import json

import pytest

from app.application.ai_provider import MalformedProviderResponseError
from app.application.screenplay_composition import SceneSourceConflict
from app.application.outline_cuts import outline_cut_problem
from app.application.scene_dialogue import wrong_voice
from app.application.screenplay_writing import write_scene
from test_scene_development import BEFORE, END, Writer, basket

ASK = ("Lan", "Mẹ giữ đầu này giúp con nhé?")
ANSWER = ("Bà Tâm", "Ừ, bên này nhé.")


def scene(*limits):
    p = basket()
    p.source_screenplay.source_outline.source.context.constraints[-1:] = [
        "Lan gọi bà Tâm là mẹ. Bà Tâm xưng mẹ, gọi Lan là con.", *limits,
    ]
    return p


def deliver(p, turns, lead=BEFORE):
    provider = Writer(lead, dialogue=[dict(speaker=name, text=text, after_action=i) for i, name, text in turns])
    result = write_scene(p, provider)
    assert result.parameters["request_bytes"] <= 12000
    request, = provider.calls
    return result.scene.blocks, json.loads(request.input_text), request


def spoken(blocks):
    return [(b.speaker, b.text) for b in blocks if b.kind == "dialogue"]


@pytest.mark.parametrize("limit", [
    "Chỉ cảnh một không có lời thoại.", "Nếu cần, có thể im lặng.",
    "Cảnh một không thoại. Cảnh hai có thể đối đáp.", "Không thêm lời giải thích tình cảm.",
])
def test_exchange_between_separate_actions_with_an_optional_silent_opening(limit):
    blocks, data, request = deliver(scene(limit), [(1, *ASK), (1, *ANSWER)])
    assert data.get("dialogue_after_action") == [1, 2, 3]
    assert data["speaker_addresses"] == {"Lan": "mẹ", "Bà Tâm": "con"}
    assert request.response_model.model_json_schema()["properties"]["dialogue"]["maxItems"] == 5
    assert spoken(blocks) == [ASK, ANSWER]
    assert blocks[0].text.endswith(END[0]) and blocks[3].text.startswith(BEFORE[1])
    assert blocks[3].text.endswith(END[1]) and blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("wrong", [
    "Để con giữ đầu nan.", "Con luồn nan nhé.", "Ba ơi, giữ đi.", "Bố giữ giúp con?",
    "Anh giữ cho em nhé.", "Để mẹ làm cho.", "Mẹ, em nhờ chút.", "Để tôi tự lo.",
    "Mẹ, luồn nan đi.", "Lan đứng dậy.", "Bà Tâm: Được.", "Con giữ xong rồi.",
    "Chờ nhé. Bà Tâm bỏ đi.", "Để lát nữa con gọi về.", "Mẹ thả tay ra.", "Mình cắt ở đây.",
])
def test_bad_opening_cannot_supply_an_answer_or_suppress_a_valid_exchange(wrong):
    blocks, _, _ = deliver(scene(), [(1, "Lan", wrong), (1, "Bà Tâm", "Ừ."), (1, *ASK), (1, *ANSWER)])
    assert spoken(blocks) == [ASK, ANSWER]
    assert blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("earlier", ["Mẹ giữ đầu này đi.", "Để mẹ giữ cho.", "Mẹ giữ nan nhé."])
def test_no_rewind_or_early_acknowledgement(earlier):
    valid = ("Lan", "Để con luồn nốt.")
    blocks, _, _ = deliver(scene(), [(1, *ANSWER), (2, "Bà Tâm", earlier), (2, *valid), (2, *ANSWER)])
    assert spoken(blocks) == [valid, ANSWER]
    assert blocks[1].text.endswith(END[1]) and blocks[4].text.endswith(END[2])


@pytest.mark.parametrize("limit", ["Không thêm thoại.", "Cảnh hai im lặng suốt cảnh.",
                                   "Chỉ có một câu cuối.", "Cảnh hai không có lời thoại."])
def test_silence_survives_a_model_trying_to_speak(limit):
    blocks, _, request = deliver(scene(limit), [(1, *ASK)])
    assert not spoken(blocks) and "dialogue" not in request.response_model.model_fields
    assert blocks[2].text.startswith(BEFORE[2])


