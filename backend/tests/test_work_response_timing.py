"""Keep a response inside the task it refers to, before an existing outcome."""
from types import SimpleNamespace

import pytest

from app.application.shared_work import carry_support
from app.application.story_turns import PENDING
from test_simultaneous_support import AIM, FINISH, PREVIOUS, STITCH
from test_story_turn_guidance import BUTTON, PLACE, SEW, TEST, assembled


START = "Lan, 27 tuổi, đặt túi xuống. Cô kéo hai lần, khóa mắc vào mép vải rồi tay cô dừng lại."
PREP = "Cha của Lan là ông Thành ngồi xuống. Ông gỡ mép vải và chà nến lên răng khóa."
TOGETHER = PREP + " " + TEST
HOLD = "Lan đưa một ngón tay giữ nhẹ mép vải"
INTENT = "để ba kéo thử cho trượt qua chỗ mắc."
SHIRT = "Nam gấp áo. Nam vuốt vạt áo rồi thả tay."
BEAT = "Nam nhịp nhẹ ngón tay theo nhịp khâu của mẹ rồi giữ lấy phần mép áo cùng mẹ"
DEADLINE = "trước khi đặt hẳn tay xuống mặt bàn"
RESPONSE = f"{BEAT} {DEADLINE}."


@pytest.mark.parametrize("role", ["cha", "bố", "ba"])
@pytest.mark.parametrize("action", [HOLD, "Lan giữ mép vải", "Lan dùng hai tay giữ chặt mép vải"])
@pytest.mark.parametrize("name", ["Lan", "Minh Anh"])
def test_a_purpose_does_not_count_as_a_second_joint_test(role, action, name):
    def rename(line):
        return line.replace("Lan", name)
    turn = rename(f"{action} {INTENT.replace('ba', role)}")
    result = assembled(turn, rename(TOGETHER), rename(START))
    assert result == rename(f"{PREP} {action}. {TEST}")
    assert result.count("kéo thử") == 1


def test_same_response_with_a_different_parent_and_no_restated_result():
    middle = TOGETHER.replace("Cha của Lan là ông Thành", "Mẹ Lan là bà Hồng").replace("Ông", "Bà")
    middle = middle.replace("cha con", "mẹ con")
    response = "Lan đỡ mép vải"
    assert assembled(response + " để mẹ kéo thử.", middle, START) == middle.replace("Hai mẹ", response + ". Hai mẹ")


@pytest.mark.parametrize("change", [
    ("Lan", "Lệ"), ("Lan đưa", "Lan chưa đưa"), ("giữ nhẹ", "không giữ"),
    ("ba kéo", "mẹ kéo"), ("ba kéo", "ông Tú kéo"), ("ba kéo", "ba chưa kéo"),
    ("kéo thử", "kéo thử lần nữa"), ("trượt qua", "không trượt qua"),
    ("chỗ mắc", "chỗ khác"), ("mép vải", "mép khăn"), ("chỗ mắc", "chỗ mắc rồi Lan bỏ đi"),
])
def test_a_conflicting_goal_or_person_is_not_silently_erased(change):
    line = (HOLD + " " + INTENT).replace(*change)
    result = assembled(line, TOGETHER, START)
    assert PENDING in result and result.startswith(TOGETHER) and result.count("kéo thử") == 1


@pytest.mark.parametrize("ending", ["", " " + DEADLINE, " trước khi đặt tay xuống bàn"])
@pytest.mark.parametrize("part", ["mép áo", "vạt áo"])
@pytest.mark.parametrize("name", ["Nam", "Hà Vy"])
def test_hand_deadline_is_not_the_placement_of_a_garment(ending, part, name):
    turn = (BEAT + ending + ".").replace("mép áo", part).replace("Nam", name)
    result = assembled(turn, BUTTON.replace("Nam", name), SHIRT.replace("Nam", name))
    assert result == f"{SEW[:-1].replace('Nam', name)} trong lúc {turn} {PLACE}"
    assert result.count(PLACE) == 1


@pytest.mark.parametrize("change", [
    ("Nam", "Minh"), ("của mẹ", "của ba"), ("cùng mẹ", "cùng chị"),
    ("giữ lấy", "muốn giữ"), ("giữ lấy", "chưa giữ"), ("mép áo", "mép khăn"),
    ("tay xuống", "áo xuống"), ("mặt bàn", "mặt ghế"), ("trước khi", "sau khi"),
    ("nhịp nhẹ", "không nhịp"), ("rồi giữ", "rồi Nam bỏ đi và giữ"),
])
def test_unresolved_contribution_needs_a_decision(change):
    result = assembled(RESPONSE.replace(*change), BUTTON, SHIRT)
    assert PENDING in result and result.startswith(BUTTON)


def test_no_reconstruction_against_the_author_or_on_unrelated_material():
    assert PENDING in assembled(RESPONSE, BUTTON, SHIRT, extra=["Không giữ lấy phần mép áo."])
    assert PENDING in assembled(HOLD + " " + INTENT, TOGETHER, START, extra=["Không giữ nhẹ mép vải."])
    assert PENDING in assembled(RESPONSE, BUTTON.replace("khâu cúc", "chưa khâu cúc"), SHIRT)
    assert PENDING in assembled(RESPONSE, BUTTON.replace("khâu cúc", "xếp vải"), SHIRT)
    assert PENDING in assembled(RESPONSE, BUTTON, "Nam vuốt mép khăn.")
    assert PENDING in assembled(HOLD + " " + INTENT, TOGETHER, START.replace("mép vải", "mép lưới"))


