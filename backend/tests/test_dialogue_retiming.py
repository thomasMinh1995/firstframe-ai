"""Move only optional turns with evidence in their own scene."""
import pytest

from test_result_dialogue_order import CLAIM, trial_scene
from test_scene_dialogue_timing import deliver, scene, spoken


def workshop(action="Lan cầm kéo rồi mở hộp giấy.", ending="Bà Tâm buông tay."):
    p = scene()
    p.source_screenplay.source_outline.scenes[-1].action = (
        f"Bà Tâm đến cạnh Lan. Lan nhìn hộp giấy. {action} {ending}")
    return p


def test_late_permission_precedes_the_action_and_keeps_the_cut():
    line = ("Lan", "Con mở nhé ạ.")
    blocks, _, _ = deliver(workshop(), [(3, *line)])
    assert spoken(blocks) == [line]
    assert blocks[2].text == line[1]
    assert blocks[3].text.endswith("Lan cầm kéo rồi mở hộp giấy.")
    assert blocks[-1].text.endswith("Bà Tâm buông tay.")


def test_result_follows_the_demonstration():
    blocks, _, _ = deliver(trial_scene(), [(2, "Bà Tâm", CLAIM)])
    assert spoken(blocks) == [("Bà Tâm", CLAIM)]
    assert blocks[-2].text == CLAIM
    assert blocks[-1].text.endswith("Bà Tâm buông tay.")


@pytest.mark.parametrize("line", [
    "Mẹ mở nhé.", "Con không mở nhé.", "Con mở xong rồi.", "Con mở cửa nhé.",
    "Con sắp mở nhé.", "Con mở rồi đóng nhé.", "Ừ, con mở nhé.",
])
def test_no_role_change_negation_wrong_object_or_reply(line):
    assert not spoken(deliver(workshop(), [(3, "Lan", line)])[0])


@pytest.mark.parametrize("action", [
    "Lan chưa mở hộp giấy.", "Bà Tâm mở hộp giấy.", "Lan nhìn bà Tâm mở hộp giấy.",
    "Lan định mở hộp giấy.", "Lan hỏi bà Tâm rồi bà Tâm mở hộp giấy.",
])
def test_no_performed_action_by_the_speaker(action):
    assert not spoken(deliver(workshop(action), [(3, "Lan", "Con mở nhé.")])[0])


def test_do_not_displace_a_valid_turn_or_repeat_one():
    for turns in ([(2, "Lan", "Con mở nhé."), (3, "Lan", "Con mở nhé.")],
                  [(3, "Bà Tâm", CLAIM), (3, "Bà Tâm", CLAIM)]):
        p = workshop() if turns[0][1] == "Lan" else trial_scene()
        assert spoken(deliver(p, turns)[0]) == [turns[0][1:]]
    blocks, _, _ = deliver(trial_scene(), [(2, "Bà Tâm", CLAIM), (3, "Lan", "Mẹ thấy sao ạ?")])
    assert spoken(blocks) == [("Lan", "Mẹ thấy sao ạ?")]


def test_no_position_after_last_action():
    p = trial_scene()
    card = p.source_screenplay.source_outline
    card.scenes[-1].action = "Bà Tâm đến cạnh Lan. Lan giữ tay kéo. Khóa trượt qua chỗ vướng."
    card.source.context.constraints[-2] = "Dừng khi khóa trượt qua chỗ vướng."
    assert not spoken(deliver(p, [(2, "Bà Tâm", CLAIM)], [""] * 3)[0])


def test_direct_object_and_changed_setting_keep_the_speaker_and_object():
    line = ("Lan", "Con mở ngăn bàn nhé?")
    blocks, _, _ = deliver(workshop("Lan mở ngăn bàn."), [(3, *line)])
    assert spoken(blocks) == [line]
    assert blocks[3].text.endswith("Lan mở ngăn bàn.")
    assert not spoken(deliver(workshop("Lan mở ngăn bàn khác."), [(3, *line)])[0])


@pytest.mark.parametrize("attempt", [
    "Khóa trượt một đoạn nhưng lại kẹt.", "Khóa chưa trượt.",
    "Lan định kéo thử.", "Khóa trượt qua rồi lại kẹt.",
    "Bà Tâm hỏi khóa trượt chưa?",
])
def test_no_positive_claim_for_an_incomplete_or_failed_trial(attempt):
    p = trial_scene()
    card = p.source_screenplay.source_outline.scenes[-1]
    card.action = f"Bà Tâm đến cạnh Lan. Lan giữ thẳng chiếc túi. {attempt} Bà Tâm buông tay."
    assert not spoken(deliver(p, [(2, "Bà Tâm", CLAIM)])[0])


