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


def check(action):
    return outline_cut_problem(source(IDEA, LOCK), [scene(action, "Lan")])


@pytest.mark.parametrize("form", ["NFC", "NFD"])
@pytest.mark.parametrize("jam", [
    JAM, "Con trượt dừng lại.", "Đầu khóa ngừng lại.", "Chiếc khóa kéo bỗng dừng lại.",
    "Con trượt của khóa kéo dừng lại ở mép túi.", "Thanh trượt  dừng  lại.",
])
def test_a_mechanical_pause_does_not_cut_the_outline_or_writer(jam, form):
    jam = unicodedata.normalize(form, jam)
    assert not performed_hand_stop(HAND_STOPS[0], jam)
    action = f"{FIRST} {jam} {SECOND} {STUCK} {CUT}"
    assert check(action) is None
    assert not check(f"{FIRST} {jam} {SECOND} {STUCK} Lan dừng tay và vẫn giữ đầu khóa.")
    p = basket(0)
    row = p.source_screenplay.source_outline.scenes[0]
    row.action = action
    assert plan_short_film_scene(p, row, p.source_screenplay.scenes[0], 0)


@pytest.mark.parametrize("action", [
    f"{FIRST} {SECOND} {JAM}", f"{FIRST} {JAM} {CUT}", f"{FIRST} {CUT} {SECOND} {JAM}",
    f"{FIRST} {JAM} {SECOND} {CUT} Lan quay đi.", f"{FIRST} Lan dừng lại. {SECOND} {CUT}",
    f"{FIRST} {JAM} {SECOND} {CUT} {CUT}", f"{FIRST} {JAM} {SECOND} Lan chưa dừng tay.",
    f"{TRIED} Lan dừng tay, rồi Lan dừng tay.", f"{TRIED} Con trượt dừng lại, ông Quân dừng tay.",
    f"{TRIED} Con trượt dừng lại, ông Hải dừng tay.", f"{TRIED} Lan dừng tay, con trượt dừng lại rồi Lan kéo tiếp.",
    f"{TRIED} Lan dừng tay và buông hẳn tay nắm khóa.", f"{TRIED} Lan dừng tay và thả nhẹ tay khỏi khóa.",
])
def test_a_missing_early_or_misattributed_hand_stop_blocks_the_outline(action):
    assert check(action)


def test_the_writer_does_not_accept_a_slider_as_the_final_hand_action():
    p = basket(0)
    row = p.source_screenplay.source_outline.scenes[0]
    row.action = f"{FIRST} {SECOND} {JAM}"
    with pytest.raises(SceneSourceConflict):
        plan_short_film_scene(p, row, p.source_screenplay.scenes[0], 0)


def test_report_the_tail_after_the_hand_even_if_the_slider_pauses_in_the_same_sentence():
    line = "Thanh trượt dừng lại, Lan dừng tay rồi ngoảnh mặt."
    assert performed_hand_stop(HAND_STOPS[0], line)
    line = "Thanh trượt dừng lại, Lan dừng tay rồi quay đi."
    assert after_hand_stop([line], HAND_STOPS[0]) == (1, "rồi quay đi.")


def test_the_author_can_lock_the_mechanical_pause_itself():
    ctx = source("Lan thử túi.", "Cảnh một dừng khi con trượt dừng lại.")
    move = "Lan kéo thanh trượt. "
    assert not outline_cut_problem(ctx, [scene(move + "Con trượt dừng lại.", "Lan")])
    assert outline_cut_problem(ctx, [scene(move + "Lan dừng tay.", "Lan")])
    assert outline_cut_problem(ctx, [scene(move + "Con trượt dừng lại. Lan nhìn xuống.", "Lan")])


@pytest.mark.parametrize("who", ["Lan", "Ông Hải"])
def test_the_person_after_a_mechanical_pause_owns_the_cut(who):
    action = f"{FIRST} {SECOND} Con trượt dừng lại, {who} dừng tay."
    problem = outline_cut_problem(source(IDEA, LOCK), [scene(action)])
    assert bool(problem) == (who != "Lan")
