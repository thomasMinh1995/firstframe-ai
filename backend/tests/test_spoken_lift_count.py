"""The acknowledgement is a turn. The count is the agreed signal, just before lifting."""
import pytest

from app.application.outline_cuts import outline_cut_problem
from app.application.scene_dialogue import wrong_voice
from app.application.screenplay_composition import SceneSourceConflict
from app.application.short_film_beats import _reported_lines
from test_dialogue_before_action import AGREE, CUT, LEAD, MOVE, OFFER, setup_scene
from test_scene_dialogue_timing import deliver, spoken

RULE = AGREE + " Lan gọi bà Tâm là mẹ. Bà Tâm gọi Lan là con."
REPLY = "Được chứ, con đếm đi rồi mình cùng nhấc lên."
ACCEPT = "Bà Tâm nhìn Lan và đáp, " + REPLY
SIGNAL = "Một, hai, ba, nhấc!"
COUNT = "Lan nói, " + SIGNAL
ASK = "Lan nhìn bà Tâm rồi nói, Mẹ nhấc cùng con nhé."


@pytest.mark.parametrize("cue", [", ", ": ", " "])
@pytest.mark.parametrize("gesture,answer", [
    ("gật đầu", "Được chứ con."),
    ("nhìn Lan và gật đầu", "Được chứ con."),
    ("nhìn sang Lan rồi khẽ gật đầu", "Được rồi con."),
])
def test_look_and_nod_keep_the_short_reply_once_before_lifting(cue, gesture, answer):
    reply = f"Bà Tâm {gesture} trả lời{cue}{answer}"
    proposal, outline = setup_scene(ASK, reply, MOVE, limit=RULE)
    assert not outline_cut_problem(outline.source.context, outline.scenes)
    blocks, _, request = deliver(proposal, [], [""] * 5)
    assert "dialogue" not in request.response_model.model_fields
    assert spoken(blocks) == [("Lan", "Mẹ nhấc cùng con nhé."), ("Bà Tâm", answer)]
    assert [b.text for b in blocks] == [
        LEAD, "Lan nhìn bà Tâm.", "Mẹ nhấc cùng con nhé.", f"Bà Tâm {gesture}.", answer, MOVE, CUT,
    ]


@pytest.mark.parametrize("cue", [", ", ": ", " "])
@pytest.mark.parametrize("lead", [
    "Bà Tâm nhìn Nga và gật đầu", "Bà Tâm nhìn Lan và lắc đầu",
    "Bà Tâm nhìn Lan và định", "Bà Tâm chưa", "Lan nhìn bà Tâm và gật đầu",
])
def test_a_pending_misdirected_or_contradictory_reply_cannot_confirm(cue, lead):
    _, outline = setup_scene(ASK, f"{lead} trả lời{cue}Được chứ con.", MOVE, limit=RULE)
    assert outline_cut_problem(outline.source.context, outline.scenes, target=2)


@pytest.mark.parametrize("parts", [
    ("Bà Tâm nhìn Lan và gật đầu.", MOVE),
    ("Bà Tâm nhìn Lan và gật đầu trả lời, Được chứ mẹ.", MOVE),
    ("Bà Tâm nhìn Lan và gật đầu trả lời, Được chứ con?", MOVE),
    (MOVE, "Bà Tâm nhìn Lan và gật đầu trả lời, Được chứ con."),
    ("Bà Tâm nhìn Lan và gật đầu trả lời, Được chứ con.", MOVE, "Dừng khi bà Tâm buông tay."),
])
def test_a_short_exchange_still_needs_spoken_assent_before_motion_and_a_clean_cut(parts):
    _, outline = setup_scene(ASK, *parts, limit=RULE)
    assert outline_cut_problem(outline.source.context, outline.scenes, target=2)


