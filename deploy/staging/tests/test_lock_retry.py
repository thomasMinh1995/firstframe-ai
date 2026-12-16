"""Run the staging step with local files, a simulated VM and a virtual retry clock."""
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

SHA = "a" * 40
SCRIPT = textwrap.dedent(Path(".github/workflows/staging.yml").read_text().rsplit("        run: |\n", 1)[1])
FAKES = r"""
unset SECONDS
SECONDS=0
record() { echo "$1" >> "$RUNNER_TEMP/events"; }
gh() {
  [[ $* == *heads/dev* ]] || return 0
  record head
  if [[ $scenario == stale && -f $RUNNER_TEMP/waited ||
        $scenario == advanced && -f $RUNNER_TEMP/maintenance/cleanup.py ]]; then
    echo bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
  else
    echo "$GITHUB_SHA"
  fi
}
sleep() {
  record "sleep-$1"
  touch "$RUNNER_TEMP/waited"
  if [[ $scenario == cancel ]]; then kill -TERM "$$"; fi
  SECONDS=$((SECONDS + $1))
}
gcloud() {
  if [[ $2 == scp ]]; then record scp; return 0; fi
  case "$*" in
    *"--deploy prepare"*) record prepare; return 0 ;;
    *"--deploy finish"*) record finish; return 0 ;;
    *"--deploy install"*) record install; cat >/dev/null; return 0 ;;
  esac
  record setup
  if [[ $scenario == ssh ]]; then return 255; fi
  if [[ $scenario == transport ]]; then echo maintenance-lock=busy; return 1; fi
  echo "Generated SSH keys"
  if [[ $scenario == missing ]]; then return 0; fi
  if [[ $scenario == duplicate ]]; then echo maintenance-lock=busy; fi
  # Redirect only the setup script's directory, then run its real branch and exit logic.
  local remote_script
  remote_script=$(printf '%s\n' "$setup" | sed "s|/srv/firstframe-staging/maintenance|$RUNNER_TEMP/maintenance|g")
  bash -ec "$vm_helpers
$remote_script" _ "$tool"
}
vm_helpers='
hostname() { echo firstframe-staging; }
stat() { echo 0:700; }
flock() {
  if [[ $scenario == denied ]]; then return 13; fi
  if [[ $scenario == always || $scenario == cancel || $scenario == stale ||
        $scenario == retry && ! -f $RUNNER_TEMP/waited ]]; then
    # Exercise the native conflicting locks on Ubuntu CI. macOS has no util-linux flock.
    if [[ -x /usr/bin/flock ]]; then
      exec 8<.
      /usr/bin/flock -n 8 || exit 70
      /usr/bin/flock "$@"
      return $?
    fi
    if [[ $* == *"-E 200"* && $* == *"-n"* ]]; then return 200; fi
    return 1
  fi
}
sha256sum() {
  if [[ $scenario == corrupt ]]; then return 1; fi
  shasum -a 256 -c --status
}
mv() { command mv "$2" "$3"; }
'
"""


class LockRetryTest(unittest.TestCase):
    def run_step(self, case):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / "staging").mkdir()
            (root / "staging/images.tar.gz").write_bytes(b"images")
            (root / "staging.tar").write_bytes(b"bundle")
            summary = root / "summary"
            env = dict(PATH="/usr/bin:/bin:/sbin", GITHUB_SHA=SHA, GITHUB_REPOSITORY="local/fixture",
                       GITHUB_STEP_SUMMARY=str(summary), GITHUB_RUN_ID="8", GITHUB_RUN_ATTEMPT="1",
                       RUNNER_TEMP=str(root), STREAM_BYTES="16", LF_ENABLED="false", scenario=case)
            proc = subprocess.run(["bash", "-eo", "pipefail", "-c", FAKES + SCRIPT], env=env,
                                  input="", text=True, capture_output=True, timeout=10)
            events = (root / "events").read_text().splitlines()
            return proc, events, summary.read_text()

    def test_busy_then_release(self):
        proc, events, summary = self.run_step("retry")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(events.count("setup"), 2)
        self.assertEqual(events.count("sleep-30"), 1)
        self.assertIn("head", events[events.index("sleep-30"):events.index("setup", events.index("setup") + 1)])
        self.assertEqual([v for v in events if v in ("prepare", "scp", "install", "finish")],
                         ["prepare", "scp", "install", "finish"])
        self.assertIn("deploy=success", summary)

    def test_deadline(self):
        proc, events, summary = self.run_step("always")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("maintenance-lock=timeout", summary)
        self.assertIn("maintenance-lock=timeout", proc.stdout)
        self.assertEqual(events.count("setup"), 30)
        self.assertEqual(events.count("sleep-30"), 30)
        self.assertFalse(set(events) & {"prepare", "finish", "scp", "install"})
        self.assertIn("cleanup=skipped", summary)

    def test_superseded_while_waiting_or_after_setup(self):
        for case in ("stale", "advanced"):
            with self.subTest(case=case):
                proc, events, summary = self.run_step(case)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertIn("deploy=skipped", summary)
                self.assertEqual(events.count("setup"), 1)
                self.assertFalse(set(events) & {"prepare", "finish", "scp", "install"})

    def test_cancel_during_wait(self):
        proc, events, summary = self.run_step("cancel")
        self.assertEqual(proc.returncode, 130)
        self.assertIn("deploy=cancelled", summary)
        self.assertNotIn("prepare", events)

    def test_permanent_errors(self):
        for case, expected in (("ssh", 255), ("transport", 1), ("denied", 13), ("corrupt", 1),
                               ("missing", 1), ("duplicate", 1)):
            with self.subTest(case=case):
                proc, events, summary = self.run_step(case)
                self.assertEqual(proc.returncode, expected, proc.stderr)
                self.assertEqual(events.count("setup"), 1)
                self.assertNotIn("sleep-30", events)
                self.assertNotIn("prepare", events)
                self.assertIn("deploy=failed", summary)
