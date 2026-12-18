"""Read-only main promotion report for FirstFrame. Never writes refs."""
import json
import os
import re
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = "thomasMinh1995/firstframe-ai"
WEB = "https://github.com/" + REPO
SENSITIVE = re.compile(r"(^\.github/|^deploy/|auth|security|secret|\.env|migration|sqlite|database|"
                       r"storage|schema|docker|compose|config|firebase|lock\.|requirements)", re.I)
CHECKS = {
    "checks.yml": {"backend", "frontend", "browser"},
    "screenplay-mobile.yml": {"Screenplay browser tests (320 px and 390 px)"},
    "staging.yml": {"deploy"},
}


def command(*args, allow_failure=False, env=None):
    proc = subprocess.run(args, capture_output=True, timeout=60, env=env)
    if not (allow_failure and proc.returncode == 1):
        proc.check_returncode()
    return proc.returncode, proc.stdout.decode("utf-8", "surrogateescape")


def git(*args):
    return command("git", *args)[1].rstrip("\n")


def api(path):
    log = path.endswith("/logs")
    options = ["--allow-escape-sequences"] if log else []
    endpoint = path if path == "/installation/repositories" else f"repos/{REPO}/{path}".rstrip("/")
    data = command("gh", "api", *options, endpoint)[1]
    return data if log else json.loads(data)


def verification(sha, workflow):
    path = f"actions/workflows/{workflow}/runs?branch=dev&event=push&per_page=1"
    run, = api(path)["workflow_runs"]
    if (run["head_branch"], run["event"], run["head_sha"], run["conclusion"]) != (
            "dev", "push", sha, "success"):
        raise ValueError
    number, attempt = int(run["id"]), int(run["run_attempt"])
    response = api(f"actions/runs/{number}/jobs?filter=latest&per_page=100")
    jobs = response["jobs"]
    if len(jobs) != response.get("total_count", len(jobs)):
        raise ValueError
    if not CHECKS[workflow].issubset({job["name"] for job in jobs}):
        raise ValueError
    if any(job["conclusion"] != "success" or job["head_sha"] != sha for job in jobs):
        raise ValueError
    if workflow == "staging.yml":
        deploy, = [job for job in jobs if job["name"] == "deploy"]
        step, = [s for s in deploy["steps"] if s["name"] == "Deploy and check HTTPS"]
        if deploy["run_attempt"] != attempt or step["conclusion"] != "success":
            raise ValueError
        log = api(f"actions/jobs/{int(deploy['id'])}/logs")
        # install.sh can print the marker directly after the /health JSON response.
        pattern = r"(?m)^(\d{4}-[\dT:.\-]+Z) (?:\{[^\r\n]*\})?Deployed ([a-f0-9]{40})\r?$"
        (timestamp, deployed), = re.findall(pattern, log)
        if deployed != sha or re.search(r"Dev advanced to [a-f0-9]{40}", log):
            raise ValueError
        # Actions reports step boundaries to whole seconds.
        second = timestamp[:19] + "Z"
        if not step["started_at"] <= second <= step["completed_at"]:
            raise ValueError
    return f"{WEB}/actions/runs/{number}/attempts/{attempt}"


def proposal(now):
    prefix = now.astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("sync-%Y.%m.%d.")
    numbers = [0]
    for tag in git("tag", "--list", prefix + "*").splitlines():
        suffix = tag[len(prefix):]
        if not re.fullmatch("[0-9]{3}", suffix):
            raise ValueError
        numbers.append(int(suffix))
    if max(numbers) == 999:
        raise ValueError
    return prefix + f"{max(numbers) + 1:03}"


def paths(left, right):
    return set(git("diff", "--name-only", "--no-renames", "-z", left, right, "--").split("\0")) - {""}


def conflicts(main, dev):
    # Keep synthetic merge objects out of the repository, even for a clean merge.
    with tempfile.TemporaryDirectory() as objects:
        original = Path(git("rev-parse", "--git-path", "objects")).resolve()
        env = dict(os.environ, GIT_OBJECT_DIRECTORY=objects, GIT_ALTERNATE_OBJECT_DIRECTORIES=str(original))
        status, output = command("git", "merge-tree", "--write-tree", "--name-only", "--no-messages",
                                 "-z", main, dev, env=env, allow_failure=True)
    return [name for name in output.split("\0")[1:] if name] if status else []


def history(report, main, dev):
    span = f"{main}...{dev}"
    left, right = map(int, git("rev-list", "--left-right", "--count", span).split())
    files = paths(main, dev)
    report.update(main_only=left, dev_only=right, changed_files=len(files),
                  sensitive=sorted(f for f in files if SENSITIVE.search(f)),
                  diff=f"{WEB}/compare/{main}..{dev}")
    missing, base = command("git", "merge-base", main, dev, allow_failure=True)
    if missing:
        return "unrelated", "No common ancestor"
    base = base.strip()
    if main == dev:
        return "equal", "Already synchronized"
    if left and right:
        report.update(overlap=sorted(paths(base, main) & paths(base, dev)), conflicts=conflicts(main, dev),
                      commits=git("rev-list", "--left-right", span).splitlines())
        return "diverged", "Review both histories and reconcile on dev, even if merge is clean"
    if left:
        return "main-ahead", "Review main-only changes before integrating them on dev"
    if base != main:
        raise ValueError
    if not files:
        return "history-only", "Identical trees, review history manually"
    return None


def preview(expected, now):
    report = dict(decision="blocked", reason="Missing refs, shallow history or stale workflow SHA")
    try:
        if git("rev-parse", "--is-shallow-repository") != "false":
            return report
        for branch in ("main", "dev"):
            report[branch] = git("rev-parse", "--verify", f"refs/remotes/origin/{branch}^{{commit}}")
        main, dev = report["main"], report["dev"]
        report["recovery"] = f"Back up {main} independently. Restore via a reviewed branch, never reset main."
        if dev != expected:
            return report
        report["reason"] = "Unable to compare complete history"
        stop = history(report, main, dev)
        if stop:
            report["decision"], report["reason"] = stop
            return report
        report["checks"] = {}
        for workflow in CHECKS:
            report["reason"] = f"Missing or unsuccessful dev evidence for {workflow}"
            report["checks"][workflow] = verification(dev, workflow)
        report["deployed_sha"] = dev
        report["reason"] = "Invalid or exhausted daily tag sequence"
        tag = proposal(now)
        report["reason"] = "Proposed tag already exists or could not be verified"
        if api("git/matching-refs/tags/" + tag) != []:
            return report
        report["reason"] = "Remote ref changed or unavailable"
        for branch in ("main", "dev"):
            if api("git/ref/heads/" + branch)["object"]["sha"] != report[branch]:
                return report
        report.update(decision="fast-forward", tag=tag, reason="Preview only. Separate approval required.")
    except (ValueError, TypeError, KeyError, OSError, subprocess.SubprocessError):
        pass  # Keep the phase above. Never echo raw job logs or command output.
    return report


if __name__ == "__main__":
    result = preview(os.environ["GITHUB_SHA"], datetime.now(timezone.utc))
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
        body = json.dumps(result, indent=2).replace(chr(96), "\\u0060")
        print("### Main sync preview\n\n```json\n" + body + "\n```", file=summary)
    raise SystemExit(1 if result["decision"] in {"blocked", "unrelated"} else 0)
