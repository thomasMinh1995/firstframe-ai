"""Writer may propose an outcome before the characters have tried the object."""
import unicodedata

import pytest

from app.application.scene_dialogue import in_sequence
from test_dialogue_confirmation import source
from test_scene_dialogue_timing import deliver, scene, spoken

PREPARE = "Quân giữ mép túi cho thẳng."
TEST = "Hai mẹ con kéo thử, khóa trượt qua chỗ vướng."
CLAIM = "Giờ thì trượt mượt rồi đấy."


def accepts(line, *, before=PREPARE, after=TEST):
    return in_sequence(dict(speaker="Bà Mai", text=line), 1, [], source(before, after), set())


@pytest.mark.parametrize(("turn", "test"), [
    (CLAIM, TEST), (unicodedata.normalize("NFD", CLAIM.upper()), TEST),
    ("Trượt được rồi!", TEST), ("Trượt qua rồi!", TEST), ("Khóa đã trượt rồi.", TEST),
    ("Giờ thì trượt rồi đấy.", TEST), ("Giờ nó trượt êm rồi con ạ.", TEST),
    ("Cái khóa trượt nhẹ rồi.", "Quân kéo thử. Chiếc khóa trượt qua mép túi."),
    ("Qua được rồi.", "Quân ngó xuống và nhấc quai túi lên. Khóa trượt qua chỗ vướng."),
    ("Khóa chạy êm rồi.", "Quân kéo thử, khóa chạy qua răng cuối."),
    ("Bánh xe lăn được rồi.", "Hai người đẩy thử, bánh xe lăn qua vạch."),
    ("Giờ thì quay trơn rồi!", "Bà Mai xoay thử, bánh xe quay trơn tru."),
    ("Cánh cửa trượt rất êm rồi.", "Quân đẩy nhẹ. Cánh cửa trượt sang bên."),
    ("Nó trượt qua được rồi.", "Hai người kéo thử và khóa trượt qua chỗ rít."),
    (CLAIM, "Hai người kéo thử, khóa vẫn không trượt được."),
])
def test_no_claim_before_the_trial(turn, test):
    assert not accepts(turn, after=test)


@pytest.mark.parametrize("line", [
    "Giờ thì trượt mượt rồi à?", "Giờ thì trượt mượt rồi đấy?",
    "Nếu trượt được rồi, con nhớ bảo mẹ.", "Chắc là trượt được rồi.",
    "Hôm qua trượt mượt rồi đấy.", "Hy vọng nó trượt được rồi.",
    "Trượt thử xem nào.", "Chưa trượt được con ạ.", "Trượt được rồi thì đưa mẹ.",
    "Dây bên kia trượt được rồi.", "Cánh cửa trượt êm rồi.",
    "Mẹ trượt chân rồi.", "Quai túi chắc rồi đấy.", "Trời lại mưa rồi.",
    "Khóa trượt không được rồi.", "Con trượt lỏng rồi.",
    "Khóa chưa trượt qua được đâu.", "Nó trượt nhẹ rồi nhỉ?",
    "Qua rồi.", "Bây giờ thì qua rồi.", "Ngày hôm qua được rồi.",
    "Khoan con, nó chưa trượt đâu.", "Giờ thì cửa trượt mượt rồi.",
])
def test_questions_intentions_memories_and_unrelated_results_remain(line):
    assert accepts(line)


@pytest.mark.parametrize("before", [
    "Quân định thử cho khóa trượt qua chỗ vướng.", "Quân nhìn con trượt.",
    "Quân muốn khóa trượt nhẹ hơn.", "Quân kéo thử nhưng khóa chưa trượt được.",
    "Quân chạm vào răng khóa để khóa trượt dễ hơn.", "Cánh cửa trượt sang bên.",
    "Quân kéo khóa thử, khóa vẫn mắc.", "Quân hỏi liệu khóa có trượt được không.",
    "Khóa trượt được không? Quân thử một lần.", "Khóa trượt một đoạn rồi kẹt.",
    "Khóa trượt nhưng lại kẹt.", "Khóa trượt qua chỗ vướng. Khóa vẫn không trượt qua chỗ hỏng.",
])
def test_intent_nouns_failed_trials_and_other_objects_cannot_prove_success(before):
    assert not accepts(CLAIM, before=before)


@pytest.mark.parametrize("after", [TEST, "Bà Mai buông tay."])
@pytest.mark.parametrize("before", [
    "Khóa vẫn không trượt được.", "Khóa trượt một đoạn, rồi kẹt.",
    "Khóa trượt, nhưng lại mắc.", TEST + " Khóa chưa trượt được.",
])
def test_a_failure_still_contradicts_a_success_claim_without_another_trial(before, after):
    assert not accepts(CLAIM, before=before, after=after)


def test_last_matching_trial_and_unrelated_objects():
    release = "Bà Mai buông tay."
    assert accepts(CLAIM, before="Khóa trượt qua chỗ kẹt.", after=release)
    assert accepts(CLAIM, before="Khóa không trượt được. " + TEST, after=release)
    assert accepts("Khóa trượt được rồi.", before="Cánh cửa chưa trượt được.", after=release)


def test_an_earlier_success_allows_a_comment_even_if_they_then_try_again():
    assert accepts(CLAIM, before=TEST)
    assert accepts(CLAIM, before="Khóa đã trượt nhẹ rồi. Quân quay lại.", after=TEST)
    assert accepts(CLAIM, before="Khóa đã trượt qua chỗ vướng.")
    assert accepts(CLAIM, before=TEST, after="Bà Mai buông tay.")
    assert accepts(CLAIM, after="Bà Mai ngước lên nhìn đồng hồ.")


