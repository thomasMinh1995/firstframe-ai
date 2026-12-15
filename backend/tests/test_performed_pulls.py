"""Count performed attempts without treating a hand direction as a new subject."""
import unicodedata

import pytest

from app.application.outline_cuts import outline_cut_problem
from app.application.scene_evidence import pull_count
from app.application.screenplay_composition import sentences
from test_staging_scene_evidence import scene, source


FIRST = "Lan dùng tay phải kéo thanh trượt của khóa kéo lên trên."
AGAIN = "Lan kéo mạnh thanh trượt thêm một lần nữa nhưng khóa vẫn không nhích."


@pytest.mark.parametrize("form", ["NFC", "NFD"])
@pytest.mark.parametrize("action, count", [
    (f"{FIRST} {AGAIN}", 2),
    (f"Lan dùng tay trái kéo dây. {AGAIN}", 2),
    (f"Lan dùng tay kéo dây. {AGAIN}", 2),
    (f"Ông Hải dùng tay phải kéo dây. {AGAIN}", 1),
    (f"Lan chưa dùng tay phải kéo dây. {AGAIN}", 1),
    (f"Lan không dùng tay trái kéo dây. {AGAIN}", 1),
    (FIRST, 1),
    (f"{FIRST} {AGAIN} Lan kéo lần thứ ba.", 3),
    ("Lan dùng tay phải giữ khóa kéo.", 0),
    ("Lan dùng tay trái giật dây hai lần.", 2),
    ("Lan định dùng tay trái kéo dây. Lan dùng tay phải kéo dây.", 1),
    ("Lan dùng tay phải kéo dây rồi dùng tay trái giật nhẹ.", 2),
    ("Lan cầm dây bằng hai tay rồi dùng tay trái kéo hai lần.", 2),
    ("Lan nhìn rồi ông Hải dùng tay trái kéo hai lần.", 0),
    ("Lan nói: “Lan dùng tay phải kéo hai lần.”", 0),
    ("Lan nhẹ nhàng dùng tay phải kéo dây 3 lần.", 3),
])
def test_direction_does_not_change_count_or_cut(form, action, count):
    ctx = source("Lan kéo hai lần. Cảnh một dừng khi Lan dừng tay.")
    line = unicodedata.normalize(form, action + " Lan dừng tay.")
    assert pull_count(sentences(line), "lan") == count
    assert (outline_cut_problem(ctx, [scene(line)]) is None) == (count == 2)


@pytest.mark.parametrize("tail", [" Lan quay lại.", " rồi nhìn lên.", " và kéo lần nữa."])
def test_two_valid_pulls_still_require_an_immediate_cut(tail):
    ctx = source("Lan kéo hai lần. Cảnh một dừng khi Lan dừng tay.")
    assert outline_cut_problem(ctx, [scene(f"{FIRST} {AGAIN} Lan dừng tay{tail}")])


@pytest.mark.parametrize("tail", [". Lan quay lại.", " và dùng tay phải kéo tiếp.", ", giật dây.", " và cô kéo thêm."])
def test_third_action_in_or_after_the_last_sentence_is_a_cut_error(tail):
    ctx = source("Lan kéo hai lần. Cảnh một dừng khi Lan dừng tay.")
    result = outline_cut_problem(ctx, [scene(f"Lan kéo dây hai lần. Lan dừng tay{tail}")])
    assert result and "câu 2" in result


@pytest.mark.parametrize("end", ["vì khóa kéo bị kẹt", "và khóa kéo vẫn mắc", "và không kéo nữa"])
def test_state_or_negation_is_not_another_pull(end):
    ctx = source("Lan kéo hai lần. Cảnh một dừng khi Lan dừng tay.")
    assert not outline_cut_problem(ctx, [scene(f"Lan kéo dây hai lần. Lan dừng tay {end}.")])


@pytest.mark.parametrize("side", ["trái", "phải"])
@pytest.mark.parametrize("count", [1, 2, 3])
def test_hand_in_the_brief_preserves_the_required_attempt_count(side, count):
    ctx = source(f"Lan dùng tay {side} kéo hai lần. Cảnh một dừng khi Lan dừng tay.")
    action = f"Lan dùng tay {side} kéo dây {count} lần. Lan dừng tay."
    assert (outline_cut_problem(ctx, [scene(action)]) is None) == (count == 2)
