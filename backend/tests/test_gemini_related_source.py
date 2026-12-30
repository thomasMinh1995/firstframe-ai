"""One opt-in to cite a second card, scoped to the decision Gemini reviewed."""
from copy import deepcopy

import pytest

from app.application.review_failure import ReviewEvidenceError
from app.application.revision_review import (
    feedback_messages, resolve_secondary_quotes, validate_feedback_for_publication,
)
from test_critic_card_alignment import ADDRESS, request_for
from test_critic_source_cards import checked_output_for_visible_card


def pair(previous=None, language="vi"):
    req, data, context = request_for(ADDRESS, previous=previous, language=language)
    raw = checked_output_for_visible_card(data)
    review = raw["reviews"][0]
    main = review.pop("card_id")
    other = review.pop("related_card_id")
    review["related_source"] = "first_support"
    for check in raw["decision_checks"]:
        check.pop("card_ids")
        check["supporting_card_ids"] = [other] if check["decision_id"] == review["decision_id"] else []
    raw["decision_checks"].reverse()
    return req, context, raw, main, other


@pytest.mark.parametrize("language", ["vi", "en"])
def test_schema_and_resolution_follow_the_selected_decision(language):
    req, ctx, raw, main, other = pair(language=language)
    fields = req.response_model.model_json_schema()["$defs"]["FocusedCardReview"]["properties"]
    assert "related_card_id" not in fields and "card_id" not in fields
    assert set(fields["related_source"]["enum"]) == {"none", "first_support"}
    assert "first_support" in req.instructions and "related_card_id" not in req.instructions
    before = deepcopy(raw)
    parsed = req.response_model.model_validate(raw)
    assert raw == before
    review = parsed.reviews[0]
    assert (review.card_id, review.related_card_id) == (main, other)
    assert req.response_model.model_validate(parsed.model_dump()) == parsed
    feedback_messages(parsed.reviews, ctx)
    raw["reviews"][0]["related_source"] = "none"
    assert req.response_model.model_validate(raw).reviews[0].related_card_id is None


@pytest.mark.parametrize("damage", ["same", "hidden", "wrong_row", "both", "wrong_mode", "absent"])
def test_never_guess_a_different_card(damage):
    req, _, raw, main, other = pair()
    note = raw["reviews"][0]
    selected = raw["decision_checks"][-1]
    if damage == "same":
        selected["supporting_card_ids"] = [main, other]
    elif damage == "hidden":
        selected["supporting_card_ids"] = ["section-99"]
    elif damage == "wrong_row":
        selected["supporting_card_ids"] = []
        raw["decision_checks"][0]["supporting_card_ids"] = [other]
    elif damage == "both":
        note["related_card_id"] = other
    elif damage == "wrong_mode":
        note["related_source"] = other
    else:
        note.pop("related_source")
    with pytest.raises(ValueError):
        req.response_model.model_validate(raw)


def test_a_legacy_self_reference_is_still_rejected():
    req, ctx, raw, main, _ = pair()
    note = raw["reviews"][0]
    note.pop("related_source")
    note["related_card_id"] = main
    parsed = req.response_model.model_validate(raw)
    with pytest.raises(ReviewEvidenceError) as err:
        feedback_messages(parsed.reviews, ctx)
    assert err.value.code == "invalid_card"


def test_repeated_action_has_two_sources_but_must_not_publish_ids():
    req, ctx, raw, main, other = pair()
    raw["reviews"][0]["observation"] = f"Lặp động tác ở card {main} sau card {other}."
    review = resolve_secondary_quotes(req.response_model.model_validate(raw), ctx)
    with pytest.raises(ReviewEvidenceError) as err:
        validate_feedback_for_publication(review.reviews[0], review.decision_checks, ctx)
    assert err.value.code == "invalid_card"


def test_continuity_still_requires_the_neighbor_of_the_edited_card():
    req, ctx, raw, _, _ = pair(previous="Bình nhìn cha. Bức tranh nghiêng. Bình cúi xuống. Cha đỡ khung.")
    feedback_messages(req.response_model.model_validate(raw).reviews, ctx)
    raw["reviews"][0]["related_source"] = "none"
    with pytest.raises(ValueError):
        req.response_model.model_validate(raw)


def test_repetition_cites_the_late_fragment_then_the_original_action():
    from app.application.revision_review import review_context, revision_notes
    from app.application.workflow import _card_review_schema, revision_evaluation

    draft = dict(title="Cúc áo", logline="Mẹ sửa áo.", sections=[dict(
        title="Middle", content="Mẹ xỏ chỉ rồi khâu cúc. Mẹ đặt áo lên bàn. Mẹ xỏ chỉ."
    )])
    author = dict(idea="Mẹ sửa áo.", constraints=["Mẹ xỏ chỉ trước khi khâu."], clarifications=[])
    ctx = review_context(draft, None, author, True)
    first, _, last = ctx["cards"][:3]
    raw = checked_output_for_visible_card(ctx)
    raw["reviews"] = [dict(decision_id="constraint-0", related_source="first_support",
                           comparison="mismatch", observation="Động tác xỏ chỉ lặp sau khi đặt áo.",
                           suggestion="Bỏ lần xỏ chỉ sau khi đặt áo.")]
    for row in raw["decision_checks"]:
        selected = row["decision_id"] == "constraint-0"
        row.pop("card_ids")
        row.update(draft_quote={"card_id": last["id"] if selected else first["id"]},
                   supporting_card_ids=[first["id"], last["id"]] if selected else [],
                   draft_comparison="mismatch" if selected else "aligned",
                   draft_reason="Mẹ xỏ chỉ lần nữa." if selected else "Mẹ sửa áo.",
                   suggestion_comparison="aligned", suggestion_reason="Vẫn giữ lần xỏ chỉ trước khi khâu.")
    parsed = _card_review_schema(ctx, card_source=True).model_validate(raw)
    result = resolve_secondary_quotes(parsed, ctx)
    assert revision_evaluation(result, ctx).passed is False
    validate_feedback_for_publication(result.reviews[0], result.decision_checks, ctx)
    note, = revision_notes(result.reviews, ctx, "plan")
    assert [(target.target_id, target.quote) for target in note.targets] == [
        (card["id"], card["text"]) for card in (last, first)
    ]
