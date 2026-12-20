"""Only a confirmed model refusal may be retried explicitly, once per draft revision."""
from dataclasses import replace
from types import SimpleNamespace
from uuid import uuid4

import httpx
import pytest
from test_draft_runs import begin, drafting, project_client  # noqa: F401
from test_gemini_provider import KEY, MODEL, REVIEW, answer, configured  # noqa: F401
from test_workflow_trace import events, langfuse, sink, staging  # noqa: F401

from app.api.routes import draft_runs
from app.application.ai_provider import ProviderRequestError, ProviderTimeoutError
from app.application.draft_progress import continuation_block, unknown_call
from app.application.draft_workflow import RecordedProvider, configuration
from app.application.workflow_tracing import TracedStoryProvider, action
from app.infrastructure.gemini_provider import GeminiProvider


def declined(status):
    reason = {429: "RESOURCE_EXHAUSTED", 503: "UNAVAILABLE"}[status]
    return {"error": {"code": status, "status": reason, "message": KEY, "details": [
        {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "26s"}]}}


def context(monkeypatch, limit=2):
    monkeypatch.setenv("GEMINI_MAX_CALLS", str(limit))
    monkeypatch.setenv("GEMINI_RUN_OUTPUT_TOKENS", "2048")
    config = configuration([GeminiProvider.from_env()])
    run = dict(cancel_requested=False, calls=[], status="interrupted", adopted_revision=None,
               config=config, original=None)
    store = SimpleNamespace(get_run=lambda *_: run, change=lambda _p, _r, apply: apply(run))
    return run, lambda: RecordedProvider(GeminiProvider.from_env(), store, "p", "r")


@pytest.mark.parametrize("code", [429, 503])
@pytest.mark.parametrize("stage", ["reasoning", "planning", "evaluation", "scene_generation",
                                   "outline_cut_review", "screenplay_generation"])
def test_confirmed_refusal_then_replay_from_cache(configured, monkeypatch, code, stage):
    run, provider = context(monkeypatch)
    sent = []

    def post(*args, **kwargs):
        sent.append(kwargs["json"])
        return httpx.Response(code, json=declined(code)) if len(sent) == 1 else httpx.Response(200, json=answer())

    monkeypatch.setattr(httpx, "post", post)
    request = replace(REVIEW, stage=stage)
    with pytest.raises(ProviderRequestError, match=str(code)):
        provider().request_structured(request)
    assert not run["sending"] and len(sent) == 1 and KEY not in str(run)
    assert continuation_block(run, run["config"]) is None
    assert continuation_block(run, {}) == "configuration_changed"
    assert continuation_block(dict(run, cancel_requested=True), run["config"]) == "cancelled"
    fresh = provider().request_structured(request)
    assert provider().request_structured(request).output == fresh.output
    assert len(run["calls"]) == len(sent) == 2 and sent[0] == sent[1]
    assert sum(x["generationConfig"]["maxOutputTokens"] for x in sent) == 2048
    with pytest.raises(ProviderRequestError):
        provider().request_structured(replace(request, input_text="new work"))
    assert len(sent) == 2


@pytest.mark.parametrize("codes", [(429, 503), (503, 429), (429, 429)])
def test_mixed_rejections_keep_status_in_trace_and_share_cap(configured, monkeypatch, sink, codes):
    run, provider = context(monkeypatch)
    pending = iter(codes)

    def post(*args, **kwargs):
        code = next(pending)
        return httpx.Response(code, json=declined(code))

    monkeypatch.setattr(httpx, "post", post)
    tid = uuid4().hex
    with action("draft_run", tid):
        for _ in codes:
            with pytest.raises(ProviderRequestError):
                TracedStoryProvider(provider()).request_structured(REVIEW)
    rows = [r for r in events(sink, tid) if r["name"] == REVIEW.stage]
    assert tuple(r["metadata"].get("http_status") for r in rows) == codes
    assert all(r["metadata"]["status"] == "failed" and "usage_details" not in r for r in rows)
    assert KEY not in str(rows) and KEY not in str(run) and "retryDelay" not in str(run)
    assert len(run["calls"]) == 2 and continuation_block(run, run["config"]) == "call_limit"


@pytest.mark.parametrize("code", [429, 503])
@pytest.mark.parametrize("defect", ["timeout", "html", "mismatch", "string", "float", "candidates",
                                    "extra", "usage", "bad_details", "unknown", "bad_message",
                                    "nested", "duplicate", "empty_type"])
