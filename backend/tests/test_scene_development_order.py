"""Cause before observation, with time for both actors and no padding after the cut."""
from types import SimpleNamespace

import pytest

from app.application.scene_development import performance_details, timed_beats
from app.application.scene_dialogue import quiet_scene
from app.application.screenplay_writing import write_scene
from app.application.short_film_beats import ONLY_DIALOGUE
from test_performable_scene_time import ScenePerformance
from test_scene_dialogue_timing import scene, spoken


THREAD = "Bà cầm cây kim khâu và xỏ chỉ qua lỗ kim."
WORK = "Bà luồn mũi kim qua lại xuyên qua vạt áo và lỗ chiếc cúc áo."
KNOT = "Bà thắt nút sợi chỉ."
PRAISE = "Đường kim của mẹ vẫn khéo như mọi khi."
CUT = "Con có mang áo này theo không?"


def sew(turns=(), action=WORK, leads=None, silence=False):
    p = scene(*(["Cảnh hai im lặng."] if silence else []))
    source = p.source_screenplay.source_outline
    source.source.context.idea = "Lan cùng mẹ là bà Tâm sửa áo."
    steps = ["Bà Tâm đến cạnh Lan.", THREAD, action, KNOT, "Bà Tâm buông tay."]
    if not silence:
        source.source.context.constraints[2] = f'Bà Tâm hỏi “{CUT}”. Cắt ngay sau câu này, Lan chưa trả lời.'
        steps.append(f'Bà Tâm hỏi: “{CUT}”.')
    source.scenes[-1].action = " ".join(steps)
    provider = ScenePerformance(leads, turns)
    result = write_scene(p, provider)
    assert len(provider.calls) == 1 and result.parameters["request_bytes"] <= 12000
    blocks = result.scene.blocks
    if not silence:
        assert spoken(blocks)[-1] == ("Bà Tâm", CUT) and blocks[-1].text == CUT
    return blocks


@pytest.mark.parametrize("work", [
    WORK, "Bà Tâm khâu cúc áo.", "Bà khâu lại chiếc cúc áo trong lúc Lan đỡ vạt áo.",
    "Bà đưa mũi kim xuyên qua lớp vải.", "Bà may một đường trên vạt áo.",
])
def test_response_to_visible_work_in_only_the_next_optional_slot(work):
    reply = "Để mẹ thắt nút cho kỹ."
    blocks = sew([(2, "Lan", PRAISE), (3, "Bà Tâm", reply)], work)
    assert [b.text for b in blocks][1:6] == [THREAD, work, PRAISE, reply, KNOT]


@pytest.mark.parametrize("work", [
    "Bà Tâm nhìn cây kim khâu.", "Bà Tâm chưa khâu cúc áo.", "Bà định khâu cúc áo.",
    "Lan khâu chiếc cúc áo.", "Bà Tâm xỏ sợi chỉ qua lỗ kim.", "Bà Tâm nhờ Lan khâu áo.",
    "Bà Tâm chờ Lan khâu cúc áo.", "Bà Tâm ngồi xuống.", "Bà Tâm nhìn đường may cũ.",
])
def test_threading_intent_other_worker_and_mention_are_not_stitching(work):
    assert spoken(sew([(2, "Lan", PRAISE)], work)) == [("Bà Tâm", CUT)]


@pytest.mark.parametrize("slot,line,after", [
    (3, PRAISE, WORK), (2, "Mẹ có mỏi mắt không?", THREAD),
    (2, "Ngày trước đường kim của mẹ đều hơn.", THREAD),
    (3, "Nút thắt của mẹ chặt thật.", KNOT),
    (3, "Để mẹ thắt nút cho kỹ.", WORK),
])
def test_already_ordered_questions_memories_and_offers(slot, line, after):
    speaker = "Bà Tâm" if line.startswith("Để") else "Lan"
    texts = [b.text for b in sew([(slot, speaker, line)])]
    assert texts[texts.index(line) - 1] == after


