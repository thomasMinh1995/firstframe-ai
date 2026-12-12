import json
from dataclasses import asdict, replace
from types import SimpleNamespace

import httpx
import pytest
from test_lf01_story_plan_tracing import (
    events_of,
    langfuse,  # noqa: F401
    project_client,  # noqa: F401
    ready,
    start_stream,
)

from app.application.ai_provider import (
    MalformedProviderResponseError,
    MissingProviderConfigurationError,
    ProviderRequestError,
    ProviderTimeoutError,
    StructuredRequest,
    strict_json_instructions,
)
from app.application.draft_workflow import RecordedProvider
from app.application.scene_suggestions import OutlineCutReview
from app.application.workflow import _PlanningOutput
from app.infrastructure.provider_factory import create_provider

MODEL = "gemini-3.5-flash-lite"
KEY = "private-qa-fixture"
REVIEW = StructuredRequest(
    "Kiểm điểm dừng.", "Con đặt bút xuống. Mẹ mở cửa.", OutlineCutReview, "outline_cut_review"
)
TEXT = '{"problem":"Một hành động thừa","scene":1,"evidence":"Mẹ mở cửa."}'


def answer(text=TEXT):
    return {
        "modelVersion": "gemini-fixture-001",
        "responseId": "response-1",
        "candidates": [{
            "finishReason": "STOP",
            "content": {"parts": [
                {"thought": True, "text": "not an answer"},
                {"text": text[:5]}, {"text": text[5:]},
            ]},
        }],
        "usageMetadata": {
            "promptTokenCount": 52, "candidatesTokenCount": 59,
            "totalTokenCount": 111, "other": KEY,
        },
    }


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_MODEL", MODEL)
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    monkeypatch.setenv("FIRSTFRAME_ENV", "staging")
    monkeypatch.setenv("FIRSTFRAME_RELEASE", "a" * 40)
    calls = []

    def post(url, **kwargs):
        calls.append((url, kwargs))
        return httpx.Response(200, json=answer())

    monkeypatch.setattr(httpx, "post", post)
    return calls


@pytest.mark.parametrize(("deadline", "expected"), [(None, 180), (1.5, 1.5), (360, 180)])
def test_gemini_contract(configured, deadline, expected):
    provider = create_provider()
    request = replace(REVIEW, timeout_seconds=deadline)
    result = provider.request_structured(request)
    (url, kw), = configured
    assert url == f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    assert kw["headers"]["x-goog-api-key"] == KEY
    assert kw["timeout"] == expected and not kw["follow_redirects"] and not kw["trust_env"]
    body = kw["json"]
    assert body["systemInstruction"]["parts"] == [{"text": strict_json_instructions(request)}]
    assert body["contents"] == [{"role": "user", "parts": [{"text": request.input_text}]}]
    assert body["generationConfig"]["responseMimeType"] == "application/json"
    assert body["generationConfig"]["responseJsonSchema"] == OutlineCutReview.model_json_schema()
    assert provider.metadata.provider == "gemini" and provider.metadata.model == MODEL
    assert result.output == OutlineCutReview.model_validate_json(TEXT)
    assert result.raw_output == TEXT and result.response_id == "response-1"
    assert result.model == "gemini-fixture-001"
    assert result.usage_details == {"input": 52, "output": 59, "total": 111}
    assert KEY not in url + repr(body) + repr(provider) + repr(asdict(provider.metadata))


@pytest.mark.parametrize(("key", "bad"), [
    ("GEMINI_API_KEY", "  "), ("GEMINI_API_KEY", "key\nbad"),
    ("GEMINI_MODEL", ""), ("GEMINI_MODEL", "gemini-test/../other?key=x"),
])
def test_explicit_config_required(configured, monkeypatch, key, bad):
    monkeypatch.setenv(key, bad)
    monkeypatch.setenv("OPENAI_API_KEY", KEY)
    with pytest.raises(MissingProviderConfigurationError, match=key):
        create_provider()
    assert not configured


def test_auto_does_not_select_gemini(configured, monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_ENV", "local")
    monkeypatch.setenv("AI_PROVIDER", "auto")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert create_provider().metadata.provider == "ollama"


@pytest.mark.parametrize("body", [
    {}, {"candidates": []}, {"candidates": [None]}, answer(""), answer("not json"),
    answer('{"problem":"x","scene":-1}'), answer('{"problem":"' + "x" * 3001 + '"}'),
    {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"thought": True, "text": TEXT}]}}]},
    {"candidates": [{"finishReason": "MAX_TOKENS", "content": {"parts": [{"text": TEXT}]}}]},
])
def test_incomplete_or_invalid_output(configured, monkeypatch, body):
    def post(*args, **kwargs):
        configured.append(True)
        return httpx.Response(200, json=body)

    monkeypatch.setattr(httpx, "post", post)
    with pytest.raises(MalformedProviderResponseError):
        create_provider().request_structured(REVIEW)
    assert len(configured) == 1


