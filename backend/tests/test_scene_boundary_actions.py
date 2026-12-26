"""Evidence at the end of a scene and before a shared action."""
import pytest

from app.application.outline_cuts import outline_cut_problem
from app.application.short_film_beats import _reported_lines
from test_dialogue_before_action import MOVE, setup_scene
from test_motion_at_cut import STOP, repair_items, single
from test_staging_scene_evidence import scene, source


SOLO = source("Linh xếp đồ.", "Cảnh một chỉ có Linh và dừng khi cô đặt hộp cạnh kệ.")
HELD = "Linh cầm lấy hộp gỗ và đặt hộp cạnh kệ."


@pytest.mark.parametrize("line", [
    HELD, "Linh cầm hộp rồi cô đặt hộp cạnh kệ.", "Linh cầm lấy hộp và Linh đặt hộp cạnh kệ.",
])
def test_final_placement_after_taking_the_same_item(line):
    row = scene(line, "Linh")
    assert not outline_cut_problem(SOLO, [row])
    assert row.action == line


@pytest.mark.parametrize("line", [
    HELD.replace("Linh", "Hà"), HELD.replace("và đặt", "và Hà đặt"), HELD.replace("hộp gỗ", "bút"),
    HELD.replace("hộp cạnh", "bút cạnh"), HELD.replace("cạnh", "lên"), HELD.replace("kệ", "kệ khác"),
    HELD.replace("cầm", "định cầm"), HELD.replace("đặt", "chưa đặt"), HELD[:-1] + "?",
    HELD + " Linh đứng lên.", HELD[:-1] + " và nhìn Hà.", HELD + " " + HELD,
    "Linh đặt hộp cạnh kệ. " + HELD, "Linh nói rằng " + HELD,
])
def test_only_one_performed_cut_with_no_tail(line):
    assert outline_cut_problem(SOLO, [scene(line, "Linh")])


def test_pronoun_needs_the_authors_solo_cast():
    ctx = source("Linh xếp đồ.", "Cảnh một dừng khi cô đặt hộp cạnh kệ.")
    assert outline_cut_problem(ctx, [scene(HELD, "Linh")])
    assert outline_cut_problem(SOLO, [scene(HELD, "Linh, Hà")])


SURFACE = source("An pha trà.", "Dừng khi " + STOP + " Hai bình còn trên khay.")
LIFT = "An nhấc bình nước lên."


@pytest.mark.parametrize("action,code", [
    ("An đặt bình nước xuống mặt bàn gỗ.", "destination"),
    ("An đặt bình nước lên bàn trước mẹ.", "destination"),
    ("An đặt bình nước lên khay trước bố.", "destination"),
    ("An nhìn mẹ.", "missing_action"),
    ("An định đặt bình nước lên bàn.", "missing_action"),
])
def test_release_feedback_points_to_the_lift_or_actual_destination(action, code):
    row = single(f"{LIFT} {action}")
    problem = outline_cut_problem(SURFACE, [row])
    assert problem
    items, message = repair_items(SURFACE, row, {}, problem)
    assert [(v["code"], v["evidence"]) for v in items] == [(code, action if code == "destination" else LIFT)]
    if code == "destination":
        assert "trên khay" in message and "trước mẹ" in message


def test_only_an_authored_surface_constrains_the_destination():
    row = single(f"{LIFT} An đặt bình nước xuống mặt khay trước mẹ.")
    assert not outline_cut_problem(SURFACE, [row])


OFFER = "Lan nói với bà Tâm rằng mẹ giúp con nhấc bên trái nhé."
REPLY = "Bà Tâm đáp lại rằng được rồi con."


def test_the_requested_lift_is_spoken_before_the_answer():
    _, outline = setup_scene(OFFER, REPLY, MOVE)
    assert not outline_cut_problem(outline.source.context, outline.scenes)
    turns = _reported_lines([OFFER, REPLY, MOVE], ["Lan", "Bà Tâm"])
    assert [(prefix, d.speaker, d.text) for prefix, d in turns.values()] == [
        ("", "Lan", "Mẹ giúp con nhấc bên trái nhé."), ("", "Bà Tâm", "Được rồi con.")]


@pytest.mark.parametrize("parts", [
    (OFFER, MOVE, REPLY), (MOVE, OFFER, REPLY), (OFFER, MOVE),
    (OFFER.replace("giúp con", "giúp mẹ"), REPLY, MOVE),
    (OFFER.replace("bà Tâm", "Lan"), REPLY, MOVE), (OFFER.replace("bà Tâm", "ông Hải"), REPLY, MOVE),
    (OFFER.replace("nói", "định nói"), REPLY, MOVE), (OFFER.replace("giúp", "đã giúp"), REPLY, MOVE),
])
def test_the_actual_lift_still_requires_the_right_exchange(parts):
    _, outline = setup_scene(*parts)
    assert outline_cut_problem(outline.source.context, outline.scenes)


