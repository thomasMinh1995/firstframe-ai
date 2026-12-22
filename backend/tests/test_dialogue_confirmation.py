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


@pytest.mark.parametrize("request_text", ["Con cầm đi.", "Con cứ cầm đi nhé!", "Con cầm lấy đi."])
def test_handover_requires_the_listener_to_take_the_item_next(request_text):
    call = dict(speaker="Bà Mai", text=request_text)
    preceding = "Bà Mai nhận quyển vở từ tay Quân."
    assert not in_sequence(call, 1, [], source(preceding, "Bà Mai tự giở trang đầu."), set())
    assert in_sequence(call, 1, [], source(preceding, "Quân cầm lấy quyển vở."), set())
    if "cầm đi" in request_text:
        assert in_sequence(call, 1, [], source(preceding, "Quân đón lấy quyển vở."), set())


@pytest.mark.parametrize("reply", ["Chắc chắn rồi thưa mẹ.", "Chắc chắn rồi, mẹ ạ!", "Chắc chắn rồi."])
def test_reply_to_a_parent_needs_their_turn_even_across_a_gesture(reply):
    p = source(HOLD)
    answer = dict(speaker="Quân", text=reply)
    own = dict(speaker="Quân", text="Con giữ đầu bên này nhé.")
    question = dict(speaker="Bà Mai", text="Con tự làm được chứ?")
    assert not in_sequence(answer, 1, [], p, set())
    assert not in_sequence(answer, 1, [], p, set(), prior=[own])
    assert in_sequence(answer, 1, [question], p, set())
    assert in_sequence(answer, 1, [], p, set(), prior=[question])


def test_description_or_offer_is_not_misread_as_a_reply_or_a_handover():
    s = source(HOLD)
    for text in ("Chắc chắn rồi đấy.", "Góc này chắc chắn rồi.", "Con cầm bút từ sáng à?"):
        assert in_sequence(dict(speaker="Bà Mai", text=text), 1, [], s, set())


MOVE = "Quân chuyển chiếc ghế khỏi lối vào rồi mở cửa."
OFFER = "Mẹ để con dịch ghế sang bên này cho rộng."


def can_offer(text=OFFER, action=MOVE, **changes):
    return in_sequence(dict(speaker="Quân", text=text), 1, [], {**source(HOLD, action), **changes}, set())


@pytest.mark.parametrize("line", [
    OFFER, "Mẹ, để con dời ghế sang đây nhé!", "Để con dịch chiếc ghế sang kia.",
    "Mẹ để con chuyển ghế sang đây cho tiện.", "Để con dời cái ghế nhé.",
])
def test_an_addressed_offer_acts_in_the_speakers_voice_on_the_next_prop(line):
    assert can_offer(line)


def test_parent_may_offer_to_move_an_item_in_their_own_voice():
    assert not can_offer("Con để mẹ dịch ghế nhé.", "Quân nhìn mẹ.")
    assert in_sequence(dict(speaker="Bà Mai", text="Con để mẹ dời ghế nhé."), 1, [],
                       source(HOLD, "Bà Mai dịch ghế về phía cửa sổ."), set())


@pytest.mark.parametrize("action", [
    "Bà Mai chuyển ghế khỏi lối vào.", "Quân chuyển chậu hoa khỏi lối vào.",
    "Quân chuyển ghế gỗ khỏi lối vào.", "Quân định chuyển ghế khỏi lối vào.",
    "Quân không chuyển ghế khỏi lối vào.", "Quân chuyển ghế khỏi lối vào nhưng không được.",
    "Quân nhìn chiếc ghế. Quân chuyển ghế khỏi lối vào.", "Quân chuyển ghế cho bà Mai.",
    "Quân chuyển ghế và bàn khỏi lối vào.", "Quân chuyển ghế khỏi lối vào rồi chuyển ghế về chỗ cũ.",
    "Quân chuyển lời cho bà Mai.", "Quân đã dời ghế khỏi lối vào.",
])
def test_distinct_work_owner_tense_or_a_second_move_is_not_a_paraphrase(action):
    assert not can_offer(action=action)


@pytest.mark.parametrize("line", [
    "Mẹ để con dịch bàn sang đây.", "Mẹ để con dịch ghế sang trái.",
    "Mẹ để con dịch ghế rồi mở cửa.", "Con để mẹ dịch ghế.", "Để con dịch ghế lần nữa.",
    "Mẹ đừng để con dịch ghế.", "Mẹ để con dịch ghế sang đây để đi.", "Để con dời ghế cho bà.",
])
def test_a_paraphrase_cannot_supply_a_new_direction_or_job(line):
    assert not can_offer(line)


def test_offer_does_not_override_slot_cast_or_cooperation():
    assert not can_offer(dialogue_after_action=[])
    assert not can_offer(required_coordination_after_action=[1])
    assert not can_offer(cooperation={"1": {"speaker": "Quân", "verb": "mở"}})
    assert not can_offer(speaker_addresses={})
    assert not can_offer(speaker_self_references={})
    assert not can_offer(allowed_cast=["Quân"])
    assert not in_sequence(dict(speaker="Quân", text=OFFER), 1, [], source(HOLD, MOVE), {OFFER})