def test_other_purposes_and_untimed_turns_are_left_to_the_existing_flow():
    for turn in ["Lan nhìn sang để biết cha đang làm gì.", "Lan đặt tay lên đùi để nghỉ."]:
        assert assembled(turn, TOGETHER, START) == TOGETHER + " " + turn
    assert "trong lúc" not in assembled(RESPONSE, BUTTON, SHIRT, timed=False)


def test_outline_can_restore_contact_only_at_the_real_stitch():
    scene = SimpleNamespace(action=f"{PREVIOUS} {STITCH} {FINISH}", characters="Nam, Bà Thu")
    middle = f"{SEW[:-1]} trong lúc {RESPONSE} {PLACE}"
    carry_support(scene, middle, "", [SHIRT, BUTTON])
    assert "trong lúc Nam giữ lấy phần mép áo." in scene.action
    assert scene.action.index("kim qua lại") < scene.action.index("Nam giữ") < scene.action.index("đặt")
    once = scene.action
    carry_support(scene, middle, "", [SHIRT, BUTTON])
    assert scene.action == once


@pytest.mark.parametrize("prefix", ["Nam ngồi im.", "Cậu đã giữ mép áo.", "Nam không đụng vào vạt áo."])
def test_carry_never_overwrites_an_existing_participant(prefix):
    original = f"{PREVIOUS} {prefix} {STITCH} {FINISH}"
    scene = SimpleNamespace(action=original, characters="Nam, Bà Thu")
    carry_support(scene, f"{SEW[:-1]} trong lúc {RESPONSE} {PLACE}", "", [SHIRT, BUTTON])
    assert scene.action == original


def test_handoff_uses_only_the_contact_for_a_matching_work_beat():
    middle = assembled(RESPONSE, BUTTON, SHIRT)
    original = f"{PREVIOUS} {STITCH} {FINISH}"
    scene = SimpleNamespace(action=original, characters="Nam, Bà Thu")
    carry_support(scene, middle, "", [SHIRT, BUTTON])
    assert scene.action == original.replace(STITCH, STITCH[:-1] + " trong lúc Nam giữ lấy phần mép áo.")
    assert "trước khi" not in scene.action


@pytest.mark.parametrize("extra", [
    "Không để Nam giữ lấy phần mép áo.", "Cấm Nam giữ lấy phần mép áo.",
    "Không thêm mẩu nến, tránh giữ lấy phần mép áo.",
])
def test_hand_off_does_not_bypass_an_explicit_veto(extra):
    middle = f"{SEW[:-1]} trong lúc {RESPONSE} {PLACE}"
    original = f"{PREVIOUS} {STITCH} {FINISH}"
    scene = SimpleNamespace(action=original, characters="Nam, Bà Thu")
    carry_support(scene, middle, "", [SHIRT, BUTTON, extra])
    assert scene.action == original


@pytest.mark.parametrize("veto", [
    "Không để Nam giữ mép áo.", "Nam không chạm vào áo.", "Nam không được chạm tay vào mép áo.",
    "Không cho Nam đụng vào áo.", "Cấm Nam giữ áo.", "Tránh để Nam chạm áo.",
])
def test_an_extra_modifier_does_not_hide_a_veto_on_the_same_part(veto):
    assert PENDING in assembled(RESPONSE, BUTTON, SHIRT, extra=[veto])
    assert PENDING in assembled("Nam giữ nhẹ mép áo.", BUTTON, SHIRT, extra=[veto])
    middle = f"{SEW[:-1]} trong lúc {RESPONSE} {PLACE}"
    original = f"{PREVIOUS} {STITCH} {FINISH}"
    scene = SimpleNamespace(action=original, characters="Nam, Bà Thu")
    carry_support(scene, middle, "", [SHIRT, BUTTON, veto])
    assert scene.action == original


@pytest.mark.parametrize("veto", ["Không để Lan chạm tay vào vải.", "Lan không giữ mép vải."])
def test_joint_goal_does_not_authorize_contact(veto):
    assert PENDING in assembled(HOLD + " " + INTENT, TOGETHER, START, extra=[veto])


@pytest.mark.parametrize("ok", [
    "Nam không chạm vào kim.", "Không cho bà giữ mép áo.", "Không để Nam chạm vào bàn.",
    "Bà không giữ áo.", "Nam không giữ áo sau khi mẹ đặt áo.", "Nam không đụng vào khăn.",
])
def test_a_veto_on_another_person_object_or_time_is_not_general(ok):
    assert PENDING not in assembled(RESPONSE, BUTTON, SHIRT, extra=[ok])


@pytest.mark.parametrize("veto", ["Không để Nam chạm vào áo.", "Cấm Nam đỡ vạt áo."])
def test_an_indirect_reference_to_the_material_still_counts_as_contact(veto):
    assert PENDING in assembled(AIM, BUTTON, SHIRT, extra=[veto])
