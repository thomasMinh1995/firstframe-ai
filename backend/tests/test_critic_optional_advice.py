"""Uncertain observations can stand on their own. An author prompt is not a story card."""
from copy import deepcopy
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.application.ai_provider import MalformedProviderResponseError
from app.application.prompt_loader import PromptLoader
from app.application.revision_review import review_context
from app.application.workflow import LLMEvaluationLayer
from test_draft_runs import drafting  # noqa: F401
from test_family_story_turns import CHOICE, REPLY, create, instrument, parts
from test_projects import project_client  # noqa: F401


LINE = "Ông Hải hỏi Bình: “Mấy giờ con về?”"
RULE = "Bình gọi ông Hải là ba và ông xưng ba, gọi Bình là con."
NOTE = "Chưa thể xác nhận cách tự xưng của ông Hải trong câu hỏi."
PUSH = "Bổ sung cách xưng hô trong lời thoại."
QUESTION = "Bạn muốn giữ cách gọi hiện tại không?"


def decision(code, card, quote, status, suggestion="not_applicable"):
    return dict(decision_id=code, draft_comparison=status, card_ids=[card], draft_quote=quote,
                draft_reason="Đối chiếu câu trên thẻ.", suggestion_comparison=suggestion,
                suggestion_reason="Đối chiếu với ý của tác giả.")


def critic(*, suggestion=PUSH, edit=None, provider="gemini", calls=None, setup="Bình gấp tấm bản đồ."):
    draft = dict(title="Đường về", logline="Bình chuẩn bị.", sections=[
        dict(title="Beginning", content=setup), dict(title="Ending", content=LINE)])
    author = dict(idea="Bình chuẩn bị ra ngoài.", constraints=[RULE], clarifications=[])
    ctx = review_context(draft, None, author, True)
    review = dict(card_id="section-1", decision_id="constraint-0", related_card_id=None,
                  observation=NOTE, comparison="uncertain", suggestion=suggestion)
    checks = [decision("idea", "section-0", setup, "aligned"),
              decision("constraint-0", "section-1", LINE, "uncertain", "aligned" if suggestion else "not_applicable")]
    if edit:
        edit(review, checks)
    snapshot, raw = deepcopy(ctx), []

    def send(req):
        if calls is not None:
            calls.append(req.stage)
        result = req.response_model(reviews=[review], decision_checks=checks, passed=False, rubric_scores=None)
        raw.append(result)
        return SimpleNamespace(output=result)

    engine = SimpleNamespace(metadata=SimpleNamespace(provider=provider, model="flash"), request_structured=send)
    layer = LLMEvaluationLayer(engine, PromptLoader(), SimpleNamespace(load_rubric=lambda *_: {}))
    plan = SimpleNamespace(target_response_language="vi", review_context=ctx,
                           metadata=SimpleNamespace(domain_id="short-film", artifact_id="plan"))
    domain = SimpleNamespace(metadata=SimpleNamespace(domain_id="short-film"))
    try:
        return layer.evaluate(plan, domain)
    finally:
        assert snapshot == ctx
        assert raw[0].reviews[0].suggestion == suggestion.strip()
        assert [row.model_dump() for row in raw[0].decision_checks] == checks


@pytest.mark.parametrize("tip", [PUSH, "Cần thêm lời của Bình.", "Add another reply.", "Hãy nói thêm!"])
def test_drop_only_the_non_question_and_publish_no_approval(tip):
    calls = []
    artifact = critic(suggestion=tip, calls=calls)
    assert calls == ["evaluation"]
    assert artifact.passed is None
    note, = artifact.revision_notes
    assert (note.observation, note.suggestion, note.comparison) == (NOTE, "", "uncertain")
    assert note.decision_quote == RULE and note.targets[0].quote == LINE
    item, = artifact.findings
    assert item.criterion_id == "clarification-1" and NOTE in item.message and tip not in item.message


@pytest.mark.parametrize("tip", ["", QUESTION, "Bạn muốn dành cách xưng hô cho lúc khác?"])
def test_safe_questions_and_empty_advice_keep_their_meaning(tip):
    artifact = critic(suggestion=tip)
    assert artifact.passed is None and artifact.revision_notes[0].suggestion == tip
    assert any(f.criterion_id.startswith("suggestion-") for f in artifact.findings) == bool(tip)


@pytest.mark.parametrize("change", [
    lambda r, c: c[1].update(draft_quote="Ông Hải tự xưng ba."),
    lambda r, c: c[1].update(draft_quote=""),
    lambda r, c: c[1].update(card_ids=["section-0"]),
    lambda r, c: c[0].update(draft_quote=LINE),
    lambda r, c: c[0].update(draft_comparison="mismatch"),
    lambda r, c: c[0].update(decision_id="constraint-0"),
    lambda r, c: c[1].update(suggestion_comparison="mismatch"),
    lambda r, c: c[0].update(suggestion_comparison="uncertain"),
    lambda r, c: c[1].update(draft_comparison="aligned"),
    lambda r, c: r.update(observation="Bình nói “Chào ba”."),
    lambda r, c: r.update(observation=NOTE + " " + PUSH),
    lambda r, c: r.update(observation="Hãy viết thêm một câu chào."),
    lambda r, c: r.update(card_id="section-0"),
    lambda r, c: r.update(comparison="aligned"),
    lambda r, c: r.update(comparison="mismatch"),
])
def test_removing_an_instruction_does_not_rescue_an_unverified_review(change):
    calls = []
    with pytest.raises(MalformedProviderResponseError):
        critic(edit=change, calls=calls)
    assert calls == ["evaluation"]


