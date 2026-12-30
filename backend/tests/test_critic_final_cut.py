"""Reject concrete instructions to stage a new beat beyond a locked last line."""

import unicodedata

import pytest

from app.application.ai_provider import MalformedProviderResponseError
from app.application.revision_review import (
    CardReview, GroundedDecisionCheck, validate_decision_checks, validate_feedback_for_publication,
)
from test_critic_dialogue_evidence import evaluate

LINE = "Mẹ có ở lại không?"
ENDING = f'Hà hỏi: “{LINE}”.'
CUT = f'Câu thoại cuối là “{LINE}”. Cắt ngay sau câu này.'
NOTE = "Cần làm rõ vị trí của chiếc ghế."


@pytest.mark.parametrize("tip", [
    "Bổ sung chi tiết ghế vẫn ở trong phòng ngay sau câu hỏi.",
    "Thêm một cái nhìn sau câu thoại cuối.",
    "Sau câu hỏi, cho mẹ nhìn con.",
    "Giữ một nhịp im lặng sau câu hỏi.",
    "Sau câu cuối, thêm một nhịp nữa.",
    "Giữ thêm một nhịp sau lời thoại cuối.",
    "Sau câu hỏi, hãy để mẹ nhìn con.",
    "Thêm một chi tiết trước câu hỏi, thêm một nhịp sau câu hỏi.",
    "Ngay sau câu hỏi, mẹ nhìn con.",
    "Sau câu hỏi, có nên để mẹ gật đầu không?",
    "Ngay sau câu cuối, viết thêm một câu trả lời.",
    "Sau lời thoại cuối hãy thêm tiếng cửa.",
    "Chèn hình ảnh chiếc ghế sau câu hỏi của Hà.",
    "Cắt bớt ở đầu, nhưng nên thêm ánh mắt sau câu cuối.",
    "Đặt thêm chiếc ghế vào khung hình sau câu kết.",
    "Cần có một cái gật đầu sau câu hỏi.",
    "Có thể thêm khoảng lặng sau câu hỏi không?",
    "Sau câu kết, mẹ gật đầu.",
    "Giữ đúng câu thoại. Sau đó thêm cảnh mẹ rời phòng ngay sau câu hỏi.",
    "Hãy để nhân vật nhìn xuống sau câu hỏi.",
    f'Sau câu “{LINE}”, thêm hình ảnh căn bếp.',
])
@pytest.mark.parametrize("form", ["NFC", "NFD"])
def test_an_aligned_self_rating_is_not_permission_to_extend_the_cut(tip, form):
    with pytest.raises(MalformedProviderResponseError, match="cut"):
        evaluate(ENDING, ENDING, claim=NOTE, tip=unicodedata.normalize(form, tip),
                 choice=unicodedata.normalize(form, CUT))


@pytest.mark.parametrize("tip", [
    "Thêm một chi tiết trước câu hỏi.",
    "Thêm chi tiết chiếc ghế trước câu hỏi. Cắt ngay sau câu hỏi.",
    "Giữ nguyên vị trí ghế, không thêm nhịp nào sau câu hỏi.",
    "Tránh thêm một cái gật đầu sau câu hỏi.",
    "Đừng để có thêm một cái gật đầu sau câu hỏi.",
    "Thêm một cái nhìn trước câu hỏi rồi cắt ngay sau câu hỏi.",
    "Thêm một cái nhìn trước đó, không thêm gì sau câu hỏi.",
    "Sau câu hỏi, chỉ cần cắt ngay.",
    'Sau câu “Anh đi à?”, thêm hình ảnh căn bếp.',
    "Sau câu hỏi, không cần thêm lời thoại.",
    "Sau câu hỏi, mẹ không gật đầu.",
    "Sau câu hỏi, Hà chưa trả lời.",
    "Cần bỏ động tác mẹ trả lời sau câu hỏi.",
    "Chỉ để chi tiết ghế trước câu kết, cắt ngay sau câu hỏi.",
    "Để tránh thêm nhịp sau câu kết, nên cắt đúng lúc.",
    "Tránh để mẹ đứng dậy sau câu hỏi.",
    "Bỏ phản ứng sau câu hỏi.",
    "Xóa chi tiết sau câu hỏi rồi thêm hình ảnh ghế trước câu hỏi.",
    "Sau câu hỏi, cắt ngay.",
    "Sau câu hỏi, đừng thêm phản ứng.",
    "Không bổ sung chi tiết ghế sau câu thoại cuối.",
    "Chuyển động tác sau câu hỏi lên trước câu kết.",
    "Thêm một ánh mắt sau câu hỏi đầu tiên.",
    "Thêm một ánh mắt sau câu hỏi của Minh.",
    "Thêm một ánh mắt sau câu hỏi trước đó.",
    "Thêm cái nhìn sau câu hỏi của người cha ở cảnh một.",
    "Giữ khoảng lặng trước câu kết.",
    "Nhắc lại vị trí ghế trước khi hỏi rồi cắt ngay sau câu thoại cuối.",
])
def test_revisions_before_the_cut_and_removing_an_overrun_are_allowed(tip):
    evaluate(ENDING, ENDING, claim=NOTE, tip=tip, choice=CUT)