@pytest.mark.parametrize("kind", ["timeout", "network", "prompt", "safety", 307, 402, 429, 503])
def test_failure_is_redacted_and_never_replayed(configured, monkeypatch, kind, caplog):
    def post(*args, **kwargs):
        configured.append(True)
        if kind == "timeout":
            raise httpx.ReadTimeout(KEY)
        if kind == "network":
            raise httpx.ConnectError(KEY)
        if kind == "prompt":
            return httpx.Response(200, json={**answer(), "promptFeedback": {"blockReason": "SAFETY"}})
        if kind == "safety":
            rejected = answer()
            rejected["candidates"][0]["finishReason"] = "SAFETY"
            return httpx.Response(200, json=rejected)
        return httpx.Response(kind, text=KEY)

    monkeypatch.setattr(httpx, "post", post)
    provider = create_provider()
    run = {"calls": [], "cancel_requested": False}
    store = SimpleNamespace(get_run=lambda *_: run, change=lambda _p, _r, apply: apply(run))
    checkpoint = RecordedProvider(provider, store, "p", "r")
    expected = ProviderTimeoutError if kind == "timeout" else ProviderRequestError
    with pytest.raises(expected) as caught:
        checkpoint.request_structured(REVIEW)
    if isinstance(kind, int):
        assert str(kind) in str(caught.value)
    assert KEY not in str(caught.value) + caplog.text + repr(run)
    with pytest.raises(RuntimeError, match="không gửi lại"):
        checkpoint.request_structured(REVIEW)
    assert len(configured) == 1


def test_deadline_elapsed_before_post(configured):
    with pytest.raises(ProviderTimeoutError):
        create_provider().request_structured(replace(REVIEW, timeout_seconds=0))
    assert not configured


def test_plan_checkpoint_and_trace_survive_critic_429(
    project_client, langfuse, monkeypatch,  # noqa: F811
):
    client, fake = project_client
    project = ready(client)
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_MODEL", MODEL)
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    monkeypatch.setattr("app.application.workflow.create_provider", create_provider)
    calls = []

    def post(url, **kw):
        calls.append(kw["json"]["generationConfig"]["responseJsonSchema"])
        if len(calls) == 1:
            planning = fake.request_structured(replace(REVIEW, response_model=_PlanningOutput))
            return httpx.Response(200, json=answer(planning.output.model_dump_json()))
        return httpx.Response(429, text=KEY)

    monkeypatch.setattr(httpx, "post", post)
    events = events_of(start_stream(client, project))
    assert [e["type"] for e in events if e["type"] != "progress"] == ["checkpoint", "result"]
    assert len(calls) == 2 and calls[0] == _PlanningOutput.model_json_schema()
    stored = client.get(f"/api/projects/{project['id']}").json()
    assert stored["plan_generations"][-1]["critic_status"] == "failed"
    assert stored["plan_generations"][-1]["draft"]["title"] == "Before She Leaves"
    (root,) = langfuse[0].children
    steps = {s.data["name"]: s.data for s in root.children}
    assert steps["planning"]["usage_details"] == {"input": 52, "output": 59, "total": 111}
    assert steps["planning"]["model"] == "gemini-fixture-001"
    assert steps["evaluation"]["level"] == "ERROR"
    assert KEY not in json.dumps(steps)


@pytest.mark.parametrize("stage", ["screenplay_generation", "screenplay_review"])
def test_screenplay_budget_and_replay(configured, stage):
    from app.application.screenplay_context import SCREENPLAY_OUTPUT_TOKENS

    run = {"calls": [], "cancel_requested": False}
    store = SimpleNamespace(get_run=lambda *_: run, change=lambda _p, _r, apply: apply(run))
    recorder = RecordedProvider(create_provider(), store, "p", "r")
    request = replace(REVIEW, stage=stage)
    fresh = recorder.request_structured(request)
    replay = recorder.request_structured(request)
    assert fresh.output == replay.output and fresh.model == replay.model
    assert replay.usage_details is None
    (_, kw), = configured
    assert kw["json"]["generationConfig"]["maxOutputTokens"] == SCREENPLAY_OUTPUT_TOKENS
    assert KEY not in repr(run)


@pytest.mark.parametrize("prompt", [True, False])
def test_safety_flag_wins_over_valid_text(configured, monkeypatch, prompt):
    denied = answer()
    target = denied.setdefault("promptFeedback", {}) if prompt else denied["candidates"][0]
    target["safetyRatings"] = [{"blocked": True}]
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: httpx.Response(200, json=denied))
    with pytest.raises(ProviderRequestError, match="blocked"):
        create_provider().request_structured(REVIEW)


@pytest.mark.parametrize(("usage", "expected"), [
    (None, None),
    ({"promptTokenCount": True, "totalTokenCount": -1, "candidatesTokenCount": "7"}, None),
    ({"thoughtsTokenCount": 3, "promptTokenCount": 0}, {"reasoning": 3, "input": 0}),
])
def test_optional_metadata_does_not_invent_counts(configured, monkeypatch, usage, expected):
    body = {"candidates": answer()["candidates"], "usageMetadata": usage}
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: httpx.Response(200, json=body))
    result = create_provider().request_structured(REVIEW)
    assert result.model == MODEL and result.response_id is None
    assert result.usage_details == expected
