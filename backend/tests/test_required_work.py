"""Preserve the role and the timing of explicit work, even when the wording changes."""
import json

import pytest

from app.application import scene_suggestions

from app.application.opening_activity import Opening
from app.application.outline_cuts import outline_cut_problem
from app.application.shared_work import carry_support
from test_continuous_support import BUTTON, END, KNOT, OPENING, PLACE, PREP, READY, SEW, THREAD, stage
from test_draft_runs import drafting  # noqa: F401
from test_projects import project_client  # noqa: F401
from test_simultaneous_support import FINISH, PREVIOUS, STITCH, SUPPORT, through_review
from test_staging_scene_evidence import scene, source

PIERCE = "Bà Thu giữ cúc áo bằng một tay và đâm kim qua vải."
TIGHTEN = "Bà kéo chỉ cho đến khi mũi khâu siết chặt cúc vào vạt áo."
LAY = "Bà Thu đặt áo đã sửa gọn gàng lên mặt bàn."
GRIP = "Nam giữ chặt phần vạt áo."
APPROVED = f"{SEW[:-1]} trong lúc {GRIP} {PLACE}"


@pytest.mark.parametrize("pierce,finish,place,ok", [
    (PIERCE, TIGHTEN, LAY, True), (PIERCE, TIGHTEN, PLACE, True),
    (PIERCE.replace("cúc", "chiếc cúc").replace("đâm kim", "đâm mũi kim"),
     TIGHTEN.replace("kéo chỉ", "kéo sợi chỉ").replace("chặt cúc", "chặt chiếc cúc"), LAY, True),
    (PIERCE, TIGHTEN.replace("Bà", "Bà Thu"), LAY, True),
    ("", TIGHTEN, LAY, False), (PIERCE, TIGHTEN.replace("Bà", "Bà Hà"), LAY, False),
    (PIERCE.replace("áo", "váy"), TIGHTEN, LAY, False), (PIERCE, TIGHTEN.replace("vạt", "cổ"), LAY, False),
    (PIERCE, TIGHTEN.replace("kéo", "định kéo"), LAY, False), (PIERCE, TIGHTEN, LAY.replace("bàn", "ghế"), False),
    (PIERCE, TIGHTEN, LAY.replace("áo", "váy"), False), (PIERCE, TIGHTEN, LAY.replace("Thu", "Mai"), False),
    (PIERCE + " Bà ngừng tay.", TIGHTEN, LAY, False), (PIERCE, TIGHTEN + " " + TIGHTEN, LAY, False),
    (PIERCE, TIGHTEN + " Nam giữ vạt áo.", LAY, False), (TIGHTEN, PIERCE, LAY, False),
])
def test_restore_only_a_unique_stitch(pierce, finish, place, ok):
    result = stage(PREP, THREAD, pierce, finish, KNOT, place, source=APPROVED, first=READY)
    assert (" trong lúc " in result) is ok
    if ok:
        assert result == f"{PREP} {THREAD} {pierce} {finish[:-1]} trong lúc {GRIP} {KNOT} {place} {END}"
        assert stage(result.removesuffix(" " + END), source=APPROVED, first=READY) == result


@pytest.mark.parametrize("activity,conflict", [
    ("Bà Thu giữ chặt vạt áo.", True), ("Bà giữ phần vạt áo.", True),
    ("Bà Thu đặt áo lên bàn và dùng tay giữ chặt vạt áo.", True),
    ("Bà Thu giữ chiếc cúc.", False), ("Bà Thu không giữ vạt áo.", False), ("Bà Thu giữ vạt váy.", False),
])
def test_do_not_assign_the_same_support_to_the_other_actor(activity, conflict):
    line = f"{PREP} {activity} Bà khâu cúc lại. {PLACE} {END}"
    candidate = scene(line, "Bà Thu, Nam")
    reason = carry_support(candidate, APPROVED, "Mai đi à?", [OPENING, BUTTON])
    assert bool(reason) is conflict
    if conflict:
        assert candidate.action == line and "Nam" in reason


@pytest.mark.parametrize("line,ok", [
    ("Hà gõ phím trên bàn làm việc sát ban công.", True),
    ("Hà đang gõ phím ở bàn làm việc sát ban công.", True),
    ("Hà chưa gõ phím trên bàn làm việc sát ban công.", False),
    ("Hà gõ phím trên bàn làm việc sát cửa.", False), ("Hà gõ phím trên bàn ăn sát ban công.", False),
    ("Hoa gõ phím trên bàn làm việc sát ban công.", False), ("Hà nhìn bàn phím sát ban công.", False),
])
def test_opening_work_requires_actor_and_matching_workspace(line, ok):
    entry = Opening("Hà", "làm việc", "", "ở đầu bàn sát ban công")
    assert entry.matches(line) is ok
    assert not Opening("Hà", "xếp giấy", "", entry.place).matches(line)


