import os

import pytest

from app.application.ai_provider import MissingProviderConfigurationError
from app.infrastructure.provider_factory import create_provider


@pytest.fixture(autouse=True)
def isolated(monkeypatch):
    for name in (
        "FIRSTFRAME_ENV",
        "FIRSTFRAME_RELEASE",
        "AI_PROVIDER",
        "MODEL",
        "OLLAMA_MODEL",
        "OLLAMA_BASE_URL",
        "OPENAI_API_KEY",
        "METRIC_VERSION",
        "GOLDEN_DATASET_VERSION",
    ):
        monkeypatch.delenv(name, raising=False)


def test_default_profile_preserves_local_ollama():
    assert create_provider().metadata.provider == "ollama"


@pytest.mark.parametrize("provider", [None, "auto", "disabled", "ollama", "bad-secret"])
def test_staging_never_falls_back_to_local_or_logs_bad_name(monkeypatch, caplog, provider):
    monkeypatch.setenv("FIRSTFRAME_ENV", "staging")
    monkeypatch.setenv("FIRSTFRAME_RELEASE", "a" * 40)
    if provider:
        monkeypatch.setenv("AI_PROVIDER", provider)
    caplog.set_level("INFO")
    with pytest.raises(MissingProviderConfigurationError, match="AI_PROVIDER") as ex:
        create_provider()
    assert "bad-secret" not in str(ex.value) + caplog.text


def test_unknown_environment_does_not_select_local(monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_ENV", "stagign")
    with pytest.raises(MissingProviderConfigurationError, match="FIRSTFRAME_ENV"):
        create_provider()


def test_benchmark_requires_versions_and_records_release(monkeypatch, caplog):
    monkeypatch.setenv("FIRSTFRAME_ENV", "benchmark")
    monkeypatch.setenv("AI_PROVIDER", "ollama")
    for name, value in [
        ("FIRSTFRAME_RELEASE", "b" * 40),
        ("GOLDEN_DATASET_VERSION", "v1"),
        ("METRIC_VERSION", "v1"),
        ("OLLAMA_MODEL", "qa-model"),
    ]:
        with pytest.raises(MissingProviderConfigurationError, match=name):
            create_provider()
        monkeypatch.setenv(name, value)
    caplog.set_level("INFO")
    assert create_provider().metadata.model == "qa-model"
    assert os.environ["FIRSTFRAME_RELEASE"] in caplog.text


@pytest.mark.parametrize("profile", ["staging", "benchmark"])
def test_nonlocal_does_not_discover_dotenv(monkeypatch, profile):
    import dotenv

    from app.infrastructure import provider_factory

    monkeypatch.setenv("FIRSTFRAME_ENV", profile)
    monkeypatch.delenv("PYTHON_DOTENV_DISABLED", raising=False)
    monkeypatch.setattr(dotenv.main, "find_dotenv", lambda: pytest.fail("dotenv lookup"))
    provider_factory.load_dotenv()


def test_staging_disabled_retains_health_and_storage(monkeypatch, tmp_path):
    from fastapi.testclient import TestClient

    from app.api.routes.projects import get_project_store
    from app.main import create_app

    monkeypatch.setenv("FIRSTFRAME_ENV", "staging")
    monkeypatch.setenv("FIRSTFRAME_RELEASE", "c" * 40)
    monkeypatch.setenv("AI_PROVIDER", "disabled")
    assert get_project_store().path.parent == tmp_path
    with TestClient(create_app()) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/api/projects").status_code == 200
        with pytest.raises(MissingProviderConfigurationError, match="disabled"):
            create_provider()


def test_benchmark_records_versions_in_run_config(monkeypatch):
    from app.application.draft_workflow import configuration

    for name, value in {
        "FIRSTFRAME_ENV": "benchmark",
        "FIRSTFRAME_RELEASE": "d" * 40,
        "METRIC_VERSION": "v1",
        "GOLDEN_DATASET_VERSION": "family-v1",
    }.items():
        monkeypatch.setenv(name, value)
    assert configuration([])["benchmark"] == {
        "release": "d" * 40,
        "metric_version": "v1",
        "dataset_version": "family-v1",
    }


def test_staging_requires_valid_release_even_without_ai(monkeypatch):
    from app.main import create_app

    monkeypatch.setenv("FIRSTFRAME_ENV", "staging")
    monkeypatch.setenv("FIRSTFRAME_RELEASE", "not-a-sha")
    with pytest.raises(MissingProviderConfigurationError, match="FIRSTFRAME_RELEASE"):
        create_app()
