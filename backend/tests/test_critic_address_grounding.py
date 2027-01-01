"""A spoken line alone does not establish an omitted form of address."""
import pytest

from app.application.review_failure import ReviewEvidenceError
from test_critic_dialogue_evidence import evaluate
from test_critic_optional_advice import critic


@pytest.mark.parametrize("observation,advice", [
    ("Bản thảo chưa thể hiện lời xưng hô ba hoặc cách gọi ba - con.",
     "Bổ sung hoặc điều chỉnh lời thoại để Bình gọi cha là ba."),
    ("Bản thảo hoàn toàn thiếu các đoạn hội thoại thể hiện cách gọi xưng hô ba và con.",
     "Thêm lời thoại hoặc chi tiết thể hiện Bình gọi ông Hải là ba."),
])
def test_unquoted_missing_terms_cannot_force_speech(observation, advice):
    def edit(review, checks):
        review.update(comparison="mismatch", observation="Ông Hải hỏi “Mấy giờ con về?” " + observation)
        checks[1].update(draft_comparison="mismatch", draft_reason="Câu hỏi thiếu cách xưng hô yêu cầu.")

    calls = []
    with pytest.raises(ReviewEvidenceError) as error:
        critic(edit=edit, suggestion=advice, calls=calls)
    assert error.value.code == "invalid_decision"
    assert calls == ["evaluation"]


LINE = "Ông Hải hỏi Bình: “Mấy giờ con về?”"


@pytest.mark.parametrize("claim,tip,reason", [
    ("Bình chưa gọi cha là ba.", "Giữ cách gọi đã chọn.", "Chỉ có lời ông Hải."),
    ("Lời thoại dùng sai cách xưng hô.", "Thêm lời thoại cho Bình.", "Có câu hỏi của cha."),
    ("Cách gọi chưa đúng.", "Giữ cách xưng hô.", "Không có lời xưng hô của Bình."),
    ("The form of address is missing.", "Add dialogue for Bình.", "Only the father speaks."),
])
def test_speech_by_another_person_is_not_evidence_of_omission(claim, tip, reason):
    with pytest.raises(ReviewEvidenceError) as error:
        evaluate(LINE, LINE, claim=claim, tip=tip, reason=reason)
    assert error.value.code == "invalid_decision"


@pytest.mark.parametrize("quote", ["ba", "ba - con", "Chào ba"])
def test_unverified_observation_still_fails_source_check_first(quote):
    with pytest.raises(ReviewEvidenceError) as error:
        evaluate(LINE, LINE, claim=f"Ông hỏi “Mấy giờ con về?” nhưng thiếu cách xưng hô “{quote}”.")
    assert error.value.code == "invalid_quote"


def test_explicit_speech_requirement_and_actual_conflict_remain_reviewable():
    evaluate(LINE, LINE, choice="Bình bắt buộc phải nói lời chào ba.",
             claim="Thiếu lời xưng hô bắt buộc.", tip="Thêm lời thoại cho Bình.")
    wrong = "Bình gọi cha là bố."
    evaluate(wrong, wrong, claim="Bình gọi cha là bố thay vì ba.", tip="Đổi cách xưng hô.")


@pytest.mark.parametrize("claim", [
    "Bình gọi cha là bố.",
    "Ông Hải gọi Bình là cháu.",
    "Bình xưng con với cha.",
])
def test_claimed_form_must_be_spoken_by_the_cited_person(claim):
    with pytest.raises(ReviewEvidenceError) as error:
        evaluate(LINE, LINE, claim=claim)
    assert error.value.code == "invalid_decision"


def test_keep_contrary_spoken_term_even_when_advice_mentions_silence():
    text = "Bình hỏi cha: “Bố đi đâu?”"
    evaluate(text, "Bố", claim="Bình gọi cha là bố.", tip="Đừng thêm lời thoại. Đổi cách gọi.")


def test_the_required_address_itself_is_not_a_violation():
    text = "Bình gọi cha là ba."
    with pytest.raises(ReviewEvidenceError) as error:
        evaluate(text, text, claim=text)
    assert error.value.code == "invalid_decision"


def test_reason_cannot_attribute_the_listeners_name_to_the_speaker():
    with pytest.raises(ReviewEvidenceError) as error:
        evaluate(LINE, LINE, reason="Bình xưng con với cha.")
    assert error.value.code == "invalid_decision"
