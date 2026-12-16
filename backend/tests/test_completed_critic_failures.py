"""An optional review may be unusable without leaving a request in flight."""
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
from types import SimpleNamespace
from uuid import uuid4

import httpx
import pytest

from app.api.routes import draft_runs
from app.application.ai_provider import MalformedProviderResponseError, ProviderError, ProviderRequestError
from app.application.draft_progress import continuation_block, unknown_call
from app.application.draft_run_store import DraftRunStore
from app.application.draft_workflow import RecordedProvider, configuration
from app.application.workflow_tracing import TracedStoryProvider, action
from app.infrastructure.gemini_provider import GeminiProvider
from test_critic_optional_advice import LINE, NOTE, PUSH, QUESTION, critic
from test_draft_runs import begin, complete, drafting, project_client  # noqa: F401
from test_gemini_provider import KEY, MODEL, REVIEW, answer, configured  # noqa: F401
from test_workflow_trace import events, langfuse, sink, staging  # noqa: F401

CRITIC = replace(REVIEW, stage="evaluation")
BAD = '{"private_note":"never persist this review"}'


def uncertain(card, checks):
    checks[1].update(suggestion_comparison="uncertain")


@pytest.mark.parametrize("advice", [PUSH, "Hãy bổ sung diễn biến sau câu hỏi.", "Cần viết thêm lời thoại."])
def test_only_the_discarded_directive_may_itself_be_uncertain(advice):
    calls = []
    review = critic(edit=uncertain, suggestion=advice, calls=calls)
    assert calls == ["evaluation"] and review.passed is None
    note, = review.revision_notes
    assert note.comparison == "uncertain" and note.observation == NOTE and note.targets[0].quote == LINE
    assert note.suggestion == "" and advice not in str(review.findings)


@pytest.mark.parametrize("change", [
    lambda r, c: c[0].update(suggestion_comparison="uncertain"),
    lambda r, c: c[0].update(suggestion_comparison="mismatch"),
    lambda r, c: c[0].update(draft_comparison="mismatch"),
    lambda r, c: c[0].update(draft_quote="Nội dung ngoài nguồn."),
    lambda r, c: c[0].update(decision_id="constraint-0"),
    lambda r, c: c[1].update(decision_id="idea"),
    lambda r, c: c[1].update(draft_quote=""),
    lambda r, c: c[1].update(draft_quote="Câu khác."),
    lambda r, c: c[1].update(card_ids=["section-0"]),
    lambda r, c: c[1].update(draft_comparison="aligned"),
    lambda r, c: r.update(card_id="section-0"),
    lambda r, c: r.update(comparison="aligned"),
    lambda r, c: r.update(observation=NOTE + " " + PUSH),
    lambda r, c: r.update(observation="Hãy cho nhân vật đáp lời."),
    lambda r, c: r.update(observation="Anh nói “Chắc vậy”."),
])
def test_never_hide_a_conflict_or_a_missing_source(change):
    def edit(card, checks):
        uncertain(card, checks)
        change(card, checks)

    with pytest.raises(MalformedProviderResponseError):
        critic(edit=edit)


def test_uncertain_question_still_requires_explicit_validation():
    with pytest.raises(MalformedProviderResponseError):
        critic(edit=uncertain, suggestion=QUESTION)


def test_local_models_keep_their_existing_contract():
    with pytest.raises(MalformedProviderResponseError):
        critic(edit=uncertain, provider="ollama")


def recorded(monkeypatch, limit=2):
    monkeypatch.setenv("GEMINI_MAX_CALLS", str(limit))
    monkeypatch.setenv("GEMINI_RUN_OUTPUT_TOKENS", "4096")
    config = configuration([GeminiProvider.from_env()])
    run = dict(cancel_requested=False, calls=[], status="interrupted", adopted_revision=None,
               config=config, original=None)
    store = SimpleNamespace(get_run=lambda *_: run, change=lambda _p, _r, apply: apply(run))

    def worker():
        return RecordedProvider(GeminiProvider.from_env(), store, "p", "r")

    return worker, run


