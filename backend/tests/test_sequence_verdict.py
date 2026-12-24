"""One semantic result, while the existing manual and repair paths still block."""
from types import SimpleNamespace

import pytest
from test_author_action_sequence import brief, COUNTER, HALL
from test_outline_action_sequence import pair

from app.application import scene_sequence as seq
from app.application.author_sequence import author_order
from app.application.outline_cuts import author_texts, outline_cut_problem, scene_requirements

CONTEXT = brief(COUNTER + " " + HALL[:-1] + " khi màn ảnh sáng lên.")
REQUIREMENTS = scene_requirements(CONTEXT)
ORDER = author_order(REQUIREMENTS)
ENTRY = "Ba bước vào."
END = "Ba ngồi bên Linh khi màn ảnh sáng lên."
SOUND = "Ba giơ hai vé. Hai tiếng tách vang lên."
ACTION = "Ba bấm cả hai vé."
CAST = ["Linh", "Ba"]


def track(*lines):
    return " ".join(lines)


def test_indirect_sound_is_not_a_proven_order_violation():
    text = track(ENTRY, SOUND, END)
    with pytest.raises(seq.SequenceViolation) as err:
        seq.sequence_problem(ORDER, 2, text, CAST, diagnose=True)
    assert getattr(err.value, "verdict", "FAIL") == "UNCERTAIN"
    assert (err.value.code, err.value.detail) == ("order", "missing_action")
    assert seq.sequence_problem(ORDER, 2, text, CAST) == str(err.value)
    assert outline_cut_problem(CONTEXT, pair(second=text)) == str(err.value)


def test_block_evidence_uses_the_action_field_and_original_indices():
    blocks = [SimpleNamespace(text=t, kind=k) for k, t in [
        ("action", ENTRY), ("dialogue", ACTION), ("action", SOUND), ("action", END)]]
    with pytest.raises(seq.SequenceViolation) as err:
        seq.sequence_problem(ORDER, 2, track(ENTRY, SOUND, END), CAST, diagnose=True, blocks=blocks)
    result = err.value.decision
    assert (result.scene, result.block_number, result.field) == (2, 3, "blocks")
    assert result.requirement == ORDER.source
    assert result.evidence in SOUND and "tách" in result.evidence
    assert result.reason == "indirect_action"


@pytest.mark.parametrize("line,ending,reason", [
    ("Linh bấm hai vé.", "Ba ngồi xuống.", "actor"),
    ("Ba bấm một vé.", END, "quantity"),
    (SOUND, "Ba ngồi xuống.", "closing_cue"),
    ("Ba lặng im.", END, "missing_action"),
])
def test_explicit_errors_win_over_weak_evidence(line, ending, reason):
    text = track(ENTRY, line, ending)
    result = seq.assess_sequence(ORDER, 2, text, CAST)
    assert (result.verdict, result.reason) == ("FAIL", reason)
    assert result.field == "action" and result.evidence in text


def test_pass_requires_an_applicable_assignment():
    scenes = pair(second=track(ENTRY, ACTION, END))
    sources = author_texts(CONTEXT)
    valid = seq.assess_outline(REQUIREMENTS, sources, scenes)
    assert valid.verdict == "PASS" and valid.scene == 2 and valid.requirement == ORDER.source
    assert seq.assess_sequence(None, 2, ACTION, CAST) is None
    for missing in (None, {}, {"2": []}, {"2": [None]}, {"2": ["Trong sân, Lan đợi."]}):
        assert seq.assess_outline(missing, sources, scenes) is None
    assert seq.assess_outline(REQUIREMENTS, sources, scenes, target=99) is None
    scenes[1].action = "The father walks in, punches both tickets and sits next to his daughter."
    assert seq.assess_outline(REQUIREMENTS, sources, scenes) is None


def test_early_action_takes_precedence_and_transition_is_a_distinct_source():
    scenes = pair(second=track(ENTRY, SOUND, END))
    result = seq.assess_outline(REQUIREMENTS, author_texts(CONTEXT), scenes, transitions={scenes[0].id: ACTION})
    assert (result.verdict, result.scene, result.reason) == ("FAIL", 1, "wrong_scene")
    assert result.evidence == ACTION and result.field == "transition"


def test_missing_multiple_requirements_preserves_original_diagnostic():
    with pytest.raises(seq.SequenceViolation) as err:
        seq.sequence_problem(ORDER, 2, track(ENTRY, SOUND, "Ba ngồi xuống."), CAST, diagnose=True)
    assert (err.value.code, err.value.detail) == ("order", "missing_action")
    assert err.value.decision.reason == "closing_cue"
