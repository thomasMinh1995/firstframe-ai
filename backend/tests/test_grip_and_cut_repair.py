"""An intended pull needs evidence that the same part actually moved or jammed."""
import unicodedata

import pytest

from app.application.outline_cuts import outline_cut_problem
from app.application.scene_evidence import pull_count
from app.application.screenplay_composition import sentences
from test_staging_scene_evidence import scene, source

FIRST = "Lan dùng ngón tay cầm thanh kéo của con trượt để kéo lần thứ nhất."
BIND = "Con trượt chạy dọc trên đường ray nhưng bị mắc chặt vào mép vải bên trong."
SECOND = "Lan thả tay ra rồi cầm thanh kéo của con trượt để kéo lần thứ hai."
AGAIN = "Con trượt lại bị kẹt cứng vào mép vải."
STOP = "Lan dừng tay."


def blocked(text):
    ctx = source("Lan kéo hai lần, khóa mắc vào vải. Cảnh một dừng khi Lan dừng tay.")
    return outline_cut_problem(ctx, [scene(text, "Lan")])


@pytest.mark.parametrize("form", ["NFC", "NFD"])
@pytest.mark.parametrize("end", [AGAIN + " " + STOP, "Con trượt bị mắc vào mép vải và Lan chịu dừng tay vì khóa mắc."])
def test_count_two_numbered_pulls_with_observed_outcomes(form, end):
    text = unicodedata.normalize(form, " ".join([FIRST, BIND, SECOND, end]))
    assert pull_count(sentences(text), "lan") == 2
    assert blocked(text) is None


@pytest.mark.parametrize("old,new", [
    (FIRST, "Lan chưa cầm thanh kéo của con trượt để kéo lần thứ nhất."),
    (SECOND, SECOND.replace("Lan", "Hoa")),
    ("lần thứ nhất", "lần thứ hai"), ("lần thứ hai", "lần thứ ba"),
    ("thanh kéo của con trượt", "quai của túi"),
    (BIND, "Lan nhìn tay."), (BIND, "Con trượt chưa mắc vào vải."),
    (AGAIN, "Con trượt khác bị mắc vào mép vải."), (AGAIN, "Con trượt bị kẹt?"),
    (SECOND, SECOND.replace("con trượt", "đầu khóa")),
    (FIRST, "Lan kéo con trượt. " + FIRST), (STOP, STOP + " Lan bước đi."),
])
def test_no_inference_from_intent_or_wrong_sequence(old, new):
    assert blocked(" ".join([FIRST, BIND, SECOND, AGAIN, STOP]).replace(old, new))


def test_handling_a_clasp_does_not_count_as_a_pull():
    assert pull_count(sentences(FIRST + " " + SECOND + " " + STOP), "lan") == 0


def test_distinguish_a_grip_instruction_from_spoken_confirmation():
    from test_dialogue_before_action import MOVE, OFFER, setup_scene

    reply = "Bà Tâm nhìn Lan và nói con giữ chặt cạnh khung bên này nhé."
    _, outline = setup_scene(OFFER, reply, MOVE)
    error = outline_cut_problem(outline.source.context, outline.scenes)
    assert error and "chỉ dẫn cách giữ" in error
    _, corrected = setup_scene(OFFER, "Bà Tâm nói: Được, con giữ chặt cạnh khung bên này nhé.", MOVE)
    assert not outline_cut_problem(corrected.source.context, corrected.scenes)


def test_one_repair_addresses_both_endings_and_keeps_the_stability_requirement(monkeypatch):
    from test_scene_repair_evidence import repair

    ctx = source("Lan chuyển giỏ vào nhà.",
                 "Cảnh một chỉ có Lan và dừng khi cô đặt giỏ xuống sân, hai tay còn giữ giỏ.",
                 "Dừng khi giỏ đã đứng vững trong nhà và hai người buông tay.")
    first = scene("Lan dịch giỏ đặt giỏ xuống sân, hai tay còn giữ giỏ.", "Lan")
    last = scene("Hai người nhấc giỏ. Hai người đặt giỏ xuống nền nhà. "
                 "Dừng khi giỏ đã đứng vững trong nhà và hai người buông tay.")
    goals, msg = repair(ctx, [first, last], monkeypatch)
    assert [g["scene"] for g in goals] == [1, 2]
    assert "viết riêng câu cuối" in msg and "trạng thái thực tế" in msg
    first.action = "Lan đặt giỏ xuống sân, hai tay còn giữ giỏ."
    last.action = last.action.replace("Dừng khi giỏ", "Giỏ")
    assert not outline_cut_problem(ctx, [first, last])
    last.action = last.action.replace(". Giỏ đã", " để giỏ đã")
    assert outline_cut_problem(ctx, [first, last])
