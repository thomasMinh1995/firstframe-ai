"""The proposed replacement is already the next beat of the same author decision."""
from copy import deepcopy
from types import SimpleNamespace

import pytest
from test_critic_source_cards import checked_output_for_visible_card

from app.application.prompt_loader import PromptLoader
from app.application.review_failure import ReviewEvidenceError
from app.application.revision_review import review_context
from app.application.workflow import LLMEvaluationLayer

FIRST = "Cảnh hai, Nam mở hộp rồi lùi lại."
MAIN = "Mai nhìn chiếc chìa khóa"
NEXT = "Mai cất chiếc chìa khóa vào túi."
CHOICE = f"{FIRST} {NEXT}"
NOTE = f"Bản thảo ở phần giữa (Card 2) viết '{MAIN}' thay vì yêu cầu gốc là '{NEXT}'"
WHY = f"Card 2 viết '{MAIN}' chưa bám sát yêu cầu '{NEXT}'"
EDIT = f"Sửa Card 2 thành: {NEXT}"


def evaluate(first=FIRST, main=MAIN, after=NEXT, constraint=CHOICE, observation=NOTE,
             reason=WHY, advice=EDIT, support=True, unsafe=False):
    draft = {"title": "Chiếc hộp", "logline": "Mai về nhà.", "sections": [
        {"title": "Middle", "content": f"{first} {main}"}, {"title": "Ending", "content": after}]}
    ctx = review_context(draft, None, {"idea": "Mai về nhà.", "constraints": [constraint], "clarifications": []}, True)
    left, center, right = [c["id"] for c in ctx["cards"][:3]]
    raw = checked_output_for_visible_card(ctx)
    raw["reviews"] = [{"decision_id": "constraint-0", "comparison": "mismatch", "related_source": "none",
                           "observation": observation, "suggestion": advice}]
    idea, rule = raw["decision_checks"]
    for row, target in [(idea, left), (rule, center)]:
        row.pop("card_ids")
        row.update(draft_quote={"card_id": target}, supporting_card_ids=[],
                   draft_comparison="aligned", suggestion_comparison="aligned")
    rule.update(draft_comparison="mismatch", draft_reason=reason,
                supporting_card_ids=[right] if support else [])
    if unsafe:
        idea["suggestion_comparison"] = "mismatch"
    saved = deepcopy((ctx, raw))
    calls = []

    def send(request):
        result = request.response_model.model_validate(raw)
        calls.append((result, result.model_dump()))
        return SimpleNamespace(output=result)

    provider = SimpleNamespace(metadata=SimpleNamespace(provider="gemini", model="flash"), request_structured=send)
    layer = LLMEvaluationLayer(provider, PromptLoader(), SimpleNamespace(load_rubric=lambda *_: {}))
    plan = SimpleNamespace(target_response_language="vi", review_context=ctx,
                           metadata=SimpleNamespace(domain_id="short-film", artifact_id="draft"))
    try:
        return layer.evaluate(plan, SimpleNamespace(metadata=plan.metadata))
    finally:
        assert (ctx, raw) == saved and len(calls) == 1
        assert calls[0][0].model_dump() == calls[0][1]


def test_existing_action_becomes_a_question_without_a_duplicate_edit():
    result = evaluate()
    assert result.passed is None
    note, = result.revision_notes
    assert note.comparison == "uncertain" and not note.suggestion
    assert note.observation.endswith("?") and MAIN in note.observation
    assert "Card" not in note.observation and EDIT not in str(result.findings)
    assert note.observation in str(result.findings) and note.decision_quote == CHOICE
    assert [(t.target_id, t.quote) for t in note.targets] == [("section-0-part-1", MAIN)]


@pytest.mark.parametrize("change", [
    {"after": "Mai ra về."}, {"after": NEXT.replace("Mai", "Nam")},
    {"after": NEXT.replace("khóa", "khóa khác")}, {"after": NEXT.replace("cất", "chưa cất")},
    {"after": "Mai đi ra cửa. " + NEXT}, {"first": FIRST.replace("Nam", "Minh")},
    {"constraint": NEXT + " " + FIRST}, {"constraint": CHOICE + " Phải làm ngay ở phần giữa."},
    {"observation": NOTE.replace("Card 2", "Card 1")}, {"reason": WHY.replace("Card 2", "Card 3")},
    {"observation": NOTE.replace(MAIN, "Mai nhìn")}, {"reason": WHY.replace(NEXT, "Mai cất chìa khóa.")},
    {"advice": EDIT + " Thêm một câu."}, {"support": False}, {"unsafe": True},
])
def test_do_not_recover_unproven_or_unsafe_comparisons(change):
    with pytest.raises(ReviewEvidenceError):
        evaluate(**change)


def test_do_not_override_a_required_immediate_transition():
    immediate = "Ngay sau đó, " + NEXT
    with pytest.raises(ReviewEvidenceError):
        evaluate(after=immediate, constraint=FIRST + " " + immediate,
                 observation=NOTE.replace(NEXT, immediate), reason=WHY.replace(NEXT, immediate),
                 advice=EDIT.replace(NEXT, immediate))


@pytest.mark.parametrize("observation", [
    NOTE.replace("thay vì yêu cầu gốc là", "làm lộ bí mật trước khi"),
    NOTE.replace("phần giữa", "phần kết"),
    NOTE.replace("Card 2", "Card 2 và section-other"),
])
def test_unrelated_or_conflicting_claim_cannot_be_hidden(observation):
    with pytest.raises(ReviewEvidenceError):
        evaluate(observation=observation)