def test_moving_a_prop_does_not_mean_translating_or_transferring_money():
    assert not can_offer("Mẹ để con chuyển bài thơ sang đây.", "Quân dịch bài thơ sang tiếng Pháp.")
    assert not can_offer("Mẹ để con dời tiền sang đây.", "Quân chuyển tiền vào tài khoản.")


def test_authorized_offer_stays_before_the_move_and_never_replaces_the_cut():
    p = scene()
    outline = p.source_screenplay.source_outline
    movement = "Lan chuyển khung đan khỏi lối đi."
    outline.scenes[-1].action = outline.scenes[-1].action.replace(END[2], movement)
    offer = ("Lan", "Mẹ để con dịch khung đan sang đây cho rộng.")
    blocks, _, _ = deliver(p, [(1, *offer), (2, *offer), (3, *offer)])
    assert spoken(blocks) == [offer]
    assert blocks[1].text.endswith(END[1]) and blocks[3].text.endswith(movement)
    assert blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("actor", ["Bà Tâm", "Lan"])
def test_explicit_contributor_can_make_the_offered_hold_even_when_the_outline_says_press(actor):
    from test_request_and_reply_ownership import during
    other, role = ("Lan", "Mẹ") if actor == "Bà Tâm" else ("Bà Tâm", "Con")
    action = f"{actor} ghì vành rổ để {other} luồn nan."
    line = f"{role} giữ vành rổ nhé."
    blocks, data, _ = during(action, [(1, actor, line)])
    assert data["cooperation"]["1"]["line"] == line
    assert spoken(blocks) == [(actor, line)]
    assert blocks[2].text == action and blocks[-1].text == END[-1]


def test_contributor_line_is_not_a_general_verb_substitution():
    action = "Quân ghì khung đan để bà Mai luồn nan."
    lead = dict(speaker="Quân", verb="giữ", prop="khung", line="Con giữ khung đan nhé.")
    call = dict(speaker="Quân", text=lead["line"])
    s = source(HOLD, action)
    assert not in_sequence(call, 1, [], s, set())
    s["cooperation"] = {"1": lead}
    assert not in_sequence(call, 1, [], s, {lead["line"]})
    for wrong in ("Con giữ khung cửa nhé.", "Con giữ khung đan rồi.", "Con giữ khung đan rồi ghì nhé."):
        assert not in_sequence(dict(call, text=wrong), 1, [], s, set())
    for wrong in ("Bà Mai ghì khung đan để Quân luồn nan.", "Quân ghì khung cửa để bà Mai luồn nan."):
        assert not in_sequence(call, 1, [], dict(source(HOLD, wrong), cooperation={"1": lead}), set())


@pytest.mark.parametrize("report", ["Nó bị kẹt ở góc rồi mẹ ạ.", "Nó vẫn mắc ở đó.", "Nó bị kẹt hẳn vào dây rồi đấy ạ."])
def test_no_claim_of_an_existing_obstruction_immediately_after_it_was_removed(report):
    turn = dict(speaker="Quân", text=report)
    assert not in_sequence(turn, 1, [], source("Bà Mai gỡ sợi dây khỏi bánh xe."), set())
    for action in ("Bà Mai chưa gỡ sợi dây khỏi bánh xe.", "Sợi dây vẫn kẹt cứng.",
                   "Bà Mai thử gỡ sợi dây khỏi bánh xe.", "Bà Mai gỡ sợi dây khỏi bánh xe nhưng không được."):
        assert in_sequence(turn, 1, [], source(action), set())


@pytest.mark.parametrize("text", [
    "Nó có còn kẹt không mẹ?", "Lúc nãy nó bị kẹt ở góc.", "Nó mắc tiền lắm.",
    "Nó bị kẹt ở góc lúc nãy.", "Nó mắc cỡ với mẹ.", "Nó bị kẹt xe.",
])
def test_a_question_or_memory_is_not_another_obstruction(text):
    assert in_sequence(dict(speaker="Quân", text=text), 1, [],
                       source("Bà Mai gỡ sợi dây khỏi bánh xe."), set())


@pytest.mark.parametrize("ask", ["Mẹ cầm giúp con.", "Mẹ cứ cầm hộ nhé!", "Mẹ cầm giùm con được không?", "Mẹ cầm hộ với!"])
def test_asking_the_listener_to_hold_something_requires_a_matching_next_step(ask):
    line = dict(speaker="Quân", text=ask)
    before = "Quân lấy khung ảnh ra khỏi hộp."
    for after in ["Quân cầm khung ảnh.", "Bà Mai nhìn Quân cầm khung ảnh.", "Quân đặt khung ảnh lên kệ.",
                  "Bà Mai nhận ra người trong ảnh.", "Bà Mai nhận xét bức ảnh."]:
        assert not in_sequence(line, 1, [], source(before, after), set())
    for after in ["Bà Mai giữ khung ảnh.", "Bà Mai đưa tay đỡ lấy khung ảnh.", "Bà Mai nhận khung ảnh."]:
        assert in_sequence(line, 1, [], source(before, after), set())