def test_two_turns_optional_no_one_has_to_speak():
    blocks, data, _ = deliver(scene(), [])
    assert "dialogue_after_action" in data
    assert not spoken(blocks) and blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("slot", [0, 1, 4])
def test_no_dialogue_before_both_arrive_or_after_the_last_action(slot):
    p = scene()
    p.source_screenplay.scenes[0].blocks = []
    p.source_screenplay.source_outline.scenes[-1].action = (
        "Lan ngồi bên khung đan. Bà Tâm đến cạnh Lan. " + END[1] + " " + END[3])
    with pytest.raises(MalformedProviderResponseError):
        deliver(p, [(slot, *ASK)])


def test_reserved_line_remains_last_and_its_answer_is_open():
    p = scene()
    o = p.source_screenplay.source_outline
    quote = "Con đan nữa không?"
    o.source.context.constraints[-2] = f'Bà Tâm hỏi “{quote}”. Cắt ngay sau câu này, Lan chưa trả lời.'
    o.scenes[-1].action += f' Bà Tâm hỏi: “{quote}”.'
    blocks, data, _ = deliver(p, [(1, *ASK), (1, *ANSWER), (2, "Bà Tâm", "Này, con đan nữa không?")])
    assert quote not in json.dumps(data, ensure_ascii=False)
    assert spoken(blocks) == [ASK, ANSWER, ("Bà Tâm", quote)]
    assert blocks[-1].kind == "dialogue" and blocks[-2].text.endswith(END[-1])


def test_permission_question_is_spoken_only_once_without_inventing_consent():
    p = scene()
    o = p.source_screenplay.source_outline
    o.scenes[-1].action = "Lan đến cạnh bà Tâm. Lan nhờ mẹ cho mượn khung đan. Bà Tâm buông tay."
    blocks, _, _ = deliver(p, [(2, "Bà Tâm", "Ừ, con cứ mượn.")], [])
    assert spoken(blocks) == [("Lan", "Mẹ cho con mượn khung đan được không?")]
    assert blocks[0].text.endswith("Lan đến cạnh bà Tâm.") and blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("mode", ["valid", "premature", "same_speaker", "wrong_address", "silence"])
def test_ai_coordination_is_a_real_ordered_exchange_before_moving(mode):
    p = scene()
    o = p.source_screenplay.source_outline
    o.scenes[-1].action = ("Bà Tâm đến cạnh Lan. Hai người thống nhất bằng lời cách nhấc khung. "
                           "Cả hai nhấc khung lên. Bà Tâm buông tay.")
    first = (1, "Lan", "Mẹ, đợi con đếm rồi nhấc nhé.")
    reply = (1, "Bà Tâm", "Ừ, mẹ đợi con.")
    if mode == "wrong_address":
        first = (1, "Lan", "Ba, đợi con đếm rồi nhấc nhé.")
    if mode == "same_speaker":
        reply = (1, "Lan", "Ừ, mẹ đợi con.")
    lines = [reply, first] if mode == "premature" else [first, reply]
    if mode != "valid":
        with pytest.raises(MalformedProviderResponseError):
            deliver(p, [] if mode == "silence" else lines)
        return
    blocks, _, _ = deliver(p, lines)
    assert spoken(blocks) == [first[1:], reply[1:]]
    assert blocks[3].text.endswith("Cả hai nhấc khung lên.")
    assert blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("raw", ["Lan hỏi: Ba cho con làm nhé?", "Lan nói: Để tôi giúp.",
                                 "Bà Tâm đáp: Con giữ nhé, mẹ."])
def test_bad_role_in_supplied_direct_speech_is_a_source_conflict(raw):
    p = scene()
    o = p.source_screenplay.source_outline
    o.scenes[-1].action = o.scenes[-1].action.replace(END[0], END[0] + " " + raw)
    with pytest.raises(SceneSourceConflict):
        deliver(p, [], [])


def test_optional_dialogue_does_not_displace_the_author_actions_when_the_brief_is_long():
    p = scene("Ghi chú trong giới hạn tác giả. " * 350)
    blocks, data, _ = deliver(p, [])
    assert "approved_beats" in data
    assert [b.text for b in blocks] == [a + " " + b for a, b in zip(BEFORE, END, strict=True)]


