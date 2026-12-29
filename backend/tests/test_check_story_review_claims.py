import pytest

from app.application.review_failure import ReviewEvidenceError
from app.application.workflow import card_review_guidance
from test_critic_dialogue_evidence import evaluate
from test_critic_final_cut import CUT, ENDING, NOTE
from test_critic_optional_advice import critic
from test_critic_source_cards import select_cards


@pytest.mark.parametrize("field,reference", [
    ("observation", "Đoạn section-0-part-1 có thông tin mới."),
    ("suggestion", "Sửa theo constraint-0?"),
    ("observation", "See section-1."),
    ("suggestion", "Use the limit in answer-2?"),
])
def test_do_not_publish_internal_references_in_prose(field, reference):
    def edit(review, checks):
        select_cards(review, checks)
        review[field] = reference

    tip = reference if field == "suggestion" else "Giữ nguyên lời của người cha?"
    calls = []
    with pytest.raises(ReviewEvidenceError) as err:
        critic(suggestion=tip, edit=edit, calls=calls)
    assert err.value.code == "invalid_card"
    assert calls == ["evaluation"]


def test_quoted_author_text_can_contain_an_identifier():
    name = "Cánh cửa ghi section-1."
    evaluate(name, name, choice="Cửa phải ghi số hai.", claim='Biển ghi “section-1”.', tip="Sửa tên biển.")


@pytest.mark.parametrize("claim", [
    "Câu hỏi thiếu vế cắt ngay sau câu này.",
    "Bản thảo chưa cắt ngay sau câu hỏi.",
    "Thiếu điểm cắt sau câu thoại cuối.",
])
def test_the_last_line_can_end_the_story_without_a_cut_instruction(claim):
    with pytest.raises(ReviewEvidenceError) as err:
        evaluate(ENDING, ENDING, choice=CUT, claim=claim, tip="Cắt ngay sau câu này.")
    assert err.value.code == "invalid_decision"


@pytest.mark.parametrize("neighbor,claim", [
    ("Mẹ vẫy tay.", "Chưa cắt ngay sau câu hỏi."),
    (None, NOTE),
    (None, "Chưa có chi tiết đóng cửa trước câu hỏi."),
])
def test_allow_a_real_overrun_or_an_independent_continuity_problem(neighbor, claim):
    evaluate(ENDING, ENDING, choice=CUT, neighbor=neighbor, claim=claim, tip="Kiểm tra lại nhịp trước câu hỏi.")


@pytest.mark.parametrize("english", [False, True])
def test_gemini_distinguishes_the_ending_from_earlier_actions(english):
    instructions = card_review_guidance(english=english, trial=False, gemini=True)
    for detail in (("earlier action", "internal IDs", "spoken words") if english else
                   ("hành động trước", "mã nội bộ", "lời đã nói")):
        assert detail in instructions
    assert "internal IDs" not in card_review_guidance(english=english, trial=False, gemini=False)


def test_an_earlier_gesture_does_not_displace_the_explicit_final_beat():
    earlier = "Minh nắm quai túi."
    final = "Dừng khi Lan đóng cửa."
    with pytest.raises(ReviewEvidenceError) as err:
        evaluate(earlier, earlier, choice=final, neighbor=final, other_passage=True,
                 claim="Cử chỉ này không khớp với kết thúc.", tip="Bỏ động tác nắm quai.",
                 reason="Cử chỉ xuất hiện trước kết thúc làm thay đổi điểm dừng.")
    assert err.value.code == "invalid_decision"
    evaluate(earlier, earlier, choice=final, neighbor="Minh đóng cửa.", other_passage=True,
             claim="Cảnh không khớp với kết thúc.", tip="Để Lan đóng cửa.",
             reason="Hành động trước kết thúc làm thay đổi điểm dừng.")


def test_an_identifier_inside_unverified_quotes_must_not_be_published():
    with pytest.raises(ReviewEvidenceError):
        evaluate(ENDING, ENDING, choice=CUT, claim=NOTE, tip="Sửa phần ‘section-7’.")


@pytest.mark.parametrize("status,claim", [
    ("uncertain", "Bản thảo thiếu điểm cắt sau câu thoại cuối."),
    ("uncertain", "Chưa thể hiện rõ việc cắt ngay sau câu hỏi trong cùng thẻ kết."),
    ("mismatch", "Chưa thể hiện rõ việc cắt ngay sau câu hỏi."),
    ("uncertain", "Chưa nêu rõ việc cắt sau câu thoại cuối."),
])
def test_no_cut_note_required_even_when_the_critic_is_unsure(status, claim):
    with pytest.raises(ReviewEvidenceError) as err:
        evaluate(ENDING, ENDING, choice=CUT, status=status, claim=claim, tip="")
    assert err.value.code == "invalid_decision"


@pytest.mark.parametrize("ending,choice,claim,neighbor", [
    (ENDING, CUT, "Chưa rõ ai đã mở cửa trước câu hỏi.", None),
    (ENDING, CUT, "Chưa thể hiện rõ việc cắt ngay sau câu hỏi.", "Hà nhìn xuống."),
    (ENDING, CUT, "Chưa thể hiện rõ việc cắt sau câu hỏi đầu tiên.", None),
    (ENDING, CUT, "Chưa rõ vì sao người mẹ im lặng.", None),
    (ENDING, "Hà có thể hỏi mẹ.", "Chưa cắt ngay sau câu hỏi.", None),
    ("Hà mở cửa.", CUT, "Chưa cắt ngay sau câu hỏi.", None),
])
def test_keep_genuine_uncertainty(ending, choice, claim, neighbor):
    evaluate(ending, ending, choice=choice, status="uncertain", claim=claim,
             neighbor=neighbor, tip="Bạn muốn giữ chi tiết này không?")


@pytest.mark.parametrize("english,detail", [(False, "thẻ cuối"), (True, "last card")])
def test_gemini_checks_the_whole_plan_before_flagging_ambiguity(english, detail):
    guidance = card_review_guidance(english=english, trial=False, gemini=True)
    assert detail in guidance


def test_removing_advice_does_not_make_a_false_cut_claim_publishable(monkeypatch):
    import test_critic_optional_advice as fixture

    monkeypatch.setattr(fixture, "RULE", 'Câu cuối là “Mấy giờ con về?”. Cắt ngay sau câu này.')

    def edit(review, checks):
        select_cards(review, checks)
        review["observation"] = "Chưa thể hiện rõ việc cắt ngay sau câu hỏi."

    calls = []
    with pytest.raises(ReviewEvidenceError) as err:
        critic(edit=edit, suggestion="Bổ sung một lời nhắc cắt.", calls=calls)
    assert err.value.code == "invalid_decision"
    assert calls == ["evaluation"]
