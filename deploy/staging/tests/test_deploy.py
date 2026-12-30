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
  if [[ $fault == stream ]]; then echo STAGING_STREAMING_UI=true >> "$release/staging.env"; fi
  if [[ $fault == import-* ]]; then
    echo FIRSTFRAME_SCREENPLAY_IMPORT=true >> "$release/staging.env"
    if [[ $fault == import-pair ]]; then
      echo NEXT_PUBLIC_SCREENPLAY_IMPORT=false >> "$release/staging.env"
    else
      echo NEXT_PUBLIC_SCREENPLAY_IMPORT=true >> "$release/staging.env"
    fi
  fi
  if [[ $fault == import-pdf-* ]]; then
    echo FIRSTFRAME_SCREENPLAY_PDF_IMPORT=true >> "$release/staging.env"
    if [[ $fault == import-pdf-pair ]]; then
      echo NEXT_PUBLIC_SCREENPLAY_PDF_IMPORT=false >> "$release/staging.env"
    else
      echo NEXT_PUBLIC_SCREENPLAY_PDF_IMPORT=true >> "$release/staging.env"
    fi
  fi
  touch "$release/images.tar.gz"
}
docker() {
  case "$*" in
    *"exec -T backend python -c"*)
      if [[ -f "$root/app/api/routes/health.py" ]]; then
        while [[ $1 != python ]]; do shift; done
        shift
        if [[ $fault == import-* && $fault != import-runtime ]] && grep -q "$sha" "$root/running"; then
          export FIRSTFRAME_SCREENPLAY_IMPORT=true
          if [[ $fault == import-pdf-ok ]]; then export FIRSTFRAME_SCREENPLAY_PDF_IMPORT=true; fi
        fi
        FIRSTFRAME_RELEASE="$(cat "$root/running")" python3 "$@"
      fi ;;
    *"image load"*) [[ $fault != load ]] || return 13 ;;
    *" up "*)
      [[ -z "${STAGING_AI_PROVIDER:-}${STAGING_GEMINI_BACKEND:-}${STAGING_GEMINI_API_KEY:-}" ]] || return 16
      [[ -z "${STAGING_VERTEX_PROJECT_ID:-}${STAGING_VERTEX_LOCATION:-}" ]] || return 16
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

    def runtime(self, **changes):
        env = {
            "PATH": "/usr/bin:/bin:/sbin", "STAGING_AI_PROVIDER": "gemini",
            "GEMINI_API_KEY": "fixture-key-601", "GEMINI_MODEL": "gemini-test",
            "GEMINI_TIMEOUT_SECONDS": "45", "GEMINI_MAX_CALLS": "2", "GEMINI_RUN_OUTPUT_TOKENS": "4001",
            "VERTEX_PROJECT_ID": "fixture-vertex-601", "VERTEX_LOCATION": "global",
        }
        env.update(changes)
        return subprocess.run(
            ["bash", "deploy/staging/runtime.sh"], capture_output=True, text=True, check=False,
            env={k: v for k, v in env.items() if v is not None},
        )

    def test_release_stage_models(self):
        routes = "scene_generation=gemini:gemini-a,outline_cut_review=gemini:gemini-b"
        models = {"scene_generation": "gemini-a", "outline_cut_review": "gemini-b"}
        result, env = self.install_runtime("666666", "developer", reported_routes=models, FIRSTFRAME_STAGE_MODELS=routes)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(env["FIRSTFRAME_STAGE_MODELS"], routes)
        missing, _ = self.install_runtime("777777", "developer", FIRSTFRAME_STAGE_MODELS=routes)
        self.assertNotEqual(missing.returncode, 0)
        for bad in ("writer=ollama:test", "critic=gemini:gemini-x\nx=y", routes + "," + routes):
            rejected = self.runtime(FIRSTFRAME_STAGE_MODELS=bad)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertEqual(rejected.stdout, "")

    def test_invalid_gemini_selection_emits_no_commands(self):
        for changes in (
            {"GEMINI_BACKEND": ""}, {"GEMINI_BACKEND": "other"}, {"GEMINI_BACKEND": "vertex\ngemini_key=x"},
            {"VERTEX_LOCATION": None}, {"VERTEX_LOCATION": "us-east1"}, {"VERTEX_PROJECT_ID": None},
            {"VERTEX_PROJECT_ID": "bad/host"}, {"VERTEX_PROJECT_ID": "fixture\ncommand"},
            {"VERTEX_PROJECT_ID": "123456789"}, {"GEMINI_MODEL": "gemini-$(id)"},
            {"GEMINI_MAX_CALLS": "0"}, {"GEMINI_RUN_OUTPUT_TOKENS": "1"},
            {"GEMINI_BACKEND": "developer", "GEMINI_API_KEY": None},
        ):
            with self.subTest(changes=changes):
                result = self.runtime(**{"GEMINI_BACKEND": "vertex", **changes})
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertNotIn("fixture", result.stderr)

    def install_runtime(self, suffix, reported_backend, reported_routes=None, **changes):
        output = self.runtime(**changes)
        self.assertEqual(output.returncode, 0, output.stderr)
        release = self.vm.releases / ("release." + suffix)
        release.mkdir()
        # Execute the actual Python probe in the stubbed container. Old releases lack the marker.
        routes = self.root / "app/api/routes"
        routes.mkdir(parents=True, exist_ok=True)
        legacy = {"status": "configured", "provider": "gemini"}
        status = {**legacy, "gemini_backend": reported_backend} if reported_backend else {"status": "disabled"}
        if reported_routes:
            status["stage_models"] = reported_routes
        (routes / "health.py").write_text(
            "import os\ndef ai_status():\n"
            f"    return {status!r} if os.environ['FIRSTFRAME_RELEASE'] == '{SHA}' else {legacy!r}\n"
        )
        result = subprocess.run(
            ["bash", "-s", "--", "bundle", str(release), SHA], cwd=self.root,
            input=output.stdout + self.installer(), capture_output=True, text=True, check=False,
            env={
                "PATH": "/usr/bin:/bin:/sbin", "STAGING_AI_PROVIDER": "gemini",
                "STAGING_GEMINI_API_KEY": "stale-key", "STAGING_GEMINI_BACKEND": "wrong",
                "STAGING_VERTEX_PROJECT_ID": "stale-project", "STAGING_VERTEX_LOCATION": "stale",
            },
        )
        for marker in ("fixture-key-601", "fixture-vertex-601", "stale-key"):
            self.assertNotIn(marker, result.stdout + result.stderr)
        path = release / "staging.env"
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        return result, dict(line.split("=", 1) for line in path.read_text().splitlines())

    def test_gemini_runtime_keeps_only_the_selected_release_settings(self):
        for suffix, backend, changes in (
            ("111111", "developer", {}), ("222222", "vertex", {"GEMINI_BACKEND": "vertex"}),
            ("333333", "vertex", {"GEMINI_BACKEND": "vertex", "GEMINI_API_KEY": None}),
            ("444444", "developer", {"GEMINI_BACKEND": "developer"}),
            ("555555", None, {"STAGING_AI_PROVIDER": "disabled", "GEMINI_BACKEND": "vertex"}),
        ):
            with self.subTest(backend=backend):
                result, env = self.install_runtime(suffix, backend, **changes)
                self.assertEqual(result.returncode, 0, result.stderr)
                expected = {"FIRSTFRAME_SHA": SHA, "STAGING_HOST": "test.invalid"}
                if backend:
                    expected.update(STAGING_AI_PROVIDER="gemini", STAGING_GEMINI_BACKEND=backend,
                                    GEMINI_MODEL="gemini-test", GEMINI_TIMEOUT_SECONDS="45",
                                    GEMINI_MAX_CALLS="2", GEMINI_RUN_OUTPUT_TOKENS="4001")
                if backend == "developer":
                    expected["STAGING_GEMINI_API_KEY"] = "fixture-key-601"
                elif backend == "vertex":
                    expected.update(STAGING_VERTEX_PROJECT_ID="fixture-vertex-601", STAGING_VERTEX_LOCATION="global")
                self.assertEqual(env, expected)

    def test_pdf_matching_runtime(self):
        self.fault = "import-pdf-ok"
        result, _ = self.install_runtime("845683", "developer")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_import_matching_runtime(self):
        self.fault = "import-ok"
        result, _ = self.install_runtime("845678", "developer")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_import_mismatch_rolls_back_to_release_without_flags(self):
        previous = self.root / "current/staging.env"
        previous.write_text(previous.read_text() + "STAGING_AI_PROVIDER=gemini\n")
        for suffix, fault in (("845679", "import-runtime"), ("845680", "import-pair"),
                              ("845681", "import-pdf-pair"), ("845682", "import-pdf-runtime")):
            with self.subTest(fault=fault):
                self.fault = fault
                result, _ = self.install_runtime(suffix, "developer")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("rollback=success", result.stdout)
                self.assertEqual(self.running.read_text().strip(), fixture.CURRENT)

    def test_missing_stream_flags_roll_back_when_release_opts_in(self):
        previous = self.root / "current/staging.env"
        previous.write_text(previous.read_text() + "STAGING_AI_PROVIDER=gemini\n")
        self.fault = "stream"
        result, _ = self.install_runtime("834567", "vertex", GEMINI_BACKEND="vertex")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("rollback=success", result.stdout)
        self.assertEqual(self.running.read_text().strip(), fixture.CURRENT)

    def test_backend_mismatch_rolls_back_to_legacy_developer(self):
        previous = self.root / "current/staging.env"
        previous.write_text(previous.read_text() + "STAGING_AI_PROVIDER=gemini\n")
        before = previous.read_bytes()
        result, _ = self.install_runtime("666666", "developer", GEMINI_BACKEND="vertex")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("rollback=success", result.stdout)
        self.assertEqual(self.running.read_text().strip(), fixture.CURRENT)
        self.assertEqual((self.root / "current/staging.env").read_bytes(), before)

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

    def test_failed_repeat_with_new_image_id_does_not_certify_rollback(self):
        original = fixture.image_id

        def changed(role, sha):
            if role == fixture.IMAGES[1] and sha == fixture.CURRENT:
                return "sha256:" + "e"*64
            return original(role, sha)

        self.fault = "start"
        with patch.dict(globals(), SHA=fixture.CURRENT):
            self.assertEqual(self.invoke("prepare"), 0)
            self.package.write_bytes(BUNDLE)
            with patch.object(fixture, "image_id", changed):
                self.assertNotEqual(self.invoke("install"), 0)
                self.assertEqual(json.loads(self.ledger.read_text())["active"]["phase"], "install")
                self.assertIn("unverified", self.output)
                self.assertNotIn("rollback=success", self.output)
                self.assertNotEqual(self.invoke("finish"), 0)

    def test_repeat_failed_before_load_keeps_original_pair(self):
        self.fault = "tar"
        with patch.dict(globals(), SHA=fixture.CURRENT):
            self.assertEqual(self.invoke("prepare"), 0)
            self.package.write_bytes(BUNDLE)
            self.assertEqual(self.invoke("install"), 12)
            self.assertEqual(json.loads(self.ledger.read_text())["active"]["phase"], "restored")
            self.assertEqual(self.invoke("finish"), 0)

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