def test_uncertain_response_remains_blocked(configured, monkeypatch, code, defect):
    run, provider = context(monkeypatch)
    sent = []

    def post(*args, **kwargs):
        sent.append(1)
        if defect == "timeout":
            raise httpx.ReadTimeout(KEY)
        if defect == "html":
            return httpx.Response(code, text=KEY)
        body = declined(code)
        if defect == "duplicate":
            import json
            return httpx.Response(code, text='{"error":{"code":400},' + json.dumps(body)[1:])
        if defect == "extra":
            body.update(answer())
        else:
            body["error"].update({
                "mismatch": {"status": declined(503 if code == 429 else 429)["error"]["status"]},
                "float": {"code": float(code)}, "string": {"code": str(code)}, "candidates": {"candidates": []},
                "nested": {"details": [dict(body["error"]["details"][0], candidates=[{}])]},
                "empty_type": {"details": [{"@type": ""}]},
                "usage": {"usageMetadata": {}}, "bad_details": {"details": [KEY]},
                "unknown": {"status": "UNKNOWN"}, "bad_message": {"message": {}},
            }[defect])
        return httpx.Response(code, json=body)

    monkeypatch.setattr(httpx, "post", post)
    with pytest.raises((ProviderTimeoutError, ProviderRequestError)):
        provider().request_structured(REVIEW)
    assert continuation_block(run, run["config"]) == "unknown_result"
    with pytest.raises((RuntimeError, ProviderRequestError)):
        provider().request_structured(REVIEW)
    assert len(sent) == 1 and KEY not in str(run)


@pytest.mark.parametrize("code,reason", [(429, "rate_limited"), (503, "unavailable")])
@pytest.mark.parametrize("idx,stage,when", [(0, "planning", 1), (0, "evaluation", 1), (1, "scene_generation", 1),
                                           (2, "screenplay_generation", 1), (2, "screenplay_generation", 2)])
def test_explicit_continue_preserves_work_and_rejects_double_submit(drafting, monkeypatch, code, reason, idx, stage, when):
    client, providers, project, _, url, _ = begin(drafting)
    original = providers[idx].request_structured
    attempts = []
    monkeypatch.setattr(httpx, "post", lambda *_a, **_kw: httpx.Response(code, json=declined(code)))

    def generate(req):
        if req.stage == stage:
            attempts.append(req.input_text)
            if len(attempts) == when:
                return GeminiProvider(MODEL, KEY).request_structured(req)
        return original(req)

    def resume(body):
        return client.post(url + "/continue", json=body).status_code

    monkeypatch.setattr(providers[idx], "request_structured", generate)
    assert resume({"candidate_revision": client.get(url).json()["candidate_revision"]}) == 200
    paused = client.get(url).json()
    assert paused["provider_rejection"] == reason and str(code) in paused["error"]
    assert paused["can_continue"] and not paused["sending"]
    assert KEY not in str(paused) and "calls" not in paused
    before = client.get(url + "/candidate").json()["project"]
    db = draft_runs.store()
    rid = url.split("/")[-1]
    prior = db.get_run(project["id"], rid)["calls"]
    if stage == "evaluation":
        failure = db.get_run(project["id"], rid)["plan_review_failure"]
        assert failure["stage"] == "provider" and failure["code"] == reason
    assert len(attempts) == when and prior[-1]["rejection"] == reason
    assert client.get(url).json() == paused
    body = {"candidate_revision": paused["candidate_revision"]}
    assert resume(body) == 200 and resume(body) == 409
    done = client.get(url).json()
    assert done["status"] == "ready" and done["provider_rejection"] is None
    assert len(attempts) == (done["total_scenes"] + 1 if idx == 2 else 2)
    assert attempts[when - 1] == attempts[when]
    final = client.get(url + "/candidate").json()["project"]
    for key in ("draft", "scene_outline"):
        if before[key] and (key == "draft" or before[key]["scenes"]):
            assert final[key] == before[key]
    if when == 2:
        assert paused["completed_scenes"] == 1
        assert final["screenplay"]["scenes"][0] == before["screenplay"]["scenes"][0]
    history = db.get_run(project["id"], rid)["calls"]
    if stage == "evaluation":
        assert "plan_review_failure" not in db.get_run(project["id"], rid)
        assert client.get(url + "/candidate").json()["plan_review"]
    assert history[:len(prior)] == prior and history[len(prior)]["key"] == prior[-1]["key"]
    assert len({c["key"] for c in history}) == len(history) - 1
    assert KEY not in str(history)


