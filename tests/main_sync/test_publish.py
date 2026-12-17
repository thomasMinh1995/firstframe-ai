import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from test_preview import TAG, git


class TransactionTest(unittest.TestCase):
    def setUp(self):
        self.assertTrue(Path("deploy/publish_main.py").is_file(),
                        "Missing approved transaction for main and annotated tag")
        from deploy import publish_main as bot
        self.bot = bot
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(temp.name)
        git("init", "-q", "-b", "main")
        git("config", "user.name", "Fixture")
        git("config", "user.email", "fixture@example.invalid")
        git("config", "commit.gpgSign", "false")
        git("commit", "-qm", "base", "--allow-empty")
        self.old = git("rev-parse", "HEAD")
        self.backup = Path("base.bundle").resolve()
        git("bundle", "create", str(self.backup), "refs/heads/main")
        git("checkout", "-qb", "dev")
        self.remote = Path("remote.git").resolve()
        self.commit()
        git("clone", "--bare", "-q", ".", str(self.remote))
        self.hook = self.remote / "hooks/update"
        self.tag = TAG

    def commit(self):
        Path("version").write_text(git("rev-parse", "HEAD"))
        git("add", "version")
        git("commit", "-qm", "next")
        self.dev = git("rev-parse", "HEAD")

    def refs(self):
        return git("ls-remote", str(self.remote))

    def publish(self, **overrides):
        report = dict(decision="fast-forward", main=self.old, dev=self.dev, tag=self.tag,
                      deployed_sha=self.dev, checks={"fixture": "passed"})
        report.update(overrides)
        request = f"{self.old} {self.dev} {self.tag}"
        with patch.object(self.bot, "authorize", return_value="reviewer"), \
                patch.object(self.bot, "download", return_value=self.backup), \
                patch.object(self.bot, "preview", return_value=report):
            return self.bot.publish(str(self.remote), request, self.dev, 101)

    def test_atomic_and_restore(self):
        ci = self.remote / "hooks/post-receive"
        ci.write_text('#!/bin/sh\nwhile read old new ref; do\n'
                      '  if test "$ref" = refs/heads/main; then git fsck --strict && git show "$new:version" > checked; fi\n'
                      'done\n')
        ci.chmod(0o700)
        receipt = self.publish()
        self.assertEqual((self.remote / "checked").read_text(), self.old)
        self.assertEqual(receipt, self.publish())
        self.assertIn(self.dev + "\trefs/heads/main", self.refs())
        self.assertIn(receipt["oid"] + "\trefs/tags/" + TAG, self.refs())
        self.assertIn(self.dev + "\trefs/tags/" + TAG + "^{}", self.refs())
        first = self.old = self.dev
        self.commit()
        git("push", str(self.remote), "dev")
        self.tag = TAG[:-1] + "2"
        git("fetch", str(self.remote), "--tags")
        self.assertEqual(self.publish()["recovery"], TAG)
        self.assertEqual((self.remote / "checked").read_text(), first)
        git("checkout", "-qb", "recovery", TAG)
        self.assertEqual(git("rev-parse", "HEAD"), first)

    def test_owner_comment_to_local_atomic_receipt(self):
        from deploy.verify_main_rules import attest
        from test_main_rules import fixture
        data = fixture()
        data["actions/runs/101/approvals"][0]["comment"] = attest(
            data.__getitem__, 101, self.old, self.dev, self.tag)
        for rid in range(29775027, 29775031):
            del data[f"rulesets/{rid}"]["bypass_actors"]
        report = dict(decision="fast-forward", main=self.old, dev=self.dev, tag=self.tag,
                      deployed_sha=self.dev, checks={"fixture": "passed"})
        with patch.object(self.bot, "api", data.__getitem__), patch.dict(os.environ, GITHUB_RUN_ATTEMPT="1"), \
                patch.object(self.bot, "download", return_value=self.backup), \
                patch.object(self.bot, "preview", return_value=report):
            receipt = self.bot.publish(str(self.remote), f"{self.old} {self.dev} {self.tag}", self.dev, 101)
        self.assertEqual(receipt["approved_by"], "thomasMinh1995")
        self.assertIn(self.dev + "\trefs/heads/main", self.refs())
        self.assertIn(receipt["oid"] + "\trefs/tags/" + self.tag, self.refs())

    def test_read_only_git_stops_at_dry_run(self):
        before = self.refs()
        real_git, pushes = self.bot.git, []

        def read_only(*args):
            if "push" in args:
                pushes.append(args)
                if "--dry-run" in args:
                    raise subprocess.CalledProcessError(128, "git push")
            return real_git(*args)

        with patch.object(self.bot, "git", read_only), self.assertRaises(ValueError):
            self.publish()
        self.assertEqual(len(pushes), 1)
        self.assertIn("--dry-run", pushes[0])
        self.assertEqual(before, self.refs())

    def test_dry_run_matches_single_atomic_write(self):
        before = self.refs()
        real_git, pushes = self.bot.git, []

        def observe(*args):
            if "push" in args:
                self.assertEqual(before, self.refs())
                pushes.append(args)
            return real_git(*args)

        with patch.object(self.bot, "git", observe):
            receipt = self.publish()
        probe, write = pushes
        self.assertIn("--dry-run", probe)
        self.assertIn("--atomic", write)
        self.assertEqual(tuple(a for a in probe if a != "--dry-run"), write)
        self.assertEqual(write[-2:], (self.dev + ":refs/heads/main", receipt["oid"] + ":refs/tags/" + TAG))

    def test_dev_moves_between_probe_and_transaction(self):
        real_git = self.bot.git

        def advance(*args):
            output = real_git(*args)
            if "--dry-run" in args:
                self.commit()
                git("push", str(self.remote), "dev")
            return output

        with patch.object(self.bot, "git", advance), self.assertRaises(ValueError):
            self.publish()
        self.assertIn(self.old + "\trefs/heads/main", self.refs())
        self.assertIn(self.dev + "\trefs/heads/dev", self.refs())
        self.assertNotIn("refs/tags/", self.refs())

    def test_remote_rejects_one_ref(self):
        before = self.refs()
        for ref in ("refs/heads/main", "refs/tags/" + TAG):
            self.hook.write_text(f'#!/bin/sh\ntest "$1" != "{ref}"\n')
            self.hook.chmod(0o700)
            with self.assertRaises(ValueError):
                self.publish()
            self.assertEqual(before, self.refs())

    def test_tag_collision_or_moved_sha(self):
        git("push", str(self.remote), self.old + ":refs/tags/" + TAG)
        before = self.refs()
        with self.assertRaises(ValueError):
            self.publish()
        self.assertEqual(before, self.refs())

        self.tag = TAG[:-1] + "2"
        self.commit()
        with self.assertRaises(ValueError):
            self.publish()
        self.assertEqual(before, self.refs())

    def test_lost_acknowledgement(self):
        send = self.bot.send

        def lost(*args):
            send(*args)
            raise subprocess.TimeoutExpired("push", 60)

        with patch.object(self.bot, "send", lost):
            first = self.publish()
        self.assertEqual(first, self.publish())

    def test_two_writers(self):
        send = self.bot.send

        def race(*args):
            with ThreadPoolExecutor(2) as pool:
                attempts = [pool.submit(send, *args) for _ in range(2)]
            self.assertEqual(sum(a.exception() is None for a in attempts), 1)

        with patch.object(self.bot, "send", race):
            self.publish()
        self.assertEqual(self.refs().count("refs/tags/" + TAG + "\n"), 1)

    def test_main_advanced_to_other_ancestor_at_push(self):
        send, middle = self.bot.send, self.dev
        self.commit()
        git("push", str(self.remote), "dev")

        def raced(*args):
            git("--git-dir", str(self.remote), "update-ref", "refs/heads/main", middle)
            send(*args)

        with patch.object(self.bot, "send", raced), self.assertRaises(ValueError):
            self.publish()
        self.assertIn(middle + "\trefs/heads/main", self.refs())
        self.assertNotIn("refs/tags/", self.refs())

    def test_untrusted_recovery_tag_cannot_bypass_backup(self):
        git("tag", "-a", TAG, self.old, "-m", "not a receipt")
        self.backup.write_text("corrupt")
        before = self.refs()
        self.tag = TAG[:-1] + "2"
        with self.assertRaises((ValueError, subprocess.SubprocessError)):
            self.publish()
        self.assertEqual(before, self.refs())

    def test_dev_changed_after_last_check(self):
        send = self.bot.send

        def changed(*args):
            self.commit()
            git("push", str(self.remote), "dev")
            send(*args)

        with patch.object(self.bot, "send", changed), self.assertRaises(ValueError):
            self.publish()
        self.assertIn(self.old + "\trefs/heads/main", self.refs())
        self.assertNotIn("refs/tags/", self.refs())

    def test_server_without_atomic_support(self):
        git("--git-dir", str(self.remote), "config", "receive.advertiseAtomic", "false")
        before = self.refs()
        with self.assertRaises(ValueError):
            self.publish()
        self.assertEqual(before, self.refs())

    def test_no_valid_backup(self):
        self.backup.write_text("incomplete")
        before = self.refs()
        with self.assertRaises(subprocess.SubprocessError):
            self.publish()
        self.assertEqual(self.refs(), before)

    def test_recheck_before_pushing(self):
        before = self.refs()
        for changed in ({"decision": "blocked"}, {"checks": {}}, {"deployed_sha": self.old},
                        {"tag": TAG[:-1] + "2"}, {"main": self.dev}):
            with self.assertRaises(ValueError):
                self.publish(**changed)
            self.assertEqual(self.refs(), before)

    def test_malformed_confirmation_or_unapproved_tag(self):
        before = self.refs()
        for self.tag in ("v1", TAG + "/sub", TAG + " extra"):
            with self.assertRaises(ValueError):
                self.publish()
        self.assertEqual(before, self.refs())


