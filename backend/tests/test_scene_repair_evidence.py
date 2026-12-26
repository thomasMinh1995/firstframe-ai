"""Independent examples for action evidence and the single outline repair."""
from types import SimpleNamespace as NS
from uuid import uuid4

import pytest

from app.api.schemas.scenes import Scene
from app.application import outline_repair, scene_assembly
from app.application.opening_activity import Opening
from app.application.outline_cuts import cut_instructions, outline_cut_problem, scene_requirements
from app.application.scene_evidence import pull_count
from app.application.screenplay_composition import sentences
from test_dialogue_before_action import MOVE, OFFER, setup_scene
from test_motion_at_cut import STOP
from test_scene_dialogue_timing import deliver, spoken
from test_staging_scene_evidence import scene, source


@pytest.mark.parametrize("lead,n", [
    ("An dùng lực", 1), ("An giữ dây rồi dùng sức", 1), ("An nắm quai và dùng lực", 1),
    ("An chưa dùng lực", 0), ("An định dùng sức", 0), ("An bảo Hà dùng lực", 0),
    ("An nắm quai và Hà dùng lực", 0), ("An nói rằng An dùng lực", 0),
])
def test_count_the_pull_not_the_modifier(lead, n):
    assert pull_count(sentences(lead + " kéo dây. An kéo lần nữa."), "an") == n + 1


@pytest.mark.parametrize("line,ok", [
    ("Nga ngồi gõ phím ở bàn sát cửa sổ.", True),
    ("Nga ngồi tại bàn làm việc sát cửa sổ, tay gõ phím.", True),
    ("Nga đang gõ trên bàn phím máy tính ở đầu bàn sát cửa sổ.", True),
    ("Nga ngồi ở bàn sát cửa sổ và gõ máy tính.", True),
    ("Nga gõ phím trên bàn làm việc sát cửa sổ.", True),
    ("Nga đặt máy tính ở bàn sát cửa sổ.", False), ("Nga ngồi bên bàn phím.", False),
    ("Nga ngồi ở bàn sát cửa sổ và định gõ máy tính.", False),
    ("Nga ngồi ở bàn sát cửa sổ, Tú gõ phím.", False),
    ("Nga ngồi tại bàn sát cửa sổ. Nga chưa gõ phím.", False),
    ("Nga đứng gõ phím ở bàn ăn sát cửa sổ.", False),
    ("Nga nhìn ra sân. Nga gõ phím ở bàn sát cửa sổ.", False),
    ("Tú ngồi gõ phím ở bàn sát cửa sổ.", False), ("Nga gõ phím ở bàn sát cửa sổ khác.", False),
    ("Nga gõ phím ở bàn sát cửa sổ?", False),
])
def test_concrete_work_requires_the_actor_and_the_workspace_at_the_opening(line, ok):
    entry = Opening("Nga", "làm việc", "", "ở đầu bàn sát cửa sổ")
    assert entry.matches(line) is ok
    assert not Opening("Nga", "viết thư", "", entry.place).matches(line)


REPLY = "Bà Tâm gật đầu và nói con giữ đầu bên kia để mẹ nâng bên này."


def test_nod_with_division_of_work_stays_before_the_lift_in_writer():
    p, o = setup_scene(OFFER, REPLY, MOVE)
    assert not outline_cut_problem(o.source.context, o.scenes)
    blocks, _, _ = deliver(p, [], [""] * 5)
    assert spoken(blocks)[-1] == ("Bà Tâm", "Con giữ đầu bên kia để mẹ nâng bên này.")
    assert [b.text for b in blocks].count("Bà Tâm gật đầu.") == 1
    assert [b.text for b in blocks][-2:] == [MOVE, "Bà Tâm buông tay."]


@pytest.mark.parametrize("parts", [
    (OFFER, MOVE, REPLY), (OFFER, REPLY.replace("gật", "lắc"), MOVE),
    (OFFER, REPLY.replace("mẹ nâng", "bố nâng"), MOVE),
    (OFFER, REPLY.replace("con giữ", "con chưa giữ"), MOVE),
    (OFFER, REPLY.replace("bên này", "bên kia"), MOVE), (OFFER, REPLY.replace("Bà Tâm", "Lan"), MOVE),
])
def test_inconsistent_or_late_reply_does_not_count(parts):
    _, o = setup_scene(*parts)
    assert outline_cut_problem(o.source.context, o.scenes)