@pytest.mark.parametrize("text", [BAD, "{", "not JSON", "[]", "null"])
def test_received_unusable_answer_is_charged_never_retried_and_never_published(configured, monkeypatch, text):
    worker, run = recorded(monkeypatch)
    wire = []

    def send(*args, **kwargs):
        wire.append(kwargs["json"])
        return httpx.Response(200, json=answer(text) if len(wire) == 1 else answer())

    monkeypatch.setattr(httpx, "post", send)
    with pytest.raises(MalformedProviderResponseError):
        worker().request_structured(CRITIC)
    call, = run["calls"]
    assert not unknown_call(call) and not run["sending"]
    assert call.get("invalid_review_sha256") == sha256(text.encode()).hexdigest()
    assert "rejection" not in call and "output" not in call and "private_note" not in str(run)
    assert continuation_block(run, run["config"]) is None
    with pytest.raises(MalformedProviderResponseError):
        worker().request_structured(CRITIC)
    assert len(wire) == 1
    other = replace(REVIEW, stage="scene_generation")
    fresh = worker().request_structured(other)
    assert worker().request_structured(other).output == fresh.output
    with pytest.raises(ProviderRequestError):
        worker().request_structured(replace(other, input_text="Another scene"))
    assert len(run["calls"]) == len(wire) == 2


@pytest.mark.parametrize("changes", [
    {"stage": "planning"}, {"invalid_review_sha256": ""}, {"invalid_review_sha256": "0" * 63},
    {"invalid_review_sha256": True}, {"invalid_review_sha256": "g" * 64}, {"invalid_review_sha256": None},
])
def test_incomplete_or_misplaced_marker_is_not_a_receipt(changes):
    assert unknown_call({"stage": "evaluation", "invalid_review_sha256": "0" * 64, **changes})


def test_one_remaining_slot_cannot_be_spent_twice(configured, monkeypatch):
    worker, run = recorded(monkeypatch, 1)
    monkeypatch.setattr(httpx, "post", lambda *_a, **_kw: httpx.Response(200, json=answer(BAD)))
    with pytest.raises(MalformedProviderResponseError):
        worker().request_structured(CRITIC)
    assert continuation_block(run, run["config"]) == "call_limit"
    with pytest.raises(ProviderRequestError):
        worker().request_structured(REVIEW)
    assert len(run["calls"]) == 1


@pytest.mark.parametrize("fault", ["timeout", "network", "blocked", "empty", "truncated", "thought", "http",
                                    "multicandidate", "missing_text", "invalid_envelope", "safety", "error", "blank",
                                    "non_text", "tool", "thought_flag"])
def test_uncertain_or_blocked_provider_result_cannot_unlock_a_later_step(configured, monkeypatch, fault):
    worker, run = recorded(monkeypatch)
    sends = []

    def send(*args, **kwargs):
        sends.append(1)
        if fault == "timeout":
            raise httpx.ReadTimeout("timeout")
        if fault == "network":
            raise httpx.ConnectError("lost")
        if fault == "invalid_envelope":
            return httpx.Response(200, text="{")
        body = answer(BAD)
        c = body["candidates"][0]
        if fault == "safety":
            c["safetyRatings"] = [{"blocked": True}]
        if fault == "blocked":
            body["promptFeedback"] = {"blockReason": "SAFETY"}
        if fault == "error":
            body["error"] = {"code": 400}
        if fault == "truncated":
            c["finishReason"] = "MAX_TOKENS"
        if fault == "tool":
            c["content"]["parts"][-1]["functionCall"] = {"name": "ignored"}
        if fault == "non_text":
            c["content"]["parts"].append({"inlineData": {}})
        if fault == "thought_flag":
            c["content"]["parts"][0]["thought"] = "true"
        if fault == "multicandidate":
            body["candidates"].append(c)
        if fault in ("thought", "missing_text", "empty", "blank"):
            c["content"]["parts"] = {"thought": [{"thought": True, "text": BAD}], "missing_text": [{}],
                                     "empty": [], "blank": [{"text": "  "}]}[fault]
        return httpx.Response(400 if fault == "http" else 200, json=body)

    monkeypatch.setattr(httpx, "post", send)
    with pytest.raises(ProviderError):
        worker().request_structured(CRITIC)
    assert continuation_block(run, run["config"]) == "unknown_result"
    with pytest.raises(ProviderRequestError):
        worker().request_structured(REVIEW)
    assert sends == [1] and BAD not in repr(run)