def test_non_gemini_contract_remains_strict():
    with pytest.raises(MalformedProviderResponseError):
        critic(provider="ollama")


def draft_with_turn(drafting, monkeypatch, turn):
    client, providers = drafting
    instrument(providers[0], monkeypatch, turn)
    url, p = create(client, [], seconds=420)
    uid = str(uuid4())
    client.post(url + "/draft-runs", json={"revision": p["revision"], "request_id": uid})
    run = url + "/draft-runs/" + uid
    if client.get(run).json()["status"] == "needs_input":
        c = client.get(run + "/candidate").json()
        client.post(run + "/continue", json={"candidate_revision": c["revision"],
                                             "answers": [""] * len(c["project"]["answers"])})
    return client.get(run).json(), client.get(run + "/candidate").json(), providers


@pytest.mark.parametrize("turn", [None, " ", CHOICE, "Lan cãi nhau với cha rồi rời nhà."])
def test_no_critic_or_writer_call_for_an_unresolved_middle(drafting, monkeypatch, turn):
    info, saved, providers = draft_with_turn(drafting, monkeypatch, turn)
    steps = {item["id"]: item for item in info["workflow_items"]}
    assert info["status"] == "partial" and "tác giả" in info["error"]
    assert "Cần tác giả duyệt" in parts(saved["project"])["Middle"]
    assert [req.stage for req in providers[0].requests] == ["reasoning", "planning"]
    assert all(not engine.requests for engine in providers[1:])
    assert steps["plan"]["status"] == "completed"
    assert steps["plan_review"]["status"] == "skipped" and not steps["plan_review"]["result"]
    assert saved["plan_review"] is None and info["review_error"] is None
    assert not info["can_continue"] and info["continue_block_reason"] == "pending_turn"


def test_a_complete_plan_still_gets_one_critic_call(drafting, monkeypatch):
    info, _, providers = draft_with_turn(drafting, monkeypatch, REPLY)
    assert [r.stage for r in providers[0].requests].count("evaluation") == 1
    assert next(i for i in info["workflow_items"] if i["id"] == "plan_review")["status"] != "skipped"


def test_retrying_an_old_rejected_critic_never_sends_a_pending_plan(drafting, monkeypatch):
    import httpx
    from app.application import draft_workflow
    from app.infrastructure.gemini_provider import GeminiProvider
    from test_draft_unavailable import UNAVAILABLE, KEY, MODEL
    from app.application.story_turns import pending_turn

    client, providers = drafting
    instrument(providers[0], monkeypatch, None)
    original = providers[0].request_structured
    seen = []

    def refusal(request):
        seen.append(request.stage)
        if request.stage == "evaluation":
            return GeminiProvider(MODEL, KEY).request_structured(request)
        return original(request)

    monkeypatch.setattr(providers[0], "request_structured", refusal)
    monkeypatch.setattr(httpx, "post", lambda *_a, **_kw: httpx.Response(503, json=UNAVAILABLE))
    # Record the old sequence, which reached Gemini before noticing a missing turn.
    monkeypatch.setattr(draft_workflow, "pending_turn", lambda draft: None, raising=False)
    url, p = create(client, [], seconds=420)
    uid = str(uuid4())
    run = url + "/draft-runs/" + uid
    client.post(url + "/draft-runs", json={"revision": p["revision"], "request_id": uid})
    if client.get(run).json()["status"] == "needs_input":
        c = client.get(run + "/candidate").json()
        client.post(run + "/continue", json={"candidate_revision": c["revision"],
                                             "answers": [""] * len(c["project"]["answers"])})
    state = client.get(run).json()
    assert state["can_continue"] and state["provider_rejection"] == "unavailable"
    saved = client.get(run + "/candidate").json()["project"]["draft"]
    monkeypatch.setattr(draft_workflow, "pending_turn", pending_turn, raising=False)
    assert client.post(run + "/continue", json={"candidate_revision": state["candidate_revision"]}).status_code == 200
    assert seen == ["reasoning", "planning", "evaluation"]
    current = client.get(run).json()
    assert "tác giả" in current["error"] and current["review_error"] is None
    assert current["provider_rejection"] is None and not current["can_continue"]
    assert client.post(run + "/continue", json={"candidate_revision": current["candidate_revision"]}).status_code == 409
    assert client.get(run + "/candidate").json()["project"]["draft"] == saved


def multi_card(review, checks):
    checks[0].update(suggestion_comparison="uncertain")
    checks[1].update(card_ids=["section-0", "section-1"], suggestion_comparison="uncertain")


