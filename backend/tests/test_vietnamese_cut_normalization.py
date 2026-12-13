"""Canonical equivalents must neither drop a cut nor conceal a duplicate."""
import unicodedata

import pytest

from app.application.outline_cuts import action_cuts, cut_instructions, outline_cut_problem
from app.application.screenplay_composition import SceneSourceConflict
from app.application.screenplay_writing import write_scene
from app.application.short_film_beats import HAND_STOPS, performed_hand_stop
from test_scene_development import END, OPEN, Writer, basket, develop
from test_staging_scene_evidence import scene, source


def decomposed(text):
    return unicodedata.normalize("NFD", text)


PULLS = "Huệ kéo dây một lần. Huệ kéo lần thứ hai."
RULE = "Huệ kéo hai lần. Cảnh một kết khi Huệ dừng tay."


@pytest.mark.parametrize("instruction", [RULE, decomposed(RULE)])
@pytest.mark.parametrize("form", ["NFC", "NFD"])
@pytest.mark.parametrize("tail,accepted", [
    ("Huệ dừng tay.", True),
    ("Huệ khựng tay lại.", True),
    ("Huệ chưa dừng tay.", False),
    ("Ông Phú dừng tay.", False),
    ("Huệ dừng tay rồi bước ra.", False),
    ("Huệ kéo dây lần nữa. Huệ dừng tay.", False),
    ("Huệ dừng tay. Huệ nhìn xuống.", False),
    ("Huệ dừng tay. Huệ dừng tay.", False),
])
def test_approval_checks_the_same_person_count_and_terminal_beat(instruction, form, tail, accepted):
    action = unicodedata.normalize(form, f"{PULLS} {tail}")
    row = scene(action, decomposed("Huệ, Ông Phú"))
    ctx = source(instruction)
    assert (outline_cut_problem(ctx, [row]) is None) is accepted
    assert row.action == action and ctx.idea == instruction


@pytest.mark.parametrize("tail", ["Huệ buông tay.", "Bàn tay của Huệ thả.", "Huệ rời tay."])
def test_final_release_does_not_need_a_numbered_scene(tail):
    ctx = source("Huệ xếp sách.", "Cắt khi Huệ buông tay.")
    row = scene("Huệ đặt sách ngay ngắn. " + decomposed(tail), "Huệ")
    assert not outline_cut_problem(ctx, [row])


@pytest.mark.parametrize("intro", ["không", "chuẩn bị", "chưa hề", "sắp", "muốn", "định"])
def test_decomposed_negation_before_a_composed_cue_is_not_an_event(intro):
    assert not performed_hand_stop(HAND_STOPS[0], decomposed("Huệ " + intro) + " dừng tay.")


def test_joint_release_and_premature_repeats_are_checked_in_both_encodings():
    ctx = source("Hai người cất đồ.", "Cắt khi hai người buông tay.")
    assert not outline_cut_problem(ctx, [scene(decomposed("Họ cùng thả tay."))])
    assert outline_cut_problem(ctx, [scene(decomposed("Lan buông tay.") + " Họ cùng thả tay.")])
    assert outline_cut_problem(ctx, [scene(decomposed("Lan buông tay."))])


def test_mixed_script_cannot_hide_an_earlier_stop_or_a_missing_attempt():
    ctx = source(RULE)
    row = scene(PULLS + decomposed(" Huệ dừng tay.") + " Huệ ngừng tay.", "Huệ")
    assert outline_cut_problem(ctx, [row])
    row.action = "Huệ kéo dây. Huệ dừng tay."
    assert outline_cut_problem(ctx, [row])
    row.action = PULLS + " Huệ dung tay."
    assert outline_cut_problem(ctx, [row])


def test_lock_is_found_without_rewriting_the_decomposed_instruction():
    text = decomposed("Cảnh một dừng khi Huệ dừng tay.")
    ctx = source("Huệ kéo sợi dây.", text)
    locks = cut_instructions(ctx)
    assert not action_cuts(locks)
    assert action_cuts(locks, include_hands=True) == {"1": ["Huệ dừng tay"]}
    assert ctx.constraints == [text]


@pytest.mark.parametrize("position,approved", [(0, OPEN), (1, END)])
def test_writer_reads_the_cut_and_preserves_the_approved_original(position, approved):
    p = basket(position)
    original = [decomposed(s) for s in approved]
    outline = p.source_screenplay.source_outline
    outline.scenes[position].action = " ".join(original)
    before = p.model_dump()
    result, data = develop(p, [""] * len(original))
    assert result == original
    assert [beat["action"] for beat in data["approved_beats"]] == original
    assert p.model_dump() == before


@pytest.mark.parametrize("position,approved", [(0, OPEN), (1, END)])
def test_writer_still_rejects_a_duplicate_before_the_provider(position, approved):
    p = basket(position)
    sc = p.source_screenplay.source_outline.scenes[position]
    sc.action = decomposed(approved[-1]) + " " + sc.action
    provider = Writer([])
    with pytest.raises(SceneSourceConflict):
        write_scene(p, provider)
    assert not provider.calls


@pytest.mark.parametrize("note", ["Cảnh một.", "Cắt khi Huệ dừng tay.", "Ghi chú cho Writer."])
def test_decomposed_stage_direction_is_not_an_action(note):
    ctx = source("Huệ xếp sách.")
    assert outline_cut_problem(ctx, [scene(decomposed(note) + " Huệ đặt sách xuống.", "Huệ")])


def test_decomposed_instruction_does_not_justify_a_repeat_in_writer():
    p = basket(0)
    outline = p.source_screenplay.source_outline
    outline.source.context.constraints[1] = decomposed(outline.source.context.constraints[1])
    outline.scenes[0].action = "Lan dừng tay. " + outline.scenes[0].action
    provider = Writer([])
    with pytest.raises(SceneSourceConflict):
        write_scene(p, provider)
    assert not provider.calls


@pytest.mark.parametrize("last", [
    "Lan buông tay.",
    "Bà Tâm buông tay rồi đứng dậy.",
    "Bà Tâm chưa buông tay.",
])
@pytest.mark.parametrize("form", ["NFC", "NFD"])
def test_invalid_release_cannot_fall_back_to_an_unlocked_final_scene(last, form):
    p = basket()
    sc = p.source_screenplay.source_outline.scenes[-1]
    sc.action = " ".join([*END[:-1], unicodedata.normalize(form, last)])
    provider = Writer([])
    with pytest.raises(SceneSourceConflict):
        write_scene(p, provider)
    assert not provider.calls


def test_decomposed_final_rule_leaves_the_source_intact():
    p = basket()
    ctx = p.source_screenplay.source_outline.source.context
    ctx.constraints[-2] = decomposed(ctx.constraints[-2])
    before = p.model_dump()
    result, _ = develop(p, [""] * len(END))
    assert result == END and p.model_dump() == before


def test_line_break_before_a_direction_does_not_disappear():
    ctx = source("Lan tiếp mẹ.")
    assert outline_cut_problem(ctx, [scene("Lan nhìn kệ sách\nCảnh hai. Lan nhấc sách.", "Lan")])
