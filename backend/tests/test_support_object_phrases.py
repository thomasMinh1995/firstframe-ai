"""Use the workpiece named by the author, never just the last word of a grip."""
import pytest

from app.application.story_turns import PENDING
from test_continuous_support import OPENING, PLACE, SEAM, SEW, END, stage
from test_story_turn_guidance import BUTTON, TEST, assembled

GRIP = "Nam giữ vạt áo sơ mi"
MIDDLE = f"{SEW[:-1]} trong lúc {GRIP}. {PLACE}"
BAG = "Ngọc thu xếp chiếc túi. Cô kéo hai lần, khóa mắc vào mép vải rồi dừng tay."
REPAIR = "Cha của Ngọc là ông Lâm nhìn thấy. Ông gỡ mép vải và chà nến lên răng khóa."
JOINT = f"{REPAIR} {TEST}"
BRACE = "Ngọc giữ mép vải căng nhẹ"
TURN = f"{BRACE} trong lúc ông Lâm kéo lại khóa túi."


@pytest.mark.parametrize("period", ["", "."])
@pytest.mark.parametrize("verb", ["giữ", "cầm lấy", "đỡ nhẹ"])
@pytest.mark.parametrize("garment", ["áo sơ mi", "áo khoác", "áo dài"])
def test_whole_name_and_short_placement_share_the_same_object(period, verb, garment):
    def change(s):
        return s.replace("áo sơ mi", garment).replace("giữ vạt", verb + " vạt")

    result = assembled(change(GRIP) + period, BUTTON, change(OPENING))
    assert result == change(MIDDLE)
    assert result.count("đặt") == 1


def test_another_task_and_material():
    start = "Linh cầm chiếc quạt giấy. Linh vuốt mép quạt."
    work = "Ông Tú buộc lại nan quạt."
    last = "Ông hạ chiếc quạt giấy xuống ghế."
    turn = "Linh giữ mép quạt giấy."
    assert assembled(turn, work + " " + last, start) == f"{work[:-1]} trong lúc {turn} {last}"


@pytest.mark.parametrize("change", [
    "Không để Nam chạm vào áo sơ mi.", "Cấm Nam đụng tay vào áo.", "Nam không được cầm áo sơ mi.",
    "Tránh để Nam giữ áo sơ mi.", "Nam chỉ giữ vạt áo sơ mi sau khi mẹ đặt áo xuống bàn.",
])
def test_full_and_short_forms_respect_author_veto(change):
    turn = GRIP.replace("giữ", "cầm") if "cầm" in change else GRIP
    result = assembled(turn, BUTTON, OPENING, extra=[change])
    assert PENDING in result and turn not in result


@pytest.mark.parametrize("opening,work,turn", [
    (OPENING.replace("sơ mi", "khoác"), BUTTON, GRIP),
    (OPENING, BUTTON.replace("áo đã sửa", "áo khoác"), GRIP),
    (OPENING, BUTTON, GRIP.replace("Nam", "Ngọc")),
    (OPENING, BUTTON, GRIP.replace("sơ mi", "sơ mi khác")),
    (OPENING, BUTTON, GRIP + " sau khi mẹ đặt áo lên bàn."),
    (OPENING, BUTTON, GRIP + " rồi nhìn ra cửa."),
    (OPENING, BUTTON.replace("khâu", "chưa khâu"), GRIP),
    (OPENING, BUTTON.replace("khâu cúc", "khâu cúc váy"), GRIP),
    (OPENING, BUTTON.replace("Bà đặt", "Nam đặt"), GRIP),
    (OPENING, BUTTON.replace("Bà đặt", "Bà Hà đặt"), GRIP),
    (OPENING + " Nam xếp áo khoác lên bàn.", BUTTON, GRIP),
    (OPENING + " Nam xếp thêm chiếc áo sơ mi lên bàn.", BUTTON, GRIP),
])
def test_no_backdating_a_different_or_ambiguous_grip(opening, work, turn):
    assert " trong lúc " not in assembled(turn, work, opening)


def test_missing_participant_recovered_in_outline_without_truncation():
    assert stage(SEAM, PLACE, source=MIDDLE, first=OPENING) == (
        f"{SEAM[:-1]} trong lúc {GRIP}. {PLACE} {END}")


@pytest.mark.parametrize("veto", [
    "Nam không được chạm vào áo.", "Cấm Nam giữ áo sơ mi.",
    "Nam chỉ giữ vạt áo sau khi mẹ đặt áo lên bàn.",
])
def test_handoff_rechecks_the_choice(veto):
    assert stage(SEAM, PLACE, source=MIDDLE, first=OPENING, extra=[veto]) == f"{SEAM} {PLACE} {END}"


@pytest.mark.parametrize("source,first,stitch", [
    (MIDDLE.replace("sơ mi", "khoác"), OPENING, SEAM),
    (MIDDLE, OPENING.replace("sơ mi", "khoác"), SEAM),
    (MIDDLE, OPENING, SEAM + " Nam ngồi xuống."),
    (MIDDLE, OPENING, SEAM + " " + SEAM),
])
def test_outline_cannot_switch_objects_or_repeat_support(source, first, stitch):
    assert stage(stitch, PLACE, source=source, first=first) == f"{stitch} {PLACE} {END}"