@pytest.mark.parametrize("ask", ["Đưa mẹ xem nào.", "Đưa cho mẹ xem với.", "Con đưa mẹ xem nhé!"])
def test_the_new_holder_does_not_ask_for_the_just_received_item(ask):
    line = dict(speaker="Bà Mai", text=ask)
    before = "Bà Mai nhận khung ảnh từ tay Quân."
    assert not in_sequence(line, 1, [], source(before, "Bà Mai tự xem ảnh."), set())
    for action in ["Quân đưa mẹ tấm ảnh thứ hai.", "Bà Mai nhận thêm tấm ảnh khác."]:
        assert in_sequence(line, 1, [], source(before, action), set())
    for action in ["Bà Mai chưa nhận khung ảnh.", "Bà Mai ngồi bên Quân.", "Quân nhận khung ảnh từ tay bà Mai.",
                   "Bà Mai nhận thấy con đang cầm ảnh.", "Bà Mai nhận lời giúp."]:
        assert in_sequence(line, 1, [], source(action, "Bà Mai xem ảnh."), set())


@pytest.mark.parametrize("other", [
    "Hôm qua con đưa mẹ xem rồi mà.", "Con đưa mẹ xem hôm qua à?",
    "Mẹ cầm giúp con từ hôm nào?", "Con đưa mẹ xem tấm kia nữa nhé!",
])
def test_not_a_bare_request_for_another_transfer(other):
    speaker = "Quân" if other.startswith("Mẹ") else "Bà Mai"
    assert in_sequence(dict(speaker=speaker, text=other), 1, [], source("Bà Mai nhận khung ảnh."), set())


@pytest.mark.parametrize("job,want", [
    ("nhờ mẹ cho xem ảnh lúc bà còn trẻ.", "Mẹ cho con xem ảnh lúc mẹ còn trẻ được không?"),
    ("xin phép mẹ cho xem ảnh khi bà mới tới.", "Mẹ cho con xem ảnh khi mẹ mới tới được không?"),
    ("nhờ mẹ cho xem ảnh hồi bà ngoại còn trẻ.", "Mẹ cho con xem ảnh hồi bà ngoại còn trẻ được không?"),
    ("hỏi: Mẹ cho con xem ảnh lúc bà còn trẻ nhé?", "Mẹ cho con xem ảnh lúc bà còn trẻ nhé?"),
])
def test_permission_refers_to_the_parent_being_addressed_without_rewriting_a_quote(job, want):
    from test_dialogue_before_action import CUT, setup_scene

    p, _ = setup_scene("Lan nhìn bà Tâm và " + job, limit="")
    blocks, _, _ = deliver(p, [], [""] * 3)
    assert spoken(blocks) == [("Lan", want)]
    assert blocks[1].text == "Lan nhìn bà Tâm." and blocks[-1].text == CUT


@pytest.mark.parametrize("person,role,refer", [
    ("Ông Thiện", "ba", "ba"), ("Ông Thiện", "cha", "cha"), ("Ông Thiện", "bố", "bố"),
    ("Ông Thiện", "", "ông"), ("Bà Hồng", "ba", "ông"),
])
def test_only_an_identified_parent_in_the_same_exchange_can_replace_a_pronoun(person, role, refer):
    from app.application.short_film_beats import _authored_speech

    voices = {"Sơn": "con", person: role}
    parent = role or "ba"
    seen = {}
    _authored_speech([f"Sơn nhìn {person} rồi xin {parent} cho xem ảnh hồi ông còn nhỏ.", "Sơn đợi."],
                     ["Sơn", person], voices, seen)
    assert seen[0][1].text == f"{parent.capitalize()} cho con xem ảnh hồi {refer} còn nhỏ được không?"


@pytest.mark.parametrize("words", ["Con đưa mẹ.", "Để con đưa cho mẹ nhé!"])
def test_a_transfer_offer_from_the_giver_also_expires_when_the_partner_has_received_it(words):
    line = dict(speaker="Quân", text=words)
    received = "Bà Mai nhận tấm ảnh từ tay Quân."
    assert not in_sequence(line, 1, [], source(received, "Bà Mai xem ảnh."), set())
    assert in_sequence(line, 1, [], source(received, "Quân đưa tấm thứ hai cho mẹ."), set())


def test_no_optional_turn_between_the_trigger_and_the_immediate_sound_at_a_cut():
    line = dict(speaker="Bà Mai", text="Để mẹ nghe xem.")
    data = source("Bà Mai gõ nhẹ lên chiếc chuông.", "Tiếng chuông vang lên.")
    data["approved_beats"][1].update(phase="end", reaction_slots=0)
    assert not in_sequence(line, 1, [], data, set())
    for step in ["Bà Mai đứng cạnh chiếc chuông.", "Bà Mai chưa gõ lên chuông."]:
        data["approved_beats"][0]["action"] = step
        assert in_sequence(line, 1, [], data, set())
