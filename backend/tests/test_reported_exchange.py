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


@pytest.mark.parametrize("verb", ["nói rằng", "nhắc rằng", "khẽ bảo rằng"])
def test_generated_words_cannot_repeat_a_complete_utterance_in_a_report(verb):
    p = scene()
    row = p.source_screenplay.source_outline.scenes[-1]
    report = f"Lan {verb} mẹ giữ đầu này giúp con."
    row.action = " ".join([END[0], report, *END[1:]])
    blocks, _, _ = deliver(p, [(2, *ASK)], [""] * 5)
    assert report in [b.text for b in blocks]
    assert not spoken(blocks)
    assert blocks[-1].text == CUT


@pytest.mark.parametrize("report", [
    "Lan chưa nói rằng mẹ giữ đầu này giúp con.",
    "Lan nói rằng mẹ giữ đầu kia giúp con.",
    "Lan nói rằng mẹ giữ đầu này giúp con hôm qua.",
])
def test_a_plan_or_a_different_sentence_does_not_mute_new_words(report):
    p = scene()
    p.source_screenplay.source_outline.scenes[-1].action = " ".join([END[0], report, *END[1:]])
    blocks, _, _ = deliver(p, [(2, *ASK)], [""] * 5)
    assert spoken(blocks) == [ASK]
