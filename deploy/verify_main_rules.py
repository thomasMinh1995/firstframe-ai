"""Run from a trusted checkout on the owner's machine. GET only, never approves."""
import argparse
import json
import os
import subprocess
import time

from deploy.main_sync import REPO, api, command
from deploy.main_rules import ENVIRONMENT, OWNER, comment, require, versions


def attest(read, run, old, dev, tag):
    revisions = versions(read, owner=True)
    return comment(run, old, dev, tag, int(time.time()), revisions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-locked", action="store_true")
    parser.add_argument("request", nargs="*", metavar="RUN_MAIN_DEV_TAG")
    args = parser.parse_args()
    require(not os.getenv("GITHUB_ACTIONS") and os.getenv("GH_HOST", "github.com") == "github.com")
    require(json.loads(command("gh", "api", "user")[1])["id"] == OWNER)
    if args.check_locked:
        require(not args.request)
        versions(api, owner=True, locked=True)
        print("All four rulesets locked. No approval issued.")
        return
    number, old, dev, tag = args.request
    run = int(number)
    info = api(f"actions/runs/{run}")
    require(info["repository"]["full_name"] == REPO and info["id"] == run and info["run_attempt"] == 1)
    require(info["path"] == ".github/workflows/sync-main.yml" and info["event"] == "workflow_dispatch")
    require(info["head_branch"] == "dev" and info["head_sha"] == dev and info["status"] == "waiting")
    pending = api(f"actions/runs/{run}/pending_deployments")
    require(any(p["environment"]["id"] == ENVIRONMENT and p["current_user_can_approve"] for p in pending))
    for branch, sha in (("main", old), ("dev", dev)):
        require(api("git/ref/heads/" + branch)["object"]["sha"] == sha)
    proof = attest(api, run, old, dev, tag)
    print(f"{REPO} run {run} main {old} dev {dev} tag {tag}")
    print(proof)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.SubprocessError):
        raise SystemExit("Check owner, waiting run, refs and all four rulesets. No approval issued.") from None
