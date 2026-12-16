import contextlib
import hashlib
import io
import json
import subprocess
import textwrap
import unittest
from pathlib import Path
from unittest.mock import patch

import test_inventory as fixture
from deploy.staging import cleanup as bot

SHA = fixture.NEXT
BUNDLE = b"fixture"
DIGEST = hashlib.sha256(BUNDLE).hexdigest()


class DeployTest(unittest.TestCase):
    def setUp(self):
        self.vm = fixture.InventoryTest()
        self.vm.setUp()
        self.addCleanup(self.vm.doCleanups)
        self.root, self.home = self.vm.root, self.vm.home
        (self.root / "data/backend").mkdir(parents=True)
        self.control = self.root / "maintenance"
        self.control.mkdir(mode=0o700)
        self.mode = self.control / "mode"
        self.ledger = self.control / "ledger.json"
        self.package = self.home / ".firstframe-staging-42-1.tar"
        self.running = self.root / "running"
        self.running.write_text(fixture.CURRENT)
        self.fault = ""

    def docker(self, *args):
        self.vm.running = self.running.read_text().strip()
        return self.vm.docker(*args)

    def installer(self):
        source = Path("deploy/staging/install.sh").read_text().replace("/srv/firstframe-staging", str(self.root))
        return f'fault={self.fault}\nsha={SHA}\n' + r"""
mountpoint() { return 0; }
tar() {
  [[ $fault != tar ]] || return 12
  printf 'FIRSTFRAME_SHA=%s\nSTAGING_HOST=test.invalid\n' "$sha" > "$release/staging.env"
  touch "$release/images.tar.gz"
}
docker() {
  case "$*" in
    *"image load"*) [[ $fault != load ]] || return 13 ;;
    *" up "*)
      if [[ "$*" == *release.aaaaaa* ]]; then
        [[ $fault != rollback ]] || return 15
        printf '%040d' 0 | tr 0 a > "$root/running"
      else
        echo "$sha" > "$root/running"
        [[ $fault != start ]] || return 14
      fi ;;
  esac
}
curl() {
  if [[ $* == *auth/me* ]]; then echo 401
  elif [[ $fault == probe || $fault == rollback ]] && grep -q "$sha" "$root/running"; then echo 302
  else echo 200; fi
}
""" + source

    def invoke(self, action, attempt="1", *completed):
        self.assertTrue(hasattr(bot, "deploy"), "No reservation, upload gate or deploy finalizer on dev")
        with patch.object(bot, "disk", self.vm.disk), patch.object(bot, "docker", self.docker), \
                patch.object(bot, "busy", return_value=False), patch("sys.stdin", io.StringIO(self.installer())), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            rc = bot.deploy(self.root, self.home, SHA, (7, 3, 8), [action, "42", attempt, DIGEST, *completed])
        self.output = out.getvalue()
        self.assertNotIn("secret42", self.output)
        return rc

    def test_redirect_is_not_a_successful_https_probe(self):
        self.fault = "probe"
        release = self.vm.releases / "release.zzzzzz"
        release.mkdir()
        result = subprocess.run(["bash", "-s", "--", "bundle", str(release), SHA],
                                input=self.installer(), capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0, "HTTP 302 was accepted as a successful deployment")
        self.assertEqual(bot.releases(self.root)["current"][1], fixture.CURRENT)

    def test_limits_and_incomplete_evidence_block_upload(self):
        for self.vm.used, self.vm.free, self.vm.inodes in ((90, 8, 5), (89, 3, 5), (50, 10, 4)):
            self.vm.free *= fixture.GIB
            self.assertNotEqual(self.invoke("prepare"), 0)
        self.vm.inodes = 6
        self.running.write_text(fixture.OLD)
        self.assertNotEqual(self.invoke("prepare"), 0)

    def test_lost_ssh_and_interrupted_upload(self):
        self.assertEqual(self.invoke("prepare"), 0)
        self.package.write_bytes(b"short")
        self.assertNotEqual(self.invoke("finish", "2"), 0)
        self.assertNotEqual(self.invoke("prepare", "2"), 0)
        self.assertEqual(self.invoke("prepare", "2", "42.1." + SHA), 0)
        self.assertTrue(self.package.exists())
        self.assertEqual(self.invoke("finish", "2"), 0)
        self.assertFalse(json.loads(self.ledger.read_text())["active"])

    def test_modified_package_never_reaches_installer(self):
        self.assertEqual(self.invoke("prepare"), 0)
        self.package.write_bytes(b"changed")
        self.assertNotEqual(self.invoke("install"), 0)
        self.assertEqual(self.invoke("finish"), 0)
        self.assertEqual(self.package.read_bytes(), b"changed")
        self.assertEqual(len(list(self.vm.releases.iterdir())), 2)

    def test_success_and_post_cleanup_failure(self):
        self.assertEqual(self.invoke("prepare"), 0)
        self.assertIn("dry-run", self.output)
        self.package.write_bytes(BUNDLE)
        self.assertEqual(self.invoke("install"), 0)
        self.assertIn("Deployed " + SHA, self.output)
        self.mode.write_text("apply")
        with patch.object(bot, "sweep", side_effect=OSError):
            self.assertNotEqual(self.invoke("finish"), 0)
        self.assertEqual(bot.releases(self.root)["current"][1], SHA)
        self.assertFalse(json.loads(self.ledger.read_text())["active"])

    def test_install_failures_preserve_status_and_rollback(self):
        for self.fault, code in (("tar", 12), ("load", 13), ("start", 14), ("probe", 1), ("rollback", 1)):
            with self.subTest(fault=self.fault):
                self.assertEqual(self.invoke("prepare"), 0)
                self.package.write_bytes(BUNDLE)
                self.assertEqual(self.invoke("install"), code)
                self.assertNotIn("Deployed ", self.output)
                if self.fault == "rollback":
                    self.assertNotEqual(self.invoke("finish"), 0)
                    self.assertTrue(json.loads(self.ledger.read_text())["active"])
                    break
                self.assertEqual(self.running.read_text().strip(), fixture.CURRENT)
                self.assertEqual(self.invoke("finish"), 0)
                self.package.unlink(missing_ok=True)
                if self.fault == "tar":
                    self.assertIn(None, [bot.revision(p, allow_empty=True) for p in self.vm.releases.iterdir()])

    def test_switch_and_remeasure(self):
        self.mode.write_text("off")
        self.assertEqual(self.invoke("prepare"), 0)
        self.package.write_bytes(b"short")
        self.assertEqual(self.invoke("finish"), 0)
        self.assertTrue(self.package.exists())
        self.mode.write_text("apply")
        with patch.object(self.vm, "disk", lambda p: (1, 75, 1, 100, 80) if self.package.exists()
                          and p == self.home else fixture.InventoryTest.disk(self.vm, p)):
            self.assertEqual(self.invoke("prepare", "2"), 0)
        self.assertFalse(self.package.exists())

    def test_workflow_rechecks_dev_and_finalizes_on_failure(self):
        script = textwrap.dedent(Path(".github/workflows/staging.yml").read_text().rsplit("        run: |\n", 1)[1])
        env = dict(PATH="/usr/bin:/bin:/sbin", GITHUB_SHA=SHA, GITHUB_RUN_ID="42", GITHUB_RUN_ATTEMPT="1",
                   GITHUB_STEP_SUMMARY=str(self.root / "summary"), RUNNER_TEMP=str(self.root), GITHUB_REPOSITORY="a/b",
                   GCE_PROJECT="p", GCE_ZONE="z", GCE_VM="vm", LF_ENABLED="false", STREAM_BYTES="8")
        (self.root / "staging.tar").write_bytes(BUNDLE)
        (self.root / "staging").mkdir()
        (self.root / "staging/images.tar.gz").write_bytes(b"abc")
        fake = r"""
gh() {
  [[ $* == *heads/dev* ]] || return 0
  if [[ $scenario == stale && -f "$RUNNER_TEMP/ready" ]]; then echo "$other"; else echo "$GITHUB_SHA"; fi
}
gcloud() {
  if [[ $* == *"sudo -n bash -ec"* ]]; then echo maintenance-lock=ready; fi
  if [[ $2 == scp ]]; then
    echo scp
    case $scenario in upload) return 17 ;; cancel) kill -TERM "$$" ;; esac
  fi
  if [[ $* == *"--deploy prepare"* ]]; then touch "$RUNNER_TEMP/ready"; fi
  if [[ $* == *"--deploy finish"* ]]; then echo finish; return 33; fi
  cat >/dev/null
  if [[ $* == *"--deploy install"* && $scenario == lost ]]; then return 255; fi
}
"""
        for case, rc, status in (("upload", 17, "failed"), ("cancel", 130, "cancelled"), ("lost", 255, "failed"),
                                 ("stale", 0, "skipped"), ("post", 0, "success")):
            (self.root / "ready").unlink(missing_ok=True)
            (self.root / "summary").write_text("")
            result = subprocess.run(["bash", "-eo", "pipefail", "-c", fake + script],
                                    env=dict(env, scenario=case, other=fixture.OLD), capture_output=True, text=True, input="")
            self.assertEqual(result.returncode, rc, result.stderr)
            self.assertIn("finish", result.stdout)
            self.assertEqual("scp" in result.stdout, case != "stale")
            self.assertIn("deploy=" + status, (self.root / "summary").read_text())
