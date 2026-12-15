import json
import unittest
from unittest.mock import patch

import test_apply
import test_deploy
import test_inventory as fixture
from deploy.staging import cleanup as bot


class RetentionTest(unittest.TestCase):
    def setUp(self):
        self.trial = trial = test_apply.ApplyTest()
        trial.setUp()
        self.addCleanup(trial.doCleanups)
        self.vm = trial.vm
        self.vm.free = 3 * fixture.GIB
        trial.record(trial.release, "success")
        self.ledger = trial.control / "ledger.json"
        self.data = trial.root / "data" / "sentinel"
        self.data.parent.mkdir()
        self.data.write_bytes(b"keep")
        for mock in (patch.object(bot, "disk", self.vm.disk), patch.object(bot, "docker", trial.docker),
                     patch.object(bot, "busy", return_value=False), patch.object(bot.time, "time", return_value=test_apply.NOW)):
            mock.start()
            self.addCleanup(mock.stop)

    def cycle(self, request):
        return bot.cycle(self.trial.root, self.trial.home, fixture.NEXT, request)

    def assert_kept(self, report, path, sha):
        states = {r["name"]: r["state"] for r in report["resources"]}
        for name in [path.name, *(f"{role}:{sha}" for role in fixture.IMAGES)]:
            self.assertEqual(states.get(name), "keep", name)
        self.assertEqual(bot.revision(path), sha)
        self.assertEqual(self.data.read_bytes(), b"keep")

    def test_preview_keeps_release_and_both_tags_under_each_limit(self):
        before = self.ledger.read_bytes()
        for self.vm.used, self.vm.free, self.vm.inodes in ((70, 4*fixture.GIB-1, 5), (90, 5*fixture.GIB, 5),
                                                         (70, 5*fixture.GIB, 4), (70, 4*fixture.GIB, 5)):
            with self.subTest(used=self.vm.used, free=self.vm.free, inodes=self.vm.inodes):
                report = self.cycle("dry-run")
                self.assertEqual(report["status"], "ok" if self.vm.free == 4*fixture.GIB else "blocked")
                self.assertEqual([r["name"] for r in report["resources"] if r["state"] == "candidate"],
                                 [self.trial.package.name])
                self.assert_kept(report, self.trial.release, fixture.OLD)
                self.assertEqual(self.ledger.read_bytes(), before)
                self.assertTrue(self.trial.package.exists())

    def test_apply_and_scheduled_retry_can_only_clean_the_package(self):
        for request, expected in (("apply", [self.trial.package.name]), ("scheduled", []), ("apply", [])):
            result = self.cycle(request)
            self.assertEqual(result["status"], "blocked")
            self.assertEqual(result["removed"], expected)
            self.assert_kept(result, self.trial.release, fixture.OLD)
            self.assertFalse(self.trial.removed)
        self.assertFalse(self.trial.package.exists())

    def test_pressure_still_retires_the_fourth_and_its_tags(self):
        newer = self.trial.add_success(fixture.NEXT)
        expected = [self.trial.package.name, self.trial.release.name, *test_apply.TAGS]
        preview = self.cycle("dry-run")
        self.assertCountEqual([r["name"] for r in preview["resources"] if r["state"] == "candidate"], expected)
        self.assert_kept(preview, newer, fixture.NEXT)
        result = self.cycle("apply")
        self.assertCountEqual(result["removed"], expected)
        self.assert_kept(result, newer, fixture.NEXT)
        self.assertEqual(self.cycle("apply")["removed"], [])

    def test_duplicate_of_current_does_not_displace_third_revision(self):
        self.vm.free = 8 * fixture.GIB
        self.trial.add_success(fixture.CURRENT)
        self.assert_kept(self.cycle("dry-run"), self.trial.release, fixture.OLD)
        self.assertEqual(self.cycle("apply")["removed"], [self.trial.package.name])

    def test_two_pins_on_one_revision_require_two_distinct_backups(self):
        (self.trial.root / "previous/staging.env").write_text(f"FIRSTFRAME_SHA={fixture.CURRENT}\n")
        newer = self.trial.add_success(fixture.NEXT)
        report = self.cycle("apply")
        self.assertEqual(report["removed"], [self.trial.package.name])
        self.assert_kept(report, self.trial.release, fixture.OLD)
        self.assert_kept(report, newer, fixture.NEXT)

    def test_tied_legacy_releases_survive_low_space(self):
        newer = self.trial.add_success(fixture.NEXT)
        item = self.trial.items[newer.name]
        item.pop("order")
        item["ended"] = self.trial.items[self.trial.release.name]["ended"]
        self.trial.write()
        report = self.cycle("apply")
        self.assertEqual(report["removed"], [self.trial.package.name])
        self.assert_kept(report, self.trial.release, fixture.OLD)
        self.assert_kept(report, newer, fixture.NEXT)

    def test_unverified_newer_release_cannot_replace_a_usable_backup(self):
        self.vm.free = 8 * fixture.GIB
        newer = self.trial.add_success(fixture.NEXT)
        item = self.trial.items[newer.name]
        original = dict(item)
        for change in ({"images": {}}, {"files": {}}, {"incomplete": True}, {"sha": fixture.PREVIOUS},
                       {"ended": test_apply.NOW + 3600}):
            with self.subTest(key=next(iter(change))):
                self.trial.items[newer.name] = dict(original, **change)
                self.trial.write()
                result = self.cycle("dry-run")
                self.assert_kept(result, self.trial.release, fixture.OLD)
                self.assertNotIn(newer.name, [r["name"] for r in result["resources"] if r["state"] == "candidate"])
        self.assertEqual(self.cycle("apply")["removed"], [self.trial.package.name])

    def test_recheck_backup_before_expiring_a_release(self):
        newer = self.trial.add_success(fixture.NEXT)
        self.vm.free = 8 * fixture.GIB
        retire = bot.retire

        def change_after_upload(path, *args):
            removed = retire(path, *args)
            if path == self.trial.package:
                (newer / "deploy").mkdir()
            return removed

        with patch.object(bot, "retire", change_after_upload):
            result = self.cycle("apply")
        self.assertEqual(result["removed"], [self.trial.package.name])
        self.assert_kept(result, self.trial.release, fixture.OLD)
        self.assertFalse(self.trial.removed)

    def test_prepare_blocks_before_scp_even_if_third_would_free_enough(self):
        disk = self.vm.disk

        def measure(path):
            self.vm.free = (3 if self.trial.release.exists() else 7) * fixture.GIB
            return disk(path)

        with patch.object(bot, "disk", measure), patch("builtins.print"):
            rc = bot.deploy(self.trial.root, self.trial.home, fixture.NEXT, (1, 1, 1),
                            ["prepare", "42", "1", test_deploy.DIGEST])
        self.assertEqual(rc, 1)
        self.assertIs(json.loads(self.ledger.read_text())["active"], False)
        self.assertTrue(self.trial.release.exists())
        self.assertFalse(self.trial.removed or self.trial.package.exists())

    def test_finish_keeps_old_previous_when_probe_succeeded_but_space_fell(self):
        deploy = test_deploy.DeployTest()
        deploy.setUp()
        self.addCleanup(deploy.doCleanups)
        deploy.mode.write_text("apply")
        self.assertEqual(deploy.invoke("prepare"), 0)
        deploy.package.write_bytes(test_deploy.BUNDLE)
        self.assertEqual(deploy.invoke("install"), 0)
        deploy.vm.free = 3 * fixture.GIB
        with patch.object(deploy, "docker", side_effect=lambda *args: [] if args[:2] == ("image", "rm")
                          else deploy.vm.docker(*args)) as docker:
            deploy.vm.running = fixture.NEXT
            self.assertEqual(deploy.invoke("finish"), 0)
        self.assertFalse(any(call.args[:2] == ("image", "rm") for call in docker.call_args_list))
        self.assertEqual({bot.revision(p) for p in deploy.vm.releases.iterdir()},
                         {fixture.CURRENT, fixture.PREVIOUS, fixture.NEXT})
        self.assertFalse(deploy.package.exists())
        self.assertIs(json.loads(deploy.ledger.read_text())["active"], False)