def repair(ctx, rows, monkeypatch):
    monkeypatch.setattr(scene_assembly, "source_digest", lambda *args: "test")
    proposal = NS(source_outline=NS(source=NS(context=ctx)))
    rows = [Scene(id=str(uuid4()), action=s.action, characters=s.characters, title="Nhà") for s in rows]
    links = {s.id: "" for s in rows}
    checks = [scene_assembly.verify(proposal, {}, rows, links, n) for n in (1, 2)]
    return outline_repair.targets(ctx, rows, links, scene_requirements(ctx), cut_instructions(ctx), checks, "")


def test_one_repair_sees_both_bad_scenes_even_if_cast_fields_are_empty(monkeypatch):
    ctx = source("An đưa bình nước về phía mẹ.", "Cảnh một chỉ có An và dừng khi cô mở hộp.", "Dừng khi " + STOP)
    first = scene("An nhìn hộp.", "")
    slide = "An dùng hai tay đẩy bình nước về phía mẹ."
    other = scene(f"{slide} {STOP}", "")
    other.id = "two"
    goals, msg = repair(ctx, [first, other], monkeypatch)
    assert [g["scene"] for g in goals] == [1, 2]
    assert any(v["code"] == "missing_action" and v["evidence"] == slide for v in goals[1]["violations"])
    assert "đặt" in msg and not other.characters


PATCH = "Nga nhìn chiếc khuy áo lỏng ở cổ áo."
SEW = "Tú khâu lại chiếc khuy áo vào túi áo."
SAME = source("Tú khâu khuy lại sau khi Nga đưa áo.", "Giữ cùng một chiếc khuy trong hai cảnh.")


def garment(first, last):
    a, b = scene(first, "Nga"), scene(last, "Tú")
    b.id = "two"
    return [a, b]


@pytest.mark.parametrize("last,bad", [
    (SEW, True), ("Tú khâu khuy áo lên tay áo.", True),
    ("Tú khâu khuy áo ở cổ áo.", False), ("Tú khâu lại khuy.", False),
    ("Tú khâu khuy khác lên túi áo.", False), ("Tú khâu cúc lên túi áo.", False),
    ("Tú định khâu khuy áo vào túi áo.", False), ("Tú không khâu khuy áo lên túi áo.", False),
    ("Tú hỏi “Khâu khuy áo lên túi áo?”", False),
])
def test_only_contradictory_repairs_of_the_same_fastener_are_rejected(last, bad):
    rows = garment(PATCH, last)
    assert not outline_cut_problem(SAME, rows, target=1)
    assert bool(outline_cut_problem(SAME, rows, target=2)) is bad


def test_evidence_points_at_the_changed_location_and_preserves_the_opening(monkeypatch):
    rows = garment(PATCH, SEW + " Tú treo áo.")
    goals, msg = repair(SAME, rows, monkeypatch)
    assert [g["scene"] for g in goals] == [2]
    violation, = goals[0]["violations"]
    assert violation["code"] == "location" and violation["evidence"] == SEW
    assert "cổ áo" in msg and "túi áo" in msg


@pytest.mark.parametrize("ctx", [
    source("Hai người sửa áo."), source("Tú khâu khuy lại.", "Chuyển khuy từ cổ áo sang túi áo."),
])
def test_no_guessed_lock_or_override_of_an_authored_move(ctx):
    assert not outline_cut_problem(ctx, garment(PATCH, SEW))


@pytest.mark.parametrize("line,ok", [
    ("Cả hai đặt kệ xuống sàn trong phòng và cùng buông tay.", False),
    ("Hai người đặt kệ trong phòng và hai người buông tay.", False),
    ("Hai người đặt kệ xuống. Kệ chưa đứng vững trong phòng và hai người buông tay.", False),
    ("Hai người nhấc kệ lên rồi đặt xuống trong phòng. Họ buông tay.", False),
    ("Hai người nhấc kệ lên rồi đặt xuống. Kệ đứng vững trong phòng. Họ buông tay.", True),
    ("Hai người đặt kệ xuống. Kệ đã đứng vững trong phòng? Họ buông tay.", False),
    ("Kệ đứng vững trong phòng. Họ đẩy kệ ra ngoài. Họ buông tay.", False),
    ("Hai người đặt kệ xuống. Kệ đã đứng vững trong phòng và hai người buông tay.", True),
    ("Hai người đặt kệ vững trong phòng. Họ buông tay.", True),
])
def test_the_required_stable_state_must_be_visible_before_release(line, ok):
    rule = source("Hai người chuyển kệ.", "Dừng khi kệ đã đứng vững trong phòng và hai người buông tay.")
    assert (not outline_cut_problem(rule, [scene(line)])) is ok


