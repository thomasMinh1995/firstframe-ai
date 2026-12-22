"""Keep a grip within the action it supports and preserve both scene cuts."""
from types import SimpleNamespace

import pytest

from app.application.scene_development import PERFORMANCE, _safe_reaction
from app.application.shared_work import carry_support
from app.application.story_turns import PENDING
from test_story_turn_guidance import BUTTON, PLACE, SEW, TEST, assembled

OPENING = ("Nam xếp áo sơ mi lên bàn ăn. Nam vuốt vạt áo, thấy chiếc cúc lung lay. "
           "Nam giữ cúc rồi thả tay.")
HOLD = "Nam cầm lấy vạt áo và giữ nhẹ cạnh chiếc cúc."
THREAD = "Bà cầm ống chỉ và kéo sợi chỉ qua lỗ kim."
AGAIN = "Bà xỏ chỉ qua cây kim khâu."
ARRANGE = "Bà đặt chiếc áo sơ mi lên mặt bàn ăn."
SEAM = "Bà Thu cầm kim khâu và đâm qua vạt áo để khâu cúc lại."
WORK = f"{SEW[:-1]} trong lúc {HOLD} {PLACE}"
END = 'Bà Thu hỏi: “Mai đi à?”.'
READY = "Nam đặt chiếc áo sơ mi lên mặt bàn ăn. Nam vuốt vạt áo rồi thả tay."
PREP = "Bà Thu ngồi cạnh bàn ăn."
KNOT = "Bà thắt nút và cắt chỉ."


@pytest.mark.parametrize("lead", ["cầm lấy", "giữ", "đỡ", "nắm nhẹ"])
@pytest.mark.parametrize("contact", ["giữ nhẹ cạnh chiếc cúc", "giữ sát cúc", "giữ bên cúc áo"])
def test_one_continuous_grip_while_stitching(lead, contact):
    turn = f"Nam {lead} vạt áo và {contact}."
    result = assembled(turn, BUTTON, OPENING)
    assert result == f"{SEW[:-1]} trong lúc {turn} {PLACE}"


@pytest.mark.parametrize("veto", [
    "Cấm Nam giữ áo.", "Nam không được chạm vào áo.", "Tránh để Nam cầm vạt áo.",
    "Không cho Nam giữ vạt áo.", "Không để Nam đụng tay vào áo.",
    "Nam không được giữ áo.", "Không để Nam cầm áo.",
])
def test_either_contact_must_respect_the_author(veto):
    assert PENDING in assembled(HOLD, BUTTON, OPENING, extra=[veto])
    assert stage(SEAM, PLACE, extra=[veto]) == f"{SEAM} {PLACE} {END}"


@pytest.mark.parametrize("turn,work,first", [
    (HOLD.replace("Nam", "Minh"), BUTTON, OPENING),
    (HOLD.replace("vạt áo", "vạt váy"), BUTTON, OPENING),
    (HOLD.replace("chiếc cúc", "cúc váy"), BUTTON, OPENING),
    (HOLD, BUTTON, OPENING.replace("vạt áo", "tay áo")),
    (HOLD, BUTTON.replace("Bà đặt", "Nam đặt"), OPENING),
    (HOLD, BUTTON.replace("Bà đặt", "Bà Hoa đặt"), OPENING),
    (HOLD, BUTTON.replace("Bà đặt", "Bà chưa đặt"), OPENING),
    (HOLD, "Bà khâu cúc lần đầu. " + BUTTON, OPENING),
    (HOLD, BUTTON, OPENING.replace("cúc", "khóa")),
    (HOLD, BUTTON.replace("khâu", "chưa khâu"), OPENING),
    (HOLD, BUTTON.replace("khâu", "định khâu"), OPENING),
    (HOLD, BUTTON.replace("khâu cúc", "vá tay áo"), OPENING),
    (HOLD, BUTTON.replace("chiếc áo", "chiếc quần"), OPENING),
    (HOLD, BUTTON.replace("Mẹ Nam là bà Thu", "Người hàng xóm"), OPENING),
    (HOLD, BUTTON.replace("khâu cúc", "khâu cúc váy"), OPENING),
    (HOLD, BUTTON.replace("khâu cúc", "khâu cúc rồi khâu cúc"), OPENING),
    (HOLD, BUTTON + " Bà ngồi xuống.", OPENING),
    ("Nam thả vạt áo rồi cầm chiếc cúc.", BUTTON, OPENING),
    ("Nam cầm vạt áo và giữ cạnh cúc sau khi mẹ đặt áo.", BUTTON, OPENING),
    ("Nam cầm vạt áo rồi giữ cạnh cúc.", BUTTON, OPENING),
    ("Nam cầm vạt áo và mẹ giữ cạnh cúc.", BUTTON, OPENING),
])
def test_no_temporal_inference_with_unknown_actor_object_or_order(turn, work, first):
    assert " trong lúc " not in assembled(turn, work, first)


