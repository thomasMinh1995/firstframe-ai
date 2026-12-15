"""Promote the approved staging commit and an immutable recovery tag together."""
import hashlib
import json
import os
import re
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from deploy.main_sync import WEB, api, command, git, preview

MAIN, DEV = "refs/heads/main", "refs/heads/dev"
TAG = re.compile(r"sync-\d{4}\.\d\d\.\d\d\.\d{3}", re.ASCII)


def require(condition):
    if not condition:
        raise ValueError("Promotion evidence did not match")


def authorize(run):
    require(os.environ.get("GITHUB_RUN_ATTEMPT", "1") == "1")
    require(api("")["permissions"]["push"] is True)
    listing = api("rules/branches/main?per_page=100")
    require(len(listing) < 100)
    rules = {rule["type"] for rule in listing}
    require({"deletion", "non_fast_forward", "update"} <= rules and "pull_request" not in rules)
    for item in api("rulesets?per_page=100"):
        if item["target"] != "tag" or item["enforcement"] != "active":
            continue
        policy = api(f"rulesets/{int(item['id'])}")
        refs = policy["conditions"]["ref_name"]
        protected = {rule["type"] for rule in policy["rules"]}
        if ("refs/tags/sync-*" in refs["include"] and not refs["exclude"] and policy["bypass_actors"] == []
                and {"update", "deletion"} <= protected):
            break
    else:
        raise ValueError
    env = api("environments/main-sync")
    require(any(r["type"] == "required_reviewers" for r in env["protection_rules"]))
    review, = [r for r in api(f"actions/runs/{run}/approvals")
               if any(e["id"] == env["id"] for e in r["environments"])]
    require(review["state"] == "approved" and review["user"]["login"])
    return review["user"]["login"]


def download(folder):
    path = folder / "main.bundle"
    command("curl", "--proto", "=https", "-fsS", "--max-time", "55", "-o", str(path),
            "--", os.environ["BACKUP_URL"])
    with path.open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == os.environ["BACKUP_SHA256"])
    return path


def recovery(remote, old):
    for line in git("for-each-ref", "--format=%(refname:strip=2) %(*objectname)", "refs/tags/sync-*").splitlines():
        tag, _, target = line.partition(" ")
        if TAG.fullmatch(tag) and target == old:
            ref = "refs/tags/" + tag
            previous = json.loads(git("cat-file", "tag", ref).split("\n\n", 1)[1])["main"]
            require(re.fullmatch("[a-f0-9]{40}", previous) and previous != old)
            git("merge-base", "--is-ancestor", previous, old)
            receipt(remote, refs(remote, ref), previous, old, tag)
            return tag
    # Bootstrap from a separately stored bundle, with no borrowed Git objects.
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        bundle = download(folder)
        git("clone", "--bare", "-q", "--branch", "main", str(bundle), str(folder / "check"))
        repo = ("-C", str(folder / "check"))
        git(*repo, "fsck", "--strict")
        require(git(*repo, "rev-parse", MAIN) == old)
    return old


def refs(remote, ref):
    lines = git("ls-remote", remote, MAIN, DEV, ref, ref + "^{}")
    return {key: sha for sha, key in (line.split() for line in lines.splitlines())}


def send(remote, old, dev, ref, oid):
    # Validate the advertised values from this very push. Even a fast-forward
    # from a different ancestor, or a push offering just one ref, must fail.
    expected = sorted([[dev, MAIN, old], [oid, ref, "0" * 40]])
    with tempfile.TemporaryDirectory() as directory:
        hook = Path(directory) / "pre-push"
        hook.write_text("#!/usr/bin/env python3\nimport subprocess, sys\n"
                        f"if sorted(s.split()[1:] for s in sys.stdin) != {expected!r}: sys.exit(1)\n"
                        f"live = subprocess.check_output(['git', 'ls-remote', sys.argv[2], '{DEV}'], timeout=20)\n"
                        f"sys.exit(live.split() != [b'{dev}', b'{DEV}'])\n")
        hook.chmod(0o700)
        git("-c", f"core.hooksPath={directory}", "push", "--atomic", "--no-follow-tags",
            remote, f"{dev}:{MAIN}", f"{oid}:{ref}")