@pytest.mark.parametrize("choice", [
    "Kết mở. Cho phép thêm hành động sau câu hỏi.",
    f'Câu cuối là “{LINE}”. Sau câu hỏi có thể giữ khoảng lặng.',
    'Câu cuối là “Hẹn gặp lại.”. Cắt ngay sau câu này.',
    'Hà hỏi “Mình về nhé?”. Cắt ngay sau câu này.',
    'Mẹ nhìn ra cửa.',
])
def test_do_not_impose_a_cut_on_a_different_or_unlocked_line(choice):
    evaluate(ENDING, ENDING, claim=NOTE, tip="Thêm một ánh mắt sau câu hỏi.", choice=choice)


@pytest.mark.parametrize("status", ["aligned", "uncertain", "mismatch"])
def test_cut_may_be_in_a_different_decision_and_restated_as_a_question(status):
    ctx = dict(cards=[dict(id="end", text=ENDING)], passages=[dict(text=ENDING, card_ids=["end"])],
               decisions=[dict(id="idea", text=CUT), dict(id="constraint-1", text="Giữ chiếc ghế trong bếp.")],
               neighbor_checks=[], focus_card_ids=[])
    review = CardReview(card_id="end", related_card_id=None, decision_id="constraint-1",
                        observation=NOTE, suggestion="Thêm hình ảnh chiếc ghế sau câu hỏi được không?",
                        comparison=status)
    checks = [GroundedDecisionCheck(decision_id=d["id"], card_ids=["end"],
              draft_comparison=status if d["id"] == "constraint-1" else "aligned",
              draft_quote=ENDING, draft_reason="Theo câu kết.", suggestion_comparison="aligned",
              suggestion_reason="Tự báo hợp lệ.") for d in ctx["decisions"]]
    with pytest.raises(MalformedProviderResponseError, match="cut"):
        validate_decision_checks([review], checks, ctx, require_target_quote=True)
        validate_feedback_for_publication(review, checks, ctx)


def test_overrun_can_be_reported_as_an_observation():
    evaluate(ENDING, ENDING, claim="Bản nháp thêm hành động sau câu hỏi.",
             tip="Bỏ hành động thừa.", choice=CUT)


def test_a_directive_in_the_observation_is_still_a_directive():
    with pytest.raises(MalformedProviderResponseError, match="cut"):
        evaluate(ENDING, ENDING, claim="Hãy thêm một động tác sau câu hỏi.",
                 tip="Giữ cách nói.", choice=CUT)

def test_earlier_question_in_a_different_card_is_not_the_final_one():
    first = 'Mẹ hỏi: “Bây giờ mấy giờ?”'
    evaluate(first, first, claim=NOTE, choice=CUT, neighbor=ENDING, other_passage=True,
             tip="Thêm một ánh mắt sau câu hỏi.")


def test_a_reference_to_the_locked_line_is_explicit_even_on_another_card():
    first = "Hà cầm chiếc ghế."
    with pytest.raises(MalformedProviderResponseError, match="cut"):
        evaluate(first, first, claim=NOTE, choice=CUT, neighbor=ENDING, other_passage=True,
                 tip="Để mẹ cầm ghế sau câu thoại cuối.")


def test_question_is_not_a_generic_reference_to_a_locked_statement():
    line = 'Hà nói: “Mẹ ở lại nhé.”'
    evaluate(line, line, claim=NOTE, choice=line + ". Cắt sau câu này.",
             tip="Bổ sung động tác sau câu hỏi.")
    with pytest.raises(MalformedProviderResponseError, match="cut"):
        evaluate(line, line, claim=NOTE, choice=line + ". Cắt sau câu này.",
                 tip="Bổ sung động tác sau lời thoại cuối.")


def test_describing_an_existing_overrun_in_the_observation_is_allowed():
    card = ENDING + " Mẹ gật đầu."
    evaluate(card, card, claim="Sau câu hỏi, mẹ gật đầu.", tip="Bỏ phản ứng này.", choice=CUT)


def test_speaker_can_be_named_by_the_author_in_a_different_way():
    choice = f'Câu cuối do con nói “{LINE}”. Cắt sau câu này.'
    with pytest.raises(MalformedProviderResponseError, match="cut"):
        evaluate(ENDING, ENDING, claim=NOTE, tip="Thêm một bước sau câu hỏi của con.", choice=choice)


@pytest.mark.parametrize("claim", [
    "Lúc giữ ghế, Hà làm lệch thứ tự kết thúc theo yêu cầu cắt ngay sau câu hỏi.",
    "Hành động nắm ghế vi phạm yêu cầu cắt ngay sau câu thoại.",
])
def test_earlier_beat_cannot_be_the_only_basis_for_a_post_line_overrun(claim):
    first = "Hà giữ ghế."
    with pytest.raises(MalformedProviderResponseError, match="cut"):
        evaluate(first, first, claim=claim, tip="Bỏ hành động giữ ghế.",
                 neighbor=ENDING, other_passage=True, choice=CUT)


@pytest.mark.parametrize("before,after", [
    ("Hà giữ ghế.", ENDING + " Mẹ quay đi."),
    (ENDING + " Hà giữ ghế.", ENDING),
    ("Hà giữ ghế.", "Hà nhìn mẹ."),
])
def test_a_repeated_missing_or_overrun_line_still_permits_feedback(before, after):
    evaluate(before, before, claim="Hành động giữ ghế vi phạm yêu cầu cắt ngay sau câu thoại.",
             tip="Bỏ hành động giữ ghế.", neighbor=after, other_passage=True, choice=CUT)