def test_reaction_cannot_skip_the_precondition_by_crossing_slots():
    p = scene()
    blocks, _, _ = deliver(p, [(1, "Bà Tâm", "Ừ."), (2, "Lan", "Để con luồn nốt."),
                               (2, "Lan", "Để con luồn nốt."), (2, "Bà Tâm", "Ừ.")])
    assert spoken(blocks) == [("Lan", "Để con luồn nốt."), ("Bà Tâm", "Ừ.")]


def test_author_identifies_parent_by_relationship_not_a_call():
    p = scene("Có Lan và bà Tâm, mẹ của Lan. Nếu có lời, giữ xưng hô mẹ và con.")
    p.source_screenplay.source_outline.source.context.constraints.pop(-2)
    blocks, data, _ = deliver(p, [(1, "Lan", "Bố giữ giùm con."), (1, *ASK)])
    assert data["speaker_self_references"] == {"Lan": "con", "Bà Tâm": "mẹ"}
    assert spoken(blocks) == [ASK]


@pytest.mark.parametrize("mode", ["valid", "missing", "vague", "reverse"])
def test_brief_requires_verbal_agreement_before_the_move_even_with_no_placeholder(mode):
    p = scene("Cảnh hai, hai mẹ con nói một lượt ngắn để thống nhất cách giữ hoặc thời điểm nhấc trước khi chuyển khung.")
    p.source_screenplay.source_outline.scenes[-1].action = (
        "Bà Tâm đến cạnh Lan. Bà Tâm nhìn Lan. Hai người nhấc khung đan. Bà Tâm buông tay.")
    pair = [(2, "Lan", "Mẹ, đếm đến ba rồi mình nhấc nhé."), (2, "Bà Tâm", "Ừ, mẹ chờ con.")]
    if mode == "missing":
        pair = []
    if mode == "vague":
        pair[0] = (2, "Lan", "Mẹ ơi.")
    if mode == "reverse":
        pair.reverse()
    if mode != "valid":
        with pytest.raises(MalformedProviderResponseError):
            deliver(p, pair)
        return
    blocks, data, _ = deliver(p, pair)
    assert data["required_coordination_after_action"] == data["dialogue_after_action"] == [2]
    assert spoken(blocks) == [t[1:] for t in pair]
    assert blocks[4].text.endswith("Hai người nhấc khung đan.") and len(blocks) == 6


def test_keep_room_for_speech_when_silence_is_only_an_option():
    blocks, _, _ = deliver(scene("Có thể giữ im lặng."), [(1, *ASK), (1, *ANSWER)])
    assert spoken(blocks) == [ASK, ANSWER]


def test_no_extra_conversation_during_a_recording():
    p = scene()
    o = p.source_screenplay.source_outline
    o.scenes[-1].action = ("Bà Tâm đến cạnh Lan. Lan bấm nút bắt đầu ghi âm. "
                           "Bà Tâm hát một câu. Lan bấm dừng ghi âm. Bà Tâm buông tay.")
    blocks, data, _ = deliver(p, [], [])
    assert data.get("dialogue_after_action") == [1, 4]
    assert not spoken(blocks)


@pytest.mark.parametrize("speaker", ["Lan", "Bà Tâm"])
def test_final_speaker_is_checked_at_outline_and_writer_even_when_line_is_exact(speaker):
    p = scene()
    outline = p.source_screenplay.source_outline
    context = outline.source.context
    context.constraints[-2] = 'Câu thoại cuối do mẹ nói nguyên văn “Ngồi đây nhé?”. Cắt ngay sau câu này.'
    outline.scenes[-1].action += f' {speaker} hỏi: “Ngồi đây nhé?”.'
    problem = outline_cut_problem(context, outline.scenes, target=2)
    if speaker == "Lan":
        assert problem and "người nói" in problem
        with pytest.raises(SceneSourceConflict):
            deliver(p, [])
    else:
        assert not problem
        assert spoken(deliver(p, [])[0]) == [("Bà Tâm", "Ngồi đây nhé?")]


