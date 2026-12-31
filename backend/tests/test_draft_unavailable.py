"""A confirmed 503 can resume without resending completed or uncertain work."""
from dataclasses import replace
from types import SimpleNamespace

import httpx
import pytest
from test_draft_runs import begin, drafting, project_client  # noqa: F401
from test_gemini_provider import KEY, MODEL, REVIEW, answer, configured  # noqa: F401

from test_workflow_trace import events, langfuse, sink, staging  # noqa: F401

from app.api.routes import draft_runs
from app.application.ai_provider import ProviderRequestError
from app.application.draft_progress import continuation_block
from app.application.draft_workflow import RecordedProvider, configuration
from app.infrastructure.gemini_provider import GeminiProvider

UNAVAILABLE = {"error": {"code": 503, "status": "UNAVAILABLE", "message": KEY}}


@pytest.mark.parametrize("stage", ["reasoning", "planning", "scene_generation", "outline_cut_review",
                                   "screenplay_generation"])
def test_confirmed_unavailable_consumes_budget_and_allows_resume(configured, monkeypatch, stage):  # noqa: F811
    monkeypatch.setenv("GEMINI_MAX_CALLS", "2")
    monkeypatch.setenv("GEMINI_RUN_OUTPUT_TOKENS", "2048")
    config = configuration([GeminiProvider.from_env()])
    run = dict(cancel_requested=False, calls=[], status="interrupted", adopted_revision=None,
               config=config, original=None)
    store = SimpleNamespace(get_run=lambda *_: run, change=lambda _p, _r, apply: apply(run))
    wire = []

    def post(*args, **kwargs):
        wire.append(kwargs["json"])
        return httpx.Response(503, json=UNAVAILABLE) if len(wire) == 1 else httpx.Response(200, json=answer())

    monkeypatch.setattr(httpx, "post", post)
    request = replace(REVIEW, stage=stage)

    def send(req):
        return RecordedProvider(GeminiProvider.from_env(), store, "p", "r").request_structured(req)

    with pytest.raises(ProviderRequestError, match="503"):
        send(request)
    assert len(wire) == 1 and KEY not in str(run)
    assert not run["sending"] and continuation_block(run, config) is None
    assert continuation_block(run, {}) == "configuration_changed"
    fresh = send(request)
    assert send(request).output == fresh.output
    assert "output" not in run["calls"][0] and "output" in run["calls"][1]
    assert wire[0] == wire[1]
    with pytest.raises(ProviderRequestError):
        send(replace(request, input_text="Other"))
    assert len(wire) == len(run["calls"]) == 2


@pytest.mark.parametrize("code,body", [(503, {}), (503, {"error": {"code": 503}}),
    (503, {**UNAVAILABLE, "candidates": [{"content": {}}]}), (429, UNAVAILABLE), (400, UNAVAILABLE)])
def test_uncertain_calls_stay_blocked(configured, monkeypatch, code, body):  # noqa: F811
    provider = GeminiProvider.from_env()
    config = configuration([provider])
    run = dict(cancel_requested=False, calls=[], status="interrupted", adopted_revision=None,
               config=config, original=None)
    store = SimpleNamespace(get_run=lambda *_: run, change=lambda _p, _r, apply: apply(run))
    monkeypatch.setattr(httpx, "post", lambda *_a, **_kw: httpx.Response(code, json=body))
    with pytest.raises(ProviderRequestError):
        RecordedProvider(provider, store, "p", "r").request_structured(replace(REVIEW, stage="planning"))
    assert continuation_block(run, config) == "unknown_result"


def test_unavailable_second_scene_resumes_without_rewriting_first(drafting, monkeypatch):  # noqa: F811
    client, providers, project, _, url, _ = begin(drafting)
    original = providers[2].request_structured
    calls = []
    monkeypatch.setattr(httpx, "post", lambda *_a, **_kw: httpx.Response(503, json=UNAVAILABLE))

    def write(request):
        calls.append(request.input_text)
        if len(calls) == 2:
            return GeminiProvider(MODEL, KEY).request_structured(request)
        return original(request)

    monkeypatch.setattr(providers[2], "request_structured", write)

    def resume():
        revision = client.get(url).json()["candidate_revision"]
        assert client.post(url + "/continue", json={"candidate_revision": revision}).status_code == 200

    resume()
    paused = client.get(url).json()
    assert paused["completed_scenes"] == 1 and len(calls) == 2
    assert paused["can_continue"] and not paused["sending"] and "503" in paused["error"]
    assert KEY not in str(paused)
    first = client.get(url + "/candidate").json()["project"]["screenplay"]["scenes"][0]
    resume()
    assert client.get(url).json()["status"] == "ready"
    assert client.get(url + "/candidate").json()["project"]["screenplay"]["scenes"][0] == first
    saved = draft_runs.store().get_run(project["id"], url.split("/")[-1])
    assert len(calls) == 3 and calls[1] == calls[2]
    assert KEY not in str(saved["calls"])

