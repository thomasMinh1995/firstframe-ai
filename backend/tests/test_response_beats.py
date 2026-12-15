"""The optional reply follows its own cue, never a later action or a previous scene."""
import pytest

from app.application.scene_development import performance_details, timed_beats
from test_scene_development import BEFORE, END, basket, develop
from test_scene_dialogue_timing import ANSWER, ASK, deliver, scene, spoken


@pytest.mark.parametrize("answer", [ANSWER, ("Bà Tâm", "Ừ, chậm thôi con."), ("Bà Tâm", "Được.")])
def test_answer_can_follow_one_gesture(answer):
    blocks, data, request = deliver(scene(), [(1, *ASK), (2, *answer)])
    assert spoken(blocks) == [ASK, answer]
    assert blocks[2].text.endswith(END[1])
    assert blocks[4].text.endswith(END[2]) and blocks[-1].text.endswith(END[-1])
    assert "một cử chỉ" in request.instructions


@pytest.mark.parametrize("reply", [
    (2, "Lan", "Dạ."), (2, "Bà Tâm", "Ừ, mẹ buông tay nhé."),
    (2, "Bà Tâm", "Dạ, con đợi."), (3, *ANSWER),
])
def test_answer_never_changes_speaker_or_anticipates_work(reply):
    blocks, _, _ = deliver(scene(), [(1, *ASK), reply])
    assert spoken(blocks) == [ASK]
    assert blocks[-1].text.endswith(END[-1])


def test_cannot_answer_twice_or_borrow_from_the_future():
    for turns in ([(2, *ANSWER), (1, *ASK)], [(1, *ASK), (1, *ANSWER), (2, "Lan", "Dạ.")]):
        blocks, _, _ = deliver(scene(), turns)
        assert spoken(blocks) == ([ASK] if turns[0][0] == 2 else [ASK, ANSWER])


def test_a_wrong_invitation_cannot_anchor_a_later_reply():
    blocks, _, _ = deliver(scene(), [(1, "Bà Tâm", "Con cầm kéo đi."), (2, "Lan", "Dạ.")])
    assert not spoken(blocks)


def test_silent_scene_does_not_grow_a_turn_over_a_gesture():
    blocks, data, _ = deliver(scene("Cảnh hai im lặng suốt cảnh."), [(1, *ASK), (2, *ANSWER)])
    assert not spoken(blocks) and not data.get("dialogue_after_action")
    assert blocks[-1].text.endswith(END[-1])


def test_remember_a_real_failed_attempt_without_scheduling_new_work():
    p = scene()
    p.source_screenplay.scenes[0].blocks[0].text = "Lan thử luồn nan tre. Nan bị kẹt. Lan dừng tay."
    line = ("Lan", "Con luồn mãi không được.")
    blocks, _, _ = deliver(p, [(1, *line)])
    assert spoken(blocks) == [line]
    assert blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("other", [
    "Bà Tâm thử luồn nan tre. Nan bị kẹt.", "Lan luồn nan tre. Nan đã qua khe.",
    "Lan thử giữ nan tre. Nan bị kẹt.", "Lan chưa luồn nan tre. Nan bị kẹt.",
])
def test_no_borrowing_failure_from_someone_else_or_another_task(other):
    p = scene()
    p.source_screenplay.scenes[0].blocks[0].text = other + " Lan dừng tay."
    blocks, _, _ = deliver(p, [(1, "Lan", "Con luồn mãi không được.")])
    assert not spoken(blocks)


@pytest.mark.parametrize("gesture", ["Lan nhìn vào nan tre.", "Lan liếc nhìn nan tre.", "Lan nhìn lại nan tre."])
def test_one_look_at_same_object_but_keep_response_to_partner(gesture):
    actions = [END[0], END[1], END[1], END[2], END[3]]
    data = dict(approved_beats=timed_beats(actions, ["Lan", "Bà Tâm"], 140, False, True, "Lan chờ."),
                allowed_cast=["Lan", "Bà Tâm"], entry_state="Lan chờ.")
    extra = ["Lan nhìn nan tre.", gesture, "Lan nhìn Bà Tâm.", "Bà Tâm nhìn nan tre.", ""]
    assert performance_details(data, extra, []) == [
        "Lan nhìn nan tre. ", "", "Lan nhìn Bà Tâm. ", "Bà Tâm nhìn nan tre. ", "",
    ]
    assert [b["action"] for b in data["approved_beats"]] == actions