@pytest.mark.parametrize("answer", [
    "Chưa, đừng nhấc.", "Không được.", "Bấm nút đi con.", "Mẹ chưa sẵn sàng.",
    "Ừ, nhưng đừng nhấc.", "Mẹ không đồng ý.", "Áo đẹp quá.",
])
def test_refusal_or_unrelated_reply_does_not_confirm_agreement(answer):
    p = scene()
    p.source_screenplay.source_outline.scenes[-1].action = (
        "Bà Tâm đến cạnh Lan. Hai người thống nhất bằng lời cách nhấc khung. "
        "Cả hai nhấc khung lên. Bà Tâm buông tay.")
    with pytest.raises(MalformedProviderResponseError):
        deliver(p, [(1, "Lan", "Mẹ, mình cùng nhấc nhé."), (1, "Bà Tâm", answer)])


def test_pronoun_in_the_previous_solo_cut_preserves_the_listener():
    p = scene()
    p.source_screenplay.scenes[0].blocks[0].text = "Cô dừng tay."
    p.source_screenplay.source_outline.scenes[-1].action = (
        "Bà Tâm bước đến gần. Hai người thống nhất bằng lời cách nhấc khung. "
        "Cả hai nhấc khung lên. Bà Tâm buông tay.")
    lines = [(1, "Lan", "Mẹ, chờ con đếm nhé."), (1, "Bà Tâm", "Ừ, mẹ đợi.")]
    blocks, _, _ = deliver(p, lines)
    assert spoken(blocks) == [line[1:] for line in lines]


def counted_lift():
    proposal = scene("Cảnh hai, hai mẹ con nói một lượt ngắn để thống nhất cách giữ "
                     "hoặc thời điểm nhấc trước khi chuyển khung.")
    proposal.source_screenplay.source_outline.scenes[-1].action = (
        "Bà Tâm đến cạnh Lan. Bà Tâm giữ một đầu khung. Hai người nhấc khung đan. Bà Tâm buông tay.")
    return proposal


@pytest.mark.parametrize("count", ["một hai ba", "một, hai, ba", "một,hai,ba"])
def test_counted_lift_preserves_the_exchange_and_cut(count):
    offer = f"Mẹ giữ bên kia nhé, con đếm {count} rồi mình cùng nâng."
    pair = [(2, "Lan", offer), (2, "Bà Tâm", "Được, con đếm đi rồi mẹ nhấc cùng con.")]
    blocks, data, _ = deliver(counted_lift(), pair)
    assert data["required_coordination_after_action"] == [2]
    assert spoken(blocks) == [t[1:] for t in pair]
    assert [b.kind for b in blocks] == ["action", "action", "dialogue", "dialogue", "action", "action"]
    assert blocks[1].text.endswith("Bà Tâm giữ một đầu khung.")
    assert blocks[4].text.endswith("Hai người nhấc khung đan.")
    assert blocks[-1].text.endswith("Bà Tâm buông tay.")


@pytest.mark.parametrize("mode", ["reverse", "early", "late", "after_cut", "wrong_addressee", "wrong_reply"])
def test_counted_lift_still_requires_both_roles_before_the_move(mode):
    slot = {"early": 1, "late": 3, "after_cut": 4}.get(mode, 2)
    parent = "Ba" if mode == "wrong_addressee" else "Mẹ"
    reply = "ba" if mode == "wrong_reply" else "mẹ"
    pair = [(slot, "Lan", f"{parent} giữ bên kia nhé, con đếm một hai ba rồi mình cùng nâng."),
            (slot, "Bà Tâm", f"Được, con đếm đi rồi {reply} nhấc cùng con.")]
    if mode == "reverse":
        pair.reverse()
    with pytest.raises(MalformedProviderResponseError):
        deliver(counted_lift(), pair)


@pytest.mark.parametrize("words,wrong", [
    ("Bố chờ con đếm một hai ba rồi mình cùng nâng.", False),
    ("Để con đếm một, hai, ba.", False),
    ("Con đếm đến ba rồi mình nhấc nhé.", False),
    ("Ba ơi, con đếm một hai ba rồi mình nhấc.", True),
    ("Đếm một hai ba rồi ba nhấc nhé.", True),
    ("Con đếm một hai, ba nhấc nhé.", True),
    ("Con đếm một, hai, ba ơi.", True),
    ("Con đếm một hai ba, để mẹ nhấc.", True),
    ("Để ba đếm một hai ba.", True),
])
def test_counted_three_is_not_a_change_of_address(words, wrong):
    assert wrong_voice(words, "con", "bố") is wrong
