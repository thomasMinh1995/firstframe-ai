import pytest

from app.application.scene_development import performance_details, scene_pacing, timed_beats
from app.application.outline_cuts import outline_cut_problem
from test_scene_development import BEFORE, END, basket, develop
from test_staging_scene_evidence import scene, source


@pytest.mark.parametrize("seconds", [44, 60, 75, 90, 151, 210])
def test_resistance_gets_a_result_not_a_second_attempt_or_a_long_freeze(seconds):
    actions = ["Lan trải nan tre.", "Lan luồn nan.", "Nan bị kẹt.",
               "Lan đổi góc rồi thử lại.", "Nan vẫn mắc vào khe.", "Lan dừng tay."]
    beats = timed_beats(actions, ["Lan"], seconds, True, False, "")
    pace = scene_pacing(seconds)
    assert [b["action"] for b in beats] == actions
    assert beats[0]["seconds"] == pace["setup_seconds"]
    assert beats[-1]["seconds"] == pace["cut_seconds"]
    assert sum(b["seconds"] for b in beats[1:-1]) == pace["development_seconds"]
    for i in (2, 4):
        assert 0 < beats[i]["seconds"] <= 3 and not beats[i]["reaction_slots"]
        assert beats[i-1]["seconds"] > beats[i]["seconds"]
        assert 0 < beats[i-1]["reaction_slots"] <= 4


@pytest.mark.parametrize("seconds", [4, 11, 12, 13, 150])
def test_no_spare_middle_action_means_no_seconds_lost_or_moved_to_cut(seconds):
    actions = ["Lan thử.", "Nan bị kẹt.", "Lan dừng tay."]
    beats = timed_beats(actions, ["Lan"], seconds, True, False, "")
    assert sum(b["seconds"] for b in beats) == seconds
    assert all(b["seconds"] > 0 for b in beats)
    assert beats[1]["reaction_slots"] == 0
    if seconds >= 12:
        assert beats[-1]["seconds"] == scene_pacing(seconds)["cut_seconds"]


@pytest.mark.parametrize("response", [
    "Lan cúi người nhìn kỹ nan tre.",
    "Lan nghiêng người nhìn đầu nan tre.",
    "Lan dõi theo cử chỉ của bà Tâm.",
])
def test_body_work_is_visible_without_a_new_person_or_a_line(response):
    texts, data = develop(basket(), ["", "", response, ""])
    assert texts == [*END[:2], response + " " + END[2], END[-1]]
    assert "dialogue_after_action" not in data


def zipper_details(line, known="Lan dừng tay bên đầu kéo khóa va-li."):
    actions = ["Bà Tâm đến cạnh Lan.", "Bà Tâm quan sát đường may.", "Lan ngẩng lên."]
    cast = ["Lan", "Bà Tâm"]
    data = dict(allowed_cast=cast, entry_state=known, speaker_addresses={"Lan": "mẹ", "Bà Tâm": "con"},
                approved_beats=timed_beats(actions, cast, 75, False, True, known))
    return performance_details(data, ["", line, ""], [])


@pytest.mark.parametrize("line", [
    "Lan nhìn xuống đầu kéo khóa va-li.",
    "Lan nhìn cử chỉ của mẹ.",
    "Lan nhìn theo ngón tay của mẹ.",
])
def test_retain_observation_of_a_present_prop_or_partner(line):
    assert zipper_details(line) == ["", line + " ", ""]


@pytest.mark.parametrize("line", [
    "Lan cúi đầu kéo khóa va-li.", "Lan cúi người kéo khóa.",
    "Lan nhìn người khâu áo.", "Lan cúi người nhìn người lạ.",
    "Lan cúi người nhìn chiếc bàn.", "Lan nhìn cử chỉ của ba.",
    "Lan nhìn cử chỉ của mẹ rồi cầm lấy va-li.",
    "Lan nhìn xuống đầu kéo khóa rồi kéo mạnh.",
    "Lan nhìn xuống đầu kéo khóa và giật thêm một lần.",
    "Lan nhìn xuống đầu kéo khóa, giật mạnh tay.",
    "Lan nhìn xuống đầu kéo khóa khi bà Tâm gỡ vải.",
    "Lan nhìn xuống đầu kéo khóa rồi dừng tay.",
    "Lan nhìn cử chỉ của mẹ chồng.",
])
def test_never_turn_an_observation_into_an_event_or_a_new_character(line):
    assert zipper_details(line) == ["", "", ""]


def test_same_type_of_detail_cannot_introduce_an_unseen_object():
    assert zipper_details("Lan nhìn xuống đầu kéo khóa.", "Lan nhìn nan tre.") == ["", "", ""]


