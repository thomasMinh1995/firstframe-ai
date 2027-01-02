"""Local empty library. Run once per mode, with no real model or external network."""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
root = Path(tempfile.mkdtemp(prefix="firstframe-author-"))
mode = sys.argv[1]
if mode not in {"disabled", "ollama"}:
    raise ValueError("Expected disabled or ollama")
os.environ.update(AUTH_MODE="local", PYTHON_DOTENV_DISABLED="1", AI_PROVIDER=mode,
                  FIRSTFRAME_SCREENPLAY_IMPORT="false", DATASET_DIR=str(root / "datasets"),
                  CORS_ORIGINS="http://127.0.0.1:3034")

import uvicorn
from app.api.routes import projects
from app.application import draft_workflow
from app.application.project_store import ProjectStore
from app.infrastructure.gemini_provider import GeminiProvider
from app.infrastructure.ollama_provider import OllamaProvider
from app.infrastructure.openai_provider import OpenAIProvider
from app.infrastructure.scene_images import MfluxSceneProvider
from app.main import create_app

calls = []


def deny(operation):
    def reject(*args, **kwargs):
        calls.append(operation)
        raise AssertionError("Unexpected generation or network access")
    return reject


def audit(event, args):
    if event in ("socket.connect", "socket.getaddrinfo"):
        deny(event)()


for provider in (GeminiProvider, OllamaProvider, OpenAIProvider):
    for method in ("request_structured", "stream_structured"):
        setattr(provider, method, deny(method))
OllamaProvider.local_model_digest = deny("digest")
MfluxSceneProvider.generate = deny("image")
draft_workflow.launch = deny("draft")
projects.get_project_store = lambda: ProjectStore(root / "projects.sqlite3")
app = create_app()


@app.get("/__test/author-first")
def evidence():
    return {"mode": mode, "calls": calls}


if __name__ == "__main__":
    sys.addaudithook(audit)
    uvicorn.run(app, host="127.0.0.1", port=8034, access_log=False)