def test_untimed_work_keeps_its_existing_contract():
    assert " trong lúc " not in assembled(HOLD, BUTTON, OPENING, timed=False)


def stage(*lines, extra=(), source=WORK, first=None, names="Bà Thu, Nam"):
    scene = SimpleNamespace(action=" ".join((*lines, END)), characters=names, location="Bàn ăn")
    context = {} if first is None else dict(previous=SimpleNamespace(
        action=first, characters="Nam", location=scene.location))
    carry_support(scene, source, "Mai đi à?", [OPENING, BUTTON, *extra], **context)
    return scene.action


@pytest.mark.parametrize("seam", [SEAM, "Bà khâu cúc lại.", "Bà Thu khâu chiếc cúc áo."])
def test_the_generated_outline_retains_one_turn_at_the_stitch(seam):
    result = stage(PREP, THREAD, AGAIN, ARRANGE, seam, KNOT, PLACE, first=READY)
    assert result == f"{PREP} {THREAD} {seam[:-1]} trong lúc {HOLD} {KNOT} {PLACE} {END}"
    assert result.count("Nam") == 1


@pytest.mark.parametrize("bad", [
    "Bà định khâu cúc lại.", "Bà cầm kim để khâu cúc lại.", "Bà cầm kim khâu.",
    "Bà Mai khâu cúc.", "Bà xỏ chỉ qua lỗ kim.", f"{SEAM} {SEAM}",
    SEAM.replace("vạt áo", "vạt váy"), SEAM.replace("vạt áo", "cổ áo"),
    SEAM.replace("vạt áo", "mép áo"), "Bà khâu cúc. Nam khẽ ngồi xuống.",
    "Bà khâu cúc. Cậu nhìn mẹ.", "Bà khâu cúc. Bà đặt áo xuống bàn.",
])
def test_never_place_contact_at_an_ambiguous_or_different_stitch(bad):
    text = f"{bad} {PLACE}"
    assert stage(text) == f"{text} {END}"


@pytest.mark.parametrize("bad", [
    "Nam cầm lấy vạt áo và giữ nhẹ cạnh chiếc cúc váy.",
    "Nam cầm lấy vạt áo và giữ nhẹ cạnh chiếc cúc sau khi mẹ đặt áo.",
    "Ngọc cầm lấy vạt áo và giữ nhẹ cạnh chiếc cúc.",
])
def test_the_source_contribution_is_rechecked_when_carrying(bad):
    assert stage(SEAM, PLACE, source=WORK.replace(HOLD, bad)) == f"{SEAM} {PLACE} {END}"


@pytest.mark.parametrize("change", [
    "Bà xỏ chỉ lần nữa.", "Bà Thu xỏ chỉ bằng kim khác.", "Bà An xỏ chỉ qua cây kim khâu.",
    "Bà xỏ chỉ qua cây kim khâu rồi thắt nút.", "Bà xỏ chỉ qua một lỗ khác.",
])
def test_keep_distinct_threading_attempts(change):
    assert f"{THREAD} {change}" in stage(THREAD, change, SEAM, PLACE)


@pytest.mark.parametrize("veto", ["Xỏ chỉ hai lần.", "Bà phải xỏ chỉ lại lần nữa."])
def test_do_not_compact_an_explicit_repeat(veto):
    assert f"{THREAD} {AGAIN}" in stage(THREAD, AGAIN, SEAM, PLACE, extra=[veto])


@pytest.mark.parametrize("prior", [
    READY + " Nam lấy áo khỏi bàn.", READY + " Nam giữ lấy áo rồi nhấc lên.",
    READY.replace("bàn ăn", "giường"), READY.replace("sơ mi", "khoác"),
    READY.replace("đặt", "chưa đặt"), READY + " Nam nhấc áo lên.",
    READY + " Nam đưa áo cho mẹ.", READY + " Nam cầm chiếc áo lên.", "",
])
def test_a_previous_placement_or_the_prop_cannot_be_assumed(prior):
    assert ARRANGE in stage(PREP, ARRANGE, SEAM, PLACE, first=prior)


@pytest.mark.parametrize("prior", [READY, READY.replace("mặt bàn ăn", "mặt gỗ")])
def test_already_on_this_table_and_left_there(prior):
    assert ARRANGE not in stage(PREP, ARRANGE, SEAM, PLACE, first=prior)