def test_respond_to_the_previous_action_before_a_quiet_cut():
    texts, _ = develop(basket(), [*BEFORE[:3], "Bà Tâm thở dài. Bà Tâm cúi người nhìn tay Lan."])
    assert texts[-1] == "Bà Tâm cúi người nhìn tay Lan. " + END[-1]


@pytest.mark.parametrize("wrong", [
    "Lan kéo cạnh nắp va-li lần thứ nhất nhưng cái khóa vướng vào mép vải.",
    "Lan dùng tay phải kéo mạnh cả chiếc va li về phía mình.",
    "Lan giật quai túi.", "Lan kéo cái nắp của chiếc vali.", "Cô kéo thân ba lô.",
    "Lan kéo một bên mép vải.", "Lan kéo khóa rồi kéo nắp va-li.",
])
def test_two_pulls_must_not_validate_displacing_a_container_or_its_lid(wrong):
    ctx = source("Lan kéo hai lần, khóa mắc vào mép vải. Cảnh một dừng khi Lan dừng tay.")
    more = "" if "rồi" in wrong else " Lan kéo lần thứ hai và khóa vẫn mắc."
    error = outline_cut_problem(ctx, [scene(wrong + more + " Lan dừng tay.")])
    assert error and "Cảnh 1" in error and "khóa" in error


@pytest.mark.parametrize("first", [
    "Lan kéo đầu khóa của chiếc va-li.", "Lan kéo khóa dọc mép nắp va-li.",
    "Lan dùng tay trái kéo con trượt trên nắp túi.", "Lan ghì nắp va-li rồi kéo thanh trượt.",
    "Lan nhìn chiếc túi rồi kéo.", "Lan kéo tay nắm khóa của túi.",
    "Lan dùng tay phải kéo dây kéo của ba lô.", "Lan kéo khóa rồi nhìn nắp túi.",
])
def test_a_container_in_the_same_sentence_is_not_evidence_of_a_wrong_pull(first):
    ctx = source("Lan kéo hai lần, khóa mắc vào mép vải. Cảnh một dừng khi Lan dừng tay.")
    assert outline_cut_problem(ctx, [scene(first + " Lan kéo thêm lần nữa. Lan dừng tay.")]) is None


def test_a_different_brief_can_require_moving_the_whole_container():
    ctx = source("Lan kéo hai lần để đưa va-li khỏi gầm bàn. Cảnh một dừng khi Lan dừng tay.")
    assert outline_cut_problem(ctx, [scene("Lan kéo chiếc va-li hai lần. Lan dừng tay.")]) is None


@pytest.mark.parametrize("action", [
    "Lan đổi góc cổ tay.", "Lan nới lực ở đầu ngón tay.", "Lan đổi thế tay trên nan tre.",
])
def test_the_person_already_holding_a_prop_can_adjust_their_own_grip(action):
    actions = ["Lan giữ nan tre.", "Lan luồn nan tre qua khe.", "Lan dừng tay."]
    data = dict(allowed_cast=["Lan"], entry_state="",
                approved_beats=timed_beats(actions, ["Lan"], 60, True, False, ""))
    assert performance_details(data, ["", action, ""], []) == ["", action + " ", ""]


@pytest.mark.parametrize("line", [
    "Lan đổi thế tay trên nắp hộp.", "Lan đổi góc cổ tay rồi kéo thêm lần nữa.",
    "Lan nới lực ở đầu ngón tay bà Tâm.", "Lan đổi góc cổ tay.", "Lan đổi thế tay trên nan tre.",
])
def test_no_previous_grip_no_change_in_grip(line):
    # Only the mother holds the material. Do not have Lan help before the agreed action.
    blocks, _ = develop(basket(), ["", "", line, ""])
    assert blocks == END


@pytest.mark.parametrize("prior", [
    "Lan giữ im lặng.", "Lan giữ khoảng cách.", "Lan giữ bình tĩnh.", "Lan giữ lời hứa.",
    "Lan giữ nan tre rồi thả tay.", "Lan nhìn nan tre.", "Bà Tâm cầm nan tre.",
    "Lan giữ nan tre một lúc nhưng đã buông.", "Lan giữ đúng lời hẹn.",
])
def test_grip_needs_ongoing_physical_contact(prior):
    actions = [prior, "Lan nhìn khe.", "Lan dừng tay."]
    data = dict(allowed_cast=["Lan"], entry_state="",
                approved_beats=timed_beats(actions, ["Lan"], 60, True, False, ""))
    assert performance_details(data, ["", "Lan đổi góc cổ tay.", ""], []) == ["", "", ""]


