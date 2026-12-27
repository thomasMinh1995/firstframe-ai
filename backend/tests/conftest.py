import os

import pytest

# Set before test collection: application modules can call load_dotenv on import.
os.environ["PYTHON_DOTENV_DISABLED"] = "1"


@pytest.fixture(autouse=True)
def isolate_gemini_backend(monkeypatch):
    # Developer fixtures stub httpx.post only. Never discover ADC from the test runner.
    for name in ("FIRSTFRAME_STAGE_MODELS", "GEMINI_BACKEND", "VERTEX_PROJECT_ID", "VERTEX_LOCATION"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture(autouse=True)
def local_dataset_directory(tmp_path, monkeypatch):
    """Record synthetic samples only in the test's isolated dataset."""
    directory = tmp_path / "datasets"
    monkeypatch.setenv("AUTH_MODE", "local")
    monkeypatch.delenv("CORS_ORIGINS", raising=False)
    monkeypatch.setenv("DATASET_DIR", str(directory))
    monkeypatch.setenv("DATASET_RECORDING", "on")
    return directory


@pytest.fixture(autouse=True)
def local_project_directory(tmp_path, monkeypatch, local_dataset_directory):
    """Default project/scene-image stores stay temporary; individual tests may override."""
    from app.api.routes import projects
    from app.application.project_store import ProjectStore

    monkeypatch.setattr(projects, "get_project_store", lambda: ProjectStore(tmp_path / "projects.sqlite3"))
