"""Keep an optional performance from spending an approved action twice."""
import copy
import unicodedata

import pytest

from app.application.scene_development import performance_details, timed_beats
from app.application.screenplay_writing import write_scene
from test_performable_scene_time import ScenePerformance
from test_scene_development import END, basket


CAST = ["Lan", "Bà Tâm"]
ENTRY = "Lan có nan tre. Bà Tâm chờ ở bên."
SAFE = "Lan xoay cổ tay."


def details(locked, *lines, entry=ENTRY):
    actions = ["Bà Tâm giữ nan tre.", "Lan luồn nan tre.", locked]
    data = dict(approved_beats=timed_beats(actions, CAST, 102, False, True, entry),
                entry_state=entry, allowed_cast=CAST, speaker_addresses={"Lan": "mẹ", "Bà Tâm": "con"})
    before = copy.deepcopy(data)
    result = performance_details(data, [*lines, *([""] * (3 - len(lines)))], [])
    assert data == before
    return [s.strip() for s in result]


@pytest.mark.parametrize("locked,echo", [
    ("Lan nhìn nan tre rồi mỉm cười.", "Lan nhìn vào nan tre."),
    ("Lan nhìn nan tre rồi mỉm cười.", "Lan khẽ mỉm cười."),
    ("Lan nhìn nan tre, bà Tâm mỉm cười.", "Bà Tâm mỉm cười."),
    ("Lan khẽ mỉm cười và nhìn bà Tâm.", "Lan nhìn mẹ."),
    ("Lan nhìn sang bà Tâm.", "Lan nhìn mẹ."),
    ("Lan mím môi, sau đó nhìn sang bà Tâm.", "Lan nhìn Bà Tâm."),
    ("Lan ngẩng mặt nhìn bà Tâm.", "Lan ngẩng đầu nhìn mẹ."),
    ("Bà Tâm nghiêng đầu.", "Bà Tâm từ từ nghiêng đầu."),
    ("Bà Tâm mím môi.", "Bà Tâm mím nhẹ môi."),
    ("Lan nhìn nan tre.", "Lan mím môi rồi nhìn vào nan tre."),
    ("Bà Tâm nhìn nan tre.", "Bà Tâm nhìn nan tre và thở dài."),
    ("Lan mím môi.", unicodedata.normalize("NFD", "Lan mím môi rồi nhíu mày.")),
])
def test_remove_an_early_cut_even_inside_a_longer_line_without_losing_the_next_sentence(locked, echo):
    assert details(locked, echo + " " + SAFE) == [SAFE, "", ""]


@pytest.mark.parametrize("line", [
    "Lan nhìn nan tre rồi nhìn lại nan tre.",
    "Lan khẽ mím môi và mím môi.",
    "Lan mím môi, rồi mím nhẹ môi.",
])
def test_do_not_count_a_repeated_gesture_inside_one_sentence(line):
    assert details("Bà Tâm buông tay.", line) == ["", "", ""]


def test_do_not_repeat_a_prior_scene_or_a_retained_compound_lead():
    previous = ENTRY + " Lan nghiêng đầu rồi nhìn nan tre."
    lead = "Lan mím môi rồi nhíu mày."
    assert details("Bà Tâm buông tay.", "Lan nhìn nan tre. " + lead,
                   "Lan nhíu mày. " + SAFE, entry=previous) == [lead, SAFE, ""]


def test_cannot_carry_over_a_different_actors_gesture_or_collapse_a_new_target():
    assert details("Lan nhìn nan tre rồi mỉm cười.",
                   "Lan nhìn mẹ.", "Bà Tâm nhìn nan tre.", "Bà Tâm mỉm cười.") == [
        "Lan nhìn mẹ.", "Bà Tâm nhìn nan tre.", "Bà Tâm mỉm cười.",
    ]


def test_negated_or_reported_actions_are_not_evidence_of_a_performed_gesture():
    for phrase in ("Lan không nhìn nan tre.", "Lan định nhìn nan tre.", "Bà Tâm hỏi Lan có nhìn nan tre không?"):
        assert details(phrase, "Lan nhìn nan tre.")[0] == "Lan nhìn nan tre."


def test_named_and_positional_leads_cannot_turn_two_authored_attempts_into_three():
    from test_scene_development import Writer
    p = basket()
    original = p.source_screenplay.source_outline.scenes[1]
    attempt = "Lan nhìn nan tre rồi luồn nan qua khe."
    actions = [END[0], END[1], attempt, attempt, END[-1]]
    original.action = " ".join(actions)
    echoes = "Lan nhìn vào nan tre. " + SAFE
    for provider in (ScenePerformance({2: echoes}), Writer(["", echoes, "", "", ""])):
        result = write_scene(p, provider)
        assert [b.text for b in result.scene.blocks] == [actions[0], SAFE + " " + actions[1], *actions[2:]]
        assert result.parameters["performance"]["retained"] == 1
        assert result.parameters["request_bytes"] <= 12000
        request, = provider.calls
        assert "từng vế" in request.instructions


@pytest.mark.parametrize("subject", ["Lan", "Bà Tâm"])
def test_one_copied_actor_label_does_not_cost_a_valid_optional_response(subject):
    clean = f"{subject} nghiêng đầu."
    echo = f"{subject} {clean}"
    assert details("Bà Tâm buông tay.", echo, clean) == [clean, "", ""]
    assert details("Bà Tâm buông tay.", clean, echo) == [clean, "", ""]
    assert details(clean, echo + " " + SAFE) == [SAFE, "", ""]


@pytest.mark.parametrize("line", [
    "Lan Lan Lan nghiêng đầu.", "Bà Tâm Lan nghiêng đầu.", "Bà Thu Bà Thu mím môi.",
    "Lan Lan nhìn chiếc túi.", "Lan Lan bước ra.", "Lan Lan thả tay.",
    "Bà Tâm Bà Tâm buông tay.", "Lan Lan khẽ mỉm cười rồi đặt nan tre xuống.",
])
def test_actor_echo_never_authorizes_a_new_character_prop_event_or_cut(line):
    assert details("Bà Tâm buông tay.", line) == ["", "", ""]


def test_repeated_given_name_is_preserved_when_it_is_the_actors_actual_name():
    names = ["An An", "Bà Ngân"]
    lead = "An An nghiêng đầu."
    data = dict(approved_beats=timed_beats(["An An gấp vải."], names, 30, False, True, "An An ngồi."),
                entry_state="An An ngồi.", allowed_cast=names)
    assert performance_details(data, [lead], []) == [lead + " "]


def test_drop_only_one_prefix_then_check_arrival_previous_gesture_and_final_block():
    p = basket()
    provider = ScenePerformance({1: "Bà Tâm Bà Tâm nghiêng đầu.", 2: "Bà Tâm Bà Tâm nghiêng đầu.",
                                 3: "Bà Tâm nghiêng đầu.", 4: "Bà Tâm Bà Tâm buông tay."})
    result = write_scene(p, provider)
    assert [b.text for b in result.scene.blocks] == [END[0], "Bà Tâm nghiêng đầu. " + END[1], *END[2:]]
    assert result.parameters["performance"]["retained"] == 1
