import json
import os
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


class RebuildTest(unittest.TestCase):
    def setUp(self):
        self.f = f = fixture.Repeat(self)
        self.t = t = f.trial
        for folder, sha in bot.releases(t.root).values():
            bot.record_release(t.items, folder, sha, t.vm.report(), "success")
        t.write()

    def candidates(self):
        before = self.f.ledger.read_bytes()
        result = self.f.cycle()
        self.assertEqual(result["status"], "ok")
        self.assertEqual(before, self.f.ledger.read_bytes())
        return [r["name"] for r in result["resources"] if r["state"] == "candidate"]

    def debt(self):
        return json.loads(self.f.ledger.read_bytes())["rebuilds"][fixture.OLD]

    def test_expired_rebuild_retires_a_then_b_tags_and_preserves_ids(self):
        f, t = self.f, self.t
        expected = [f.a, *test_apply.TAGS, *sorted(f.old.values())]
        self.assertCountEqual(self.candidates(), expected)
        self.assertTrue(t.release.exists())
        result = f.cycle("apply")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["removed"], expected)
        self.assertFalse(t.release.exists())
        self.assertEqual(t.removed, test_apply.TAGS)
        archived = f.at_removal[0]
        self.assertEqual(archived["records"][f.a]["images"], f.old)
        self.assertEqual(archived["records"][f.b]["images"], f.live)
        self.assertEqual(archived["done"], test_apply.TAGS)
        self.assertFalse(json.loads(f.ledger.read_bytes()).get("rebuilds"))
        self.assertEqual(self.candidates(), [])
        self.assertEqual(f.cycle("apply")["removed"], [])
        self.assertTrue(f.backup.exists() and t.partial.exists())

    def test_one_role_reused(self):
        tag = test_apply.TAGS[1]
        self.t.items[self.f.a]["images"][tag] = self.f.live[tag]
        self.t.write()
        single = self.f.old[test_apply.TAGS[0]]
        self.assertEqual(self.f.cycle("apply")["removed"], [self.f.a, *test_apply.TAGS, single])
        self.assertEqual(self.f.at_removal[0]["records"][self.f.a]["images"][tag], self.f.live[tag])

    def test_missing_history_new_alias_tied_backup_and_mount(self):
        f, t = self.f, self.t
        for item, diff in ((f.b, {"order": 1}), (f.b, {"status": "failed"}),
                           (f.a, {"images": {}}), (f.a, {"files": {}}),
                           (f.backup.name, {"order": 2}), (f.backup.name, {"images": {}})):
            with self.subTest(diff=diff), patch.dict(t.items[item], diff):
                t.write()
                self.assertNotIn(f.a, self.candidates())
                self.assertEqual(f.cycle("apply")["removed"], [])
        t.write()
        for mock in (patch.object(f, "extra", ["other:hold"]),
                     patch.object(t.vm, "protected", next(iter(f.old.values()))),
                     patch.object(t.vm, "mounts", [{"Type": "bind", "Source": str(t.release)}])):
            with mock:
                self.assertEqual(self.candidates(), [])
                self.assertEqual(f.cycle("apply")["removed"], [])
        self.assertTrue(t.release.exists())

    def test_conflicting_ledger_and_unknown_same_sha_folder(self):
        f, t = self.f, self.t
        other = dict(t.items[f.a], sha=fixture.NEXT, status="retired")
        with patch.dict(t.items, {"release.001100": other}):
            t.write()
            self.assertNotIn(f.a, self.candidates())
            self.assertNotIn(f.a, f.cycle("apply")["removed"])
        t.write()
        (t.partial / "staging.env").write_text(f"FIRSTFRAME_SHA={fixture.OLD}\n")
        self.assertEqual(self.candidates(), [])
        self.assertEqual(f.cycle("apply")["removed"], [])

    def test_both_pins_same_sha_and_incoming(self):
        t = self.t
        with patch("builtins.print"):
            self.assertEqual(bot.deploy(t.root, t.home, fixture.OLD, (1, 1, 1),
                                        ["prepare", "42", "1", test_deploy.DIGEST]), 0)
        self.assertTrue(t.release.exists())
        (t.root / "previous/staging.env").write_text(f"FIRSTFRAME_SHA={fixture.CURRENT}\n")
        previous = (t.root / "previous").resolve()
        bot.record_release(t.items, previous, fixture.CURRENT, t.vm.report(), "success")
        t.write()
        with patch.object(bot, "image_evidence", return_value=(None, 200)):
            self.assertEqual(self.candidates(), [])
            self.assertEqual(self.f.cycle("apply")["removed"], [])

    def test_lost_backup_between_release_and_tag(self):
        f = self.f
        retire = bot.retire

        def change(*args):
            ok = retire(*args)
            (f.backup / "deploy").mkdir()
            return ok

        with patch.object(bot, "retire", change):
            self.assertEqual(f.cycle("apply")["removed"], [f.a])
        self.assertFalse(self.t.removed)
        self.assertEqual(json.loads(f.ledger.read_bytes())["items"][f.a]["images"], f.old)

    def test_interruption_after_tag_then_mode_or_alias_blocks_resume(self):
        f, t = self.f, self.t

        def stop(*args):
            response = f.docker(*args)
            if args[:2] == ("image", "rm"):
                raise OSError
            return response

        with patch.object(bot, "docker", stop):
            self.assertEqual(f.cycle("apply")["status"], "failed")
        self.assertEqual(t.removed, test_apply.TAGS[:1])
        self.assertEqual(self.debt()["intent"], test_apply.TAGS[0])
        t.mode.write_text("off")
        self.assertEqual(f.cycle("apply")["status"], "denied")
        t.mode.write_text("apply")
        with patch.object(f, "extra", ["outside:hold"]):
            self.assertEqual(f.cycle("apply")["removed"], [])
        remaining = [test_apply.TAGS[1], *sorted(f.old.values())]
        self.assertCountEqual(self.candidates(), remaining)
        self.assertEqual(f.cycle("apply")["removed"], remaining)
        self.assertEqual(t.removed, test_apply.TAGS)

    def test_lost_mode_after_first_tag(self):
        f, t = self.f, self.t

        def disarm(*args):
            response = f.docker(*args)
            if args[:2] == ("image", "rm"):
                t.mode.write_text("dry-run")
            return response

        with patch.object(bot, "docker", disarm):
            self.assertEqual(f.cycle("apply")["status"], "failed")
        self.assertEqual(t.removed, test_apply.TAGS[:1])
        t.mode.write_text("apply")
        self.assertEqual(f.cycle("apply")["removed"], [test_apply.TAGS[1], *sorted(f.old.values())])

    def test_retag_after_first_removal_cannot_redirect_second(self):
        f, t = self.f, self.t
        tag = test_apply.TAGS[1]
        saved = f.live[tag]

        def changed(*args):
            lines = f.docker(*args)
            if t.removed and args[0] == "image":
                return [s.replace(saved, "sha256:" + "9"*64) for s in lines]
            return lines

        with patch.object(bot, "docker", changed):
            result = f.cycle("apply")
            self.assertTrue(any("unknown owner" in r["reason"] for r in result["resources"]))
        self.assertEqual(t.removed, test_apply.TAGS[:1])
        self.assertEqual(self.debt()["records"][f.b]["images"][tag], saved)
        self.assertEqual(f.cycle("apply")["removed"], [tag, *sorted(f.old.values())])

    def test_saved_first_retirement_then_restart_with_second_folder(self):
        f, t = self.f, self.t
        second = t.vm.releases / f.b
        second.mkdir()
        (second / "staging.env").write_text(f"FIRSTFRAME_SHA={fixture.OLD}\n")
        t.items[f.b].update(status="success", files=bot.fingerprint(second, os.geteuid()))
        t.write()
        retire = bot.retire

        def interrupted(*args):
            retire(*args)
            raise OSError

        with patch.object(bot, "retire", interrupted):
            self.assertEqual(f.cycle("apply")["status"], "failed")
        self.assertTrue(second.is_dir() and not t.release.exists() and not t.removed)
        expected = [f.b, *test_apply.TAGS, *sorted(f.old.values())]
        self.assertCountEqual(self.candidates(), expected)
        self.assertEqual(f.cycle("apply")["removed"], expected)
        self.assertEqual(f.at_removal[0]["records"][f.a]["images"], f.old)

    def test_incomplete_retirement_evidence_blocks_the_exception(self):
        f, t = self.f, self.t
        for change in ({"files": {".": [], "staging.env": []}}, {"ended": test_apply.NOW}):
            with patch.dict(t.items[f.b], change):
                with patch.dict(t.items[f.backup.name], ended=test_apply.NOW-1):
                    t.write()
                    self.assertEqual(self.candidates(), [])
                    self.assertEqual(f.cycle("apply")["removed"], [])

    def test_two_recoverable_pins_can_share_a_sha_when_two_others_remain(self):
        t, f = self.t, self.f
        t.items.pop((t.root / "previous").resolve().name)
        path = t.vm.releases / "release.22ff22"
        path.mkdir()
        (path / "staging.env").write_text(f"FIRSTFRAME_SHA={fixture.PREVIOUS}\n")
        bot.record_release(t.items, path, fixture.PREVIOUS, t.vm.report(), "success")
        previous = (t.root / "previous").resolve()
        (previous / "staging.env").write_text(f"FIRSTFRAME_SHA={fixture.CURRENT}\n")
        bot.record_release(t.items, previous, fixture.CURRENT, t.vm.report(), "success")
        t.write()
        with patch.object(bot, "image_evidence", return_value=(None, 200)):
            self.assertEqual(f.cycle("apply")["removed"], [f.a, *test_apply.TAGS, *sorted(f.old.values())])
        self.assertTrue(path.is_dir() and f.backup.is_dir())
