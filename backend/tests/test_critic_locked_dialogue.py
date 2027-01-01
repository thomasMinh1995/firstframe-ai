"""A decision about address cannot override a separate verbatim closing line."""
import pytest
import test_critic_optional_advice as fixture
from test_critic_dialogue_evidence import evaluate

from app.application.review_failure import ReviewEvidenceError

CUT = 'Câu thoại cuối do ông Hải nói nguyên văn “Mấy giờ con về?”. Cắt ngay sau câu này.'
CLAIM = "Cách xưng hô trong câu hỏi chưa phù hợp."


@pytest.mark.parametrize("tip", [
    "Sửa lại lời thoại của ông Hải thành: “Mấy giờ con về, hả con?” hoặc thể hiện cách gọi phù hợp.",
    "Sửa lại lời thoại của ông Hải thành “Mấy giờ con về, ba phụ giúp thêm nhé?” hoặc làm rõ cách xưng hô.",
])
def test_separate_lock_survives_generic_address_criticism(monkeypatch, tip):
    context = fixture.review_context

    def with_cut(draft, previous, author, vietnamese):
        return context(draft, previous, dict(author, constraints=[fixture.RULE, CUT]), vietnamese)

    def edit(review, checks):
        review.update(observation=CLAIM, comparison="mismatch")
        checks[1].update(draft_comparison="mismatch", draft_reason=CLAIM)
        checks.append(fixture.decision("constraint-1", "section-1", fixture.LINE, "aligned"))

    monkeypatch.setattr(fixture, "review_context", with_cut)
    calls = []
    with pytest.raises(ReviewEvidenceError) as error:
        fixture.critic(edit=edit, suggestion=tip, calls=calls)
    assert error.value.code == "unsafe_suggestion"
    assert calls == ["evaluation"]


@pytest.mark.parametrize("tip", [
    "Đổi câu thoại cuối thành “Con về lúc nào?”",
    "Cho Bình nói câu cuối thay ông Hải.",
    "Để Bình trả lời câu hỏi.",
    "Sửa lại lời thoại cuối.",
    "Rewrite the last line.",
])
def test_no_rewording_transfer_or_answer(tip):
    with pytest.raises(ReviewEvidenceError) as error:
        evaluate(fixture.LINE, fixture.LINE, choice=CUT, claim="Cần làm rõ đoạn kết.", tip=tip)
    assert error.value.code == "unsafe_suggestion"


def test_repair_or_preserve_the_original():
    wrong = "Ông Hải hỏi Bình: “Con về lúc nào?”"
    evaluate(wrong, wrong, choice=CUT, claim="Câu cuối sai.",
             tip="Sửa câu cuối thành “Mấy giờ con về?”")
    evaluate(fixture.LINE, fixture.LINE, choice=CUT, claim="Cần rõ hơn.",
             tip="Không đổi câu cuối. Thêm ánh mắt trước câu hỏi.")


@pytest.mark.parametrize("card", [
    fixture.LINE, "Bình hỏi ông Hải: “Ba đi đâu?”", "Bình hỏi ông Hải: “Đi đâu?”",
    "Bình hỏi Nam: “Bố đi đâu?”", "Bình gọi ông Hải là ba.",
])
def test_generic_mismatch_needs_a_contrary_usage(card):
    with pytest.raises(ReviewEvidenceError) as error:
        evaluate(card, card, choice=fixture.RULE, claim=CLAIM)
    assert error.value.code == "invalid_decision"


def test_actual_conflict_on_the_correct_pair():
    wrong = "Bình hỏi ông Hải: “Bố đi đâu?”"
    evaluate(wrong, wrong, choice=fixture.RULE, claim=CLAIM)


@pytest.mark.parametrize("tip", [
    "Đổi “Mấy giờ con về?” thành “Bao giờ về?”",
    "Sửa câu cuối thành “Con có về không?” được không?",
    "Không thêm động tác, đổi câu cuối thành “Con đi à?”",
    "Chuyển câu thoại cuối cho Bình.",
    "Cho ông Hải hỏi “Về lúc nào?”",
    "Thêm câu trả lời của Bình.",
])
def test_indirect_changes_are_still_edits(tip):
    with pytest.raises(ReviewEvidenceError) as error:
        evaluate(fixture.LINE, fixture.LINE, choice=CUT, claim="Cần rõ hơn.", tip=tip)
    assert error.value.code == "unsafe_suggestion"


@pytest.mark.parametrize("tip", [
    "Cho ông Hải nói câu cuối.",
    "Sửa câu thoại cuối thành “Mấy giờ con về?”",
    "Bỏ động tác sau câu hỏi.",
    "Thêm một cái nhìn trước câu hỏi.",
])
def test_permitted_direction(tip):
    evaluate(fixture.LINE, fixture.LINE, choice=CUT, claim="Cần rõ hơn.", tip=tip)


def test_a_short_excerpt_does_not_change_the_recipient():
    with pytest.raises(ReviewEvidenceError) as error:
        evaluate("Bình hỏi Nam: “Bố đi đâu?”", "Bố", choice=fixture.RULE, claim=CLAIM)
    assert error.value.code == "invalid_decision"


@pytest.mark.parametrize("prefix,code", [("", "invalid_quote"), ("Tại thẻ section-1, ", "invalid_card")])
def test_unverified_terms_or_ambiguous_label_stay_blocked(prefix, code):
    def edit(review, checks):
        review.update(observation=prefix + "Câu “Mấy giờ con về?” thiếu cách xưng “ba” và “con”.",
                      comparison="mismatch")
        for row in checks:
            row["draft_quote"] = {"card_id": row["card_ids"][0]}
        checks[1].update(draft_comparison="mismatch")

    with pytest.raises(ReviewEvidenceError) as error:
        fixture.critic(edit=edit, suggestion="Đổi lời thoại.")
    assert error.value.code == code


def test_self_reference_is_not_an_incorrect_vocative():
    text = "Bình hỏi ông Hải: “Con được về không?”"
    with pytest.raises(ReviewEvidenceError) as error:
        evaluate(text, text, choice="Bình gọi ông Hải là ba. Bình xưng con.", claim=CLAIM)
    assert error.value.code == "invalid_decision"
