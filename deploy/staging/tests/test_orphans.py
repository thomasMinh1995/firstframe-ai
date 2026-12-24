import json
import subprocess
import unittest
from unittest.mock import patch

import test_apply
import test_deploy
import test_inventory as fixture
import test_retention
from deploy.staging import cleanup as bot


class OrphanTest(unittest.TestCase):
    """Resume an existing retired A/B archive written by the tag-only tool."""
    def setUp(self):
        case = test_retention.RebuildTest()
        case.setUp()
        self.addCleanup(case.doCleanups)
        self.t, self.f = t, f = case.t, case.f
        t.release.rename(t.root / "retired")
        t.removed.extend(test_apply.TAGS)
        records = {k: dict(t.items.pop(k), status="retired") for k in (f.a, f.b)}
        self.debt = dict(records=records, done=test_apply.TAGS.copy())
        self.state = dict(active=False, items=t.items, rebuilds={fixture.OLD: self.debt}, timer={})
        self.ids = sorted(f.old.values())
        self.witness = "sha256:" + "8"*64
        f.untagged.add(self.witness)
        self.write()

    def write(self):
        bot.save(self.t.control, self.state)

    def assert_complete(self):
        self.assertEqual(self.f.untagged, {self.witness})
        ledger = json.loads(self.f.ledger.read_bytes())
        self.assertFalse(ledger.get("rebuilds"))
        self.assertEqual(ledger["items"], self.t.items)
        self.assertEqual(self.f.cycle("apply")["removed"], [])

    def test_three_builds_shared_id_and_unrelated_untagged(self):
        f = self.f
        extra = "sha256:" + "7"*64
        f.untagged.add(extra)
        for item in self.t.items.values():
            item["order"] += 1
        records = self.debt["records"]
        records[f.b]["order"] = 3
        records["release.abc111"] = dict(records[f.a], order=2, images={**f.old, test_apply.TAGS[1]: extra})
        self.write()
        before = f.ledger.read_bytes()
        preview = f.cycle()
        self.assertCountEqual([r["name"] for r in preview["resources"] if r["state"] == "candidate"],
                              [extra, *self.ids])
        self.assertEqual(f.ledger.read_bytes(), before)
        self.assertCountEqual(f.cycle("apply")["removed"], [extra, *self.ids])
        self.assertEqual(len(set(f.deleted)), 3)
        self.assert_complete()

    def test_container_alias_bad_label_and_reused_release(self):
        f = self.f
        for change in (patch.object(f, "digests", ["example@"+self.witness]),
                       patch.object(f, "extra", ["foreign:keep"]), patch.object(f, "label", fixture.NEXT),
                       patch.object(self.t.vm, "protected", self.ids[0])):
            with change:
                self.assertEqual(f.cycle("apply")["removed"], [])
        self.t.release.mkdir()
        self.assertEqual(f.cycle("apply")["removed"], [])
        self.assertFalse(f.deleted)

    def test_timeout_after_removal_and_inconclusive_listing(self):
        f = self.f

        def timeout(*args):
            lines = f.docker(*args)
            if args[:2] == ("image", "rm"):
                raise subprocess.TimeoutExpired("docker", 15)
            return lines

        with patch.object(bot, "docker", timeout):
            self.assertEqual(f.cycle("apply")["status"], "failed")
        snapshot = json.loads(f.ledger.read_bytes())["rebuilds"][fixture.OLD]
        self.assertEqual(snapshot["id_intent"], self.ids[0])
        for answer in ([], ["bad"], [self.ids[1]]):
            with patch.object(bot, "docker", lambda *a: answer if "--quiet" in a else f.docker(*a)):
                self.assertEqual(f.cycle("apply")["removed"], [])
            self.assertEqual(json.loads(f.ledger.read_bytes())["rebuilds"][fixture.OLD], snapshot)
        self.assertEqual(f.cycle("apply")["removed"], self.ids[1:])
        self.assert_complete()

    def test_never_complete_on_missing_without_intent_or_lying_docker(self):
        f = self.f
        f.untagged.remove(self.ids[0])
        self.assertEqual(f.cycle("apply")["removed"], [])
        self.assertEqual(json.loads(f.ledger.read_bytes())["rebuilds"][fixture.OLD], self.debt)
        f.untagged.add(self.ids[0])
        with patch.object(bot, "docker", lambda *a: [] if a[:2] == ("image", "rm") else f.docker(*a)):
            result = f.cycle("apply")
        self.assertFalse(result["removed"])
        self.assertIn("unconfirmed", str(result["resources"]))
        self.assertEqual(f.cycle("apply")["removed"], self.ids)
        self.assert_complete()

    def test_new_alias_before_second_id_and_retry(self):
        f = self.f
        save = bot.save

        def changed(control, state):
            save(control, state)
            if self.ids[1] == state["rebuilds"][fixture.OLD].get("id_intent"):
                f.extra = ["other:keep"]

        with patch.object(bot, "save", changed):
            self.assertEqual(f.cycle("apply")["removed"], self.ids[:1])
        self.assertEqual(f.deleted, self.ids[:1])
        f.extra.clear()
        self.assertEqual(f.cycle("apply")["removed"], self.ids[1:])
        self.assert_complete()

    def test_timer_and_duplicate(self):
        with patch.object(bot, "timer_home", return_value=self.t.home):
            self.assertEqual(bot.timer_cycle(self.t.root, "dry-run")["candidate_names"], self.ids)
            self.assertEqual(bot.timer_cycle(self.t.root, "scheduled")["removed"], self.ids)
            self.assertEqual(bot.timer_cycle(self.t.root, "scheduled")["status"], "duplicate")
        self.assert_complete()

    def test_corrupt_progress_and_competing_owner(self):
        for change in ({"id_intent": self.witness}, {"removed_ids": self.ids[1:]},
                       {"removed_ids": self.ids[:1]}, {"id_intent": self.ids[0], "done": []}):
            with patch.dict(self.debt, change):
                self.write()
                self.assertFalse(self.f.cycle("apply")["removed"])
        self.t.items["release.ff2222"] = dict(self.debt["records"][self.f.a], sha=fixture.PREVIOUS)
        self.write()
        self.assertFalse(self.f.cycle("apply")["removed"])
        self.assertFalse(self.f.deleted)

    def test_mode_changed_under_intent(self):
        save = bot.save

        def pause(control, state):
            save(control, state)
            if state["rebuilds"][fixture.OLD].get("id_intent"):
                self.t.mode.write_text("off")

        with patch.object(bot, "save", pause):
            self.assertEqual(self.f.cycle("apply")["status"], "failed")
        self.assertFalse(self.f.deleted)
        self.t.mode.write_text("apply")
        self.assertEqual(self.f.cycle("apply")["removed"], self.ids)
        self.assert_complete()

    def test_backup_loss_after_first_id_preserves_unresolved_intent(self):
        f = self.f

        def change(*args):
            lines = f.docker(*args)
            if args[:2] == ("image", "rm"):
                (f.backup / "unexpected").touch()
            return lines

        with patch.object(bot, "docker", change):
            f.cycle("apply")
        self.assertEqual(f.deleted, self.ids[:1])
        self.assertEqual(json.loads(f.ledger.read_bytes())["rebuilds"][fixture.OLD]["id_intent"], self.ids[0])
        self.assertFalse(f.cycle("apply")["removed"])

    def test_no_distinct_old_id_after_reusing_both_roles(self):
        self.debt["records"][self.f.a]["images"] = dict(zip(test_apply.TAGS, reversed(self.f.live.values())))
        self.write()
        self.assertEqual(self.f.cycle("apply")["removed"], [])
        self.assertFalse(self.f.deleted)
        self.assertFalse(json.loads(self.f.ledger.read_bytes()).get("rebuilds"))

    def test_owner_with_a_new_name_prevents_claiming_completion(self):
        self.f.untagged.add(self.f.live[test_apply.TAGS[0]])
        self.assertFalse(self.f.cycle("apply")["removed"])
        self.assertEqual(json.loads(self.f.ledger.read_bytes())["rebuilds"][fixture.OLD], self.debt)

    def deploy(self, step):
        with patch("builtins.print"):
            return bot.deploy(self.t.root, self.t.home, fixture.CURRENT, (5, 3, 7),
                              [step, "42", "1", test_deploy.DIGEST])

    def test_prepare(self):
        self.assertEqual(self.deploy("prepare"), 0)
        self.assertEqual(self.f.deleted, self.ids)
        self.assertEqual(self.deploy("finish"), 0)
        self.assert_complete()

    def test_finish(self):
        self.t.mode.write_text("dry-run")
        self.assertEqual(self.deploy("prepare"), 0)
        self.assertFalse(self.f.deleted)
        self.t.mode.write_text("apply")
        self.assertEqual(self.deploy("finish"), 0)
        self.assertEqual(self.f.deleted, self.ids)
        self.assert_complete()
