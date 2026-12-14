"""Run the actual cleanup step with a disposable, offline SSH transport."""
import json
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

WORKFLOW = Path(".github/workflows/staging-cleanup.yml")
SHA = "c" * 40
BANNER = """Generating public/private rsa key pair.
Your identification has been saved in /tmp/mock_key
Your public key has been saved in /tmp/mock_key.pub
The key fingerprint is:
SHA256:secret42
The key's randomart image is:
+---[RSA 3072]----+
|  ....=O  *      |
+----[SHA256]-----+
"""


class CleanupReportTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.summary = self.root / "summary"
        self.script = textwrap.dedent(WORKFLOW.read_text().split("        run: |\n", 1)[1].split("\n      - ", 1)[0])
        volume = dict(used_percent=81, free_bytes=5 << 30, free_inodes=2000, total_inodes=9000)
        self.report = dict(workflow=SHA, request="dry-run", mode="dry-run", status="ok", depth="full",
                           current="a"*40, previous="b"*40, last_full=0, removed=[], blockers=[],
                           resources=[dict(state="candidate", name="release.abc123", reason="verified expired")],
                           before=dict(scp=volume), after=dict(scp=volume), debug="secret42")

    def invoke(self, output, rc=0, request="dry-run"):
        self.summary.write_text("")
        env = dict(PATH="/usr/bin:/bin:/sbin", GITHUB_SHA=SHA, GITHUB_RUN_ID="99", GITHUB_RUN_ATTEMPT="2",
                   GITHUB_EVENT_NAME="schedule" if request == "scheduled" else "workflow_dispatch",
                   GITHUB_STEP_SUMMARY=str(self.summary), RUNNER_TEMP=str(self.root), GCE_PROJECT="firstframe-staging",
                   GCE_VM="firstframe-staging", GCE_ZONE="asia-southeast1-b", REQUEST=request,
                   SSH_OUTPUT=output, SSH_EXIT=str(rc))
        fake = 'gcloud() { printf "%s\\n" "$SSH_OUTPUT"; echo secret42 >&2; return "$SSH_EXIT"; }\n'
        run = subprocess.run(["bash", "-eo", "pipefail", "-c", fake+self.script], env=env, capture_output=True,
                             text=True, timeout=10)
        self.assertNotIn("secret42", self.summary.read_text()+run.stdout+run.stderr)
        self.addCleanup(self.assertFalse, list(self.root.glob("cleanup.*")), "Runner retained a report file")
        return run, self.summary.read_text()

    def test_first_connection_and_clean_response(self):
        for prefix in (BANNER, BANNER.replace("\n", "\r\n"), ""):
            with self.subTest(first=bool(prefix)):
                run, summary = self.invoke(prefix+json.dumps(self.report))
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertIn("status=ok", summary)
                self.assertIn("candidate release.abc123", summary)
                self.assertIn("free_bytes_change=0", summary)
                self.assertIn("::warning::", run.stdout)
                self.assertNotIn("mock_key", summary)

    def test_reject_ambiguous_or_invalid_reports(self):
        good = json.dumps(self.report)
        for invalid in ("", BANNER, "secret42", good+"\n"+good, good+good, "[]\n"+good, '{"broken":\n'+good,
                        good+"\nsecret42", json.dumps(dict(self.report, workflow="e"*40)),
                        json.dumps(dict(self.report, request="apply")), json.dumps(dict(self.report, removed=["unsafe"])),
                        json.dumps(dict(workflow=SHA, request="dry-run", status="ok"))):
            with self.subTest(length=len(invalid)):
                run, summary = self.invoke(invalid)
                self.assertNotEqual(run.returncode, 0)
                self.assertIn("Invalid cleanup report", run.stdout+summary)
                self.assertNotIn("status=ok", summary)

    def test_transport_failure_is_not_reported_as_success(self):
        for output in (BANNER, BANNER+json.dumps(self.report), json.dumps(self.report)):
            run, summary = self.invoke(output, rc=255)
            self.assertEqual(run.returncode, 255)
            self.assertIn("IAP", run.stdout+summary)
            self.assertNotIn("status=ok", summary)

    def test_inconsistent_status_or_mode_cannot_claim_success(self):
        for changes, rc in ((dict(status="denied"), 0), (dict(status="ok"), 1),
                            (dict(mode="off", removed=["release.abc123"]), 0), (dict(mode="other"), 0)):
            payload = dict(self.report, request="scheduled", **changes)
            run, summary = self.invoke(json.dumps(payload), rc, request="scheduled")
            self.assertNotEqual(run.returncode, 0)
            self.assertNotIn("status=ok", summary)

    def assert_invalid_report(self, payload):
        request = payload["request"]
        for prefix in ("", BANNER):
            with self.subTest(ssh_banner=bool(prefix)):
                run, summary = self.invoke(prefix+json.dumps(payload), request=request)
                self.assertNotEqual(run.returncode, 0)
                self.assertIn("Invalid cleanup report", run.stdout)
                self.assertNotIn("status=", summary)

    def quick_report(self):
        normal = dict(scp=dict(self.report["before"]["scp"], used_percent=65))
        report = dict(self.report, request="scheduled", depth="quick", mode="apply", before=normal, after=normal)
        del report["resources"]
        return report

    def test_ok_requires_empty_blockers_even_on_quick_checks(self):
        for report in (dict(self.report), self.quick_report()):
            depth = report["depth"]
            del report["blockers"]
            with self.subTest(depth=depth, blockers="missing"):
                self.assert_invalid_report(report)
            for blockers in (None, False, "invalid", {}, ["scp: insufficient capacity"]):
                with self.subTest(depth=depth, blockers=blockers):
                    self.assert_invalid_report(dict(report, blockers=blockers))

    def test_full_check_requires_a_nonempty_inventory_of_valid_rows(self):
        report = dict(self.report)
        row, = report.pop("resources")
        with self.subTest(resources="missing"):
            self.assert_invalid_report(report)
        for resources in (None, [], {}, "invalid", [None], [row, {}], [dict(row, state="other")],
                          [dict(row, name=" ")], [dict(row, name=None)], [dict(row, reason=42)],
                          [dict(row, reason="")], [dict(row, reason="first\nsecond")]):
            with self.subTest(resources=resources):
                self.assert_invalid_report(dict(report, resources=resources))

    def test_scheduled_quick_and_deferred_cannot_report_work(self):
        quick = self.quick_report()
        run, summary = self.invoke(BANNER+json.dumps(quick), request="scheduled")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("status=ok   depth=quick", summary)
        deferred = dict(workflow=SHA, request="scheduled", status="deferred", removed=[])
        for invalid in (dict(quick, resources=self.report["resources"]), dict(quick, removed=["release.abc123"]),
                        deferred, dict(deferred, depth="full"), dict(deferred, depth="none", blockers=["busy"]),
                        dict(deferred, depth="none", mode="apply", removed=["release.abc123"])):
            with self.subTest(status=invalid["status"], depth=invalid.get("depth")):
                self.assert_invalid_report(invalid)

    def test_valid_inventory_and_blocked_result_remain_visible(self):
        rows = [dict(state=state, name=f"release.abc12{i}", reason="verified")
                for i, state in enumerate(("keep", "review", "skip", "candidate"))]
        for status, rc, blockers in (("ok", 0, []), ("blocked", 1, ["scp: insufficient capacity"])):
            with self.subTest(status=status):
                payload = dict(self.report, status=status, resources=rows, blockers=blockers)
                if blockers:
                    payload["after"] = dict(scp=dict(self.report["after"]["scp"], free_bytes=3 << 30))
                run, summary = self.invoke(BANNER+json.dumps(payload), rc)
                self.assertEqual(run.returncode, rc, run.stderr)
                self.assertIn("status="+status, summary)
                for row in rows:
                    self.assertIn(row["state"]+" "+row["name"], summary)
                for blocker in blockers:
                    self.assertIn(blocker, summary)

    def test_authenticated_non_success_and_scheduled_results(self):
        for status in ("blocked", "failed", "denied", "deferred"):
            rc = 0 if status == "deferred" else 1
            payload = dict(workflow=SHA, request="dry-run", depth="none", status=status, removed=[])
            run, summary = self.invoke(BANNER+json.dumps(payload), rc)
            self.assertEqual(run.returncode, rc)
            self.assertIn("status="+status, summary)
        live = dict(self.report, request="scheduled", mode="apply", removed=["release.abc123"])
        run, summary = self.invoke(BANNER+json.dumps(live), request="scheduled")
        self.assertEqual(run.returncode, 0)
        self.assertIn("removed release.abc123", summary)