@pytest.mark.parametrize("opening,bad", [
    ("Hộp vẫn nằm trên kệ.", True), ("Hộp còn nằm trên kệ.", True),
    ("Hộp vẫn nằm trên sàn.", False), ("Hộp thư vẫn nằm trên kệ.", False),
    ("Linh đặt hộp lên kệ. Hộp vẫn nằm trên kệ.", False), ("Linh nói rằng hộp vẫn nằm trên kệ.", False),
])
def test_continuation_compares_the_actual_final_placement(opening, bad):
    first, second = scene(HELD, "Linh"), scene(opening, "Linh")
    second.id = "two"
    assert not outline_cut_problem(SOLO, [first, second], target=1)
    issue = outline_cut_problem(SOLO, [first, second], target=2)
    assert bool(issue) is bad
    if bad:
        assert HELD in issue and opening in issue


@pytest.mark.parametrize("prefix,mode", [
    ("Linh định", "intention"), ("Linh chưa", "negative"), ("Linh nói rằng Linh", "reported"),
    ("Linh quay lại để", "purpose"), ("Linh đang", "ongoing"),
])
def test_no_inferred_grip_for_an_unperformed_lead(prefix, mode):
    from app.application.scene_evidence import observations

    row = scene(HELD.replace("Linh", prefix), "Linh")
    grip, place = observations(row, 1)
    assert grip.mode == mode and grip.after is None and grip.source.text == row.action
    assert place.link == "then" and place.source == grip.source
    assert outline_cut_problem(SOLO, [row])


def test_the_completed_gesture_does_not_erase_a_compound_cut():
    row = scene("Linh khẽ cầm lấy chiếc hộp gỗ rồi đặt hộp cạnh kệ.", "Linh")
    assert not outline_cut_problem(SOLO, [row])


@pytest.mark.parametrize("line,ok", [
    (HELD, True), ("Linh cầm hộp rồi Linh đặt hộp cạnh kệ.", True),
    ("Linh cầm hộp rồi cô đặt hộp cạnh kệ.", False), ("Linh cầm hộp rồi Hà đặt hộp cạnh kệ.", False),
    ("Hà cầm hộp và Linh đặt hộp cạnh kệ.", False), ("Linh cầm hộp thư và đặt hộp cạnh kệ.", False),
    ("Linh cầm hộp rồi đặt hộp cạnh kệ?", False), ("Linh cầm hộp và đặt hộp cạnh kệ. " + HELD, False),
    ("Linh định cầm hộp rồi Linh đặt hộp cạnh kệ.", False),
])
def test_explicit_actor_in_a_shared_scene(line, ok):
    ctx = source("Linh và Hà dọn đồ.", "Cảnh một dừng khi Linh đặt hộp cạnh kệ.")
    assert (not outline_cut_problem(ctx, [scene(line, "Linh, Hà")])) is ok


JOINT = ("Cảnh hai, hai mẹ con nói một lượt ngắn để thống nhất cách giữ trước khi chuyển khung. "
         "Hai người nhấc khung đan rồi bà Tâm buông tay.")


@pytest.mark.parametrize("action,ok", [
    (MOVE, True), ("Bà Tâm và Lan cùng nâng khung đan lên.", True),
    ("Hai người nhấc khung đan khác.", False), ("", False), ("Hai người định nhấc khung đan.", False), ("Hai người chưa nhấc khung đan.", False),
    ("Hai người không nhấc khung đan.", False), ("Lan bảo hai người nhấc khung đan.", False),
    ("Hai người nhấc khung đan?", False), ("Hai người nhấc ghế.", False), ("Lan nhấc khung đan.", False),
    ("Hai người đứng dậy để nhấc khung đan.", False),
])
def test_an_agreement_is_not_the_required_joint_lift(action, ok):
    _, o = setup_scene(OFFER, REPLY, action, limit=JOINT)
    assert (not outline_cut_problem(o.source.context, o.scenes)) is ok


def test_different_scene_does_not_supply_a_lift_requirement():
    _, o = setup_scene(OFFER, REPLY, MOVE, limit=JOINT + " Cảnh ba, hai người nhấc ghế.")
    assert not outline_cut_problem(o.source.context, o.scenes)


@pytest.mark.parametrize("separator", [", rồi ", ", và "])
def test_pause_in_the_same_placement(separator):
    assert not outline_cut_problem(SOLO, [scene(HELD.replace(" và ", separator), "Linh")])


def test_previous_question_does_not_count_as_an_extra_placement():
    row = scene("Linh cầm hộp rồi đặt hộp cạnh kệ? " + HELD, "Linh")
    assert not outline_cut_problem(SOLO, [row])


def test_an_opening_question_does_not_assert_a_contradictory_state():
    first, second = scene(HELD, "Linh"), scene("Hộp vẫn nằm trên kệ?", "Linh")
    second.id = "two"
    assert not outline_cut_problem(SOLO, [first, second])


@pytest.mark.parametrize("prefix", ["Cảnh hai, hai người", "Sau đó hai người", "Hai mẹ con cùng"])
def test_approved_scene_heading_does_not_hide_a_required_lift(prefix):
    rule = JOINT.replace("Hai người", prefix)
    for movement, ok in [(MOVE, True), ("", False)]:
        _, o = setup_scene(OFFER, REPLY, movement, limit=rule)
        assert (not outline_cut_problem(o.source.context, o.scenes)) is ok