def test_hold_a_fastener_not_lift_the_garment_out_of_place():
    prior = "Nam đặt chiếc áo sơ mi lên mặt gỗ. Nam giữ lấy chiếc cúc lỏng rồi thả tay."
    assert stage(PREP, THREAD, AGAIN, ARRANGE, SEAM, KNOT, PLACE, first=prior) == (
        f"{PREP} {THREAD} {SEAM[:-1]} trong lúc {HOLD} {KNOT} {PLACE} {END}")


@pytest.mark.parametrize("change", [
    "Bà nhấc áo khỏi bàn.", "Bà cầm chiếc áo lên.", "Bà rút áo ra khỏi túi.",
    "Bà nhấc vạt áo lên.", "Bà chuyển áo sang ghế.",
])
def test_keep_the_setup_when_the_garment_moves_in_scene_two(change):
    assert ARRANGE in stage(PREP, change, ARRANGE, SEAM, PLACE, first=READY)


@pytest.mark.parametrize("choice", [
    "Bà đặt áo lên bàn trước khi khâu.", "Đặt áo hai lần.",
    "Mẹ đặt áo sơ mi lên mặt bàn ăn trước khi khâu cúc.",
])
def test_protect_an_authored_placement_with_other_words(choice):
    assert ARRANGE in stage(PREP, ARRANGE, SEAM, PLACE, extra=[choice], first=READY)


def test_preserve_an_explicit_request_for_preparation():
    choice = "Bà đặt chiếc áo sơ mi lên mặt bàn ăn trước khi khâu."
    assert ARRANGE in stage(PREP, ARRANGE, SEAM, PLACE, first=READY, extra=[choice])


def test_no_prior_scene_means_no_permission_to_remove_a_preparation():
    assert ARRANGE in stage(ARRANGE, SEAM, PLACE)


def test_never_clean_up_past_the_point_of_approval():
    late = f"{THREAD} {AGAIN} {SEAM} {PLACE} Nam cúi đầu."
    assert stage(late) == f"{late} {END}"


BAG = "Linh đặt túi xuống. Cô kéo hai lần, khóa mắc vào mép vải rồi dừng tay."
PARENT = "Cha của Linh là ông Vũ thấy vậy. Ông gỡ mép vải và chà nến."
JOINT = f"{PARENT} {TEST}"
SHARE = "Linh giữ lấy quai túi và kéo cùng ông Vũ."


@pytest.mark.parametrize("who", ["ba", "cha", "bố"])
def test_family_words_can_refer_to_the_same_parent(who):
    joint = JOINT.replace("cha con", f"{who} con")
    assert assembled(SHARE, joint, BAG) == f"{PARENT} Linh giữ lấy quai túi. {joint.split('. ')[-1]}"


def test_a_named_partners_pull_is_the_existing_joint_test():
    assert assembled(SHARE, JOINT, BAG) == f"{PARENT} Linh giữ lấy quai túi. {TEST}"


@pytest.mark.parametrize("other", [
    SHARE.replace("Linh", "Dung"), SHARE.replace("ông Vũ", "ông Sơn"),
    SHARE.replace("túi", "balo"), SHARE.replace("ông Vũ", "bà Vy"),
    SHARE.replace("kéo cùng", "kéo căng túi cùng"),
    SHARE.replace("kéo cùng", "kéo thêm lần nữa cùng"),
])
def test_a_different_pull_is_not_folded_into_the_joint_test(other):
    assert "Linh giữ lấy quai túi. " + TEST not in assembled(other, JOINT, BAG)


@pytest.mark.parametrize("veto", ["Linh không chạm vào túi.", "Không để Linh giữ quai túi."])
def test_no_joint_grip_if_touch_is_forbidden(veto):
    assert PENDING in assembled(SHARE, JOINT, BAG, extra=[veto])


@pytest.mark.parametrize("reaction", ["rướn", "nhổm", "hơi rướn", "khẽ nhổm"])
def test_a_truncated_gesture_does_not_earn_extra_screen_time(reaction):
    assert not _safe_reaction("Nam " + reaction + ".", ["Nam"], OPENING, {})


def test_prompt_uses_prior_actions_and_playable_reactions_instead_of_a_list_of_verbs():
    assert "nheo mắt, rướn, nhổm" not in PERFORMANCE
    assert "reaction_slots" in PERFORMANCE and "responder" in PERFORMANCE
    assert "điểm cắt" in PERFORMANCE and "đối tượng" in PERFORMANCE