SHIFT = "Lan nhấc thân máy in tới phía bàn khuất nắng."
DRAG = "Lan kéo chân ghế gỗ dịch về bên trái."


@pytest.mark.parametrize("events,ok", [
    (SHIFT + " " + DRAG, True), (DRAG + " " + SHIFT, False),
    (SHIFT.replace("khuất", "có") + " " + DRAG, False), (SHIFT.replace("máy", "hộp") + " " + DRAG, False),
    (SHIFT + " " + DRAG.replace("trái", "phải"), False), (SHIFT + " " + DRAG.replace("dịch", "định dịch"), False),
    (SHIFT.replace("thân máy in", "màn hình máy in") + " " + DRAG, False),
    (SHIFT.replace("thân máy in", "thân máy in khác") + " " + DRAG, False),
    (SHIFT + " " + DRAG.replace("Lan", "Hà"), False), (SHIFT + " " + DRAG.replace("ghế", "bàn"), False),
    (SHIFT.replace("nhấc", "sắp nhấc") + " " + DRAG, False), (SHIFT + " " + DRAG + " " + DRAG, False),
])
def test_shift_named_machine_before_pulling_the_chair(events, ok):
    ctx = source("Lan dọn chỗ.", "Cảnh hai, Lan dời máy khỏi chỗ nắng rồi kéo ghế về phía trái.")
    assert (outline_cut_problem(ctx, [scene("Lan ngồi."), scene(events)], target=2) is None) is ok

@pytest.mark.parametrize("obstacle,ok", [
    ("Bóng vách đổ trùm lên trang sổ.", True),
    ("Bóng vách không đổ trùm lên trang sổ.", False),
    ("Ông Hải kéo khăn trùm lên vai.", False),
])
def test_first_try_precedes_the_visible_obstacle(obstacle, ok):
    rule = "Ông Hải thử dịch cuốn sổ. Tấm vách chắn ánh đèn."
    ctx = source(rule, "Cảnh một kết khi ông Hải dừng dịch cuốn sổ.", "Cảnh hai Lan đến.")
    first = scene(f"Ông Hải dịch cuốn sổ. {obstacle} Ông Hải dừng dịch cuốn sổ.")
    assert (outline_cut_problem(ctx, [first, scene("Lan đến.")], target=1) is None) is ok


@pytest.mark.parametrize("prior,after,ok", [
    ("Ông Hải đặt sổ lên mép kệ bị che khuất bởi đèn.", "Vách chắn ánh đèn.", True),
    ("Ông Hải đặt sổ lên mép kệ bị che khuất bởi đèn.", "", False),
    ("Bóng đèn che sổ.", "Vách chắn ánh đèn.", False),
    ("Cuốn sổ bị che khuất bởi đèn.", "Vách chắn ánh đèn.", False),
    ("Ông Hải đặt sổ lên mép kệ. Đèn che mất trang.", "Vách chắn ánh đèn.", False),
])
def test_shaded_destination_does_not_itself_show_a_blocked_attempt(prior, after, ok):
    ctx = source("Ông Hải thử dịch cuốn sổ. Tấm vách chắn ánh đèn.", "Cảnh một kết khi ông Hải dừng dịch cuốn sổ.", "Cảnh hai Lan đến.")
    row = scene(f"{prior} Ông Hải dịch cuốn sổ. {after} Ông Hải dừng dịch cuốn sổ.")
    assert (outline_cut_problem(ctx, [row, scene("Lan đến.")], target=1) is None) is ok


def test_disputed_support_is_repaired_before_review_without_replacing_first_scene(drafting, monkeypatch):
    wrong = f"{PREVIOUS} Bà Thu giữ chặt vạt áo. {STITCH} {FINISH}"
    stages = []
    request = scene_suggestions.request_with_cancellation

    def observe(provider, req):
        data = json.loads(req.input_text)
        stages.append(req.stage)
        result = request(provider, req)
        if req.stage == "scene_generation" and len(stages) == 2:
            assert data["preserve_scenes"] == [1] and "Cảnh 2." in data["handoff_feedback"]
            first, second = result.output.scenes
            first.action = "Nam bước đi."
            second.action = f"{PREVIOUS} {STITCH} {FINISH}"
        return result

    monkeypatch.setattr(scene_suggestions, "request_with_cancellation", observe)
    approved = through_review(drafting, monkeypatch, wrong, SUPPORT + ".")
    assert stages == ["scene_generation", "scene_generation", "outline_cut_review"]
    assert approved.count(SUPPORT) == 1 and "Bà Thu giữ chặt vạt áo" not in approved
