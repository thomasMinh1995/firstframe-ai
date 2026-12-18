"""Exercise Gemini routing through the public factory, persisted drafts and staging status."""

import json
from dataclasses import asdict, replace
from uuid import uuid4

import httpx
import pytest
from fastapi.testclient import TestClient
from test_draft_runs import begin, drafting, project_client  # noqa: F401
from test_gemini_provider import KEY, MODEL, REVIEW, answer, configured  # noqa: F401
from test_provider_checkpoint_recovery import context, declined
from test_vertex_transport import PROJECT, TOKEN, wire  # noqa: F401
from test_workflow_trace import events, langfuse, sink, staging  # noqa: F401

from app.api.schemas.screenplays import SceneWritingResult
from app.application.ai_provider import (
    MissingProviderConfigurationError,
    ProviderRequestError,
    ProviderTimeoutError,
    StructuredRequest,
)
from app.application.draft_progress import continuation_block
from app.application.draft_workflow import RunCallLimitReached
from app.application.trace_policy import export_fields
from app.application.workflow_tracing import TracedStoryProvider, action
from app.infrastructure.provider_factory import create_provider
from app.main import create_app


@pytest.fixture
def vertex(monkeypatch, wire):  # noqa: F811
    monkeypatch.setenv("GEMINI_BACKEND", "vertex")
    monkeypatch.setenv("VERTEX_PROJECT_ID", PROJECT)
    monkeypatch.setenv("VERTEX_LOCATION", "global")
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "unrelated-vm-project")
    monkeypatch.setenv("FIREBASE_PROJECT_ID", "unrelated-firebase-project")
    return wire


@pytest.mark.parametrize("explicit", [False, True])
def test_existing_developer_config_is_identical(vertex, monkeypatch, explicit):
    if explicit:
        monkeypatch.setenv("GEMINI_BACKEND", "developer")
    else:
        monkeypatch.delenv("GEMINI_BACKEND")
    provider = create_provider()
    assert provider.metadata.provider == "gemini"
    assert "gemini_backend" not in provider.metadata.parameters
    assert TestClient(create_app()).get("/api/ai/status").json()["gemini_backend"] == "developer"
    provider.request_structured(REVIEW)
    (_, options), = vertex.developer
    assert options["headers"] == {"x-goog-api-key": KEY}
    monkeypatch.delenv("GEMINI_API_KEY")
    with pytest.raises(MissingProviderConfigurationError, match="GEMINI_API_KEY"):
        create_provider()
    assert not vertex.calls and not vertex.discovery


@pytest.mark.parametrize("with_key", [False, True])
def test_vertex_uses_only_explicit_project_and_adc(vertex, monkeypatch, with_key):
    if not with_key:
        monkeypatch.delenv("GEMINI_API_KEY")
    provider = create_provider()
    metadata = provider.metadata
    assert metadata.provider == "gemini" and metadata.model == MODEL
    assert metadata.parameters["gemini_backend"] == "vertex"
    assert not vertex.discovery
    provider.request_structured(REVIEW)
    request, = vertex.calls
    assert f"/projects/{PROJECT}/locations/global/" in request.url.path
    assert "x-goog-api-key" not in request.headers and not vertex.developer
    assert request.headers["authorization"] == f"Bearer {TOKEN}1"
    assert all(x not in str(asdict(metadata)) for x in (PROJECT, TOKEN, KEY))


@pytest.mark.parametrize(("name", "value"), [
    ("GEMINI_BACKEND", ""), ("GEMINI_BACKEND", "Vertex"), ("GEMINI_BACKEND", "auto"),
    ("GEMINI_BACKEND", " vertex "), ("VERTEX_PROJECT_ID", None),
    ("VERTEX_PROJECT_ID", "bad/host"), ("VERTEX_PROJECT_ID", "123456789"),
    ("VERTEX_LOCATION", None), ("VERTEX_LOCATION", ""), ("VERTEX_LOCATION", "us-east1"),
    ("GEMINI_MODEL", None), ("GEMINI_MODEL", "gemini-foo:predict"),
    ("GEMINI_TIMEOUT_SECONDS", "181"), ("GEMINI_MAX_CALLS", "0"),
])
def test_configuration_errors_never_fall_back(vertex, monkeypatch, name, value):
    if value is None:
        monkeypatch.delenv(name)
    else:
        monkeypatch.setenv(name, value)
    with pytest.raises(MissingProviderConfigurationError, match=name):
        create_provider()
    assert TestClient(create_app()).get("/api/ai/status").json() == {"status": "misconfigured"}
    assert not vertex.discovery and not vertex.calls and not vertex.developer


def test_status_is_authenticated_and_does_not_discover_adc(vertex, monkeypatch):
    client = TestClient(create_app())
    url = "/api/ai/status"
    monkeypatch.setenv("AUTH_MODE", "google")
    assert client.get(url).status_code == 401
    monkeypatch.setenv("AUTH_MODE", "local")
    status = client.get(url).json()
    assert status["gemini_backend"] == "vertex" and status["provider"] == "gemini"
    assert status["model"] == MODEL and status["max_calls"] == 1
    assert all(x not in str(status) for x in (PROJECT, TOKEN, KEY))
    monkeypatch.setenv("AI_PROVIDER", "disabled")
    assert client.get(url).json() == {"status": "disabled", "release": "a" * 40}
    assert client.get("/health").json() == {"status": "ok", "service": "firstframe-backend"}
    with pytest.raises(MissingProviderConfigurationError, match="disabled"):
        create_provider()
    assert not vertex.discovery and not vertex.calls and not vertex.developer