def trial_scene():
    project = scene()
    project.source_screenplay.source_outline.scenes[-1].action = (
        "Bà Tâm đến cạnh Lan. Lan giữ thẳng chiếc túi. "
        "Hai mẹ con kéo thử, khóa trượt qua chỗ vướng. Bà Tâm buông tay.")
    return project


@pytest.mark.parametrize("outcome", [
    "Khóa trượt một đoạn, rồi lại kẹt.", "Khóa trượt một đoạn, rồi bị kẹt.",
    "Khóa trượt, rồi lại mắc.", "Khóa trượt một đoạn, bị kẹt lại.",
    "Khóa trượt một đoạn, rồi không trượt được nữa.", "Khóa trượt một đoạn, lại dừng.",
])
def test_punctuation_does_not_erase_the_failed_trial(outcome):
    for separator in (",", ";", ""):
        before = outcome.replace(",", separator)
        assert not accepts(CLAIM, before=before, after="Bà Mai buông tay.")
    proposal = trial_scene()
    card = proposal.source_screenplay.source_outline.scenes[-1]
    card.action = card.action.replace(TEST, outcome)
    blocks, _, _ = deliver(proposal, [(3, "Bà Tâm", CLAIM)])
    assert not spoken(blocks)
    assert any(outcome in b.text for b in blocks)


@pytest.mark.parametrize("outcome", [
    "Khóa trượt qua chỗ kẹt, rồi Quân dừng tay.",
    "Khóa trượt qua điểm mắc, rồi cánh cửa bị kẹt.",
    "Khóa trượt qua chỗ vướng, rồi không ai lên tiếng.",
])
def test_an_unrelated_following_action_does_not_cancel_a_real_success(outcome):
    assert accepts(CLAIM, before=outcome, after="Bà Mai buông tay.")


def test_only_one_claim_at_the_correct_position_survives_the_writer():
    blocks, _, _ = deliver(trial_scene(), [(s, "Bà Tâm", CLAIM) for s in (2, 3)])
    assert spoken(blocks) == [("Bà Tâm", CLAIM)]
    index = next(i for i, block in enumerate(blocks) if block.kind == "dialogue")
    assert any(TEST in block.text for block in blocks[:index])
    assert blocks[-1].text.endswith("Bà Tâm buông tay.")


def test_do_not_move_a_response_or_displace_a_later_exchange():
    turns = [(2, "Bà Tâm", CLAIM), (2, "Lan", "Vâng, mẹ ạ."), (3, "Lan", "Cảm ơn mẹ.")]
    blocks, _, _ = deliver(trial_scene(), turns)
    assert spoken(blocks) == [("Lan", "Cảm ơn mẹ.")]
    assert any(TEST in b.text for b in blocks)
    assert blocks[-1].text.endswith("Bà Tâm buông tay.")


@pytest.mark.parametrize("upcoming", [
    "Quân đặt tay lên cánh cửa trượt.", "Quân đẩy thử cánh cửa trượt sang bên.",
    "Quân cất bánh xe lăn vào hộp.", "Quân chỉnh lại bánh xe quay phim.",
    "Quân nhìn cánh cửa trượt rồi quay đi.", "Quân mở khóa chạy ra ngoài.",
    "Quân muốn khóa trượt dễ hơn.", "Bà Mai nhìn con trượt.",
    "Bà Mai tả lại cảnh khóa trượt qua đoạn cong.", "Bà Mai hỏi khóa trượt được không.",
])
def test_other_objects_questions_and_wishes_do_not_establish_an_upcoming_trial(upcoming):
    assert accepts(CLAIM, after=upcoming)


@pytest.mark.parametrize("line", ["Giờ khóa kéo trượt mượt rồi.", "Chiếc khóa trượt trơn tru rồi.",
                                  "Bây giờ thì nó trượt êm lắm rồi.", "Khóa trượt được rồi con nhé."])
def test_an_explicit_reference_to_the_same_object(line):
    assert not accepts(line)


@pytest.mark.parametrize("before,slot", [("Bà Mai bôi sáp.", 1), (TEST, 2)])
def test_a_preparation_between_a_line_and_the_next_trial(before, slot):
    data = source(before, PREPARE)
    data["approved_beats"].append({"action": TEST})
    if slot == 2:
        data["dialogue_after_action"].append(slot)
    assert bool(in_sequence(dict(speaker="Bà Mai", text=CLAIM), slot, [], data, set())) is (slot == 2)


def test_an_authored_line_is_never_removed_as_an_early_generated_claim():
    p = trial_scene()
    card = p.source_screenplay.source_outline.scenes[-1]
    card.action = card.action.replace(TEST, f'Bà Tâm nói: {CLAIM} {TEST}')
    blocks, _, _ = deliver(p, [])
    assert spoken(blocks) == [("Bà Tâm", CLAIM)]
    assert blocks[-1].text.endswith("Bà Tâm buông tay.")


def test_an_adjacent_answer_still_follows_a_valid_observation():
    blocks, _, _ = deliver(trial_scene(), [(3, "Bà Tâm", CLAIM), (3, "Lan", "Vâng, mẹ ạ.")])
    assert spoken(blocks) == [("Bà Tâm", CLAIM), ("Lan", "Vâng, mẹ ạ.")]
