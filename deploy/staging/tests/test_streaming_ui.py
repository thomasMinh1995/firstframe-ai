import json
import os
import subprocess
import unittest
from pathlib import Path


class StreamingUI(unittest.TestCase):
    def test_release_switch(self):
        workflow = Path(".github/workflows/staging.yml").read_text()
        build = workflow.split("Build and bundle staging images")[1].split("docker compose")[0]
        self.assertIn("vars.STAGING_STREAMING_UI == 'true'", build)
        self.assertIn("printf 'STAGING_STREAMING_UI=%s\\n'", build)
        installer = Path("deploy/staging/install.sh").read_text()
        self.assertIn("unset STAGING_STREAMING_UI", installer)

    def test_build_and_runtime(self):
        dockerfile = Path("deploy/staging/frontend.Dockerfile").read_text().split("RUN npm run build")[0]
        self.assertIn("ARG STAGING_STREAMING_UI=false", dockerfile)
        for name in ("WORKSPACE_STREAM_V2", "ASSISTANT_STREAM_V2", "ASSISTANT_STOP", "SCREENPLAY_PREVIEW",
                     "DRAFT_RUN_EVENTS", "STREAM_RECOVERY", "STAGING_STREAM_METRICS"):
            self.assertIn("NEXT_PUBLIC_" + name + "=$STAGING_STREAMING_UI", dockerfile)

        for switch in (None, "true", "false"):
            with self.subTest(switch=switch):
                env = dict(PATH=os.environ["PATH"], STAGING_HOST="localhost", FIRSTFRAME_SHA="f"*40,
                           STAGING_DATA_DIR="/tmp/test", FIREBASE_PROJECT_ID="fixture",
                           FIREBASE_API_KEY="fixture", FIREBASE_AUTH_DOMAIN="fixture", FIREBASE_APP_ID="test",
                           FIRSTFRAME_OPENAI_STREAM="true", FIRSTFRAME_VERTEX_PREVIEW_MODEL="wrong")
                if switch:
                    env["STAGING_STREAMING_UI"] = switch
                command = ["docker", "compose", "--env-file", "/dev/null", "-f", "compose.staging.yaml",
                           "config", "--format", "json"]
                services = json.loads(subprocess.check_output(command, env=env))["services"]
                args = services["frontend"]["build"]["args"]
                self.assertEqual(args["STAGING_STREAMING_UI"], switch or "false")
                backend = services["backend"]["environment"]
                for name in ("STRUCTURED_STREAM", "STREAM_BLOCKS", "SCREENPLAY_PREVIEW",
                             "DRAFT_RUN_EVENTS", "STREAM_RECOVERY", "VERTEX_STREAM"):
                    self.assertEqual(backend["FIRSTFRAME_" + name], switch or "false")
                self.assertEqual(backend["FIRSTFRAME_VERTEX_PREVIEW_MODEL"], "gemini-3.5-flash-lite")
                for other in ("GEMINI", "OPENAI", "OLLAMA"):
                    self.assertNotIn("FIRSTFRAME_" + other + "_STREAM", backend)
                self.assertEqual(backend["AUTH_MODE"], "google")
                self.assertEqual(backend["AI_PROVIDER"], "disabled")