def test_local_auto_ignores_vertex_until_explicitly_selected(vertex, monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_ENV", "local")
    monkeypatch.setenv("AI_PROVIDER", "auto")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert create_provider().metadata.provider == "ollama"
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.delenv("GEMINI_API_KEY")
    assert create_provider().metadata.parameters == {"timeout_seconds": 180, "gemini_backend": "vertex"}
    assert not vertex.discovery and not vertex.calls and not vertex.developer


def test_vertex_writer_schema_deadline_and_limit_without_usage(vertex, monkeypatch):
    monkeypatch.setenv("GEMINI_MAX_CALLS", "2")
    monkeypatch.setenv("GEMINI_RUN_OUTPUT_TOKENS", "4001")
    monkeypatch.setenv("GEMINI_TIMEOUT_SECONDS", "45")
    writer = create_provider()
    blocks = [{"kind": "action", "text": "Lan ngồi xuống."}]
    vertex.response = answer(json.dumps({"scene": {"heading": "Bếp", "blocks": blocks}}))
    vertex.response.pop("usageMetadata")
    req = StructuredRequest("Write", "scene", SceneWritingResult, "screenplay_generation")
    assert writer.request_structured(req).usage_details is None
    vertex.response = answer()
    writer.request_structured(replace(REVIEW, timeout_seconds=1.5))
    with pytest.raises(ProviderRequestError, match="limit"):
        writer.request_structured(REVIEW)
    first, second = vertex.calls
    expected = SceneWritingResult.model_json_schema()
    assert expected["$defs"]["WrittenScene"]["properties"]["blocks"].pop("maxItems") == 200
    assert json.loads(first.content)["generationConfig"]["responseJsonSchema"] == expected
    for request, ceiling in ((first, 45), (second, 1.5)):
        assert 0 < request.extensions["timeout"]["read"] <= ceiling
        assert json.loads(request.content)["generationConfig"]["maxOutputTokens"] == 2000
    assert not vertex.developer


@pytest.mark.parametrize("original", ["developer", "vertex"])
def test_draft_cannot_mix_backends_with_same_model(vertex, monkeypatch, drafting, original):  # noqa: F811
    monkeypatch.setenv("GEMINI_MAX_CALLS", "12")
    mentor = drafting[1][0]

    def select(backend):
        monkeypatch.setenv("GEMINI_BACKEND", backend)
        monkeypatch.setattr(mentor, "metadata", create_provider().metadata)

    select(original)
    client, providers, _, _, url, _ = begin(drafting)
    assert client.get(url).json()["can_continue"]
    saved = client.get(url + "/candidate").json()
    counts = [len(p.requests) for p in providers]
    select("developer" if original == "vertex" else "vertex")
    report = client.get(url).json()
    assert not report["can_continue"] and report["continue_block_reason"] == "configuration_changed"
    assert client.post(url + "/continue", json={"candidate_revision": saved["revision"]}).status_code == 409
    assert client.get(url + "/candidate").json() == saved
    assert [len(p.requests) for p in providers] == counts
    select(original)
    assert client.get(url).json()["can_continue"]
    assert not vertex.discovery and not vertex.calls and not vertex.developer


def test_vertex_retry_replay_and_trace_are_bounded_and_redacted(vertex, monkeypatch, sink, caplog):  # noqa: F811
    run, provider = context(monkeypatch)
    tid = uuid4().hex
    vertex.status, vertex.response = 429, declined(429)
    with action("draft_run", tid):
        with pytest.raises(ProviderRequestError, match="429"):
            TracedStoryProvider(provider()).request_structured(REVIEW)
        vertex.status, vertex.response = 200, answer()
        result = TracedStoryProvider(provider()).request_structured(REVIEW)
        assert TracedStoryProvider(provider()).request_structured(REVIEW).output == result.output
    with pytest.raises(RunCallLimitReached):
        provider().request_structured(replace(REVIEW, stage="screenplay_review"))
    assert len(vertex.calls) == len(run["calls"]) == 2 and not vertex.developer
    rows = [e for e in events(sink, tid) if e["name"] == REVIEW.stage]
    assert [r["metadata"]["status"] for r in rows] == ["failed", "completed", "replay"]
    assert all(r["metadata"]["gemini_backend"] == "vertex" for r in rows)
    assert all(x not in str(rows) + str(run) + caplog.text for x in (KEY, TOKEN, PROJECT, "retryDelay"))
    for name, marker in (("gemini", PROJECT), ("openai", "vertex")):
        exported = export_fields({"metadata": {"provider": name, "gemini_backend": marker}})
        assert "gemini_backend" not in exported["metadata"]


def test_uncertain_vertex_result_stops_the_draft_even_after_restart(vertex, monkeypatch):
    run, provider = context(monkeypatch)
    vertex.response = httpx.ReadTimeout(PROJECT)
    with pytest.raises(ProviderTimeoutError, match="timed out"):
        provider().request_structured(REVIEW)
    assert continuation_block(run, run["config"]) == "unknown_result"
    with pytest.raises(ProviderRequestError, match="stopped"):
        provider().request_structured(replace(REVIEW, stage="screenplay_review"))
    assert len(vertex.calls) == len(run["calls"]) == 1 and not vertex.developer
    assert PROJECT not in str(run)