def test_unknown_rejection_tags_are_not_permission_to_send():
    assert all(unknown_call({"rejection": v}) for v in ["429", "quota", {}, None, True])

@pytest.mark.parametrize("code", [429, 503])
def test_a_later_timeout_is_not_covered_by_a_previous_refusal(drafting, monkeypatch, code):
    client, providers, project, _, url, _ = begin(drafting)
    calls = []

    def post(*args, **kwargs):
        calls.append(1)
        if len(calls) == 1:
            return httpx.Response(code, json=declined(code))
        raise httpx.ReadTimeout(KEY)

    monkeypatch.setattr(httpx, "post", post)
    monkeypatch.setattr(providers[2], "request_structured", GeminiProvider(MODEL, KEY).request_structured)
    for _ in range(2):
        rev = client.get(url).json()["candidate_revision"]
        assert client.post(url + "/continue", json={"candidate_revision": rev}).status_code == 200
    state = client.get(url).json()
    assert state["continue_block_reason"] == "unknown_result" and not state["can_continue"]
    assert state["provider_rejection"] is None and KEY not in str(state)
    assert client.post(url + "/continue", json={"candidate_revision": state["candidate_revision"]}).status_code == 409
    assert len(calls) == 2 and state["completed_scenes"] == 0
    saved = draft_runs.store().get_run(project["id"], url.split("/")[-1])
    assert saved["candidate"]["scene_outline"]["scenes"] and KEY not in str(saved)


@pytest.mark.parametrize("code", [429, 503])
def test_optional_review_failure_never_restarts_a_completed_script(drafting, monkeypatch, code):
    client, providers, _, _, url, _ = begin(drafting)
    calls = []

    def post(*args, **kwargs):
        calls.append(1)
        return httpx.Response(code, json=declined(code))

    monkeypatch.setattr(httpx, "post", post)
    monkeypatch.setattr(providers[3], "request_structured", GeminiProvider(MODEL, KEY).request_structured)
    rev = client.get(url).json()["candidate_revision"]
    assert client.post(url + "/continue", json={"candidate_revision": rev}).status_code == 200
    state = client.get(url).json()
    assert state["status"] == "ready" and state["review_error"] and not state["can_continue"]
    assert state["completed_scenes"] == state["total_scenes"] == 2 and state["provider_rejection"] is None
    assert client.post(url + "/continue", json={"candidate_revision": state["candidate_revision"]}).status_code == 409
    assert len(calls) == 1 and KEY not in str(state)


@pytest.mark.parametrize("code", [429, 503])
def test_successful_retry_using_last_slot_keeps_scene_without_offering_more_calls(drafting, monkeypatch, code):
    from app.application.ai_provider import ProviderMetadata

    writer = drafting[1][2]
    monkeypatch.setattr(writer, "metadata", ProviderMetadata("gemini", MODEL, {"max_calls": 6}))
    client, _, project, _, url, _ = begin(drafting)
    original = writer.request_structured
    attempts = []

    def write(request):
        attempts.append(request.input_text)
        if len(attempts) == 1:
            return GeminiProvider(MODEL, KEY).request_structured(request)
        return original(request)

    monkeypatch.setattr(writer, "request_structured", write)
    monkeypatch.setattr(httpx, "post", lambda *_a, **_kw: httpx.Response(code, json=declined(code)))
    for _ in range(2):
        rev = client.get(url).json()["candidate_revision"]
        assert client.post(url + "/continue", json={"candidate_revision": rev}).status_code == 200
    saved = draft_runs.store().get_run(project["id"], url.split("/")[-1])
    assert len(saved["calls"]) == 6 and "output" in saved["calls"][-1]
    assert len(attempts) == 2 and attempts[0] == attempts[1]
    done = client.get(url).json()
    assert done["completed_scenes"] == 1 and done["provider_rejection"] is None
    assert done["continue_block_reason"] == "call_limit" and not done["can_continue"]
    assert client.post(url + "/continue", json={"candidate_revision": done["candidate_revision"]}).status_code == 409