def test_two_confirmed_503_are_bounded_and_traced_without_payload(sink, configured, monkeypatch):  # noqa: F811
    from uuid import uuid4

    from app.application.workflow_tracing import TracedStoryProvider, action

    monkeypatch.setenv("GEMINI_MAX_CALLS", "2")
    monkeypatch.setenv("GEMINI_RUN_OUTPUT_TOKENS", "2048")
    config = configuration([GeminiProvider.from_env()])
    run = dict(cancel_requested=False, calls=[], status="interrupted", adopted_revision=None,
               config=config, original=None)
    store = SimpleNamespace(get_run=lambda *_: run, change=lambda _p, _r, apply: apply(run))
    monkeypatch.setattr(httpx, "post", lambda *_a, **_kw: httpx.Response(503, json=UNAVAILABLE))
    trace_id = uuid4().hex
    with action("draft_run", trace_id):
        for _ in range(2):
            provider = TracedStoryProvider(RecordedProvider(GeminiProvider.from_env(), store, "p", "r"))
            with pytest.raises(ProviderRequestError):
                provider.request_structured(REVIEW)
    rows = [r for r in events(sink, trace_id) if r["name"] == REVIEW.stage]
    assert [r["metadata"].get("http_status") for r in rows] == [503, 503]
    assert all(r["metadata"]["status"] == "failed" and "usage_details" not in r for r in rows)
    assert KEY not in str(rows) and KEY not in str(run)
    assert len(run["calls"]) == 2 and continuation_block(run, config) == "call_limit"


def test_critic_resume_reuses_same_plan(drafting, monkeypatch):  # noqa: F811
    client, providers, _, _, url, _ = begin(drafting)
    original = providers[0].request_structured
    stages = []
    monkeypatch.setattr(httpx, "post", lambda *_a, **_kw: httpx.Response(503, json=UNAVAILABLE))

    def plan(req):
        stages.append(req.stage)
        if stages == ["planning", "evaluation"]:
            return GeminiProvider(MODEL, KEY).request_structured(req)
        return original(req)

    monkeypatch.setattr(providers[0], "request_structured", plan)
    for n in range(2):
        revision = client.get(url).json()["candidate_revision"]
        assert client.post(url + "/continue", json={"candidate_revision": revision}).status_code == 200
        if n == 0:
            assert stages == ["planning", "evaluation"]
            assert client.get(url).json()["can_continue"]
            draft = client.get(url + "/candidate").json()["project"]["draft"]
    assert stages == ["planning", "evaluation", "evaluation"]
    assert client.get(url + "/candidate").json()["project"]["draft"] == draft
    assert client.get(url).json()["status"] == "ready"


@pytest.mark.parametrize("first_failure", ["evaluation", "reasoning"])
def test_critic_outage_keeps_one_plan_and_no_invented_review(drafting, monkeypatch, first_failure):
    client, providers = drafting
    original = providers[0].request_structured
    stages = []
    monkeypatch.setattr(httpx, "post", lambda *_a, **_kw: httpx.Response(503, json=UNAVAILABLE))

    def respond(request):
        stages.append(request.stage)
        if request.stage == "evaluation" or stages == [first_failure]:
            return GeminiProvider(MODEL, KEY).request_structured(request)
        return original(request)

    monkeypatch.setattr(providers[0], "request_structured", respond)
    _, _, project, _, url, _ = begin(drafting)
    for _ in range(2):
        revision = client.get(url).json()["candidate_revision"]
        assert client.post(url + "/continue", json={"candidate_revision": revision}).status_code == 200
    status = client.get(url).json()
    assert status["step"] == "plan_review" and status["provider_rejection"] == "unavailable"
    candidate = client.get(url + "/candidate").json()
    assert candidate["project"]["draft"] and not candidate["plan_review"]
    expected = ["reasoning", "planning", "evaluation"]
    expected.insert(0 if first_failure == "reasoning" else 3, first_failure)
    calls = draft_runs.store().get_run(project["id"], url.split("/")[-1])["calls"]
    assert stages == [c["stage"] for c in calls] == expected
    assert [c["stage"] for c in calls if "output" in c] == ["reasoning", "planning"]


@pytest.mark.parametrize("header,delay", [
    (None, 65), ("0", 65), ("80", 80), ("90", 90), ("91", None),
    ("Thu, 31 Dec 2026 00:01:15 GMT", 75), ("-1", None), ("oops", None),
    ("9999999999999999999", None),
])
def test_developer_retry_window(configured, monkeypatch, header, delay):  # noqa: F811
    from datetime import UTC, datetime, timedelta

    from app.infrastructure import gemini_provider

    start = datetime(2026, 12, 31, tzinfo=UTC)
    monkeypatch.setattr(gemini_provider, "datetime", SimpleNamespace(now=lambda tz: start), raising=False)
    run = {"cancel_requested": False, "calls": []}
    store = SimpleNamespace(get_run=lambda *_: run, change=lambda _p, _r, apply: apply(run))
    wire = []

    def send(*args, **kwargs):
        wire.append(1)
        headers = {} if header is None else {"Retry-After": header}
        return httpx.Response(503, json=UNAVAILABLE, headers=headers)

    monkeypatch.setattr(httpx, "post", send)
    with pytest.raises(ProviderRequestError, match="503"):
        RecordedProvider(GeminiProvider.from_env(), store, "p", "r").request_structured(REVIEW)
    assert wire == [1]
    call, = run["calls"]
    assert call.get("retry_not_before") == ((start + timedelta(seconds=delay)).isoformat() if delay else None)
    assert KEY not in str(call) and "Retry-After" not in str(call)
