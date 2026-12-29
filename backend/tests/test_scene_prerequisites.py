"""Compare only assigned or approved actions with the actual scene."""
from types import SimpleNamespace as Row
from uuid import uuid4

import pytest

from app.api.schemas.scenes import Scene
from app.application.outline_cuts import outline_cut_problem
from app.application.scene_sequence import SequenceViolation
from app.application.screenplay_writing import _scene_order_error
from test_staging_scene_evidence import source


LIFT = "Linh nhấc nắp hộp."
LOOK = "Linh thấy một cốc sữa và một cốc trống."
STOP = "Linh đặt nắp hộp cạnh khay."
IDEA = "Ở quầy, cô nhấc nắp hộp, thấy một cốc sữa và một cốc trống. Sang cảnh hai, Linh rót sữa."
RULE = "Cảnh một chỉ có Linh và dừng khi cô đặt nắp hộp cạnh khay."
WORK = "Bà An vá túi"
HOLD = "Minh giữ mép túi"
JOINT = f"{WORK} trong lúc {HOLD}."


def scene(action, cast="Linh"):
    return Scene(id=str(uuid4()), characters=cast, action=action)


def writer(ctx, approved, *actions, speech=""):
    script = Row(source_outline=Row(source=Row(context=ctx), scenes=[approved]))
    blocks = [Row(kind="action", text=s) for s in actions]
    if speech:
        blocks.insert(1, Row(kind="dialogue", text=speech))
    target = Row(source_scene_id=approved.id)
    return _scene_order_error(script, target, Row(heading="", blocks=blocks))


@pytest.mark.parametrize("action", [
    LIFT, LIFT + " Linh thấy một cốc sữa.", LIFT + " Linh thấy hai cốc trống.",
    LIFT + " " + LOOK.replace("sữa", "trà"), LIFT + " " + LOOK.replace("Linh", "An"),
    LIFT + " " + LOOK.replace("thấy", "định nhìn"), LIFT + " " + LOOK.replace("thấy", "không thấy"),
    LIFT + f' Linh nói “{LOOK}”', LOOK + " " + LIFT, f"{LIFT} {STOP} {LOOK}",
    "Linh nhấc nắp hộp, An cúi xuống rồi thấy một cốc sữa và một cốc trống.",
    "An nhấc nắp hộp. " + LOOK, "Linh chưa nhấc nắp hộp. " + LOOK,
])
def test_missing_or_out_of_order_before_first_cut(action):
    ctx = source(IDEA, RULE)
    first = scene(f"{action} {STOP}")
    decisions = []
    assert outline_cut_problem(ctx, [first], target=1, decisions=decisions)
    assert any(d.reason == "missing_action" and d.verdict == "FAIL" for d in decisions)
    with pytest.raises(SequenceViolation):
        writer(ctx, scene(f"{LIFT} {LOOK} {STOP}"), action, STOP, speech=LOOK)


@pytest.mark.parametrize("action", [
    "Linh đưa tay nhấc nắp hộp. " + LOOK,
    "Tay phải Linh chạm vào nắp hộp rồi nhấc nắp hộp lên cao. " + LOOK,
    f"{LIFT} {LOOK}", "Linh nhấc nắp hộp, thấy một cốc sữa và một cốc trống.",
    LIFT + " Cô nhìn thấy một cốc sứ đựng sữa và một chiếc cốc rỗng.",
    LIFT + " Trên khay có một cốc sữa và một cốc trống. Linh nhìn vào hai cốc.",
    LIFT + " Linh thấy 1 cốc trống và 1 cốc sữa.",
])
def test_visible_pair_in_the_right_window(action):
    ctx = source(IDEA, RULE)
    first = scene(f"{action} {STOP}")
    assert not outline_cut_problem(ctx, [first], target=1)
    assert not writer(ctx, first, LIFT, LOOK, STOP)


def test_no_obligation_from_a_hypothesis_or_another_scene():
    first = scene(f"{LIFT} {STOP}")
    assert not outline_cut_problem(source(IDEA.replace("cô nhấc", "cô định nhấc"), RULE), [first], target=1)
    assert not outline_cut_problem(source(IDEA, RULE), [first, scene("Linh rót sữa.")], target=2)


@pytest.mark.parametrize("new", [
    WORK + ".", JOINT.replace("Minh", "Bà An"), JOINT.replace("giữ", "chưa giữ"),
    JOINT.replace("giữ", "định giữ"), JOINT.replace("mép", "quai"), JOINT.replace("trong lúc", "rồi"),
])
def test_keep_approved_shared_contact_only_when_sourced(new):
    ctx = source("Hai người ngồi cạnh nhau.")
    original = scene(JOINT, "Bà An, Minh")
    assert not outline_cut_problem(ctx, [scene(WORK + ".", original.characters)], target=1)
    with pytest.raises(SequenceViolation):
        writer(ctx, original, new, speech=HOLD)
    assert outline_cut_problem(source(ctx.idea, "Cảnh một, " + JOINT),
                               [scene(new, original.characters)], target=1)


def test_preserve_concurrency_in_either_direction_and_standalone_grip():
    ctx = source("Hai người ngồi cạnh nhau.")
    original = scene(JOINT, "Bà An, Minh")
    assert not writer(ctx, original, f"{HOLD} trong khi {WORK}.")
    assert not writer(ctx, original, JOINT)
    separate = scene(f"{HOLD}. {WORK}.", original.characters)
    assert not writer(ctx, separate, HOLD, WORK)
    with pytest.raises(SequenceViolation):
        writer(ctx, separate, WORK)


def test_ambiguous_sighting_is_left_for_review():
    ctx = source(IDEA, RULE)
    first = scene(f"{LIFT} Linh thấy hai cốc, một đựng sữa, một để trống. {STOP}")
    decisions = []
    assert not outline_cut_problem(ctx, [first], target=1, decisions=decisions, defer_uncertain=True)
    assert any(d.verdict == "UNCERTAIN" for d in decisions)
    assert outline_cut_problem(ctx, [first], target=1)


def test_optional_example_does_not_lock_a_grip():
    ctx = source("Hai người ngồi cạnh nhau.", "Cảnh một, Minh có thể giữ mép túi.")
    assert not outline_cut_problem(ctx, [scene(WORK + ".", "Minh, Bà An")], target=1)
    ctx.constraints = ["Cảnh một, " + JOINT]
    assert outline_cut_problem(ctx, [scene(WORK + ".", "Bà An")], target=1)


@pytest.mark.parametrize("support", [HOLD, HOLD + " để vải nằm phẳng"])
def test_a_purpose_after_a_performed_action_does_not_cancel_contact(support):
    ctx = source("Hai người ngồi cạnh nhau.")
    work = "Bà An luồn kim qua vải để vá túi"
    joint = f"{work} trong lúc {support}."
    approved = scene(joint, "Minh, Bà An")
    assert not writer(ctx, approved, joint)
    with pytest.raises(SequenceViolation):
        writer(ctx, approved, work + ".")
    with pytest.raises(SequenceViolation):
        writer(ctx, approved, joint.replace("Minh giữ", "Bà An giữ"))


def test_concurrent_clause_may_come_first_and_paraphrase_needs_review():
    ctx = source("Hai người ngồi cạnh nhau.")
    original = scene(JOINT, "Minh, Bà An")
    assert not writer(ctx, original, "Trong lúc bà An vá túi, Minh vẫn giữ mép túi.")
    with pytest.raises(SequenceViolation) as error:
        writer(ctx, original, "Bà An khâu lại túi trong lúc Minh giữ mép túi.")
    assert error.value.verdict == "UNCERTAIN"