def test_no_added_gaze_when_it_is_already_in_the_approved_action():
    p = basket()
    p.source_screenplay.source_outline.scenes[1].action = "Lan nhìn nan tre. " + " ".join(END)
    texts, _ = develop(p, ["Lan nhìn vào nan tre.", "", "", "", ""])
    assert texts == ["Lan nhìn nan tre.", *END]


def test_answer_across_gesture_cannot_start_a_second_exchange():
    blocks, _, _ = deliver(scene(), [(1, *ASK), (2, *ANSWER), (2, "Lan", "Dạ.")])
    assert spoken(blocks) == [ASK, ANSWER]


def test_accepted_later_line_does_not_move_a_question_back_in_time():
    blocks, _, _ = deliver(scene(), [(2, "Lan", "Mẹ thấy sao?"), (1, *ASK), (2, *ANSWER)])
    assert spoken(blocks) == [("Lan", "Mẹ thấy sao?"), ANSWER]


@pytest.mark.parametrize("earlier,words", [
    ("Lan nhìn bà Tâm luồn nan tre. Nan bị kẹt.", "Con luồn mãi không được."),
    ("Lan luồn nan tre. Nan không bị kẹt.", "Con luồn mãi không được."),
    ("Lan luồn nan tre. Cửa bị kẹt.", "Con luồn mãi không được."),
    ("Lan luồn nan tre. Nan bị kẹt.", "Cái cửa này cứng quá nên con luồn mãi không được."),
    ("Lan luồn nan tre. Nan bị kẹt.", "Con luồn mãi không được. Con dừng nhé."),
])
def test_past_attempt_needs_its_own_evidence(earlier, words):
    p = scene()
    p.source_screenplay.scenes[0].blocks[0].text = earlier + " Lan dừng tay."
    blocks, _, _ = deliver(p, [(1, "Lan", words)])
    assert not spoken(blocks)


def test_keep_the_authored_second_try_after_one_sigh():
    actions = ["Lan thở dài và dùng tay kéo đầu khóa lần hai.", *END]
    data = dict(approved_beats=timed_beats(actions, ["Lan", "Bà Tâm"], 140, False, True, "Lan chờ."),
                allowed_cast=["Lan", "Bà Tâm"], entry_state="Lan chờ.")
    extra = ["Lan thở ra một hơi dài.", "", "Bà Tâm thở dài.", "", ""]
    assert performance_details(data, extra, []) == ["", "", "Bà Tâm thở dài. ", "", ""]
    assert data["approved_beats"][0]["action"] == actions[0]


def test_acknowledgment_cannot_hide_a_wrong_actor():
    for who in ("mẹ", "con"):
        answer = ("Bà Tâm", f"Ừ, {who} luồn nhé.")
        blocks, _, _ = deliver(scene(), [(1, *ASK), (2, *answer)])
        assert spoken(blocks) == ([ASK, answer] if who == "con" else [ASK])


def test_named_listener_and_family_address_are_the_same_person():
    prefix = ["", "Lan nhìn mẹ.", "Lan nhìn Bà Tâm.", "Bà Tâm nhìn Lan."]
    blocks, data, _ = deliver(scene(), [], prefix)
    assert data["speaker_addresses"]["Lan"] == "mẹ"
    assert blocks[1].text.startswith(prefix[1])
    assert blocks[2].text == END[2]
    assert blocks[3].text.startswith(prefix[3])


def test_sticking_does_not_mean_the_action_was_negated():
    p = scene()
    p.source_screenplay.scenes[0].blocks[0].text = (
        "Lan hít sâu rồi dùng tay luồn nan tre thêm lần nữa. Nan tre vẫn bị kẹt không di chuyển. Lan dừng tay.")
    line = ("Lan", "Cái nan này cứng quá nên con luồn hoài không được.")
    blocks, _, _ = deliver(p, [(1, *line)])
    assert spoken(blocks) == [line]