def test_never_move_past_another_turn_or_across_two_beats():
    own = ("Bà Tâm", "Con đi sớm à?")
    assert spoken(sew([(2, "Lan", PRAISE), (2, *own)])) == [own, ("Bà Tâm", CUT)]
    assert spoken(sew([(1, "Lan", PRAISE)])) == [("Bà Tâm", CUT)]
    assert not spoken(sew([(2, "Lan", PRAISE)], silence=True))


@pytest.mark.parametrize("lead", [
    "Bà Tâm dõi theo mũi kim đâm qua vạt áo.", "Lan nhìn mũi kim xuyên qua vải.",
    "Bà Tâm nhìn đường kim đều tăm tắp.", "Lan dõi theo nút thắt chặt dần.",
    "Lan nhìn mũi kim đâm xuống.", "Lan nhìn chiếc cúc nằm trên mặt bàn ăn.",
])
def test_no_action_or_new_result_before_its_source(lead):
    assert [b.text for b in sew(leads={3: lead})][2] == WORK


def perform(lines, first="An giữ mép vải trên mặt bàn ăn.", location=""):
    beats = timed_beats([first, "Bà Hà xỏ chỉ.", "An thả tay."], ["An", "Bà Hà"], 66,
                        True, False, "", ["An", "Bà Hà"])
    data = dict(approved_beats=beats, entry_state="", allowed_cast=["An", "Bà Hà"], location=location)
    return performance_details(data, ["", lines, ""], [CUT])[1].strip()


@pytest.mark.parametrize("pose", [
    "An hạ thấp vai xuống sát mặt bàn.", "An hạ thấp cổ tay xuống sát mặt bàn.",
    "An nhổm người sát hơn về phía trước.", "Bà Hà khẽ nhổm người về phía trước.",
    "An xoay nhẹ cổ tay để thay đổi điểm tì của ngón cái.", "Bà Hà nhìn sang An.",
])
def test_supported_pose_uses_existing_surface_or_the_actors_own_grip(pose):
    assert perform(pose) == pose


def test_existing_location_and_repeated_motion():
    first = "An co các ngón tay."
    line = "Bà Hà hạ thấp vai xuống sát mặt bàn."
    assert perform(line, first, "Bàn ăn nhà Hà") == line
    assert perform(line, first) == ""
    assert perform(line, "An nhìn bàn tay mình.") == ""
    start = "An xoay nhẹ cổ tay."
    assert perform(start + " An xoay cổ tay. An khẽ xoay cổ tay.") == start
    assert perform(line + " Bà Hà hạ thấp vai.") == line
    assert perform("An hạ thấp vai. Bà Hà hạ thấp vai.") == "An hạ thấp vai. Bà Hà hạ thấp vai."


@pytest.mark.parametrize("invalid", [
    "An hạ thấp vai xuống sát mặt bàn rồi lấy kéo.", "An hạ thấp vai xuống sát mặt ghế.",
    "An nhổm người sát hơn về phía trước để lấy áo.", "An xoay nhẹ cổ tay để đẩy vải.",
    "Bà Hà xoay nhẹ cổ tay để thay đổi điểm tì của ngón cái.", "An hạ thấp cổ tay bà Hà.",
    "An thả tay.", "An hạ thấp vai, nhìn chiếc đồng hồ.", "Hà nhổm người sát hơn về phía trước.",
])
def test_no_new_event_actor_or_prop(invalid):
    assert not perform(invalid)


@pytest.mark.parametrize("phrase", [
    "Mũi khâu của mẹ thật đều.", "Đường may của mẹ đẹp đấy.", "Đường kim này đều quá.",
])
def test_a_noun_is_not_an_offer_to_sew_again(phrase):
    blocks = sew([(2, "Lan", phrase)])
    assert [b.text for b in blocks][2:4] == [WORK, phrase]


@pytest.mark.parametrize("phrase", [
    "Đường kim của con đẹp thật.", "Đường kim của ba vẫn đều quá.",
])
def test_result_has_to_belong_to_the_named_worker(phrase):
    assert spoken(sew([(2, "Lan", phrase)])) == [("Bà Tâm", CUT)]