@pytest.mark.parametrize("stage", ["reasoning", "planning", "scene_generation", "outline_cut_review",
                                   "screenplay_generation", "screenplay_review"])
def test_other_shapes_still_block_continuation(configured, monkeypatch, stage):
    worker, run = recorded(monkeypatch)
    monkeypatch.setattr(httpx, "post", lambda *_a, **_kw: httpx.Response(200, json=answer(BAD)))
    with pytest.raises(MalformedProviderResponseError):
        worker().request_structured(replace(CRITIC, stage=stage))
    assert continuation_block(run, run["config"]) == "unknown_result"


def test_failure_remains_a_failure_in_trace(sink, configured, monkeypatch):
    worker, run = recorded(monkeypatch)
    monkeypatch.setattr(httpx, "post", lambda *_a, **_kw: httpx.Response(200, json=answer(BAD)))
    trace = uuid4().hex
    with action("draft_run", trace):
        with pytest.raises(MalformedProviderResponseError):
            TracedStoryProvider(worker()).request_structured(CRITIC)
    event, = [e for e in events(sink, trace) if e["name"] == "evaluation"]
    assert event["metadata"]["status"] == "failed" and event["metadata"].get("raw_sha256")
    assert "private_note" not in str(event) and not unknown_call(run["calls"][0])
    assert event["metadata"]["raw_sha256"] == run["calls"][0]["invalid_review_sha256"]


@pytest.mark.parametrize("restart", [True, False])
def test_invalid_optional_review_is_a_visible_warning_with_no_retry(drafting, monkeypatch, restart):
    client, providers = drafting
    with monkeypatch.context() as env:
        env.setenv("FIRSTFRAME_ENV", "staging")
        env.setenv("GEMINI_MAX_CALLS", "24")
        env.setenv("GEMINI_RUN_OUTPUT_TOKENS", "49152")
        gemini = GeminiProvider(MODEL, KEY)
    original = providers[0].request_structured
    calls = []

    def plan(req):
        if req.stage == "evaluation":
            calls.append(req.stage)
            return gemini.request_structured(req)
        return original(req)

    monkeypatch.setattr(httpx, "post", lambda *_a, **_kw: httpx.Response(200, json=answer(BAD)))
    monkeypatch.setattr(providers[0], "request_structured", plan)
    for provider in providers[:2]:
        monkeypatch.setattr(provider, "metadata", gemini.metadata)
    receipts = []
    change = DraftRunStore.change

    def capture(self, *args):
        result = change(self, *args)
        if not receipts and result["calls"] and "invalid_review_sha256" in result["calls"][-1]:
            receipts.append(deepcopy(result))
        return result

    monkeypatch.setattr(DraftRunStore, "change", capture)
    _, _, project, _, url, _ = begin(drafting)
    public, candidate = complete(client, url)
    if restart:
        checkpoint, = receipts
        assert checkpoint["step"] == "plan_review" and not checkpoint["candidate"]["scene_outline"]
        store = draft_runs.store()
        store.change(project["id"], url.split("/")[-1], lambda r: (r.clear(), r.update(checkpoint)))
        store.recover("different-process")
        stopped = client.get(url).json()
        assert stopped["status"] == "interrupted" and stopped["can_continue"]
        request = {"candidate_revision": stopped["candidate_revision"]}
        assert client.post(url + "/continue", json=request).status_code == 200
        public, candidate = complete(client, url)
        assert candidate["project"]["draft"] == checkpoint["candidate"]["draft"]
    assert calls == ["evaluation"] and public["review_error"] and not candidate["plan_review"]
    state = draft_runs.store().get_run(project["id"], url.split("/")[-1])
    assert all(not unknown_call(c) for c in state["calls"])
    item = next(i for i in state["workflow_items"] if i["id"] == "plan_review")
    assert item["status"] == "warning" and item["error_code"] == "review_unavailable"
    assert candidate["project"]["screenplay"]["scenes"] and "private_note" not in str(state)
