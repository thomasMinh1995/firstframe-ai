import json
import os
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path


class ImportSwitch(unittest.TestCase):
    def test_build_and_runtime_share_release_choice(self):
        workflow = Path(".github/workflows/staging.yml").read_text()
        build = workflow.split("Build and bundle staging images")[1].split(
            "docker compose"
        )[0]
        self.assertIn(
            "STAGING_SCREENPLAY_IMPORT: ${{ vars.STAGING_SCREENPLAY_IMPORT == 'true' }}",
            build,
        )
        setup = textwrap.dedent(build.split("run: |\n", 1)[1])
        for choice, pdf in (("true", "true"), ("true", "false"), ("false", "true"), ("false", "false")):
            with self.subTest(choice=choice, pdf=pdf), tempfile.TemporaryDirectory() as tmp:
                env = {
                    "PATH": os.environ["PATH"],
                    "STAGING_HOST": "test.invalid",
                    "STAGING_STREAMING_UI": "true",
                    "GITHUB_SHA": "a" * 40,
                    "RUNNER_TEMP": tmp,
                    "STAGING_SCREENPLAY_IMPORT": choice,
                    "STAGING_SCREENPLAY_PDF_IMPORT": pdf,
                    "NEXT_PUBLIC_SCREENPLAY_PDF_IMPORT": "stale",
                    "FIRSTFRAME_SCREENPLAY_PDF_IMPORT": "stale",
                    "FIREBASE_PROJECT_ID": "fixture",
                    "FIREBASE_API_KEY": "fixture",
                    "FIREBASE_AUTH_DOMAIN": "fixture",
                    "FIREBASE_APP_ID": "test",
                    "FIRSTFRAME_SCREENPLAY_IMPORT": "stale",
                    "NEXT_PUBLIC_SCREENPLAY_IMPORT": "stale",
                }
                cmd = (
                    setup
                    + 'docker compose --env-file "$bundle/staging.env" -f compose.staging.yaml config --format json'
                )
                services = json.loads(
                    subprocess.check_output(["bash", "-ec", cmd], env=env)
                )["services"]
                self.assertEqual(
                    services["frontend"]["build"]["args"][
                        "NEXT_PUBLIC_SCREENPLAY_IMPORT"
                    ],
                    choice,
                )
                backend = services["backend"]["environment"]
                self.assertEqual(backend["FIRSTFRAME_SCREENPLAY_IMPORT"], choice)
                self.assertEqual(backend["AUTH_MODE"], "google")
                self.assertEqual(backend["FIRSTFRAME_SCREENPLAY_PREVIEW"], "true")
                config = (Path(tmp) / "staging/staging.env").read_text().splitlines()
                self.assertIn("FIRSTFRAME_SCREENPLAY_IMPORT=" + choice, config)
                self.assertIn("NEXT_PUBLIC_SCREENPLAY_IMPORT=" + choice, config)

                expected = pdf if choice == "true" else "false"
                args = services["frontend"]["build"]["args"]
                self.assertEqual(args["NEXT_PUBLIC_SCREENPLAY_PDF_IMPORT"], expected)
                self.assertEqual(backend["FIRSTFRAME_SCREENPLAY_PDF_IMPORT"], expected)
                self.assertIn("FIRSTFRAME_SCREENPLAY_PDF_IMPORT=" + expected, config)
                self.assertIn("NEXT_PUBLIC_SCREENPLAY_PDF_IMPORT=" + expected, config)

    def test_pdf_defaults_off(self):
        self.assertIn("vars.STAGING_SCREENPLAY_PDF_IMPORT == 'true'",
                      Path(".github/workflows/staging.yml").read_text())
        dockerfile = Path("deploy/staging/frontend.Dockerfile").read_text()
        self.assertIn("ARG NEXT_PUBLIC_SCREENPLAY_PDF_IMPORT=false", dockerfile.split("RUN npm run build")[0])
        compose = Path("compose.staging.yaml").read_text()
        for prefix in ("NEXT_PUBLIC", "FIRSTFRAME"):
            self.assertIn(prefix + "_SCREENPLAY_PDF_IMPORT:-false", compose)