@pytest.mark.parametrize("original", [
    "Lan kéo hai lần, khóa mắc vào mép vải.",
    "Lan dùng tay phải kéo hai lần, khóa kéo bị kẹt.",
    "Lan kéo con trượt hai lần, vải đang vướng.",
    "Lan giật thanh trượt 2 lần để kéo khóa.",
])
def test_working_part_can_be_explicit_or_grounded_in_the_result(original):
    ctx = source(original + " Cảnh một dừng khi Lan dừng tay.")
    assert outline_cut_problem(ctx, [scene("Lan kéo va-li hai lần. Lan dừng tay.")])


@pytest.mark.parametrize("line", [
    "Lan kéo hai lần, khóa cửa vẫn kẹt.",
    "Lan kéo hai lần để đưa va-li đi. Bà đẩy chốt, khóa bị kẹt.",
    "Lan kéo hai lần, khóa mắc vào mép vải. Lan kéo quai túi để tránh dây khóa.",
])
def test_do_not_infer_a_zipper_action_over_a_different_explicit_request(line):
    ctx = source(line + " Cảnh một dừng khi Lan dừng tay.")
    assert outline_cut_problem(ctx, [scene("Lan kéo quai túi hai lần. Lan dừng tay.")]) is None


def test_duration_guidance_is_specific_to_timed_drafts_without_repeating_the_brief():
    from app.application.draft_workflow import scene_request
    timed = scene_request(source("Phim gia đình 3 phút. Lan đang đan một chiếc rổ."))
    assert "working part" in timed and "position" in timed and "Lan" not in timed
    assert "working part" not in scene_request(source("Lan đang đan một chiếc rổ."))


@pytest.mark.parametrize("pull", [
    "Lan kéo một lần.", "Lan dùng tay kéo ba lần.", "Bà Tâm kéo khóa hai lần.", "Lan định kéo hai lần.",
])
def test_naming_the_working_part_must_not_weaken_the_authors_attempt_count(pull):
    ctx = source("Lan kéo con trượt hai lần. Cảnh một dừng khi Lan dừng tay.")
    assert outline_cut_problem(ctx, [scene(pull + " Lan dừng tay.")])


def test_repair_feedback_identifies_both_an_early_cut_and_the_wrong_part():
    ctx = source("Lan kéo hai lần, khóa mắc vào vải. Cảnh một dừng khi Lan dừng tay.")
    draft = scene("Lan kéo cạnh nắp va-li lần đầu. Lan dừng tay rồi kéo lần thứ hai.")
    issue = outline_cut_problem(ctx, [draft])
    assert "câu 2" in issue and "con trượt" in issue


def test_a_character_working_on_an_obstruction_still_needs_time_to_do_it():
    actions = ["Lan ngồi xuống.", "Lan điều chỉnh tư thế.", "Lan gỡ nan tre bị mắc.", "Lan dừng tay."]
    beats = timed_beats(actions, ["Lan"], 80, True, False, "")
    assert abs(beats[1]["seconds"] - beats[2]["seconds"]) <= 1
    assert beats[2]["reaction_slots"] > 0


def test_do_not_take_a_quoted_instruction_for_an_explicit_exception():
    ctx = source('Lan kéo hai lần, khóa mắc vào vải. Bà nói “Lan kéo cái túi”. Cảnh một dừng khi Lan dừng tay.')
    assert outline_cut_problem(ctx, [scene("Lan kéo nắp túi hai lần. Lan dừng tay.")])


@pytest.mark.parametrize("focus", ["đồng hồ", "điện thoại", "một người lạ", "đầu chiếc kéo bằng sắt"])
def test_leaning_cannot_introduce_an_unsupported_target(focus):
    assert zipper_details(f"Lan cúi người nhìn {focus}.") == ["", "", ""]


def test_silent_chain_preserves_attempt_result_change_of_grip_and_cut_in_order():
    p = basket(0)
    actions = ["Lan cầm nan tre.", "Lan thử luồn nan.", "Nan bị kẹt.", "Lan giữ nan tre.",
               "Lan thử lại ở góc khác.", "Nan vẫn mắc.", "Lan dừng tay."]
    p.source_screenplay.source_outline.scenes[0].action = " ".join(actions)
    lead = ["", "", "Lan thở dài.", "Lan cúi người nhìn kỹ nan tre.",
            "Lan đổi góc cổ tay.", "Lan chớp mắt.", ""]
    texts, _ = develop(p, lead)
    assert texts == [*actions[:3], lead[3] + " " + actions[3], lead[4] + " " + actions[4], *actions[5:]]