def test_multi_card_observation_keeps_only_grounded_draft_feedback():
    calls = []
    artifact = critic(edit=multi_card, calls=calls)
    assert calls == ["evaluation"]
    assert artifact.passed is None
    note, = artifact.revision_notes
    assert (note.observation, note.suggestion, note.comparison) == (NOTE, "", "uncertain")
    finding, = artifact.findings
    assert NOTE in finding.message and PUSH not in finding.message


@pytest.mark.parametrize("change", [
    lambda r, c: c[0].update(draft_comparison="uncertain"),
    lambda r, c: c[0].update(draft_quote=""),
    lambda r, c: c[1].update(card_ids=["section-0"]),
    lambda r, c: c[1].update(draft_quote=c[0]["draft_quote"]),
    lambda r, c: c[1].update(suggestion_comparison="mismatch"),
    lambda r, c: c[1].update(draft_comparison="mismatch"),
    lambda r, c: c[0].update(decision_id="constraint-0"),
    lambda r, c: r.update(observation=NOTE + " Gộp hai cảnh."),
    lambda r, c: r.update(observation="Each card counts as one scene."),
    lambda r, c: r.update(observation="Mỗi thẻ là một cảnh."),
])
def test_multi_card_invalid_evidence_or_directive_stays_blocked(change):
    def edit(review, checks):
        multi_card(review, checks)
        change(review, checks)

    with pytest.raises(MalformedProviderResponseError):
        critic(edit=edit)


def test_multi_card_question_still_requires_safe_suggestion():
    with pytest.raises(MalformedProviderResponseError):
        critic(edit=multi_card, suggestion=QUESTION)


FIRST = "Bình gấp tấm bản đồ."
NEXT = "Bình đặt tiền lẻ lên quầy."
PASSAGE = FIRST + " " + NEXT


def misplaced(review, checks):
    checks[0].update(draft_quote=NEXT)


def test_gemini_secondary_quote_recovers_one_exact_sibling_without_resending():
    calls = []
    artifact = critic(edit=misplaced, setup=PASSAGE, calls=calls)
    assert calls == ["evaluation"]
    assert artifact.passed is None
    note, = artifact.revision_notes
    assert note.targets[0].quote == LINE and note.observation == NOTE and not note.suggestion


@pytest.mark.parametrize("setup,provider,change", [
    (PASSAGE + " " + NEXT, "gemini", lambda r, c: None),
    (PASSAGE, "gemini", lambda r, c: c[0].update(draft_quote="đặt tiền lẻ")),
    (PASSAGE, "gemini", lambda r, c: c[0].update(draft_quote=NEXT.lower())),
    (PASSAGE, "gemini", lambda r, c: c[0].update(draft_quote=LINE)),
    (PASSAGE, "gemini", lambda r, c: c[0].update(draft_comparison="uncertain")),
    (PASSAGE, "gemini", lambda r, c: c[1].update(card_ids=["section-0"], draft_quote=NEXT)),
    (PASSAGE, "ollama", lambda r, c: None),
])
def test_secondary_quote_requires_exact_scoped_evidence(setup, provider, change):
    def edit(review, checks):
        misplaced(review, checks)
        change(review, checks)

    with pytest.raises(MalformedProviderResponseError):
        critic(suggestion="", edit=edit, setup=setup, provider=provider)


@pytest.mark.parametrize("claim", [
    "Ba thẻ cho thấy có ba cảnh.",
    "3 thẻ = 3 cảnh.",
    "Three cards are three scenes.",
    "Three cards imply three scenes.",
])
def test_secondary_quote_does_not_license_layout_claim(claim):
    from app.application.review_failure import ReviewEvidenceError

    def edit(review, checks):
        misplaced(review, checks)
        review.update(comparison="mismatch", observation=claim)
        checks[1].update(draft_comparison="mismatch")

    with pytest.raises(ReviewEvidenceError) as error:
        critic(suggestion="Kiểm tra lại.", setup=PASSAGE, edit=edit)
    assert error.value.code == "invalid_decision"


def test_secondary_quote_never_imports_a_hidden_sibling():
    from app.application.revision_review import resolve_secondary_quotes
    from app.application.workflow import _card_review_schema

    draft = dict(title="Vé", logline="Bình mua vé.", sections=[
        dict(title="Beginning", content=PASSAGE), dict(title="Ending", content=LINE)])
    ctx = review_context(draft, None, dict(idea="Bình đi xem phim.", constraints=[RULE], clarifications=[]), True)
    ctx["focus_card_ids"] = ["section-0", "section-1"]
    raw = _card_review_schema(ctx)(
        reviews=[dict(card_id="section-1", related_card_id=None, decision_id="constraint-0",
                      comparison="uncertain", observation=NOTE, suggestion="")],
        decision_checks=[decision("idea", "section-0", NEXT, "aligned"),
                         decision("constraint-0", "section-1", LINE, "uncertain")],
        passed=False, rubric_scores=None)
    assert resolve_secondary_quotes(raw, ctx).decision_checks[0].card_ids == ["section-0"]
    ctx["focus_card_ids"] = []
    assert resolve_secondary_quotes(raw, ctx).decision_checks[0].card_ids == ["section-0-part-1"]
    assert raw.decision_checks[0].card_ids == ["section-0"]