@pytest.mark.parametrize("cue", [", ", ": "])
@pytest.mark.parametrize("gesture", ["gật đầu", "nhìn Lan"])
@pytest.mark.parametrize("verb", ["nâng", "nhấc", "bưng"])
def test_exchange_signal_action_and_cut_in_that_order(cue, gesture, verb):
    def use(text):
        return text.replace("nhấc", verb)

    second = f"Bà Tâm {gesture} và đáp{cue}{use(REPLY)}"
    third = "Lan nói" + cue + use(SIGNAL)
    proposal, outline = setup_scene(use(OFFER), second, third, use(MOVE), limit=RULE)
    assert not outline_cut_problem(outline.source.context, outline.scenes)
    blocks, _, request = deliver(proposal, [], [""] * 6)
    assert "dialogue" not in request.response_model.model_fields
    assert spoken(blocks) == [
        ("Lan", use("Mẹ nhấc cùng con nhé.")), ("Bà Tâm", use(REPLY)), ("Lan", use(SIGNAL)),
    ]
    assert [b.text for b in blocks] == [
        LEAD, "Lan nhìn bà Tâm.", use("Mẹ nhấc cùng con nhé."), f"Bà Tâm {gesture}.",
        use(REPLY), use(SIGNAL), use(MOVE), CUT,
    ]


@pytest.mark.parametrize("parts", [
    (OFFER, ACCEPT, MOVE),
    (OFFER, ACCEPT, MOVE, COUNT),
    (OFFER, COUNT, ACCEPT, MOVE),
    (COUNT, OFFER, ACCEPT, MOVE),
    (OFFER, ACCEPT, COUNT, COUNT, MOVE),
    (OFFER, ACCEPT, COUNT.replace("Lan", "Bà Tâm"), MOVE),
    (OFFER, ACCEPT.replace("con đếm", "bố đếm"), COUNT, MOVE),
    (OFFER, ACCEPT.replace("con đếm", "mẹ đếm"), COUNT, MOVE),
    (OFFER, ACCEPT.replace("Lan", "Hà"), COUNT, MOVE),
    (OFFER, ACCEPT.replace("nhìn Lan", "lắc đầu"), COUNT, MOVE),
    (OFFER, ACCEPT.replace("cùng nhấc", "chưa nhấc"), COUNT, MOVE),
    (OFFER, ACCEPT.replace("Bà Tâm", "Lan"), COUNT, MOVE),
    (OFFER, ACCEPT, COUNT.replace("nhấc", "bưng"), MOVE),
    (OFFER, ACCEPT, COUNT.replace("hai, ba", "ba, hai"), MOVE),
    (OFFER, ACCEPT, COUNT.replace("nói", "định nói"), MOVE),
    (OFFER, ACCEPT, "Lan định nói: " + SIGNAL, MOVE),
    (OFFER, ACCEPT, "Lan chưa nói: " + SIGNAL, MOVE),
    (OFFER, "Bà Tâm chưa đáp: " + REPLY, COUNT, MOVE),
    (OFFER, ACCEPT, COUNT, MOVE.replace("nhấc", "bưng")),
    (OFFER, ACCEPT, COUNT, MOVE, COUNT),
    (OFFER, ACCEPT, COUNT, "Lan nói: Mẹ ơi.", MOVE),
    (OFFER, COUNT, MOVE),
    (ACCEPT, COUNT, MOVE),
    (OFFER, MOVE, ACCEPT, COUNT),
])
def test_misplaced_missing_repeated_or_misattributed_signal_blocks_before_writer(parts):
    _, outline = setup_scene(*parts, limit=RULE)
    assert outline_cut_problem(outline.source.context, outline.scenes, target=2)
    assert not outline_cut_problem(outline.source.context, outline.scenes, target=1)


def test_action_count_is_not_an_extra_spoken_turn():
    proposal, outline = setup_scene(OFFER, ACCEPT, "Lan đếm đến ba.", MOVE, limit=RULE)
    assert not outline_cut_problem(outline.source.context, outline.scenes)
    blocks, _, _ = deliver(proposal, [], [""] * 6)
    assert spoken(blocks) == [("Lan", "Mẹ nhấc cùng con nhé."), ("Bà Tâm", REPLY)]
    assert [b.text for b in blocks][-3:] == ["Lan đếm đến ba.", MOVE, CUT]