@pytest.mark.parametrize("action", ["An đặt hộp cạnh ghế.", "An cúi người và đặt hộp cạnh ghế."])
def test_a_locked_solo_pronoun_can_be_realized_by_the_name(action):
    ctx = source("An dọn đồ.", "Cảnh một chỉ có An và dừng khi cô đặt hộp cạnh ghế.")
    assert not outline_cut_problem(ctx, [scene(action, "An")])
    assert outline_cut_problem(ctx, [scene(action.replace("An", "Hà"), "An")])
    assert outline_cut_problem(ctx, [scene(action + " An đứng lên.", "An")])


def test_a_purpose_clause_cannot_move_the_authored_repair_site():
    row = "Tú cầm kim để khâu chiếc khuy áo đang lỏng lên túi áo khoác."
    assert outline_cut_problem(SAME, garment(PATCH, row))


@pytest.mark.parametrize("first", [
    "Nga hỏi chiếc khuy áo ở cổ áo?", "Nga không thấy khuy áo ở cổ áo.",
    "Nga nhìn một khuy áo ở cổ áo và một khuy áo ở túi áo.",
])
def test_ambiguous_or_negative_position_does_not_lock_a_repair(first):
    assert not outline_cut_problem(SAME, garment(first, SEW))


@pytest.mark.parametrize("first,ok", [
    ("Minh gõ phím trên bàn phím máy tính tại bàn sát giá sách.", True),
    ("Minh đang ngồi ở đầu bàn sát giá sách, hai tay gõ trên bàn phím.", True),
    ("Minh gõ phím trên máy tính xách tay ở bàn làm việc sát giá sách.", True),
    ("Minh làm việc trên máy tính tại đầu bàn sát giá sách.", True),
    ("Minh ngồi gõ phím bên bàn sát giá sách.", True),
    ("Minh gõ bàn phím của máy tính để trên bàn sát giá sách.", True),
    ("Minh đang gõ phím bằng hai tay ở bàn sát giá sách.", True),
    ("Minh gõ phím bằng hai tay, Hoa ngồi ở bàn sát giá sách.", False),
    ("Minh ngồi ở đầu bàn sát giá sách và nhìn máy tính.", False),
    ("Minh định gõ phím trên máy tính tại đầu bàn sát giá sách.", False),
    ("Minh gõ phím trên máy tính tại bàn sát giá sách khác.", False),
    ("Minh đang ngồi ở đầu bàn sát giá sách, Hoa gõ trên bàn phím.", False),
    ("Minh gõ phím trên máy tính ở bàn cạnh cửa sổ.", False),
    ("Minh gõ máy tính ở bàn sát giá sách, phải không?", False),
    ("Minh gõ phím ở bàn sát giá sách, trong giấc mơ.", False),
    ("Minh gõ phím ở bàn sát giá sách, trong tưởng tượng.", False),
    ("Minh gõ phím đều đặn trên máy tính ở bàn sát giá sách.", True),
])
def test_opening_can_name_the_tool_but_has_to_show_the_work(first, ok):
    assert Opening("Minh", "làm việc", "", "ở bàn sát giá sách").matches(first) is ok


def test_cast_error_does_not_invalidate_the_correct_final_placement(monkeypatch):
    ctx = source("An dọn nhà.", "Cảnh một chỉ có An và dừng khi cô đặt hộp cạnh kệ.")
    first = scene("An đặt hộp cạnh kệ.", "")
    second = scene("An bước đi.", "An")
    second.id = "two"
    goals, _ = repair(ctx, [first, second], monkeypatch)
    goal, = goals
    assert [v["code"] for v in goal["violations"]] == ["actor"]


@pytest.mark.parametrize("verb", ["định", "không", "chưa"])
def test_empty_cast_does_not_turn_a_plan_into_a_delivery(verb):
    ctx = source("An đưa bình nước về phía mẹ.", "Dừng khi " + STOP)
    row = scene(f"An {verb} đẩy bình nước về phía mẹ. {STOP}", "")
    assert not outline_cut_problem(ctx, [row])


def test_missing_cast_does_not_assign_the_authors_pronoun_to_the_wrong_actor():
    ctx = source("Cô đưa bình nước về phía mẹ.", "Dừng khi " + STOP)
    row = scene("An đẩy bình nước về phía mẹ. " + STOP, "")
    assert not outline_cut_problem(ctx, [row])