@pytest.mark.parametrize("modifier", ["", " căng", " căng nhẹ"])
@pytest.mark.parametrize("bag", ["túi", "va-li"])
@pytest.mark.parametrize("link", ["trong lúc", "trong khi"])
def test_corresponding_pull_is_the_one_joint_test(modifier, bag, link):
    def change(s):
        return s.replace("túi", bag).replace(" căng nhẹ", modifier).replace("trong lúc", link)

    assert assembled(change(TURN), JOINT, change(BAG)) == change(f"{REPAIR} {BRACE}. {TEST}")


def test_other_parent():
    base = JOINT.replace("Cha", "Mẹ").replace("ông Lâm", "bà Lan").replace("Ông", "Bà")
    base = base.replace("cha con", "mẹ con")
    turn = TURN.replace("ông Lâm", "bà Lan").replace("kéo lại", "kéo")
    assert assembled(turn, base, BAG) == base.replace("Hai mẹ", BRACE + ". Hai mẹ")


@pytest.mark.parametrize("change", [
    ("Ngọc", "Tâm"), ("ông Lâm", "ông Sơn"), ("ông Lâm", "bà Thu"),
    ("mép vải", "mép da"), ("khóa túi", "khóa vali"), ("kéo lại", "không kéo"),
    ("kéo lại", "kéo lại lần nữa"), ("túi.", "túi rồi bước ra."),
])
def test_no_guess_when_coordination_is_unclear(change):
    assert PENDING in assembled(TURN.replace(*change), JOINT, BAG)


@pytest.mark.parametrize("veto", [
    "Ngọc không chạm vào vải.", "Không để Ngọc giữ mép vải.",
    "Ngọc chỉ giữ mép vải sau khi khóa trượt.", "Cha kéo lại khóa túi lần nữa sau khi thử.",
])
def test_do_not_override_timing_or_hide_an_authored_additional_pull(veto):
    assert PENDING in assembled(TURN, JOINT, BAG, extra=[veto])


def test_untimed_work_remains_untouched():
    assert assembled(GRIP, BUTTON, OPENING, timed=False) == BUTTON + " " + GRIP
    assert assembled(TURN, JOINT, BAG, timed=False) == JOINT + " " + TURN


@pytest.mark.parametrize("first,turn", [
    ("Nam xếp áo rồi đi.", "Nam giữ vạt áo rồi đi."),
    ("Nam xếp áo và quần.", "Nam giữ vạt áo và quần."),
    ("Nam chưa xếp áo sơ mi lên bàn.", GRIP),
    (OPENING, GRIP + " khác."),
])
def test_a_sequence_or_unestablished_object_cannot_be_an_alias(first, turn):
    assert " trong lúc " not in assembled(turn, BUTTON, first)


@pytest.mark.parametrize("base", [
    BUTTON.replace("xỏ chỉ", "khâu cúc lần một"),
    BUTTON.replace("xỏ chỉ", "xỏ chỉ cho áo khoác"),
    BUTTON.replace("khâu cúc", "khâu cúc váy rồi khâu cúc"),
    BUTTON.replace("Bà đặt", "Bà chưa đặt"),
    BUTTON.replace("cúc lại", "cúc lại lần nữa"),
])
def test_never_pick_one_of_several_possible_jobs(base):
    assert " trong lúc " not in assembled(GRIP, base, OPENING)


@pytest.mark.parametrize("opening,base,turn", [
    (BAG.replace("chiếc túi", "chiếc va-li có túi nhỏ"), JOINT, TURN),
    (BAG, JOINT.replace("gỡ mép vải", "gỡ một sợi dây"), TURN),
    (BAG, JOINT.replace("Ông gỡ", "Ông Trí gỡ"), TURN),
    (BAG, JOINT, TURN.replace("ông Lâm", "cha")),
    (BAG, JOINT, TURN.replace("ông Lâm", "ông Lâm không")),
])
def test_different_or_ambiguous_repair_cannot_absorb_an_action(opening, base, turn):
    assert PENDING in assembled(turn, base, opening)


@pytest.mark.parametrize("first,turn", [
    (OPENING.replace("vạt áo", "cổ áo"), GRIP),
    (OPENING.replace("xếp áo", "xếp hai chiếc áo"), GRIP),
    (OPENING, GRIP.replace("vạt", "quai")),
])
def test_require_the_same_part_of_one_item(first, turn):
    assert " trong lúc " not in assembled(turn, BUTTON, first)


def test_full_name_in_both_placements():
    full = PLACE.replace("áo đã", "áo sơ mi đã")
    assert stage(SEAM, full, source=MIDDLE.replace(PLACE, full), first=OPENING) == (
        f"{SEAM[:-1]} trong lúc {GRIP}. {full} {END}")
