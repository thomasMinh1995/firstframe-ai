"""An offered line belongs to its speaker. A request is distinct from consent."""
import pytest

from app.application.screenplay_composition import SceneSourceConflict
from app.application.short_film_beats import direct_permission
from test_dialogue_before_action import CUT, ORDER, check, setup_scene
from test_scene_development import END
from test_scene_dialogue_timing import deliver, scene, spoken
from test_staging_scene_evidence import NOD

QUESTION = "Lan nhìn ông Hải và nói cô nhờ bố cho thu tiếng đàn."
TURNS = [(1, "Lan", "Mẹ để con tự làm được mà."), (1, "Bà Tâm", "Ừ, con.")]


def during(work, turns=TURNS, *limits):
    p = scene(*limits)
    p.source_screenplay.source_outline.scenes[-1].action = " ".join([END[0], work, *END[2:]])
    return deliver(p, turns, [""] * len(END))


@pytest.mark.parametrize("work", [
    "Bà Tâm cầm nan tre và sợi dây để so hai đầu.",
    "Bà Tâm giữ vành rổ để nhìn khe.",
    "Bà Tâm nhấc chiếc rổ để bà Tâm ngắm kỹ.",
    "Bà Tâm đỡ nan tre để khỏi cong.",
    "Bà Tâm giữ nan tre để con mèo khỏi nghịch.",
    "Bà Tâm đỡ chiếc rổ để Lan không bị đau tay.",
    "Bà Tâm giữ vành rổ để Lan khỏi lo.",
])
def test_individual_purpose_does_not_replace_the_other_speakers_line(work):
    blocks, data, _ = during(work)
    assert not data["cooperation"]
    assert spoken(blocks) == [turn[1:] for turn in TURNS]
    assert [b.text for b in blocks if b.kind == "action"] == [END[0], work, *END[2:]]
    assert blocks[1].speaker == "Lan" and blocks[-1].text == END[-1]


@pytest.mark.parametrize("subject", ["Lan", "con"])
def test_joint_work_still_identifies_the_contributor(subject):
    work = f"Bà Tâm giữ vành rổ để {subject} luồn nan."
    blocks, data, _ = during(work)
    assert data["cooperation"]["1"]["speaker"] == "Bà Tâm"
    assert spoken(blocks) == [("Bà Tâm", "Mẹ giữ vành rổ nhé.")]
    assert blocks[-1].text == END[-1]


def test_silence_still_overrides_optional_dialogue():
    blocks, _, _ = during("Bà Tâm cầm nan tre để so hai đầu.", TURNS, "Cảnh hai im lặng, không thoại.")
    assert not spoken(blocks) and blocks[-1].text == END[-1]


@pytest.mark.parametrize("line", [
    QUESTION,
    "Lan quay sang ông Hải rồi nói rằng cô nhờ bố cho con ghi âm tiếng đàn.",
    "Lan nhìn lên ông Hải và nói cô nhờ bố cho thu lại một tiếng đàn hồi ông còn trẻ.",
])
def test_explicit_report_of_request_is_neither_an_intention_nor_permission(line):
    assert not check(line)
    assert "Cảnh 1" in (check(f"{line} {NOD}") or "")
    assert "Cảnh 2" in (check(line, ORDER.replace(NOD, "")) or "")


@pytest.mark.parametrize("bad", [
    "Lan nhìn ông Hải và nói cô muốn thu tiếng đàn.",
    "Lan nhìn ông Hải và nói cô chưa nhờ bố cho thu tiếng đàn.",
    "Lan nhìn ông Hải và nói cô sẽ nhờ bố cho thu tiếng đàn.",
    "Lan nhìn ông Hải và nói em gái nhờ bố cho thu tiếng đàn.",
    "Lan nhìn ông Hải và nói cô đã nhờ bố cho thu tiếng đàn.",
    "Lan định nhìn ông Hải và nói cô nhờ bố cho thu tiếng đàn.",
    "Lan nhìn ông Vinh và nói cô nhờ bố cho thu tiếng đàn.",
    "Lan nhìn ông Hải và nói cô nhờ mẹ cho thu tiếng đàn.",
    "Ông Hải nhìn Lan và nói ông nhờ bố cho thu tiếng đàn.",
    "Lan nhìn ông Hải và nói cô nhờ bố cho thu tiếng sáo.",
    "Lan nhìn ông Hải và nói cô nhờ bố cho thu tiếng đàn rồi ra về.",
    "Lan nhìn ông Hải và nói cô nhờ bố cho thu tiếng đàn và bố đồng ý.",
    "Lan nhìn ông Hải và nói cô nhờ bố cho thu tiếng đàn hôm qua.",
    "Lan nhìn ông Hải và nói cô nhờ bố cho thu tiếng đàn nhưng bố từ chối.",
    "Lan nhìn ông Hải và nói cô nhờ bố cho thu tiếng đàn nếu bố còn rảnh.",
    "Lan nhìn ông Hải và nói cô nhờ bố cho thu tiếng đàn nhé.",
])
def test_wrong_person_work_or_extra_event_cannot_supply_evidence(bad):
    assert "Cảnh 1" in (check(bad, target=1) or "")


def test_missing_parent_or_third_person_is_ambiguous():
    for cast in [["Lan"], ["Lan", "Bà Tâm"], ["Lan", "Ông Hải", "Mai"]]:
        assert direct_permission(QUESTION, cast) is None


@pytest.mark.parametrize("reported,words", [
    ("cô nhờ mẹ cho xem tấm ảnh lúc bà mới học đan.", "Mẹ cho con xem tấm ảnh lúc mẹ mới học đan được không?"),
    ("cô nhờ mẹ cho mượn khung.", "Mẹ cho con mượn khung được không?"),
    ("cô nhờ mẹ cho con xem khung hồi bà còn trẻ.", "Mẹ cho con xem khung hồi mẹ còn trẻ được không?"),
])
def test_gaze_then_one_request_with_the_right_person_and_no_automatic_consent(reported, words):
    line = f"Lan nhìn bà Tâm và nói {reported}"
    p, _ = setup_scene(line, limit="")
    blocks, _, _ = deliver(p, [(1, "Bà Tâm", "Được.")], [""] * 3)
    assert spoken(blocks) == [("Lan", words)]
    assert blocks[1].text == "Lan nhìn bà Tâm." and blocks[2].speaker == "Lan"
    assert blocks[-1].text == CUT
    quiet, _ = setup_scene(line, limit="Không có lời thoại.")
    with pytest.raises(SceneSourceConflict):
        deliver(quiet, [], [""] * 3)


def test_one_slot_per_action_can_hold_a_sequence_of_short_gestures():
    work = "Bà Tâm cầm nan tre để xem vết gấp."
    p, _ = setup_scene(work, limit="")
    beat = "Lan nhìn bà Tâm. Bà Tâm liếc xuống nan tre."
    blocks, data, request = deliver(p, [], ["", beat, ""])
    assert data["approved_beats"][1]["reaction_slots"] >= 2
    assert blocks[1].text == f"{beat} {work}"
    assert blocks[-1].text == CUT
    schema = request.response_model.model_json_schema()["properties"]["lead_ins"]
    assert "reaction_slots" in schema["description"]
    assert "cùng một chuỗi" in request.instructions