def test_deliberate_relocation_takes_precedence_over_the_first_scene():
    ctx = source("Tú tháo khuy cũ ở cổ áo rồi khâu lại khuy lên túi áo.")
    assert not outline_cut_problem(ctx, garment(PATCH, SEW))


@pytest.mark.parametrize("line", ["Tú đáp: Khâu lại khuy ở túi áo.", "Tú khâu khuy vào túi áo khác."])
def test_dialogue_or_another_garment_is_not_a_repair_of_the_original(line):
    assert not outline_cut_problem(SAME, garment(PATCH, line))


def test_a_pull_question_does_not_consume_a_pull():
    assert pull_count(["An dùng lực kéo dây?"], "an") == 0


@pytest.mark.parametrize("lead,ok", [
    ("An cầm lấy quai giỏ rồi dịch sang trái.", True),
    ("An nắm chặt mép giỏ và kéo sang trái.", True),
    ("An nắm hai quai giỏ rồi nhấc sang bên trái.", True),
    ("An cầm chiếc giỏ bằng cả hai tay rồi dời sang trái.", True),
    ("An nắm hai quai giỏ rồi nhấc lên.", False),
    ("An nắm hai quai giỏ rồi Mai nhấc sang trái.", False),
    ("An dùng hai tay giữ thân giỏ rồi chuyển sang trái.", True),
    ("An cầm một chiếc giỏ rồi đi sang trái.", False),
    ("An giữ quai giỏ rồi Mai dịch sang trái.", False),
    ("An nắm mép thùng rồi dịch sang trái.", False),
    ("An nắm quai giỏ rồi định dịch sang trái.", False),
    ("An cầm giỏ rồi dịch ghế sang trái.", False),
])
def test_movement_requires_the_held_object_and_the_same_actor(lead, ok):
    ctx = source("An dọn hàng.", "Cảnh hai, An dời giỏ sang trái rồi kéo ghế về phía trái.")
    rows = [scene("An vào nhà.", "An"), scene(lead + " An kéo ghế về phía trái.", "An")]
    assert (not outline_cut_problem(ctx, rows, target=2)) is ok


@pytest.mark.parametrize("signal,ok", [
    ("Ông Hải giơ ngón tay trỏ lên ra hiệu dừng.", True),
    ("Ông Hải giơ bàn tay lên và ra hiệu dừng.", True),
    ("Ông Hải giơ tay rồi ra hiệu cho Lan bấm dừng.", True),
    ("Ông Hải giơ tay rồi Lan ra hiệu dừng.", False),
    ("Ông Hải giơ tay nhưng không ra hiệu dừng.", False),
    ("Ông Hải giơ tay và ra hiệu bắt đầu.", False),
    ("Ông Hải giơ tay và ra hiệu dừng?", False),
])
def test_a_signal_needs_the_stop_and_the_performer(signal, ok):
    from test_dialogue_before_action import ASK, BEGIN, FIRST, NOD, PREP, QUESTION, RULE, SOUND

    ending = "Lan bấm dừng theo dấu tay của ông."
    ctx = source(ASK, PREP, RULE + " Ông đánh đàn một lần. Cảnh kết khi " + ending)
    rows = [scene(f"{QUESTION} {FIRST}"), scene(f"{NOD} {BEGIN} {SOUND} {signal} {ending}")]
    assert (not outline_cut_problem(ctx, rows)) is ok


@pytest.mark.parametrize("site,bad", [("cổ áo", True), ("túi áo", False)])
def test_explicit_repair_target_wins_over_the_inferred_location(site, bad):
    request = source(f"Tú khâu lại khuy ở {site}.")
    assert bool(outline_cut_problem(request, garment(PATCH, SEW))) is bad


@pytest.mark.parametrize("line,valid", [
    ("Mai ngồi gõ phím trên máy tính đặt ở bàn sát cửa.", True),
    ("Mai ngồi ở bàn làm việc sát cửa, hai tay gõ lên bàn phím máy tính.", True),
    ("Mai gõ phím trên máy tính ở bàn sát cửa, trong ký ức.", False),
    ("Mai ngồi ở bàn sát cửa, Hà gõ phím trên máy tính.", False),
])
def test_current_activity_and_station(line, valid):
    assert Opening("Mai", "làm việc", "", "ở bàn sát cửa").matches(line) is valid