def receipt(remote, state, old, dev, tag):
    ref = "refs/tags/" + tag
    require(state.get(MAIN) == state.get(ref + "^{}") == dev)
    git("fetch", "--no-tags", remote, ref)
    require(git("rev-parse", "FETCH_HEAD") == state[ref])
    require(refs(remote, ref) == state)
    head, body = git("cat-file", "tag", state[ref]).split("\n\n", 1)
    require(head.startswith(f"object {dev}\ntype commit\ntag {tag}\n"))
    data = json.loads(body)
    require((data["main"], data["dev"], data["tag"]) == (old, dev, tag))
    require(data["approved_by"] and data["checks"] and re.fullmatch(re.escape(WEB) + "/actions/runs/[0-9]+", data["run"]))
    return dict(data, oid=state[ref])


def publish(remote, confirmation, expected, run):
    print("Checking the requested main, dev and tag against the remote.")
    old, dev, tag = confirmation.split()
    require(re.fullmatch("[0-9a-f]{40}", old) and re.fullmatch("[0-9a-f]{40}", dev))
    require(old != dev and dev == expected and TAG.fullmatch(tag))
    ref = "refs/tags/" + tag
    initial = refs(remote, ref)
    if ref in initial:
        print("Tag exists. Verifying the original receipt without pushing.")
        return receipt(remote, initial, old, dev, tag)
    require(initial.get(MAIN) == old and initial.get(DEV) == dev)
    git("merge-base", "--is-ancestor", old, dev)
    require(git("rev-parse", old + "^{tree}") != git("rev-parse", dev + "^{tree}"))
    print("Verifying the recovery tag or independent backup.")
    backup = recovery(remote, old)
    print("Checking write permission, protection rules and environment approval.")
    reviewer = authorize(run)
    print("Rechecking the approved version and staging evidence.")
    report = preview(dev, datetime.now(timezone.utc))
    require(report["decision"] == "fast-forward" and report["deployed_sha"] == dev and report["checks"])
    require((report["main"], report["dev"], report["tag"]) == (old, dev, tag))
    data = dict(main=old, dev=dev, tag=tag, checks=report["checks"], approved_by=reviewer,
                run=f"{WEB}/actions/runs/{run}", recovery=backup)
    text = (f"object {dev}\ntype commit\ntag {tag}\ntagger FirstFrame <sync@users.noreply.github.com> "
            f"{int(time.time())} +0000\n\n{json.dumps(data, sort_keys=True)}\n")
    oid = subprocess.run(["git", "mktag"], input=text, capture_output=True, text=True,
                         check=True, timeout=10).stdout.strip()
    require(refs(remote, ref) == initial)
    print("Submitting the atomic update and checking the receipt.")
    try:
        send(remote, old, dev, ref, oid)
    except subprocess.SubprocessError:
        pass  # A lost acknowledgement is ambiguous. Never retry a partial push.
    after = refs(remote, ref)
    require(after.get(ref) == oid)
    return receipt(remote, after, old, dev, tag)


if __name__ == "__main__":
    try:
        require(os.environ["GH_TOKEN"])
        os.environ.update(GIT_TERMINAL_PROMPT="0", GIT_CONFIG_COUNT="1",
                          GIT_CONFIG_KEY_0="credential.https://github.com.helper",
                          GIT_CONFIG_VALUE_0="!gh auth git-credential")
        result = publish(WEB + ".git", os.environ["CONFIRMATION"], os.environ["GITHUB_SHA"],
                         int(os.environ["GITHUB_RUN_ID"]))
        (Path(os.environ["RUNNER_TEMP"]) / "receipt.json").write_text(json.dumps(result, indent=2))
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
            print(f"Verified {result['tag']} at {result['dev']} (tag object {result['oid']})", file=summary)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, subprocess.SubprocessError):
        raise SystemExit("Sync unconfirmed. Inspect main and the requested tag before a new preview.") from None
