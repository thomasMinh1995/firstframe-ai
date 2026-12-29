from types import SimpleNamespace
from uuid import uuid4

import pytest
from app.api.schemas.projects import Scene
from app.application.outline_cuts import outline_cut_problem
from app.application.scene_sequence import SequenceViolation
from app.application.screenplay_writing import _scene_order_error
from test_dialogue_before_action import MOVE, OFFER, REPLY, setup_scene
from test_motion_at_cut import READY, RULE, STOP, single
from test_scene_dialogue_timing import deliver, spoken

TRANSFER = "An bưng bình nước rồi An đưa một phần về phía mẹ."


@pytest.mark.parametrize("text", [
    TRANSFER, "An nhấc bình nước và đưa một phần về phía mẹ.",
    TRANSFER + " An định đặt bình nước trước mẹ.",
    TRANSFER + " Bà Nhàn đặt bình nước trước mẹ.",
    TRANSFER + " An đặt bình nước trước bố.",
])
def test_carried_portion_needs_a_real_placement_before_release(text):
    assert outline_cut_problem(RULE, [single(text)])


@pytest.mark.parametrize("text", [
    TRANSFER + " " + READY, TRANSFER.replace("nước", "sữa"),
    TRANSFER.replace("bưng", "chưa bưng"), TRANSFER.replace("An đưa", "Bà Nhàn đưa"),
    "An bưng bình nước. An đưa một phần về phía mẹ.",
    "An bưng bình nước rồi An đưa một phần bánh về phía mẹ.",
])
def test_avoid_binding_an_unrelated_portion_or_blocking_a_valid_placement(text):
    assert not outline_cut_problem(RULE, [single(text)])


def test_writer_cannot_substitute_dialogue_for_placement():
    original = Scene(id=str(uuid4()), title="Sảnh", characters="An, Bà Nhàn",
                     action=single(TRANSFER + " " + READY).action)
    script = SimpleNamespace(source_outline=SimpleNamespace(source=SimpleNamespace(context=RULE), scenes=[original]))
    blocks = [SimpleNamespace(kind="action", text=TRANSFER), SimpleNamespace(kind="dialogue", text=READY),
              SimpleNamespace(kind="action", text=STOP)]
    target = SimpleNamespace(source_scene_id=original.id)
    edit = SimpleNamespace(blocks=blocks, heading="Sảnh")
    with pytest.raises(SequenceViolation):
        _scene_order_error(script, target, edit)
    blocks[1].kind = "action"
    assert not _scene_order_error(script, target, edit)


COUNT = "Lan siết chặt ngón tay vào khung và Lan đếm một hai ba."
LIFT = "Hai người cùng dùng lực nâng khung đan."


@pytest.mark.parametrize("count,lift", [
    ("Lan đếm một hai ba.", MOVE), ("Lan đếm đến ba.", LIFT), (COUNT, LIFT),
])
def test_agreed_count_and_lift_survive_writer(count, lift):
    proposal, outline = setup_scene(OFFER, REPLY, count, lift)
    assert not outline_cut_problem(outline.source.context, outline.scenes, target=2)
    blocks, _, _ = deliver(proposal, [], [""] * 6)
    assert [s for s, _ in spoken(blocks)] == ["Lan", "Bà Tâm"]
    assert [b.text for b in blocks if b.kind == "action"][-3:-1] == [count, lift]


@pytest.mark.parametrize("count,lift", [
    (COUNT.replace("Lan đếm", "Bà Tâm đếm"), LIFT), (COUNT.replace("một hai", "một"), LIFT),
    (COUNT.replace("đếm", "định đếm"), LIFT), (COUNT + " Lan đếm đến ba.", LIFT),
    (COUNT, "Lan dùng lực nâng khung đan."), (COUNT, "Hai người chưa nâng khung đan."),
])
def test_invalid_counter_or_lift_does_not_pass(count, lift):
    _, outline = setup_scene(OFFER, REPLY, count, lift)
    assert outline_cut_problem(outline.source.context, outline.scenes, target=2)


def test_stopping_beside_someone_is_not_a_collective_release():
    from test_staging_scene_evidence import scene, source

    ctx = source("Lan và ông Hải chuyển kệ.", "Dừng khi kệ đứng vững trong phòng và hai người buông tay.")
    lead = "Ông Hải dừng lại cạnh Lan. Hai người nhấc kệ. Hai người đặt kệ xuống. Kệ đứng vững trong phòng."
    blocked = outline_cut_problem(ctx, [scene(lead)])
    assert blocked and "buông tay" in blocked and "Bỏ phần sau" not in blocked
    assert not outline_cut_problem(ctx, [scene(lead + " Họ buông tay.")])
    assert outline_cut_problem(ctx, [scene(lead + " Họ buông tay. Lan đi ra ngoài.")])
