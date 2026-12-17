import copy
import os
import unittest
from unittest.mock import patch

from deploy import publish_main as bot

OLD, DEV, TAG = "a"*40, "b"*40, "sync-2026.12.17.001"
NOW = 1797523200
OWNER = {"login": "thomasMinh1995", "id": 178884600}
APP = {"actor_type": "Integration", "actor_id": 6268126, "bypass_mode": "always"}


def fixture():
    env = dict(id=31107973173, name="main-sync", can_admins_bypass=False, protection_rules=[
        dict(type="required_reviewers", reviewers=[dict(type="User", reviewer=OWNER)])])
    data = {
        "/installation/repositories": dict(total_count=1, repositories=[dict(
            id=1281908914, full_name="thomasMinh1995/firstframe-ai",
            permissions=dict(pull=False, push=False, admin=False))]),
        "rules/branches/main?per_page=100": [dict(type=t) for t in ("deletion", "non_fast_forward", "update")],
        "environments/main-sync": env,
        "actions/runs/101/approvals": [dict(state="approved", user=OWNER, environments=[env])],
    }
    for i, types in enumerate((["deletion", "non_fast_forward"], ["update", "deletion"], ["update"], ["creation"])):
        rid = 29775027 + i
        ref = "refs/tags/sync-*" if i % 2 else "refs/heads/main"
        data[f"rulesets/{rid}"] = dict(
            id=rid, target="tag" if i % 2 else "branch", source="thomasMinh1995/firstframe-ai",
            source_type="Repository", enforcement="active", updated_at="2026-12-17T12:16:02.808+07:00",
            conditions={"ref_name": {"include": [ref], "exclude": []}},
            rules=[{"type": t} for t in types], bypass_actors=[] if i < 2 else [APP])
    return data