class WorkflowTest(unittest.TestCase):
    def test_policy(self):
        from deploy import publish_main as bot
        from test_main_rules import DEV, OLD, TAG as PROPOSAL, fixture
        from deploy.verify_main_rules import attest
        data = fixture()
        review = data["actions/runs/101/approvals"][0]
        review["comment"] = attest(data.__getitem__, 101, OLD, DEV, PROPOSAL)
        permissions = data["/installation/repositories"]["repositories"][0]["permissions"]
        policy = data["rulesets/29775028"]
        with patch.object(bot, "api", data.__getitem__), patch.dict(os.environ, GITHUB_RUN_ATTEMPT="1"):
            self.assertEqual(bot.authorize(101, OLD, DEV, PROPOSAL), "thomasMinh1995")
            with patch.dict(os.environ, GITHUB_RUN_ATTEMPT="2"), self.assertRaises(ValueError):
                bot.authorize(101, OLD, DEV, PROPOSAL)
            for target, change in [(permissions, dict(admin=True)), (review, dict(state="rejected")),
                                   (policy, dict(bypass_actors=[1])), (policy, dict(rules=[])),
                                   (data, {"rules/branches/main?per_page=100": []})]:
                with patch.dict(target, change), self.assertRaises(ValueError):
                    bot.authorize(101, OLD, DEV, PROPOSAL)

    def test_installation_endpoint_is_not_repository_relative(self):
        from deploy import main_sync
        with patch.object(main_sync, "command", return_value=(0, "{}")) as call:
            main_sync.api("/installation/repositories")
        call.assert_called_once_with("gh", "api", "/installation/repositories")

    def test_git_ignores_preconfigured_helpers(self):
        from deploy import publish_main as bot
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            gh = root / "gh"
            gh.write_text("#!/bin/sh\nprintf 'username=fixture-app\\npassword=fixture\\n'\n")
            gh.chmod(0o700)
            (root / ".gitconfig").write_text("[credential]\n    helper = !echo quit=1\n")
            with patch.dict(os.environ, {"HOME": folder, "PATH": folder + os.pathsep + os.environ["PATH"],
                                          "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"}, clear=True):
                bot.configure_git()
                result = subprocess.run(["git", "credential", "fill"], cwd=folder, capture_output=True,
                                        input="protocol=https\nhost=github.com\n\n", text=True, timeout=10)
                self.assertEqual(result.returncode, 0)
                self.assertIn("username=fixture-app", result.stdout)

    def test_named_secrets_only_in_protected_job(self):
        source = Path(".github/workflows/sync-main.yml").read_text()
        gate = Path(".github/workflows/publish-main.yml").read_text()
        publish = source.split("\n  publish:\n")[1]
        tokens = {"MAIN_SYNC_TOKEN": "GH_TOKEN", "MAIN_SYNC_BACKUP_URL": "BACKUP_URL"}
        self.assertIn("uses: ./.github/workflows/publish-main.yml", publish)
        self.assertIn("inputs.confirmation != ''", publish)
        self.assertIn("github.event_name == 'workflow_dispatch'", publish)
        self.assertIn("\n    secrets:\n", publish)
        self.assertEqual(publish.count("secrets."), len(tokens))
        self.assertEqual(gate.count("secrets."), len(tokens))
        for secret, variable in tokens.items():
            expr = "${{ secrets." + secret + " }}"
            self.assertIn(f"      {secret}: {expr}\n", publish)
            self.assertIn(f"      {secret}:\n", gate.split("\npermissions:")[0])
            self.assertIn(f"          {variable}: {expr}\n", gate.split("environment: main-sync")[1])

    def test_missing_settings_report_names_only(self):
        from deploy import publish_main as bot
        result = subprocess.run([sys.executable, "-B", "-m", "deploy.publish_main"],
                                env={"GH_TOKEN": "", "BACKUP_URL": "sensitive-fixture"},
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("sensitive-fixture", result.stderr + result.stdout)
        self.assertIn("MAIN_SYNC_TOKEN", result.stderr)
        with patch.dict(os.environ, BACKUP_URL="", BACKUP_SHA256="a"*64), \
                patch.object(bot, "command") as curl, self.assertRaisesRegex(SystemExit, "MAIN_SYNC_BACKUP_URL"):
            bot.download(Path("."))
        curl.assert_not_called()

    def test_separate_guarded_job(self):
        source = Path(".github/workflows/sync-main.yml").read_text()
        gate = Path(".github/workflows/publish-main.yml").read_text()
        self.assertIn("/deploy/main_rules.py", gate)
        self.assertNotIn("verify_main_rules.py", gate)
        self.assertIn("deploy/verify_main_rules.py", source)
        self.assertIn("publish-main.yml", source, "No gated publication step")
        for text in ("environment: main-sync", "workflow_call:", "refs/heads/dev",
                     "concurrency:", "cancel-in-progress: false", "persist-credentials: false"):
            self.assertIn(text, gate)
        for text in ("id-token", "gcloud", "schedule:", "pull_request:", "staging-cleanup"):
            self.assertNotIn(text, gate)
        self.assertIn("push:\n    branches: [dev, main]", Path(".github/workflows/checks.yml").read_text())
