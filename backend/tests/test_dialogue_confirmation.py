"""Confirm the listener's existing grip without giving them another turn to do it."""
import unicodedata

import pytest

from app.application.scene_dialogue import in_sequence
from test_scene_development import END
from test_scene_dialogue_timing import deliver, scene, spoken


LINE = "Mẹ giữ chặt tay thế này là được."
CONFIRM = ("Lan", LINE)


@pytest.mark.parametrize("line", [
    LINE, "Mẹ giữ như vậy là được rồi.", "Mẹ giữ thế là ổn.",
    unicodedata.normalize("NFD", "Mẹ giữ thế này là vừa!"),
])
def test_acknowledgement_is_spoken_after_the_grip_and_before_the_next_action(line):
    blocks, data, _ = deliver(scene(), [(2, "Lan", line)])
    assert data["dialogue_after_action"] == [1, 2, 3]
    assert spoken(blocks) == [("Lan", line)]
    assert blocks[1].text.endswith(END[1]) and blocks[3].text.endswith(END[2])
    assert blocks[-1].text.endswith(END[-1])


def test_asking_before_and_confirming_after_are_two_different_beats():
    ask = ("Lan", "Mẹ giữ đầu này giúp con nhé?")
    blocks, _, _ = deliver(scene(), [(1, *ask), (2, *CONFIRM), (2, *CONFIRM)])
    assert spoken(blocks) == [ask, CONFIRM]
    assert blocks[2].text.endswith(END[1]) and blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("turn", [
    (1, *CONFIRM), (3, *CONFIRM), (2, "Bà Tâm", LINE),
    (2, "Lan", "Con giữ thế là được."), (2, "Lan", "Ba giữ thế này là được."),
    (2, "Lan", "Mẹ giữ tay con thế này là được."), (2, "Lan", "Mẹ giữ lại đi."),
    (2, "Lan", "Mẹ giữ thế này là được, giờ thả ra."), (2, "Lan", "Mẹ giữ như vậy được không?"),
    (2, "Lan", "Mẹ đã giữ xong rồi."), (2, "Lan", "Mẹ đừng giữ như vậy."),
    (2, "Lan", "Mẹ giữ thế này là được. Rồi mẹ kéo."),
])
def test_no_request_wrong_actor_new_prop_early_or_stale_confirmation(turn):
    blocks, _, _ = deliver(scene(), [turn])
    assert not spoken(blocks)
    assert blocks[-1].text.endswith(END[-1])


def source(previous, following="Bà Mai khâu mũi thứ hai."):
    return {
        "allowed_cast": ["Bà Mai", "Quân"],
        "speaker_self_references": {"Bà Mai": "mẹ", "Quân": "con"},
        "speaker_addresses": {"Bà Mai": "con", "Quân": "mẹ"},
        "approved_beats": [{"action": action} for action in [previous, following]],
        "required_coordination_after_action": [], "cooperation": {}, "dialogue_after_action": [1],
    }


ANSWER = dict(speaker="Bà Mai", text="Con giữ chặt tay thế này là được.")
HOLD = "Quân giữ mép vải phẳng để bà Mai luồn kim qua."


@pytest.mark.parametrize("action", [
    HOLD, "Quân đang giữ mép vải.", "Quân giữ chặt miếng vải.", "Quân vẫn giữ tà áo.",
])
def test_both_directions_of_address_are_supported(action):
    assert in_sequence(ANSWER, 1, [], source(action), set())


@pytest.mark.parametrize("action", [
    "Bà Mai giữ tà áo.", "Quân bảo bà Mai giữ mép vải.", "Quân định giữ vạt áo.",
    "Quân không giữ được mép vải.", "Quân giữ mép vải nhưng không được.",
    "Quân giữ rồi thả mép vải.", "Quân giữ mép vải. Quân buông tay.",
    "Quân giữ mép vải, sau đó rút tay lại.", "Quân gỡ kim khỏi vải.",
    "Quân giữ thăng bằng.", "Quân giữ im lặng.", "Quân giữ lời hứa.",
    "Quân giữ tay mẹ lại.", "Quân giữ mép vải để rồi buông tay.",
])
def test_confirmation_requires_a_positive_unfinished_hold_even_if_it_comes_next(action):
    for upcoming in ["Bà Mai khâu mũi thứ hai.", "Quân giữ mép vải."]:
        assert not in_sequence(ANSWER, 1, [], source(action, upcoming), set())


def test_optional_confirmation_never_counts_as_a_required_agreement_or_reserved_ending():
    s = source(HOLD)
    assert not in_sequence(ANSWER, 1, [], s, {ANSWER["text"]})
    assert not in_sequence(ANSWER, 1, [ANSWER], s, set())
    s["required_coordination_after_action"] = [1]
    assert not in_sequence(ANSWER, 1, [], s, set())
    s["required_coordination_after_action"] = []
    s["cooperation"] = {"1": {"speaker": "Bà Mai", "verb": "khâu"}}
    assert not in_sequence(ANSWER, 1, [], s, set())


def test_no_guessing_the_family_relationship():
    for key in ("speaker_self_references", "speaker_addresses"):
        s = source(HOLD)
        s[key].clear()
        assert not in_sequence(ANSWER, 1, [], s, set())


@pytest.mark.parametrize("action", [
    "Quân giữ đầu gối của bà Mai.", "Quân giữ miệng để tránh cãi nhau.",
    "Quân giữ chặt đầu ngón tay của mẹ.", "Quân giữ vạt áo trong trí nhớ.",
    "Quân giữ mép vải làm gì?", "Quân giữ mép vải đến khi tay mỏi.",
    "Quân giữ mép vải trong chốc lát.", "Quân giữ bát cho đến lúc Quân mệt.",
])
def test_do_not_treat_body_parts_figures_of_speech_or_a_bounded_hold_as_a_prop(action):
    assert not in_sequence(ANSWER, 1, [], source(action), set())


def test_the_confirmation_cannot_be_moved_past_the_cut_or_overrule_silence():
    from app.application.ai_provider import MalformedProviderResponseError
    blocks, _, request = deliver(scene("Cảnh hai im lặng."), [(2, *CONFIRM)])
    assert not spoken(blocks) and "dialogue" not in request.response_model.model_fields
    with pytest.raises(MalformedProviderResponseError):
        deliver(scene(), [(4, *CONFIRM)])


def test_keeps_a_separate_final_question_unanswered():
    p = scene()
    outline = p.source_screenplay.source_outline
    quote = "Con đan tiếp không?"
    outline.source.context.constraints[-2] = f'Bà Tâm hỏi “{quote}”. Cắt ngay sau câu này, Lan chưa trả lời.'
    outline.scenes[-1].action += f' Bà Tâm hỏi: “{quote}”.'
    blocks, _, _ = deliver(p, [(2, *CONFIRM)])
    assert spoken(blocks) == [CONFIRM, ("Bà Tâm", quote)]
    assert blocks[-1].kind == "dialogue" and blocks[-2].text.endswith(END[-1])