def test_count_is_never_a_parent_but_ba_elsewhere_is():
    assert not wrong_voice(SIGNAL, "con", "mẹ")
    assert wrong_voice("Ba, nhấc!", "con", "mẹ")
    assert wrong_voice("Một, hai, ba, ba nhấc!", "con", "mẹ")
    assert wrong_voice("Một, ba, nhấc!", "con", "mẹ")


def test_no_added_voice_in_a_silent_scene():
    proposal, _ = setup_scene(COUNT, MOVE, limit="Cảnh hai không có lời thoại.")
    with pytest.raises(SceneSourceConflict):
        deliver(proposal, [], [""] * 4)


@pytest.mark.parametrize("lead", ["Lan nghĩ", "Lan định nói", "Lan chưa nói", "Lan nhìn bà Nga và đáp"])
def test_intent_or_wrong_listener_is_not_spoken(lead):
    assert not _reported_lines([lead + ", " + SIGNAL, CUT], ["Lan", "Bà Tâm"])


@pytest.mark.parametrize("answer", ["Được rồi con.", "Con nâng đi.", "Con đếm đi để mẹ nâng cùng.", "Con cứ đếm đi để mẹ nâng cùng."])
@pytest.mark.parametrize("look", ["nhìn", "quay sang nhìn", "ngẩng đầu nhìn", "ngước lên nhìn"])
@pytest.mark.parametrize("cue,ask", [(", Mẹ", "nhấc cùng con nhé."), (" mẹ", "giữ cạnh bên này giúp con.")])
def test_an_exchange_embedded_in_actions_is_delivered_once_in_order(answer, look, cue, ask):
    count = ["Lan đếm đến ba."] if "đếm" in answer else []
    reply = "Bà Tâm gật đầu và đáp" + (" " + answer.lower() if count else ", " + answer)
    p, outline = setup_scene(f"Lan {look} bà Tâm và nói{cue} {ask}", reply, *count, MOVE)
    assert not outline_cut_problem(outline.source.context, outline.scenes)
    lines = [(1, "Lan", f"Mẹ {ask}"), (1, "Bà Tâm", answer)]
    blocks, _, request = deliver(p, [] if count else lines, [""] * (5 + len(count)))
    assert "dialogue" not in request.response_model.model_fields
    assert spoken(blocks) == [line[1:] for line in lines]
    assert [b.text for b in blocks] == [LEAD, f"Lan {look} bà Tâm.", lines[0][2], "Bà Tâm gật đầu.", answer, *count, MOVE, CUT]


@pytest.mark.parametrize("text", ["Lan nói mẹ đã giữ cạnh này giúp con.", "Lan nói, mẹ đã về.", "Lan định nói, Mẹ nhấc cùng con nhé.",
                                  "Lan nhìn bà Hồng và nói, Mẹ nhấc cùng con nhé.", "Lan nhìn bà Hồng và nói mẹ giữ cạnh này giúp con.",
                                  "Bà Tâm chưa đáp, Được rồi con.", "Lan nói, mẹ sẽ đi."])
def test_indirect_or_unspoken_words_remain_prose(text):
    assert not _reported_lines([text, CUT], ["Lan", "Bà Tâm"])


@pytest.mark.parametrize("parts", [
    (OFFER, ACCEPT, COUNT),
    (OFFER, ACCEPT, COUNT, "Lan nhấc khung đan."),
    (OFFER, ACCEPT, COUNT, "Hai người định nhấc khung đan."),
    (OFFER, ACCEPT, "Lan đếm đến ba.", COUNT, MOVE),
    (OFFER, ACCEPT, COUNT, "Lan đếm đến ba.", MOVE),
    (OFFER, ACCEPT, COUNT, MOVE, "Lan đếm đến ba."),
    ("Lan đếm đến ba.", OFFER, ACCEPT, COUNT, MOVE),
])
def test_count_cannot_stand_in_for_joint_movement_or_happen_twice(parts):
    _, outline = setup_scene(*parts, limit=RULE)
    assert outline_cut_problem(outline.source.context, outline.scenes, target=2)