def test_diagnostics_keep_positions_and_reasons_without_copying_the_script():
    from app.application.screenplay_writing import write_scene
    from test_scene_development import BEFORE, Writer

    lines = [(1, "Con xem này."), (3, "Con mở nhé."), (3, "Con mở nhé.")]
    provider = Writer(BEFORE, dialogue=[dict(after_action=s, speaker="Lan", text=w) for s, w in lines])
    result = write_scene(workshop(), provider)
    decisions = result.parameters["dialogue_timing"]
    assert decisions[0] == {"from": 1, "to": 1, "reason": "kept"}
    assert all(set(d) == {"from", "to", "reason"} for d in decisions)
    assert sum(d["to"] is not None for d in decisions) == len(spoken(result.scene.blocks))
    assert len(provider.calls) == 1


@pytest.mark.parametrize("action", [
    "Lan mở hộp giấy?", "Lan cầm kéo rồi bà Tâm mở hộp giấy.",
    "Lan mở hộp giấy rồi mở hộp giấy khác.",
])
def test_no_offer_when_action_is_not_unique_and_performed_by_speaker(action):
    assert not spoken(deliver(workshop(action), [(3, "Lan", "Con mở nhé.")])[0])


def test_no_room_before_arrival_and_no_speech_in_silent_scene():
    p = workshop()
    p.source_screenplay.source_outline.scenes[-1].action = (
        "Lan nhìn hộp giấy. Lan mở hộp giấy khi bà Tâm đến cạnh Lan. Lan nhìn bà Tâm. Bà Tâm buông tay.")
    assert not spoken(deliver(p, [(2, "Lan", "Con mở nhé.")])[0])
    silent = scene("Cảnh hai không có lời thoại.")
    assert not spoken(deliver(silent, [(3, "Lan", "Con luồn nhé.")])[0])


def test_moved_and_duplicate_turns_are_accounted_for_once():
    from app.application.screenplay_writing import write_scene
    from test_scene_development import BEFORE, Writer

    line = {"speaker": "Lan", "text": "Con mở nhé.", "after_action": 3}
    provider = Writer(BEFORE, dialogue=[line, line])
    result = write_scene(workshop(), provider)
    assert spoken(result.scene.blocks) == [("Lan", line["text"])]
    assert result.parameters["dialogue_timing"] == [
        {"from": 3, "to": 2, "reason": "before_action"},
        {"from": 3, "to": None, "reason": "duplicate"},
    ]


def test_do_not_reclassify_an_unrelated_result_as_pending():
    blocks, _, _ = deliver(workshop("Lan định thử kéo khóa."), [(2, "Lan", "Bánh xe quay trơn rồi.")])
    assert spoken(blocks) == [("Lan", "Bánh xe quay trơn rồi.")]


def test_first_demonstration_after_preparation_without_crossing_an_exchange():
    p = trial_scene()
    blocks, _, _ = deliver(p, [(1, "Bà Tâm", CLAIM)])
    assert spoken(blocks) == [("Bà Tâm", CLAIM)]
    assert blocks[-2].text == CLAIM
    blocks, _, _ = deliver(p, [(1, "Bà Tâm", CLAIM), (2, "Lan", "Mẹ xem nhé.")])
    assert spoken(blocks) == [("Lan", "Mẹ xem nhé.")]


def test_an_offer_may_not_separate_an_authored_last_question_from_the_cut():
    p = workshop()
    card = p.source_screenplay.source_outline
    quote = "Con làm nữa không?"
    card.source.context.constraints[-2] = f'Bà Tâm hỏi “{quote}”. Cắt ngay sau câu này.'
    card.scenes[-1].action += f' Bà Tâm hỏi: “{quote}”.'
    blocks, _, _ = deliver(p, [(3, "Lan", "Con mở nhé."), (3, "Bà Tâm", quote)])
    assert spoken(blocks)[-1] == ("Bà Tâm", quote)
    assert blocks[-1].text == quote and sum(b.text == quote for b in blocks) == 1
