"""A continuous quotation is necessary, but narration is not a speaker's voice."""

import pytest

from app.application.ai_provider import MalformedProviderResponseError
from app.application.revision_review import (
    CardReview, GroundedDecisionCheck, validate_decision_checks, validate_feedback_for_publication,
)

from test_draft_runs import begin, complete, drafting  # noqa: F401
from test_projects import project_client  # noqa: F401

CHOICE = "Bình gọi cha là ba. Ông xưng ba và gọi Bình là con."
NARRATION = "Cha của Bình là ông Hải đứng bên cửa."
DIALOGUE = "Bình hỏi: “Bố lấy áo chưa?”"


def evaluate(card, quote, *, claim="Bản thảo dùng sai cách xưng hô.", tip="Giữ cách gọi đã chốt.",
             choice=CHOICE, neighbor=None, other_passage=False, status="mismatch", reason="Dẫn chứng trên thẻ."):
    cards = [dict(id="a", text=card)]
    passages = [dict(text=card, card_ids=["a"])]
    if neighbor:
        cards.append(dict(id="b", text=neighbor))
        if other_passage:
            passages.append(dict(text=neighbor, card_ids=["b"]))
        else:
            passages = [dict(text=card + "\n" + neighbor, card_ids=["a", "b"])]
    ctx = dict(cards=cards, passages=passages, decisions=[dict(id="constraint-0", text=choice)],
               neighbor_checks=[], focus_card_ids=[])
    review = CardReview(card_id="a", related_card_id="b" if neighbor else None,
                        decision_id="constraint-0", observation=claim, suggestion=tip, comparison=status)
    check = GroundedDecisionCheck(decision_id="constraint-0", card_ids=[c["id"] for c in cards],
                                  draft_comparison=status, draft_quote=quote, draft_reason=reason,
                                  suggestion_comparison="aligned" if tip else "not_applicable",
                                  suggestion_reason="Đã kiểm.")
    validate_decision_checks([review], [check], ctx, require_target_quote=True)
    validate_feedback_for_publication(review, [check], ctx)


@pytest.mark.parametrize("text", [
    NARRATION, "Bình im lặng nhìn cha.", "Tấm biển ghi “Bố”.", "Bình gọi điện cho cha.",
    "Bình nhìn dòng chữ: “Bố ơi”.", "Bình chưa gọi cha là bố.", "The father waits in the hall.",
    "Bình định gọi cha là bố.", "Bình không xưng tôi.", "Bình chưa nói: “Bố ơi”.",
])
def test_narration_intent_and_quoted_props_are_not_verbal_address(text):
    with pytest.raises(MalformedProviderResponseError, match="address"):
        evaluate(text, text)


@pytest.mark.parametrize("where,claim", [
    ("claim", "Cách xưng của hai người chưa đúng."),
    ("tip", "Đổi cách xưng hô giữa hai nhân vật."),
    ("reason", "Nhân vật không xưng hô đúng."),
    ("claim", "Wrong term of address."),
    ("claim", "The form of address is incorrect."),
    ("claim", "Bình gọi cha là bố."),
])
def test_review_cannot_turn_a_narrator_into_a_speaker(where, claim):
    args = dict(claim="Có điểm chưa khớp.", tip="Sửa chi tiết này.")
    args[where] = claim
    with pytest.raises(MalformedProviderResponseError, match="address"):
        evaluate(NARRATION, NARRATION, **args)


@pytest.mark.parametrize("text,excerpt", [
    (DIALOGUE, "Bố lấy áo"),
    ("Bình thưa với cha: ‘Bố ơi’.", "Bố"),
    ("Bình nói với cha “Bố ơi”.", "Bố ơi"),
    ('Bình: "Bố ơi!"', 'Bình: "Bố ơi!"'),
    ("“Bố về rồi.”", "Bố"),
    ("Bình gọi cha là bố.", "gọi cha là bố"),
    ("Bình xưng tôi với cha.", "xưng tôi"),
    ("Bình says, 'Dad, wait.'", "Dad"),
    ("Binh calls his father Dad.", "calls his father Dad"),
    ("Bình gọi cha là “bố”.", "bố"),
])
def test_keep_feedback_supported_by_actual_speech_or_reported_usage(text, excerpt):
    evaluate(text, excerpt)


