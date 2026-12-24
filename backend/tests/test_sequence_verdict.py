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


@pytest.mark.parametrize("line,verdict", [
    ("Ba đưa chiếc kìm lên bấm nhẹ vào hai tấm vé.", "PASS"),
    ("Ba bấm khẽ vào cả hai tấm vé.", "PASS"),
    ("Ba bấm nhẹ vào một tấm vé.", "FAIL"),
    ("Linh đưa chiếc kìm lên bấm nhẹ vào hai tấm vé.", "FAIL"),
    ("Ba cầm kìm để bấm hai tấm vé.", "UNCERTAIN"),
    ("Ba định bấm hai vé.", "UNCERTAIN"),
    ("Ba giơ hai vé. Hai tiếng tách. Ba không bấm vé.", "FAIL"),
    ("Ba không lấy kìm để bấm hai vé.", "FAIL"),
    ("Ba đưa hai vé cho Linh. Ba bấm cả hai.", "FAIL"),
    ("Ba giơ hai vé. Linh cầm kìm. Ba bấm cả hai.", "FAIL"),
    ("Ba cầm hai vé và hai tấm ảnh. Ba bấm cả hai.", "FAIL"),
    ("Ba lấy hai vé. Cắt cảnh. Ba bấm cả hai.", "FAIL"),
    ("Ba bấm hai vé trong ký ức.", "FAIL"),
    ("Ba cầm kìm để bấm một vé.", "FAIL"),
    ("Ba lấy kìm. Linh định bấm hai vé.", "FAIL"),
    ("Ba kể: “Ba bấm nhẹ vào hai tấm vé.”", "FAIL"),
    ("Ba đã cầm hai vé. Ông bấm cả hai.", "PASS"),
    ("Ba bấm nhẹ hai tờ giấy. Hai tiếng tách.", "FAIL"),
    ("Ba giơ hai vé. Linh bấm nhẹ vào một vé. Tiếng tách.", "FAIL"),
])
def test_local_evidence(line, verdict):
    assert seq.assess_sequence(ORDER, 2, track(ENTRY, line, END), CAST).verdict == verdict


@pytest.mark.parametrize("cue,verdict", [
    ("Đúng lúc đó, màn ảnh bừng sáng.", "PASS"),
    ("Ánh máy chiếu hắt lên mặt hai cha con.", "UNCERTAIN"),
    ("Ánh sáng máy chiếu hắt lên màn ảnh.", "PASS"),
    ("Màn ảnh đã sáng từ lâu.", "FAIL"),
    ("Lát sau, màn ảnh bừng sáng.", "FAIL"),
    ("Màn hình vẫn tối. Ánh máy chiếu hắt lên mặt họ.", "FAIL"),
    ("Cắt cảnh. Màn ảnh bừng sáng.", "FAIL"),
    ("Mai nhìn ra cửa. Màn ảnh bừng sáng.", "FAIL"),
    ("Màn ảnh không sáng lên.", "FAIL"),
])
def test_final_cue_requires_a_change_in_the_same_beat(cue, verdict):
    result = seq.assess_sequence(ORDER, 2, track(ENTRY, ACTION, "Ba ngồi xuống.", cue), CAST)
    assert result.verdict == verdict


def test_dialogue_does_not_connect_an_implicit_object_or_two_beats():
    for start, end in [
        ("Ba bước vào, cầm hai vé.", "Ba bấm cả hai. " + END),
        (track(ENTRY, ACTION, "Ba ngồi xuống."), "Màn ảnh sáng lên."),
    ]:
        blocks = [SimpleNamespace(kind="action", text=start), SimpleNamespace(kind="dialogue", text="Ba ơi!"),
                  SimpleNamespace(kind="action", text=end)]
        assert seq.assess_sequence(ORDER, 2, start + ". " + end, CAST, blocks=blocks).verdict != "PASS"


def test_non_ticket_intent_and_early_adverb():
    order = author_order({"2": ["Trong sân, An bước vào, mở hộp rồi ngồi xuống."]})
    line = "An bước vào sân. An lấy dao để mở hộp. An ngồi xuống."
    assert seq.assess_sequence(order, 2, line, ["An"]).verdict == "UNCERTAIN"
    assert seq.assess_sequence(ORDER, 1, "Ba bấm nhẹ vào hai vé ở quầy.", CAST).reason == "wrong_scene"


