import os
import subprocess
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

NOW = datetime(2026, 12, 14, 16, 59, tzinfo=timezone.utc)
TAG = "sync-2026.12.14.001"


def git(*args):
    return subprocess.check_output(["git", *args], text=True, stderr=subprocess.PIPE).strip()


class PreviewTest(unittest.TestCase):
    def setUp(self):
        self.assertTrue(Path("deploy/main_sync.py").is_file(),
                        "No two-way main/dev decision or staging verification on dev")
        from deploy import main_sync
        self.bot = main_sync
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(temp.name)
        git("init", "-q", "-b", "fixture")
        git("config", "user.name", "Fixture")
        git("config", "user.email", "test@example.invalid")
        git("config", "commit.gpgSign", "false")
        self.base = self.commit("main", "initial")
        self.dev = self.commit("dev", "next")
        self.receipt = f'2026-12-14T07:24:00.000Z {{"ok":true}}Deployed {self.dev}\n'
        self.run = dict(id=12, head_sha=self.dev, conclusion="success",
                        head_branch="dev", event="push", run_attempt=2)
        self.job = dict(id=44, name="deploy", head_sha=self.dev, run_attempt=2,
                        conclusion="success", steps=[dict(name="Deploy and check HTTPS", conclusion="success")])
        self.job["steps"][0].update(started_at="2026-12-14T07:22:03Z", completed_at="2026-12-14T07:24:09Z")
        self.remote_tags = []

    def commit(self, branch, value=None):
        if value:
            Path("auth.py").write_text(value)
        git("add", "auth.py")
        git("commit", "-qm", "fixture", "--allow-empty")
        sha = git("rev-parse", "HEAD")
        git("update-ref", "refs/remotes/origin/" + branch, sha)
        return sha

    def api(self, path):
        if path.startswith("actions/workflows/"):
            self.flow = path.split("/")[2]
            return {"workflow_runs": [self.run]}
        if path.startswith("actions/runs/12/jobs"):
            if self.flow != "staging.yml":
                names = (["frontend", "backend", "browser"] if self.flow == "checks.yml"
                         else ["Screenplay browser tests (320 px and 390 px)"])
                return {"jobs": [dict(self.job, name=name) for name in names]}
            return {"jobs": [self.job]}
        if path == "actions/jobs/44/logs":
            return self.receipt
        if path.startswith("git/matching-refs/tags/"):
            return self.remote_tags
        if path.startswith("git/ref/heads/"):
            return {"object": {"sha": git("rev-parse", "origin/" + path.split("/")[-1])}}
        self.fail("Unexpected network operation")

    def preview(self, now=NOW):
        before = git("show-ref")
        with patch.object(self.bot, "api", self.api):
            result = self.bot.preview(self.dev, now)
        self.assertEqual(git("show-ref"), before)
        return result

    def test_fast_forward_full_sha_and_vietnamese_day(self):
        result = self.preview()
        self.assertEqual(result["decision"], "fast-forward")
        self.assertEqual((result["main"], result["dev"]), (self.base, self.dev))
        self.assertEqual((result["main_only"], result["dev_only"]), (0, 1))
        self.assertEqual(result["sensitive"], ["auth.py"])
        self.assertEqual(result["tag"], TAG)
        git("tag", TAG)
        self.assertEqual(self.preview()["tag"], "sync-2026.12.14.002")
        self.assertEqual(self.preview(NOW.replace(hour=17, minute=0))["tag"], "sync-2026.12.15.001")
        git("tag", "sync-2026.12.14.999")
        self.assertEqual(self.preview()["decision"], "blocked")

    def test_equal_main_ahead_and_identical_content(self):
        git("update-ref", "refs/remotes/origin/main", self.dev)
        self.assertEqual(self.preview()["decision"], "equal")
        self.commit("main", "only on main")
        self.assertEqual(self.preview()["decision"], "main-ahead")
        self.dev = self.commit("dev")
        self.assertEqual(self.preview()["decision"], "history-only")

    def test_conflicts_and_clean_divergence(self):
        git("checkout", "-q", "--detach", self.base)
        self.commit("main", "different")
        result = self.preview()
        self.assertEqual(result["decision"], "diverged")
        self.assertEqual(result["conflicts"], ["auth.py"])
        git("checkout", "-q", "--detach", self.base)
        self.commit("main")
        self.assertEqual(self.preview()["decision"], "diverged")
        self.assertFalse(self.preview()["conflicts"])

    def test_unrelated_and_missing_history(self):
        git("checkout", "-q", "--orphan", "other")
        self.commit("main", "orphan")
        self.assertEqual(self.preview()["decision"], "unrelated")
        git("update-ref", "-d", "refs/remotes/origin/main")
        self.assertEqual(self.preview()["decision"], "blocked")

    def test_green_but_skipped_or_mismatched(self):
        valid = self.receipt
        for self.receipt in ("", f"Dev advanced to {self.base}.", valid.replace(self.dev, self.base),
                             valid + valid, valid + f"Dev advanced to {self.base}."):
            self.assertEqual(self.preview()["decision"], "blocked")
        self.receipt = valid
        for change in ({"run_attempt": 1}, {"conclusion": "skipped"}, {"steps": []}):
            with patch.dict(self.job, change):
                self.assertEqual(self.preview()["decision"], "blocked")
        for change in ({"head_sha": self.base}, {"event": "pull_request"}, {"conclusion": "failure"}):
            with patch.dict(self.run, change):
                self.assertEqual(self.preview()["decision"], "blocked")

    def test_marker_outside_deploy_step_and_expired_log(self):
        valid = self.receipt
        for self.receipt in (valid.replace("07:24", "07:21"), valid.replace("07:24", "07:26"), ""):
            result = self.preview()
            self.assertEqual(result["decision"], "blocked")
            self.assertNotIn("tag", result)

    def test_tag_taken_after_checkout(self):
        self.remote_tags = [{"ref": "refs/tags/" + TAG}]
        self.assertEqual(self.preview()["decision"], "blocked")

    def test_stale_or_shallow_checkout(self):
        with patch.object(self.bot, "api", self.api):
            self.assertEqual(self.bot.preview(self.base, NOW)["decision"], "blocked")
        Path(".git/shallow").write_text(self.base + "\n")
        self.assertEqual(self.preview()["decision"], "blocked")

    def test_truncated_jobs_do_not_prove_success(self):
        original = self.api

        def incomplete(path):
            result = original(path)
            if path.startswith("actions/runs/12/jobs"):
                result["total_count"] = 101
            return result

        with patch.object(self, "api", incomplete):
            self.assertEqual(self.preview()["decision"], "blocked")

    def test_remote_ref_changed_during_check(self):
        original = self.api

        def changed(path):
            if path == "git/ref/heads/dev":
                return {"object": {"sha": self.base}}
            return original(path)

        with patch.object(self, "api", changed):
            self.assertEqual(self.preview()["decision"], "blocked")


class WorkflowTest(unittest.TestCase):
    def test_manual_read_only_preview(self):
        workflow = Path(".github/workflows/sync-main.yml")
        self.assertTrue(workflow.exists(), "Missing manual read-only preview")
        source = workflow.read_text()
        for text in ["workflow_dispatch:", "refs/heads/dev", "persist-credentials: false",
                     "fetch-depth: 0", "actions: read", "contents: read", "discover -s tests/main_sync"]:
            self.assertIn(text, source)
        preview, publish = source.split("\n  publish:\n")
        self.assertNotIn("secrets", preview)
        self.assertNotIn("secrets: inherit", publish)
        for text in [": write", "id-token", "ssh ", "git push", "pull_request_target"]:
            self.assertNotIn(text, source)