def test_quote_cannot_borrow_other_speech_in_the_same_card():
    full = "Cha đặt tay lên túi và hỏi: “Con đi à?”"
    with pytest.raises(MalformedProviderResponseError, match="address"):
        evaluate(full, "Cha đặt tay lên túi")
    evaluate(full, "Con đi à?")


def test_only_speech_on_the_main_card_supports_the_claim():
    with pytest.raises(MalformedProviderResponseError, match="address"):
        evaluate(NARRATION, NARRATION + "\n" + DIALOGUE, neighbor=DIALOGUE)
    evaluate(DIALOGUE, "Bố lấy áo chưa?”\nCha của Bình", neighbor=NARRATION)


@pytest.mark.parametrize("separator,other_passage", [(" ", False), ("\n", True), (" … ", False)])
def test_do_not_stitch_sentences_or_passages(separator, other_passage):
    with pytest.raises(MalformedProviderResponseError, match="quote"):
        evaluate(DIALOGUE, DIALOGUE + separator + NARRATION, neighbor=NARRATION, other_passage=other_passage)


def test_do_not_skip_a_sentence_to_reach_a_character():
    card = "Cha về. Bình đứng dậy. Bình nói: “Bố ơi”."
    with pytest.raises(MalformedProviderResponseError, match="quote"):
        evaluate(card, "Cha về. Bình nói: “Bố ơi”.")


@pytest.mark.parametrize("status,tip", [("aligned", ""), ("uncertain", "Bạn muốn giữ cách xưng hô nào?")])
def test_silence_does_not_force_an_answer(status, tip):
    evaluate(NARRATION, NARRATION, status=status, claim="Chưa có lời xưng hô.", tip=tip)


def test_keep_a_real_non_dialogue_violation():
    evaluate(NARRATION, NARRATION, choice="Bình đứng một mình.", claim="Người cha đã tới.",
             tip="Bỏ sự xuất hiện của người cha.")


def test_honor_explicit_narration_and_required_utterance():
    evaluate(NARRATION, NARRATION, choice="Trong lời kể, gọi người cha là ba.",
             claim="Lời kể dùng sai cách xưng hô.")
    evaluate(NARRATION, NARRATION, choice="Bình bắt buộc phải nói thành tiếng từ ba.",
             claim="Chưa có lời xưng hô bắt buộc.")


@pytest.mark.parametrize("text,excerpt", [
    ("Biển: “Bố”.", "Bố"), ("Bình gọi cha là bố.", "gọi cha"),
    ("Bình chỉ tay vào biển “Bình gọi cha là bố”.", "bố"),
    ("Binh calls his father on the phone.", "calls his father"),
    ("Bình chưa nói “Bố ơi” nhưng cha đã quay lại.", "Bố"),
    ("Bình không cần phải nói từ ba.", "phải nói từ ba"),
])
def test_require_cited_usage_instead_of_a_prop_or_phone_call(text, excerpt):
    with pytest.raises(MalformedProviderResponseError, match="address"):
        evaluate(text, excerpt)


def test_mandatory_and_optional_are_different():
    with pytest.raises(MalformedProviderResponseError, match="address"):
        evaluate(NARRATION, NARRATION, choice="Bình không phải nói thành tiếng. Nếu gọi cha, hãy dùng ba.")


def test_do_not_publish_a_false_correction_or_restart_the_plan(drafting, monkeypatch):
    client, providers, _, _, url, _ = begin(drafting)
    original = providers[0].request_structured
    calls = []

    def reply(request):
        result = original(request)
        if request.stage == "evaluation":
            calls.append(request)
            review = result.output.reviews[0]
            review.comparison = "mismatch"
            review.observation = "Bản thảo dùng sai cách xưng hô."
            review.suggestion = "Đổi cách gọi giữa hai người."
            for check in result.output.decision_checks:
                if check.decision_id == review.decision_id:
                    check.draft_comparison = "mismatch"
                check.suggestion_comparison = "aligned"
        return result

    monkeypatch.setattr(providers[0], "request_structured", reply)
    run, candidate = complete(client, url)
    assert len(calls) == 1
    assert run["review_error"] and not candidate["plan_review"]
    assert candidate["project"]["draft"]
    assert all(scene["blocks"] for scene in candidate["project"]["screenplay"]["scenes"])