def test_do_not_displace_an_existing_exchange():
    first, next_line = ("Lan", "Tối nay mẹ ngủ sớm nhé."), ("Bà Tâm", "Ừ.")
    assert spoken(sew([(2, "Lan", PRAISE), (3, *first), (3, *next_line)])) == [first, next_line, ("Bà Tâm", CUT)]
    assert spoken(sew([(2, "Lan", PRAISE), (3, *first)])) == [first, ("Bà Tâm", CUT)]


@pytest.mark.parametrize("action", [
    "Bà khâu áo không được.", "Bà may mắn thấy lỗ kim.", "Bà thắt nút.",
    "Bà đâm kim qua lỗ kim.", "Bà nhìn Lan luồn kim qua vạt áo.",
])
def test_no_failed_or_unrelated_work(action):
    assert spoken(sew([(2, "Lan", PRAISE)], action)) == [("Bà Tâm", CUT)]


def test_retained_response_requires_the_other_person_to_do_the_work_first():
    line = "Lan nhìn động tác luồn kim của mẹ rồi khẽ cử động ngón tay."
    blocks = sew(leads={3: line, 4: line})
    assert [b.text for b in blocks][2:4] == [WORK, line + " " + KNOT]


@pytest.mark.parametrize("action, line", [
    (WORK, "Lan nhìn động tác xỏ chỉ của mẹ."),
    (WORK, "Lan nhìn động tác luồn kim của ba."),
    (WORK, "Lan nhìn động tác luồn kim của mẹ rồi đưa tay giữ áo."),
    (WORK, "Lan nhìn động tác luồn kim của mẹ rồi khẽ cử động ngón tay của mẹ."),
    (WORK, "Bà Tâm nhìn động tác luồn kim của con."),
    ("Lan luồn kim qua áo.", "Lan nhìn động tác luồn kim của mẹ."),
    ("Bà chưa luồn kim qua áo.", "Lan nhìn động tác luồn kim của mẹ."),
    ("Bà đâm kim qua vạt áo.", "Lan nhìn động tác luồn kim của mẹ."),
])
def test_no_remembered_movement_wrong_actor_or_added_contact(action, line):
    assert [b.text for b in sew(action=action, leads={4: line})][3] == KNOT


@pytest.mark.parametrize("first", [
    "An giữ mép vải rồi buông tay.", "An giữ im lặng.", "An chưa giữ vạt áo.",
    "An giữ khoảng cách.", "Bà Hà giữ vạt áo.", "An ăn trên mặt bàn ăn.",
])
def test_finger_pressure_requires_a_real_grip(first):
    assert not perform("An xoay cổ tay để đổi điểm tì của ngón trỏ.", first)


@pytest.mark.parametrize("positions,required,coordination", [
    ([1, 2], [], {}), ([1, 2, 4], [], {}), ([1, 2, 3], [2], {}), ([2, 3], [3], {}),
    ([2, 3], [], {"2": {}}), ([2, 3], [], {"3": {}}),
])
def test_no_move_into_a_cut_recording_or_coordination(positions, required, coordination):
    from app.application.scene_dialogue import observation_slot

    turn = {"speaker": "Lan", "text": PRAISE}
    source = dict(approved_beats=[{"action": text} for text in ["Bà Tâm ngồi.", THREAD, WORK, KNOT]],
                  allowed_cast=["Bà Tâm", "Lan"], speaker_self_references={"Bà Tâm": "mẹ", "Lan": "con"},
                  dialogue_after_action=positions, required_coordination_after_action=required,
                  cooperation=coordination)
    assert observation_slot(turn, 2, source, [SimpleNamespace(after_action=2, **turn)]) is None


@pytest.mark.parametrize("text, silent", [
    ("Cảnh hai im lặng.", True), ("Cảnh 2: im lặng.", True), ("Cảnh một im lặng.", False),
    ("Cảnh hai im lặng lúc đầu.", False), ("Cảnh hai có thể im lặng.", False),
    ("Cảnh hai Lan im lặng.", False), ("Mẹ nhắc cảnh hai im lặng.", False),
])
def test_silence_is_an_explicit_whole_scene_rule(text, silent):
    assert quiet_scene([text], 1, ONLY_DIALOGUE) is silent
