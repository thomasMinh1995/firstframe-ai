import hashlib
import json
import os
import subprocess
import textwrap
import unittest
from contextlib import redirect_stderr
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import test_inventory as fixture
from deploy.staging import cleanup as bot

WORKFLOW = Path(".github/workflows/staging-cleanup.yml")
THREE = int(datetime(2026, 12, 14, 20, tzinfo=timezone.utc).timestamp())  # 03:00 in Vietnam
SIX = 21600


class ActionsTest(unittest.TestCase):
    def setUp(self):
        self.vm = fixture.InventoryTest()
        self.vm.setUp()
        self.addCleanup(self.vm.doCleanups)
        self.root, self.home = self.vm.root, self.vm.home
        self.control = self.root / "maintenance"
        self.control.mkdir(mode=0o700)
        self.mode = self.control / "mode"
        self.ledger = self.control / "ledger.json"
        bot.save(self.control, dict(active=False, items={}))

    def cycle(self, at=THREE, request="scheduled"):
        self.assertTrue(hasattr(bot, "cycle"), "Missing independent disk check on dev")
        with patch.object(bot, "docker", self.vm.docker), patch.object(bot, "disk", self.vm.disk), \
                patch.object(bot, "busy", return_value=False), patch.object(bot.time, "time", return_value=at):
            result = bot.cycle(self.root, self.home, fixture.NEXT, request)
        self.assertNotIn("secret42", json.dumps(result))
        return result

    def test_gemini_routing_only_after_build(self):
        flow = Path(".github/workflows/staging.yml").read_text()
        build, deploy = flow.split("      - name: Deploy and check HTTPS")
        for field in ("GEMINI_API_KEY", "GEMINI_BACKEND", "VERTEX_PROJECT_ID", "VERTEX_LOCATION"):
            self.assertNotIn(field, build)
        self.assertIn("vars.GEMINI_BACKEND || 'developer'", deploy)
        common = "vars.STAGING_AI_PROVIDER == 'gemini' && "
        for field, condition, source in (
            ("GEMINI_API_KEY", "(!vars.GEMINI_BACKEND || vars.GEMINI_BACKEND == 'developer')", "secrets"),
            ("VERTEX_PROJECT_ID", "vars.GEMINI_BACKEND == 'vertex'", "secrets"),
            ("VERTEX_LOCATION", "vars.GEMINI_BACKEND == 'vertex'", "vars"),
        ):
            expected = common + condition + " && " + source + "." + field + " || ''"
            self.assertIn(field + ": ${{ " + expected + " }}", deploy)
            self.assertEqual(flow.count(source + "." + field), 1)
        self.assertLess(deploy.index("bash deploy/staging/runtime.sh"), deploy.index("cat deploy/staging/install.sh"))

    def test_schedule_and_privilege_boundary(self):
        self.assertIn("      - .github/workflows/staging-cleanup.yml", Path(".github/workflows/staging.yml").read_text())
        flow = WORKFLOW.read_text()
        for required in ("0 20 * * *", "0 2,8,14 * * *", "workflow_dispatch:", "default: dry-run",
                         "github.repository == 'thomasMinh1995/firstframe-ai'", "github.ref == 'refs/heads/dev'",
                         "github.event.repository.default_branch == 'dev'", "vars.FIRSTFRAME_STAGING_ENABLED == 'true'",
                         "vars.FIRSTFRAME_CLEANUP_SCHEDULE_ENABLED == 'true'", "github.event_name == 'schedule'",
                         "github.event_name == 'workflow_dispatch'", "group: firstframe-staging-cleanup",
                         "cancel-in-progress: false", "environment: staging", "contents: read", "id-token: write",
                         "--tunnel-through-iap", "GITHUB_STEP_SUMMARY"):
            self.assertIn(required, flow)
        self.assertEqual(flow.count("cron:"), 2)
        for forbidden in ("contents: write", "pull_request:", "push:", "docker compose", "compute scp", "install.sh"):
            self.assertNotIn(forbidden, flow)

    def test_vietnam_day_and_missed_full_check(self):
        self.assertEqual(self.cycle(THREE-1)["depth"], "full")
        self.assertEqual(self.cycle()["depth"], "full")
        for offset in (1, SIX, 2*SIX, 3*SIX):
            self.assertEqual(self.cycle(THREE+offset)["depth"], "quick")
        self.assertEqual(self.cycle(THREE+5*SIX)["depth"], "full")
        self.assertEqual(self.cycle(THREE+5*SIX+10)["depth"], "quick")

    def test_quick_escalation_and_recheck(self):
        self.assertEqual(self.cycle()["status"], "ok")
        self.vm.used = 80
        self.assertEqual(self.cycle(THREE+SIX)["depth"], "full")
        self.vm.used, self.vm.free = 79, 4*fixture.GIB-1
        result = self.cycle(THREE+2*SIX)
        self.assertEqual((result["depth"], result["status"]), ("full", "blocked"))
        self.vm.free, self.vm.inodes = 6*fixture.GIB, 4
        self.assertEqual(self.cycle(THREE+2*SIX)["status"], "blocked")
        self.vm.inodes = 5
        self.assertEqual(self.cycle(THREE+3*SIX)["depth"], "full")
        self.assertEqual(self.cycle(THREE+3*SIX+1)["depth"], "quick")

    def test_local_authority_and_serving_sha(self):
        package = self.home / ".firstframe-staging-51-1.tar"
        package.write_bytes(b"fixture")
        record = dict(status="closed", ended=THREE-1, files=bot.fingerprint(package, self.home.stat().st_uid))
        bot.save(self.control, dict(active=False, items={package.name: record}))
        original = self.ledger.read_bytes()
        for mode in ("off", "dry-run"):
            self.mode.write_text(mode)
            self.assertEqual(self.cycle(request="apply")["status"], "denied")
            self.assertTrue(package.exists())
        self.mode.write_text("apply")
        result = self.cycle(request="dry-run")
        self.assertEqual((result["current"], result["workflow"]), (fixture.CURRENT, fixture.NEXT))
        candidates = [row["name"] for row in result["resources"] if row["state"] == "candidate"]
        self.assertEqual(candidates, [package.name])
        self.assertEqual(self.ledger.read_bytes(), original)
        self.assertTrue(package.exists())
        applied = self.cycle(request="apply")
        self.assertEqual(applied["removed"], [package.name])
        self.assertFalse(package.exists())
        self.assertEqual(self.cycle(request="apply")["removed"], [])
        self.assertEqual(self.cycle()["depth"], "full")

    def test_preview_matches_removed_tags_and_respects_other_references(self):
        import test_apply
        trial = test_apply.ApplyTest()
        trial.setUp()
        self.addCleanup(trial.doCleanups)

        def preview():
            result = bot.cycle(trial.root, trial.home, fixture.NEXT, "dry-run")
            self.assertEqual(result["status"], "ok")
            self.assertFalse(trial.removed)
            return {row["name"] for row in result["resources"] if row["state"] == "candidate"}

        with patch.object(bot, "docker", trial.docker), patch.object(bot, "disk", trial.vm.disk), \
                patch.object(bot, "busy", return_value=False), patch.object(bot.time, "time", return_value=test_apply.NOW):
            planned = preview()
            self.assertTrue(set(test_apply.TAGS) <= planned)
            protected = trial.vm.protected
            trial.vm.protected = fixture.image_id(fixture.IMAGES[0], fixture.OLD)
            self.assertEqual(preview(), planned - {test_apply.TAGS[0]})
            trial.vm.protected = protected
            other = trial.vm.releases / "release.zzzzzz"
            other.mkdir()
            (other / "staging.env").write_text(f"FIRSTFRAME_SHA={fixture.OLD}\n")
            self.assertEqual(preview(), planned - set(test_apply.TAGS))
            other.rename(trial.root / "outside")
            result = bot.cycle(trial.root, trial.home, fixture.NEXT, "apply")
            self.assertEqual(result["status"], "ok")
            self.assertCountEqual(planned, result["removed"])

    def test_same_second_successes_keep_the_latest_regardless_of_folder_name(self):
        items = {}
        for name, sha in (("release.zzzzzz", fixture.OLD), ("release.111111", fixture.NEXT)):
            path = self.vm.releases / name
            path.mkdir()
            (path / "staging.env").write_text(f"FIRSTFRAME_SHA={sha}\n")
            with patch.object(bot.time, "time", return_value=THREE):
                bot.record_release(items, path, sha, self.vm.report(), "success")
        bot.save(self.control, dict(active=False, items=items))
        rows = {r["name"]: r["state"] for r in self.cycle(request="dry-run")["resources"]}
        self.assertEqual((rows["release.zzzzzz"], rows["release.111111"]), ("candidate", "keep"))

    def test_deploy_wins_and_failure_does_not_satisfy_schedule(self):
        self.cycle()
        with bot.locked(self.control):
            self.assertEqual(self.cycle(THREE+SIX)["status"], "deferred")
        self.assertEqual(self.cycle(THREE+2*SIX)["depth"], "full")
        ledger = json.loads(self.ledger.read_text())
        bot.save(self.control, dict(ledger, active={"phase": "install"}))
        self.assertEqual(self.cycle(THREE+4*SIX)["status"], "deferred")
        bot.save(self.control, ledger)
        running = self.vm.running
        self.vm.running = fixture.OLD
        self.assertEqual(self.cycle(THREE+4*SIX)["status"], "failed")
        self.vm.running = running
        self.assertEqual(self.cycle(THREE+5*SIX)["depth"], "full")

    def test_backlog_and_emergency_stop(self):
        self.cycle()
        with patch.object(bot, "inventory", side_effect=AssertionError("Not a quick check")):
            self.assertEqual(self.cycle(THREE+SIX)["depth"], "quick")
        package = self.home / ".firstframe-staging-44-2.tar"
        package.write_bytes(b"fake")
        ledger = json.loads(self.ledger.read_text())
        ledger["items"][package.name] = dict(status="closed", ended=THREE, files=bot.fingerprint(package, os.geteuid()))
        bot.save(self.control, ledger)
        self.mode.write_text("off")
        self.assertEqual(self.cycle(THREE+2*SIX)["depth"], "full")
        self.assertTrue(package.exists())
        self.mode.write_text("apply")
        self.assertEqual(self.cycle(THREE+2*SIX)["removed"], [package.name])
        self.assertEqual(self.cycle(THREE+3*SIX)["depth"], "quick")

    def test_cli_rejects_stale_tool_and_mixed_arguments(self):
        self.assertTrue(hasattr(bot, "cycle"), "No versioned check available")
        digest = hashlib.sha256(Path(bot.__file__).read_bytes()).hexdigest()
        args = ["cleanup.py", "--sha", fixture.NEXT, "--cycle", "dry-run", "--tool"]
        with patch.dict(os.environ, SUDO_UID="501"), patch.object(bot.os, "geteuid", return_value=0), \
                patch.object(bot.socket, "gethostname", return_value="firstframe-staging"), \
                patch.object(bot.pwd, "getpwuid", return_value=type("User", (), {"pw_dir": self.home})), \
                patch.object(Path, "stat", return_value=type("Info", (), {"st_uid": 501})), \
                patch.object(bot, "cycle") as handler, redirect_stderr(StringIO()):
            for tail in [["bad"], [digest, "--apply"], [digest, "--deploy", "prepare"]]:
                with patch("sys.argv", args+tail), self.assertRaises(SystemExit):
                    bot.main()
            handler.assert_not_called()

    def test_iap_failure_redacts_output_and_refuses_unsafe_mode(self):
        self.assertTrue(WORKFLOW.exists(), "Missing cleanup workflow on dev")
        script = textwrap.dedent(WORKFLOW.read_text().split("        run: |\n", 1)[1].split("\n      - ", 1)[0])
        summary = self.root / "summary"
        env = dict(PATH="/usr/bin:/bin:/sbin", GITHUB_SHA=fixture.NEXT, GITHUB_RUN_ID="3", GITHUB_RUN_ATTEMPT="2",
                   GITHUB_EVENT_NAME="workflow_dispatch", GITHUB_STEP_SUMMARY=str(summary), RUNNER_TEMP=str(self.root),
                   GCE_PROJECT="firstframe-staging", GCE_VM="firstframe-staging", GCE_ZONE="asia-southeast1-b")
        fake = 'gcloud() { echo called >> "$RUNNER_TEMP/trace"; echo secret42; echo secret42 >&2; return 17; }\n'
        for mode in ("dry-run", "apply; echo bad"):
            result = subprocess.run(["bash", "-eo", "pipefail", "-c", fake+script], env=dict(env, REQUEST=mode),
                                    text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("secret42", result.stdout+result.stderr+summary.read_text())
        self.assertEqual((self.root / "trace").read_text().splitlines(), ["called"])
        summary.write_text("")
        env.update(REQUEST="dry-run", RESPONSE=json.dumps(dict(self.cycle(request="dry-run"), debug="secret42")))
        fake = 'gcloud() { echo "$RESPONSE"; }\n'
        result = subprocess.run(["bash", "-eo", "pipefail", "-c", fake+script], env=env, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("current="+fixture.CURRENT, summary.read_text())
        self.assertIn("free_inodes=", summary.read_text())
        self.assertNotIn("secret42", summary.read_text()+result.stdout+result.stderr)