class EvidenceTest(unittest.TestCase):
    def setUp(self):
        self.owner = fixture()
        self.data = copy.deepcopy(self.owner)
        self.review = self.data["actions/runs/101/approvals"][0]
        for i in range(29775027, 29775031):
            policy = self.data[f"rulesets/{i}"]
            del policy["bypass_actors"]
            policy["updated_at"] = "2026-12-17T05:16:02.808Z"
        self.enterContext(patch.object(bot, "api", self.data.__getitem__))
        self.enterContext(patch.dict(os.environ, GITHUB_RUN_ATTEMPT="1"))
        self.enterContext(patch("time.time", return_value=NOW))

    def issue(self, *args):
        from deploy.verify_main_rules import attest
        return attest(self.owner.__getitem__, *(args or (101, OLD, DEV, TAG)))

    def check(self):
        return bot.authorize(101, OLD, DEV, TAG)

    def test_owner_approval_with_hidden_actors(self):
        self.review["comment"] = self.issue()
        self.assertEqual(self.check(), OWNER["login"])

    def test_scoped_installation_with_false_repo_role(self):
        self.review["comment"] = self.issue()
        role = self.data["/installation/repositories"]["repositories"][0]["permissions"]
        self.assertFalse(role["push"])
        self.assertFalse(role["pull"])
        self.assertEqual(self.check(), OWNER["login"])

    def test_missing_or_wrong_installation(self):
        self.review["comment"] = self.issue()
        scope = self.data["/installation/repositories"]
        repo, = scope["repositories"]
        for obj, changes in [
            (scope, dict(total_count=2)), (scope, dict(repositories=[])),
            (scope, dict(repositories=[repo, repo])), (repo, dict(id=42)),
            (repo, dict(full_name="another/repo")), (repo["permissions"], dict(admin=True)),
        ]:
            with self.subTest(changes=changes), patch.dict(obj, changes), self.assertRaises(ValueError):
                self.check()
        with patch.dict(self.data), self.assertRaises((KeyError, ValueError)):
            del self.data["/installation/repositories"]
            self.check()

    def test_binding_and_expiry(self):
        for args in [(102, OLD, DEV, TAG), (101, DEV, OLD, TAG), (101, OLD, DEV, TAG[:-1]+"2")]:
            self.review["comment"] = self.issue(*args)
            with self.assertRaises(ValueError):
                self.check()
        self.review["comment"] = self.issue()
        for now in (NOW - 60, NOW + 901):
            with patch("time.time", return_value=now), self.assertRaises(ValueError):
                self.check()

    def test_no_implicit_approval(self):
        self.review["comment"] = self.issue()
        for obj, field, value in [
            (self.review, "state", "rejected"), (self.review, "comment", ""),
            (self.review, "comment", self.review["comment"] + "x"),
            (self.review, "user", dict(OWNER, id=1)),
            (self.review, "environments", [dict(id=1)]),
            (self.data["environments/main-sync"], "protection_rules", []),
            (self.data["environments/main-sync"], "can_admins_bypass", True),
            (self.data["environments/main-sync"], "id", 42),
            (self.data, "actions/runs/101/approvals", [self.review, self.review]),
            (self.data["/installation/repositories"], "total_count", 0),
            (self.data, "rules/branches/main?per_page=100", []),
            (self.data["rulesets/29775028"], "bypass_actors", [APP]),
            (self.data["rulesets/29775028"], "rules", []),
            (os.environ, "GITHUB_RUN_ATTEMPT", "2"),
        ]:
            with self.subTest(field=field), patch.dict(obj, {field: value}), self.assertRaises(ValueError):
                self.check()

    def test_every_rule_is_bound(self):
        self.review["comment"] = self.issue()
        for rid in range(29775027, 29775031):
            key = f"rulesets/{rid}"
            with patch.dict(self.data[key], updated_at="2026-12-17T05:16:02.809Z"), self.assertRaises(ValueError):
                self.check()
            for change in [dict(target="push"), dict(enforcement="disabled"), dict(id=4),
                           dict(source="another/repo"), dict(bypass_actors=None), dict(rules=[]),
                           dict(bypass_actors=[dict(APP, actor_id=1)]), dict(bypass_actors=[APP, APP]),
                           dict(bypass_actors=[dict(APP, bypass_mode="pull_request")])]:
                with patch.dict(self.owner[key], change), self.assertRaises(ValueError):
                    self.issue()
            with patch.dict(self.owner[key]["conditions"]["ref_name"], exclude=["x"]), self.assertRaises(ValueError):
                self.issue()
            with patch.dict(self.owner[key]):
                del self.owner[key]["bypass_actors"]
                with self.assertRaises(ValueError):
                    self.issue()

    def test_no_evidence_while_locked(self):
        from deploy.main_rules import versions
        for rid in (29775029, 29775030):
            self.owner[f"rulesets/{rid}"]["bypass_actors"] = []
        self.assertEqual(len(versions(self.owner.__getitem__, owner=True, locked=True)), 4)
        with self.assertRaises(ValueError):
            self.issue()

    def test_local_command_requires_waiting_first_run(self):
        from deploy import verify_main_rules as cli
        run = dict(repository={"full_name": "thomasMinh1995/firstframe-ai"}, id=101, run_attempt=1,
                   path=".github/workflows/sync-main.yml", event="workflow_dispatch",
                   head_branch="dev", head_sha=DEV, status="waiting")
        pending = dict(environment=dict(id=31107973173), current_user_can_approve=True)
        self.owner.update({"actions/runs/101": run, "actions/runs/101/pending_deployments": [pending],
                           "git/ref/heads/main": {"object": {"sha": OLD}},
                           "git/ref/heads/dev": {"object": {"sha": DEV}}})
        self.enterContext(patch.dict(os.environ, GITHUB_ACTIONS=""))
        self.enterContext(patch("sys.argv", ["owner", "101", OLD, DEV, TAG]))
        self.enterContext(patch.object(cli, "command", return_value=(0, '{"id":178884600}')))
        self.enterContext(patch.object(cli, "api", self.owner.__getitem__))
        output = self.enterContext(patch("builtins.print"))
        cli.main()
        output.assert_called_with(self.issue())
        output.reset_mock()
        for obj, changes in [(run, dict(status="completed")), (run, dict(run_attempt=2)),
                             (run, dict(head_branch="main")), (run, dict(path="other.yml")),
                             (pending, dict(current_user_can_approve=False)),
                             (os.environ, dict(GITHUB_ACTIONS="true"))]:
            with patch.dict(obj, changes), self.assertRaises(ValueError):
                cli.main()
        output.assert_not_called()

    def test_changed_rule_stops_transaction_after_preview(self):
        self.review["comment"] = self.issue()

        def changed(*args):
            self.data["rulesets/29775027"]["updated_at"] = "2026-12-17T05:17:02Z"
            return dict(decision="fast-forward", deployed_sha=DEV, checks={"ci": "ok"},
                        main=OLD, dev=DEV, tag=TAG)

        self.enterContext(patch.object(bot, "refs", return_value={bot.MAIN: OLD, bot.DEV: DEV}))
        self.enterContext(patch.object(bot, "git", side_effect=["", "tree-one", "tree-two"]))
        self.enterContext(patch.object(bot, "recovery", return_value=OLD))
        self.enterContext(patch.object(bot, "preview", side_effect=changed))
        send = self.enterContext(patch.object(bot, "send"))
        with self.assertRaises(ValueError):
            bot.publish("fixture", f"{OLD} {DEV} {TAG}", DEV, 101)
        send.assert_not_called()