@pytest.mark.parametrize("order", [
    "Sau khi mẹ khâu xong, Nam mới được giữ vạt áo.",
    "Nam chỉ cầm vạt áo sau khi mẹ đặt áo lên bàn.",
    "Nam giữ vạt áo trước khi mẹ bắt đầu khâu.",
    "Nam chỉ giữ áo khi mẹ đã khâu xong.",
])
def test_an_explicit_time_for_the_same_contact_wins_over_a_model_inference(order):
    assert PENDING in assembled(HOLD, BUTTON, OPENING, extra=[order])
    assert stage(SEAM, PLACE, extra=[order]) == f"{SEAM} {PLACE} {END}"


@pytest.mark.parametrize("order", [
    "Sau khi khâu xong, Nam giữ túi.",
    "Nam nhìn áo sau khi khâu.",
    "Nam không giữ áo sau khi mẹ đặt áo.",
    "Sau khi mẹ khâu xong, Lan mới cầm vạt áo.",
])
def test_a_different_action_person_or_item_does_not_change_the_grip(order):
    assert assembled(HOLD, BUTTON, OPENING, extra=[order]) == WORK


def test_an_explicit_later_grip_on_the_bag_is_not_preparation():
    order = "Linh chỉ giữ quai túi sau khi khóa đã trượt qua."
    assert PENDING in assembled(SHARE, JOINT, BAG, extra=[order])


@pytest.mark.parametrize("rewrite", ["khâu lại chiếc cúc", "khâu cúc áo", "khâu lại cúc áo"])
def test_same_task_can_be_worded_differently_at_the_handoff(rewrite):
    start = BUTTON.replace("khâu cúc lại", rewrite)
    mid = assembled(HOLD, start, OPENING)
    assert mid == WORK.replace("khâu cúc lại", rewrite)
    assert "trong lúc " + HOLD in stage(SEAM, PLACE, source=mid)


def test_a_grip_before_the_test_or_final_placement_is_consistent():
    assert assembled(SHARE, JOINT, BAG, extra=["Linh giữ quai túi trước khi cùng cha kéo thử."]) == (
        f"{PARENT} Linh giữ lấy quai túi. {TEST}")
    assert assembled(HOLD, BUTTON, OPENING, extra=["Nam giữ áo trước khi mẹ đặt áo xuống."]) == WORK


@pytest.mark.parametrize("first", [
    "Nam đặt chiếc áo sơ mi lên mặt gỗ. Nam mang áo đi.",
    "Nam đặt chiếc áo sơ mi lên mặt bàn ăn. Nam xách chiếc áo ra khỏi bàn.",
])
def test_no_silent_deletion_if_an_item_was_taken_away(first):
    assert ARRANGE in stage(ARRANGE, SEAM, PLACE, first=first)


@pytest.mark.parametrize("seam,expected", [
    ("Bà Thu cầm áo sơ mi lên và khâu chiếc cúc lỏng bằng các mũi kim đều đặn.", True),
    ("Bà nhấc chiếc áo lên rồi khâu cúc áo lại.", True),
    ("Bà Thu khâu cúc lỏng.", True),
    ("Bà Thu cầm váy lên và khâu cúc.", False),
    ("Bà Thu cầm áo lên rồi định khâu cúc.", False),
    ("Bà Thu cầm áo lên và nhờ Nam khâu cúc.", False),
    ("Bà Tú nhấc áo lên và khâu cúc.", False),
    ("Bà cầm áo lên và khâu cúc. Nam giữ mép áo.", False),
])
def test_restore_a_single_shared_action_before_placement(seam, expected):
    grip = "Nam giữ chặt phần vạt áo."
    middle = f"{SEW[:-1]} trong lúc {grip} {PLACE}"
    result = stage(PREP, THREAD, seam, KNOT, PLACE, source=middle, first=READY)
    work = f"{seam[:-1]} trong lúc {grip}" if expected else seam
    assert result == f"{PREP} {THREAD} {work} {KNOT} {PLACE} {END}"


@pytest.mark.parametrize("line,ok", [
    ("ông Vũ cùng kéo trượt khóa qua chỗ mắc", True),
    ("ông Sơn cùng kéo trượt khóa qua chỗ mắc", False),
    ("ông Vũ cùng kéo trượt khóa qua đoạn kẹt", False),
    ("ông Vũ cùng kéo trượt khóa qua đoạn sau", False),
    ("ông Vũ cùng kéo trượt khóa qua chỗ mắc lần nữa", False),
    ("ông Vũ kéo trượt khóa qua chỗ mắc", False),
])
def test_an_explicit_joint_result_is_performed_only_once(line, ok):
    turn = f"Linh giữ quai túi trong lúc {line}."
    expected = f"{PARENT} Linh giữ quai túi. {TEST}"
    assert (assembled(turn, JOINT, BAG) == expected) is ok
    assert PENDING in assembled(turn, JOINT, BAG, extra=["Cấm Linh giữ túi."])
