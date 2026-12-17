"""Timer contract with isolated inventory and a simulated deployment account."""
import hashlib
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import test_apply
import test_deploy
import test_inventory as fixture
from deploy.staging import cleanup as bot

UNITS = Path("deploy/staging/systemd")
NAME = "firstframe-staging-cleanup"
CALENDAR = "*-*-* 03,09,15,21:00:00 Asia/Ho_Chi_Minh"
SIX = 21600


class TimerTest(unittest.TestCase):
    def setUp(self):
        t = self.t = test_apply.ApplyTest()
        t.setUp()
        self.addCleanup(t.doCleanups)
        self.ledger = t.control / "ledger.json"
        if os.geteuid() == 0:
            for path in (t.home, t.package):
                os.chown(path, 12345, -1)
            t.items[t.package.name]["files"] = bot.fingerprint(t.package, 12345)
            t.write()
        self.identity = dict(sha=fixture.CURRENT, uid=t.home.stat().st_uid, home=str(t.home),
                             tool=hashlib.sha256(Path(bot.__file__).read_bytes()).hexdigest())
        self.write_identity()

    def write_identity(self, **changes):
        ledger = json.loads(self.ledger.read_bytes())
        bot.save(self.t.control, dict(ledger, timer=dict(self.identity, **changes)))

    def tick(self, at=test_apply.NOW, request="scheduled"):
        self.assertTrue(hasattr(bot, "timer_cycle"), "No local timer entry point")
        t = self.t
        with patch.object(bot, "docker", t.docker), patch.object(bot, "disk", t.vm.disk), \
                patch.object(bot, "busy", return_value=False), patch.object(bot.time, "time", return_value=at), \
                patch.object(bot.pwd, "getpwuid", return_value=SimpleNamespace(pw_dir=str(t.home))):
            return bot.timer_cycle(t.root, request)

    def test_service_and_vietnam_calendar(self):
        timer = UNITS / (NAME + ".timer")
        service = UNITS / (NAME + ".service")
        self.assertTrue(timer.exists() and service.exists(), "Missing systemd units")
        for line in ("OnCalendar=" + CALENDAR, "Persistent=true", "WantedBy=timers.target"):
            self.assertIn(line, timer.read_text().splitlines())
        unit = service.read_text()
        for line in ("Type=oneshot", "ConditionHost=firstframe-staging", "UMask=0077",
                     "ExecStart=/usr/bin/python3 -IB /srv/firstframe-staging/maintenance/cleanup.py --timer scheduled"):
            self.assertIn(line, unit.splitlines())
        self.assertNotIn("SUDO_UID", unit)
        if shutil.which("systemd-analyze"):
            subprocess.run(["systemd-analyze", "verify", str(service), str(timer)], check=True)
            output = subprocess.check_output(["systemd-analyze", "calendar", "--base-time=2026-12-16 19:59:00 UTC",
                                              "--iterations=4", CALENDAR], text=True, env={"TZ": "UTC", "LC_ALL": "C"})
            for hour in ("20", "02", "08", "14"):
                self.assertIn(hour + ":00:00 UTC", output)

    def test_bind_only_served_deployment(self):
        d = test_deploy.DeployTest()
        d.setUp()
        self.addCleanup(d.doCleanups)
        self.assertEqual(d.invoke("prepare"), 0)
        self.assertEqual(d.invoke("finish"), 0)
        self.assertNotIn("timer", json.loads(d.ledger.read_text()))
        self.assertEqual(d.invoke("prepare"), 0)
        d.package.write_bytes(test_deploy.BUNDLE)
        self.assertEqual(d.invoke("install"), 0)
        self.assertEqual(d.invoke("finish"), 0)
        saved = json.loads(d.ledger.read_text())
        self.assertIn("timer", saved)
        self.assertEqual(saved["timer"], dict(sha=fixture.NEXT, uid=d.home.stat().st_uid,
                                              home=str(d.home), tool=self.identity["tool"]))

    def test_install_requires_deployed_dev_and_disabled_actions(self):
        path = UNITS / "stage-units.sh"
        self.assertTrue(path.is_file(), "Missing isolated installation step")
        mocks = r"""
gh() {
  case "$*" in
    *heads/dev*) echo "$sha_fixture" ;;
    *actions/variables*) echo "$enabled_fixture" ;;
    *"run list"*) echo "$status_fixture" ;;
    *) return 2 ;;
  esac
}
git() {
  if [[ $1 == rev-parse ]]; then echo "$head_fixture"; else cat "${2#*:}"; fi
}
gcloud() { cat > "$capture"; }
"""
        with tempfile.TemporaryDirectory() as temp:
            capture = Path(temp) / "remote"
            for head, status, enabled in ((fixture.OLD, "success", "false"), (fixture.CURRENT, "failure", ""),
                                          (fixture.CURRENT, "success", "true"), (fixture.CURRENT, "success", "")):
                env = dict(PATH="/usr/bin:/bin", sha_fixture=fixture.CURRENT, head_fixture=head,
                           enabled_fixture=enabled, status_fixture=status, capture=str(capture))
                result = subprocess.run(["bash", "-c", mocks + path.read_text()], env=env, capture_output=True)
                allowed = head == fixture.CURRENT and status == "success" and not enabled
                self.assertEqual(result.returncode == 0, allowed, result.stderr)
                self.assertEqual(capture.exists(), allowed)
            script = capture.read_text()
            self.assertIn("--timer dry-run", script)
            self.assertNotIn("systemctl enable", script)
            self.assertNotIn("systemctl start", script)

    def test_preview_full_quick_duplicate_and_catch_up(self):
        t = self.t
        t.record(t.release, "success")
        self.write_identity()
        original = self.ledger.read_bytes()
        report = self.tick(request="dry-run")
        self.assertEqual((report["status"], report["removed"]), ("ok", []))
        self.assertEqual(original, self.ledger.read_bytes())
        self.assertTrue(t.package.exists())
        self.assertNotIn("resources", report)
        self.assertNotIn(str(t.home), json.dumps(report))
        self.assertEqual(report.get("candidate_names"), [t.package.name])
        first = self.tick()
        self.assertNotIn("candidate_names", first)
        self.assertEqual((first["status"], first["depth"]), ("ok", "full"))
        self.assertEqual(first["removed"], [t.package.name])
        self.assertFalse(t.package.exists())
        self.assertTrue(t.release.exists())
        self.assertFalse(t.removed)
        with patch.object(bot, "sweep", side_effect=AssertionError("duplicate sweep")):
            self.assertEqual(self.tick()["status"], "duplicate")
        at = test_apply.NOW
        self.assertEqual(self.tick(at + SIX)["depth"], "quick")
        self.assertEqual(self.tick(at + 3*SIX)["depth"], "full")

    def test_next_slot_handles_a_fourth_release_left_after_deployment(self):
        t = self.t
        t.record(t.release, "success")
        third = t.add_success(fixture.NEXT)
        self.write_identity()
        ledger = json.loads(self.ledger.read_bytes())
        del ledger["items"][t.package.name]
        now = test_apply.NOW
        bot.save(t.control, dict(ledger, schedule=dict(full=now, slot=bot.schedule_window(now)[1])))
        report = self.tick(now + SIX)
        self.assertEqual((report["status"], report["depth"]), ("ok", "full"))
        self.assertTrue(third.exists())
        self.assertFalse(t.release.exists())
        self.assertCountEqual(t.removed, test_apply.TAGS)

    def test_preview_names_only_eligible_resources(self):
        report = self.tick(request="dry-run")
        self.assertCountEqual(report.get("candidate_names", []),
                              [self.t.package.name, self.t.release.name, *test_apply.TAGS])
        self.assertNotIn("private", json.dumps(report))
        self.assertTrue(self.t.release.exists())
        self.assertFalse(self.t.removed)

    def test_refuse_unverified_context(self):
        for bad in (dict(uid=0), dict(uid=self.identity["uid"]+1), dict(sha=fixture.OLD),
                    dict(home="/root"), dict(tool="0"*64)):
            with self.subTest(bad=bad):
                self.write_identity(**bad)
                original = self.ledger.read_bytes()
                self.assertEqual(self.tick()["status"], "failed")
                self.assertEqual(original, self.ledger.read_bytes())
        self.t.write()
        self.assertEqual(self.tick()["status"], "failed")
        self.assertTrue(self.t.package.exists())

    def test_modes_and_busy(self):
        with bot.locked(self.t.control):
            self.assertEqual(self.tick()["status"], "deferred")
        self.t.mode.write_text("off")
        before = self.ledger.read_bytes()
        self.assertEqual(self.tick()["status"], "off")
        self.assertEqual(self.ledger.read_bytes(), before)
        self.t.mode.unlink()
        self.assertEqual(self.tick()["mode"], "dry-run")
        self.t.write(active={"phase": "upload"})
        self.assertEqual(self.tick()["status"], "deferred")
        self.assertTrue(self.t.package.exists())

    def test_cli_without_sudo_environment(self):
        self.assertTrue(hasattr(bot, "timer_cycle"), "No local timer entry point")
        args = ["cleanup.py", "--timer", "scheduled"]
        with patch.dict(os.environ, {}, clear=True), patch.object(bot.os, "geteuid", return_value=0), \
                patch.object(bot.socket, "gethostname", return_value="firstframe-staging"), \
                patch.object(bot, "timer_cycle") as handler, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            for extra in (["--apply"], ["--sha", fixture.NEXT], ["--cycle", "apply"]):
                with patch("sys.argv", args + extra), self.assertRaises(SystemExit):
                    bot.main()
            with patch("sys.argv", args), patch.object(bot.socket, "gethostname", return_value="other"), \
                    self.assertRaises(SystemExit):
                bot.main()
            handler.assert_not_called()
            for status, rc in (("ok", 0), ("blocked", 1), ("failed", 1), ("deferred", 0), ("duplicate", 0)):
                handler.return_value = dict(status=status)
                with patch("sys.argv", args):
                    self.assertEqual(bot.main(), rc)