@pytest.mark.parametrize("names", ["Lan", "Lan, Bà Tâm, Vũ", ""])
def test_missing_or_ambiguous_cast_is_a_scene_problem(names):
    _, outline = setup_scene(OFFER, ACCEPT, COUNT, MOVE, limit=RULE)
    outline.scenes[-1].characters = names
    assert "Cảnh 2" in (outline_cut_problem(outline.source.context, outline.scenes, target=2) or "")


def test_short_confirmation_can_also_be_followed_by_the_spoken_count():
    proposal, outline = setup_scene(OFFER, "Bà Tâm gật đầu và đáp: Con cứ đếm đi.", COUNT, MOVE, limit=RULE)
    assert not outline_cut_problem(outline.source.context, outline.scenes)
    blocks, _, _ = deliver(proposal, [], [""] * 6)
    assert spoken(blocks)[-2:] == [("Bà Tâm", "Con cứ đếm đi."), ("Lan", SIGNAL)]
    assert [b.text for b in blocks][-2:] == [MOVE, CUT]


@pytest.mark.parametrize("answer", ["Con cứ đếm đi.", "Con đếm đi để mẹ nâng cùng."])
@pytest.mark.parametrize("actions", [
    [], [MOVE], ["Bà Tâm đếm đến ba.", MOVE], [MOVE, "Lan đếm đến ba."],
    ["Lan đếm đến ba.", "Lan đếm đến ba.", MOVE], ["Lan đếm đến ba.", "Lan nhấc khung đan."],
])
def test_short_reply_still_needs_the_other_person_to_count_once_before_lifting(answer, actions):
    _, outline = setup_scene(OFFER, "Bà Tâm gật đầu và đáp: " + answer, *actions, limit=RULE)
    assert outline_cut_problem(outline.source.context, outline.scenes, target=2)
    assert not outline_cut_problem(outline.source.context, outline.scenes, target=1)


@pytest.mark.parametrize("lead", [
    "Lan nhìn bà Nga và nói", "Lan quay sang nhìn bà Nga rồi nói", "Lan nhìn Quân và nói",
    "Lan đợi nói", "Lan chờ nói",
])
@pytest.mark.parametrize("punctuation", [": ", ", "])
def test_a_wrong_listener_or_a_pending_signal_does_not_trigger_the_lift(lead, punctuation):
    cue = lead + punctuation + SIGNAL
    assert not _reported_lines([cue, CUT], ["Lan", "Bà Tâm"])
    _, outline = setup_scene(OFFER, "Bà Tâm gật đầu và đáp: Con cứ đếm đi.", cue, MOVE, limit=RULE)
    assert "Cảnh 2" in (outline_cut_problem(outline.source.context, outline.scenes) or "")


@pytest.mark.parametrize("lead", [
    "Lan nhìn bà Tâm", "Lan nhìn khung đan", "Lan nắm quai", "Lan đợi",
    "Lan nhìn bà Tâm rồi gật đầu", "Lan nhìn bà Tâm một thoáng", "Lan nhìn Mẹ",
])
def test_colon_count_keeps_the_approved_gesture_once(lead):
    cue = lead + " rồi nói: " + SIGNAL
    proposal, outline = setup_scene(OFFER, "Bà Tâm gật đầu và đáp: Con cứ đếm đi.", cue, MOVE, limit=RULE)
    assert not outline_cut_problem(outline.source.context, outline.scenes)
    blocks, _, _ = deliver(proposal, [], [""] * 6)
    assert [b.text for b in blocks][-4:] == [lead + ".", SIGNAL, MOVE, CUT]
    assert spoken(blocks)[-1] == ("Lan", SIGNAL)
