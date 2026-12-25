"""Spoken coordination and its gesture occupy one beat, even with 'rằng'."""
import unicodedata

import pytest

from app.application.outline_cuts import outline_cut_problem
from app.application.short_film_beats import _reported_lines
from test_dialogue_before_action import CUT, LEAD, MOVE, setup_scene
from test_scene_dialogue_timing import ASK, END, deliver, scene, spoken

CALL = "Lan ngẩng đầu nhìn bà Tâm và nói rằng mẹ giúp con nhấc qua cửa nhé."
REPLY = "Bà Tâm gật đầu và đáp lại rằng được chứ con để mẹ cùng nâng bên này."


@pytest.mark.parametrize("form", ["NFC", "NFD"])
@pytest.mark.parametrize("rule", ["đáp lại rằng", "trả lời rằng", "đáp rằng"])
def test_keep_each_gesture_immediately_before_its_only_spoken_turn(form, rule):
    lines = [unicodedata.normalize(form, line) for line in (CALL, REPLY.replace("đáp lại rằng", rule))]
    p, o = setup_scene(*lines, MOVE)
    assert not outline_cut_problem(o.source.context, o.scenes)
    blocks, _, request = deliver(p, [(1, "Lan", "Mẹ giúp con nhấc qua cửa nhé.")], [""] * 5)
    assert "dialogue" not in request.response_model.model_fields
    assert spoken(blocks) == [("Lan", "Mẹ giúp con nhấc qua cửa nhé."),
                              ("Bà Tâm", "Được chứ con để mẹ cùng nâng bên này.")]
    assert [b.text for b in blocks] == [
        LEAD, "Lan ngẩng đầu nhìn bà Tâm.", spoken(blocks)[0][1],
        "Bà Tâm gật đầu.", spoken(blocks)[1][1], MOVE, CUT,
    ]


@pytest.mark.parametrize("line", [
    "Lan nói rằng mẹ đã về.", "Lan nói rằng mẹ đã nhấc khung rồi nhé.",
    "Lan nói rằng mẹ cho con thu tiếng đàn nhé.", "Lan nói rằng cô muốn nhờ mẹ.",
    "Lan chưa nói rằng mẹ giúp con nâng nhé.", "Lan định nói rằng mẹ giúp con đỡ nhé.",
    "Lan nhờ bà Tâm nói rằng mẹ giúp con nhấc nhé.",
    "Lan nói rằng mẹ giúp con nhấc nhé rồi buông khung.",
    "Lan nhìn bà Hoa và nói rằng mẹ giúp con nâng nhé.",
    "Lan đang đợi bà Tâm đáp lại rằng được chứ con để mẹ cùng nâng bên này.",
    "Bà Tâm đáp rằng được chứ con để mẹ cùng nâng bên này rồi đi về.",
])
def test_no_direct_words_invented_from_reports(line):
    assert not _reported_lines([line, CUT], ["Lan", "Bà Tâm"])


@pytest.mark.parametrize("parts", [
    (CALL, MOVE), (REPLY, MOVE), (CALL, MOVE, REPLY), (REPLY, CALL, MOVE),
    (CALL, REPLY, REPLY, MOVE), (CALL, REPLY.replace("Bà Tâm", "Lan"), MOVE),
    (CALL, REPLY.replace("gật đầu", "lắc đầu"), MOVE),
])
def test_cannot_fill_in_a_missing_late_or_wrong_confirmation(parts):
    _, o = setup_scene(*parts)
    assert outline_cut_problem(o.source.context, o.scenes)


@pytest.mark.parametrize("report,repeated", [
    *((f"Lan {v} rằng mẹ giữ đầu này giúp con.", True) for v in
      ("đáp lại lời bà Tâm", "nói", "nhắc", "khẽ bảo", "nói với bà Tâm", "khẽ bảo với bà Tâm")),
    *((f"Lan chưa {v} rằng mẹ giữ đầu này giúp con.", False) for v in ("nói", "đáp lại lời bà Tâm", "nói với bà Tâm")),
    *((f"Lan nói{who} rằng mẹ giữ đầu {what}.", False) for who in (" với bà Tâm", "")
      for what in ("kia giúp con", "này giúp con hôm qua")),
])
def test_only_a_complete_performed_report_suppresses_the_new_turn(report, repeated):
    p = scene()
    p.source_screenplay.source_outline.scenes[-1].action = " ".join([END[0], report, *END[1:]])
    blocks, _, _ = deliver(p, [(2, *ASK)], [""] * 5)
    assert report in [b.text for b in blocks] and blocks[-1].text == CUT
    assert spoken(blocks) == ([] if repeated else [ASK])


PEN_HELD = ["cầm bút bằng tay phải", "cầm hộp mực và cây bút chì lên bàn", "giữ cây bút"]
PEN_FREE = ["cầm bút và trả lại cho Lan", "cầm bút rồi buông xuống", "cầm hộp bút", "cầm hộp và chưa lấy bút",
            "cầm bút khác", "cầm thẻ và bảo Lan lấy bút", "chờ Lan cầm bút", "cầm vở và mua bút",
            "cầm hộp và chờ Lan lấy bút", "chưa cầm hộp và cây bút", "cầm vở và Lan cầm bút"]
NEEDLE = "cầm cuộn chỉ trắng và cây kim khâu lên mặt bàn"

@pytest.mark.parametrize("action,line,keep", [
    *((act, f"lấy {obj} cho mẹ.", obj != "bút" or act in PEN_FREE) for act in PEN_FREE + PEN_HELD for obj in ("bút", "thước")),
    *((NEEDLE, f"lấy {obj} cho mẹ.", False) for obj in ("kim", "cây kim", "kim khâu")),
    *((NEEDLE, f"lấy {obj} cho mẹ.", True) for obj in ("kim khác", "kim băng", "cái kéo", "hộp kim")),
    ("cầm thước", "lấy cây kim khâu cho mẹ nhé.", True), ("cầm thước", "lấy chiếc kéo cho mẹ.", True),
    ("cầm thước", "kéo cho mẹ.", False), ("cầm thước", "khâu cho mẹ.", False),
])
def test_offer_a_needed_tool_without_reassigning_the_work(action, line, keep):
    p = scene()
    p.source_screenplay.source_outline.scenes[-1].action = f"{LEAD} Bà Tâm {action}. Lan mở hộp. {CUT}"
    turn = ("Lan", f"Để con {line}")
    blocks, _, _ = deliver(p, [(2, *turn)], [""] * 4)
    assert blocks[-1].text == CUT and spoken(blocks) == ([turn] if keep else [])