@pytest.mark.parametrize("text,verdict", [
    ("Ba cầm hai vé. Hai tiếng “tách” vang lên.", "UNCERTAIN"),
    ("Ba cầm hai vé. Ba nói: “Hai tiếng tách.”", "FAIL"),
    ("Ba lấy kìm để bấm hai vé nhưng rồi không bấm.", "FAIL"),
    ("Ba cầm hai vé. Tiếng tách chỉ vang lên trong ký ức.", "FAIL"),
    ("Ba cầm hai vé. Ba đưa cho Linh, rồi bấm cả hai.", "FAIL"),
    ("Ba giơ kìm nhưng không bấm nhẹ vào hai vé.", "FAIL"),
    ("Ba bấm nhẹ từng tấm ảnh.", "FAIL"),
    ("Ba cầm hai vé. Ba không bấm. Hai tiếng tách vang lên.", "FAIL"),
    ("Ba giơ hai vé. Ba nhắc Linh bấm hai vé.", "FAIL"),
    ("Ba bấm nhẹ vào cả hai vé. Linh cầm kìm bấm hai vé nữa.", "FAIL"),
])
def test_speech_memory_and_direct_contradictions(text, verdict):
    assert seq.assess_sequence(ORDER, 2, track(ENTRY, text, END), CAST).verdict == verdict


@pytest.mark.parametrize("cue", [
    "Màn ảnh sáng từ trước khi ba vào và vẫn sáng suốt.",
    "Màn ảnh bừng sáng sau hai phút.",
    "Linh vẫy tay. Màn ảnh sáng lên.",
    "Linh quay lại, màn ảnh sáng lên.",
    "Màn ảnh không sáng. Màn ảnh bừng sáng.",
    "Màn ảnh sáng lên trong trí tưởng tượng của ba.",
])
def test_no_borrowing_a_screen_event_from_another_beat(cue):
    result = seq.assess_sequence(ORDER, 2, track(ENTRY, ACTION, "Ba ngồi.", cue), CAST)
    assert result.verdict == "FAIL" and result.reason == "closing_cue"


def test_closing_evidence_is_bound_to_its_own_action_block():
    cue = "Ánh máy chiếu hắt lên mặt hai người."
    lines = [ENTRY, ACTION, "Ba ngồi xuống.", cue]
    blocks = [SimpleNamespace(kind="action", text=line) for line in lines]
    finding = seq.assess_sequence(ORDER, 2, track(*lines), CAST, blocks=blocks)
    assert (finding.reason, finding.evidence, finding.block_number) == ("indirect_light", "Ánh máy chiếu", 4)


@pytest.mark.parametrize("line", [
    "Ba nhìn Linh bấm hai vé.", "Linh nâng ba tấm vé rồi bấm hai vé.",
    "Linh bảo ba bấm hai vé.", "Ba giả vờ bấm hai vé.", "Ba nhờ Linh bấm hai vé.",
    "Linh đưa cho Ba một chiếc kìm rồi bấm hai vé.",
])
def test_observers_requests_and_number_words_do_not_assign_the_action(line):
    assert seq.assess_sequence(ORDER, 2, track(ENTRY, line, END), CAST).verdict == "FAIL"


@pytest.mark.parametrize("cue", ["Không rõ lúc nào màn ảnh sáng lên.", "Hình như màn ảnh vừa bừng sáng.",
                                 "Màn ảnh bừng sáng, không rõ lúc nào."])
def test_uncertain_timing_is_not_an_assertion(cue):
    result = seq.assess_sequence(ORDER, 2, track(ENTRY, ACTION, "Ba ngồi.", cue), CAST)
    assert result.verdict == "UNCERTAIN" and result.reason == "indirect_light"


def test_actor_name_is_not_a_reporting_verb():
    order = author_order({"2": ["Trong sân, Bảo bước vào, mở hộp rồi ngồi xuống."]})
    line = "Bảo bước vào sân. Bảo mở hộp. Bảo ngồi xuống."
    assert order is not None
    assert seq.assess_sequence(order, 2, line, ["Bảo"]).verdict == "PASS"
