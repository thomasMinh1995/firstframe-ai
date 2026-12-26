"""The slider can stop moving between two pulls. The performer's hand has its own cut."""
import unicodedata

import pytest

from app.application.outline_cuts import after_hand_stop, outline_cut_problem
from app.application.screenplay_composition import SceneSourceConflict
from app.application.short_film_beats import HAND_STOPS, performed_hand_stop, plan_short_film_scene
from test_scene_development import basket
from test_staging_scene_evidence import scene, source
from test_stopped_slider import CUT, FIRST, IDEA, LOCK, SECOND, STUCK

JAM = "Thanh trượt dừng lại khi mắc vào vải."
TRIED = f"{FIRST} {SECOND}"
CONTEXT = source(IDEA, LOCK)


@pytest.mark.parametrize("form", ["NFC", "NFD"])
@pytest.mark.parametrize("jam", [
    JAM, "Con trượt dừng lại.", "Đầu khóa ngừng lại.", "Chiếc khóa kéo bỗng dừng lại.",
    "Con trượt của khóa kéo dừng lại ở mép túi.", "Thanh trượt  dừng  lại.",
])
def test_a_mechanical_pause_does_not_cut_the_outline_or_writer(jam, form):
    jam = unicodedata.normalize(form, jam)
    assert not performed_hand_stop(HAND_STOPS[0], jam)
    action = f"{FIRST} {jam} {SECOND} {STUCK} {CUT}"
    assert outline_cut_problem(CONTEXT, [scene(action, "Lan")]) is None
    held = action.replace(CUT, "Lan dừng tay và vẫn giữ đầu khóa.")
    assert not outline_cut_problem(CONTEXT, [scene(held, "Lan")])
    p = basket(0)
    row = p.source_screenplay.source_outline.scenes[0]
    row.action = action
    assert plan_short_film_scene(p, row, p.source_screenplay.scenes[0], 0)
    row.action = f"{TRIED} {jam}"
    with pytest.raises(SceneSourceConflict):
        plan_short_film_scene(p, row, p.source_screenplay.scenes[0], 0)


@pytest.mark.parametrize("action", [
    f"{FIRST} {SECOND} {JAM}", f"{FIRST} {JAM} {CUT}", f"{FIRST} {CUT} {SECOND} {JAM}",
    f"{FIRST} {JAM} {SECOND} {CUT} Lan quay đi.", f"{FIRST} Lan dừng lại. {SECOND} {CUT}",
    f"{FIRST} {JAM} {SECOND} {CUT} {CUT}", f"{FIRST} {JAM} {SECOND} Lan chưa dừng tay.",
    f"{TRIED} Lan dừng tay, rồi Lan dừng tay.", f"{TRIED} Con trượt dừng lại, ông Quân dừng tay.",
    f"{TRIED} Con trượt dừng lại, ông Hải dừng tay.", f"{TRIED} Lan dừng tay, con trượt dừng lại rồi Lan kéo tiếp.",
    f"{TRIED} Lan dừng tay và buông hẳn tay nắm khóa.", f"{TRIED} Lan dừng tay và thả nhẹ tay khỏi khóa.",
])
def test_a_missing_early_or_misattributed_hand_stop_blocks_the_outline(action):
    assert outline_cut_problem(CONTEXT, [scene(action, "Lan")])


def test_report_the_tail_after_the_hand_even_if_the_slider_pauses_in_the_same_sentence():
    line = "Thanh trượt dừng lại, Lan dừng tay rồi quay đi."
    assert performed_hand_stop(HAND_STOPS[0], line)
    assert after_hand_stop([line], HAND_STOPS[0]) == (1, "rồi quay đi.")


def test_the_author_can_lock_the_mechanical_pause_itself():
    ctx = source("Lan thử túi.", "Cảnh một dừng khi con trượt dừng lại.")
    move = "Lan kéo thanh trượt. "
    assert not outline_cut_problem(ctx, [scene(move + "Con trượt dừng lại.", "Lan")])
    assert outline_cut_problem(ctx, [scene(move + "Lan dừng tay.", "Lan")])
    assert outline_cut_problem(ctx, [scene(move + "Con trượt dừng lại. Lan nhìn xuống.", "Lan")])


@pytest.mark.parametrize("who", ["Lan", "Ông Hải", "Ông Hải khẽ"])
@pytest.mark.parametrize("join", [", ", " và ", " rồi "])
def test_the_person_after_a_mechanical_pause_owns_the_cut(who, join):
    action = f"{TRIED} Con trượt dừng lại{join}{who} dừng tay."
    assert bool(outline_cut_problem(CONTEXT, [scene(action)])) == (who != "Lan")
    rows = [scene(f"{TRIED} {who} dừng tay.", "Lan"), scene("Ông Hải đến bên con.", "Ông Hải")]
    assert bool(outline_cut_problem(CONTEXT, rows, target=1)) == (who != "Lan")

@pytest.mark.parametrize("act,ok", [
    ("Lan buông ngón tay ra khỏi chiếc ghim áo.", True), ("Lan buông ngón tay ra khỏi chiếc kẹp.", False),
    ("Bà Tâm buông ngón tay ra khỏi chiếc ghim.", False), ("Lan buông ngón tay nhưng vẫn cầm chiếc ghim.", False),
    ("Lan buông ngón tay ra khỏi chiếc ghim. Lan nhìn lên.", False),
    ("Lan buông hẳn chiếc ghim ra.", True), ("Lan thả lỏng ngón tay và buông hẳn chiếc ghim áo ra.", True),
    ("Bà Tâm buông hẳn chiếc ghim ra.", False), ("Lan buông hẳn chiếc ghim khác ra.", False),
    ("Lan chưa buông hẳn chiếc ghim ra.", False), ("Lan thả lỏng ngón tay.", False),
    ("Lan buông hẳn chiếc ghim ra. Lan nhìn lên.", False), ("Lan buông hẳn chiếc kẹp ra.", False),
    ("Lan buông hẳn chiếc ghim ra. Lan buông hẳn chiếc ghim ra.", False), ("Lan buông hẳn chiếc ghim quần ra.", False),
])
def test_release_requires_the_actor_and_object_through_writer(act, ok):
    p = basket(0)
    row = (outline := p.source_screenplay.source_outline).scenes[0]
    row.action = f"Lan giữ chiếc ghim áo. {act}"
    outline.source.context.constraints[1] = "Cảnh một dừng khi Lan thả tay khỏi chiếc ghim."
    assert (outline_cut_problem(outline.source.context, outline.scenes, target=1) is None) is ok
    if ok:
        assert plan_short_film_scene(p, row, p.source_screenplay.scenes[0], 0).actions[-1] == act
