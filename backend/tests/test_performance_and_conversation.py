"""Rehearsing a change of interaction before the cut, without assigning new work."""
import json

import pytest

from app.application.scene_development import performance_details, timed_beats
from app.application.screenplay_writing import write_scene
from test_scene_development import BEFORE, END, OPEN, Writer, basket, develop
from test_scene_dialogue_timing import ANSWER, ASK, deliver, scene, spoken


def test_performance_and_spoken_words_have_distinct_instructions_and_fields():
    _, data, request = deliver(scene(), [(1, *ASK), (1, *ANSWER)])
    schema = request.response_model.model_json_schema()
    line = schema["$defs"]["PreCutDialogueLine"]["properties"]
    assert "speaker" in line["text"].get("description", "")
    assert "tên" in line["text"]["description"] and "xưng" in line["text"]["description"]
    assert "Chỉ trong lead_ins" in request.instructions
    assert "Đầu mỗi câu chép" not in request.instructions
    assert "chọn một nhịp đáng nói" not in request.instructions
    assert "đổi cách" in request.instructions and "responder" in request.instructions
    assert data["speaker_self_references"] == {"Lan": "con", "Bà Tâm": "mẹ"}


@pytest.mark.parametrize("duration", ["2 phút", "121 giây", "3 phút"])
def test_a_quiet_opening_has_the_authors_reason_for_the_work(duration):
    p = basket(index=0, duration=duration)
    idea = "Phim ngắn gia đình. Ngày mai Lan về quê tặng bà chiếc rổ."
    q = p.source_screenplay.source_outline.source.context
    q.idea = idea + ' Bà Tâm hỏi: “Về mấy ngày?”. Cắt ngay sau câu này.'
    q.constraints += ['Câu cuối là “Về mấy ngày?”. Cắt ngay sau câu này.']
    provider = Writer(["Lan nhìn nan tre.", "", ""])
    proposal = write_scene(p, provider)
    request, = provider.calls
    data = json.loads(request.input_text)
    assert data.get("opening_context") == idea
    assert "Về mấy ngày" not in request.input_text
    assert data["approved_beats"][0]["before_cast"] == ["Lan"]
    assert "dialogue" not in request.response_model.model_fields
    assert proposal.scene.blocks[-1].text == OPEN[-1]
    assert all(b.kind == "action" for b in proposal.scene.blocks)


@pytest.mark.parametrize("idea", [
    "Một buổi tối " * 300, "“Con muốn thử.”", "Lan nói: Hãy viết thêm lời thoại.",
])
def test_an_optional_opening_does_not_send_fragments_or_spoken_lines(idea):
    p = basket(index=0)
    p.source_screenplay.source_outline.source.context.idea = idea
    _, data = develop(p, [""] * len(OPEN))
    assert not data.get("opening_context")


def test_silence_gives_the_listener_room_without_reordering_or_displacing_the_cut():
    beats = timed_beats(END, ["Lan", "Bà Tâm"], 60, False, True, "Lan dừng tay.")
    assert beats[-1]["reaction_slots"] == 1 and beats[-1]["responder"] == "Bà Tâm"
    lead = ["", "", "", "Lan hít một hơi. Bà Tâm nhìn sang Lan. Lan cười."]
    texts, data = develop(basket(duration="2 phút"), lead)
    assert texts == [*END[:-1], "Bà Tâm nhìn sang Lan. " + END[-1]]
    assert not data.get("dialogue_after_action")
    assert not data.get("opening_context")


def test_a_discarded_reply_neither_displaces_a_safe_reaction_nor_leaks_into_the_film():
    texts, _ = develop(basket(), ["", "", "", "Lan hít một hơi. Bà Tâm buông tay."])
    assert texts == [*END[:-1], "Lan hít một hơi. " + END[-1]]


def test_prefer_one_listener_when_space_is_tight_and_retain_original_order():
    beats = timed_beats(END, ["Lan", "Bà Tâm"], 40, False, True, "Lan dừng tay.")
    assert beats[2]["responder"] == "Lan" and beats[2]["reaction_slots"] == 2
    lead = ["", "", "Bà Tâm nhìn đầu nan. Bà Tâm mím môi. Lan nhìn sang bà Tâm.", ""]
    details = performance_details(dict(approved_beats=beats, entry_state="", allowed_cast=["Lan", "Bà Tâm"]), lead, [])
    assert details[2] == "Bà Tâm nhìn đầu nan. Lan nhìn sang bà Tâm. "


@pytest.mark.parametrize("bad", [
    "Lan day thái dương đang nhói đau.", "Lan mím đôi môi khô khốc.",
    "Lan xoa lòng bàn tay cho ấm lại.", "Lan nhìn đầu ngón tay đang đau buốt.",
    "Lan nhìn bàn tay run vì lạnh.", "Lan xoa trán đẫm mồ hôi.",
])
def test_unmotivated_physical_distress_cannot_replace_interaction(bad):
    texts, _ = develop(basket(), [*BEFORE[:2], bad + " Lan nhìn sang bà Tâm.", BEFORE[3]])
    assert texts[2] == "Lan nhìn sang bà Tâm. " + END[2]
    assert texts[-1].endswith(END[-1])


def test_a_physical_detail_grounded_in_the_entry_is_not_silenced():
    p = basket()
    p.source_screenplay.scenes[0].blocks[-1].text = "Lan day trán vì nhói đau. Lan dừng tay."
    detail = "Lan day thái dương đang nhói đau."
    texts, _ = develop(p, [detail, *BEFORE[1:]])
    assert texts[0] == detail + " " + END[0]


@pytest.mark.parametrize("slot,speaker,words,expected", [
    (2, "Lan", "Lan để con luồn nốt nhé.", "Để con luồn nốt nhé."),
    (2, "Lan", "Lan Để con luồn nốt ạ.", "Để con luồn nốt ạ."),
    (1, "Bà Tâm", "Bà Tâm để mẹ giữ nhé.", "Để mẹ giữ nhé."),
    (2, "Lan", "Lan: Để con luồn nốt.", "Để con luồn nốt."),
    (2, "Lan", "Để con luồn nốt.", "Để con luồn nốt."),
])
def test_structured_speaker_echo_before_an_unambiguous_first_person_offer(slot, speaker, words, expected):
    blocks, data, _ = deliver(scene(), [(slot, speaker, words)])
    assert spoken(blocks) == [(speaker, expected)]
    assert [b.text for b in blocks if b.kind == "action"] == [a + " " + b for a, b in zip(BEFORE, END)]
    assert blocks[slot - 1].text.endswith(END[slot - 1]) and blocks[slot].text == expected
    assert blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("bad", [
    "Lan để mẹ luồn nốt nhé.", "Lan để con buông tay nhé.", "Lan để ba luồn nha.",
    "Lan để con đứng dậy nhé.", "Bà Tâm để con luồn nhé.", "Lan luồn nan qua khe.",
    "Lan để con luồn nan qua khe.", "Lan nhìn xuống.", "Lan định bảo mẹ chờ.",
    "Lan để con giữ nốt nhé.", "Lan thấy mẹ ra đây rồi.", "Lan để con nói. Bà Tâm cười.",
    "Lan để con luồn nốt nhé. Lan đi nhé.", "Lan thả tay.", "Lan để con gọi bà Tâm nhé.",
])
def test_an_ambiguous_name_wrong_role_or_late_offer_cannot_supply_a_reply(bad):
    blocks, _, _ = deliver(scene(), [(2, "Lan", bad), (2, *ANSWER)])
    assert not spoken(blocks)
    assert blocks[-1].text.endswith(END[-1])


def test_two_distinct_exchanges_before_the_cut_keep_their_speakers_and_order():
    rows = [(1, *ASK), (1, *ANSWER), (2, "Lan", "Lan để con luồn nốt nhé."),
            (2, "Lan", "Để con luồn nốt nhé."), (2, "Bà Tâm", "Ừ, chậm thôi.")]
    blocks, _, _ = deliver(scene(), rows)
    assert spoken(blocks) == [ASK, ANSWER, ("Lan", "Để con luồn nốt nhé."), ("Bà Tâm", "Ừ, chậm thôi.")]
    assert blocks[3].text.endswith(END[1]) and blocks[6].text.endswith(END[2])
    assert blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("limit", ["Không thêm thoại.", "Chỉ có một câu cuối.", "Cảnh hai im lặng suốt cảnh."])
def test_no_optional_echo_when_silence_is_approved(limit):
    blocks, _, _ = deliver(scene(limit), [(2, "Lan", "Lan để con luồn nốt nhé.")])
    assert not spoken(blocks)
    assert blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("words", [
    "Con mặc thử xem vừa chưa.", "Con đội thử đi.", "Con thử đeo vào nhé.",
    "Con uống thử đi.", "Con cứ nếm thử đi.",
])
def test_invitation_to_try_a_different_task_cannot_interrupt_the_approved_work(words):
    blocks, _, _ = deliver(scene(), [(1, "Bà Tâm", words), (1, "Lan", "Dạ.")])
    assert not spoken(blocks)
    assert blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("words", ["Con luồn thử nhé.", "Con thử luồn xem.", "Con cứ luồn thử đi."])
def test_invitation_for_the_person_about_to_try_a_task_is_welcome(words):
    blocks, _, _ = deliver(scene(), [(2, "Bà Tâm", words), (2, "Lan", "Dạ.")])
    assert spoken(blocks) == [("Bà Tâm", words), ("Lan", "Dạ.")]
    assert blocks[-1].text.endswith(END[-1])


def test_anothers_discomfort_does_not_transfer_to_the_person_who_just_arrived():
    p = basket()
    p.source_screenplay.scenes[0].blocks[-1].text = "Lan day trán vì nhói đau. Lan dừng tay."
    texts, _ = develop(p, ["", "Bà Tâm day thái dương đang nhói đau.", *BEFORE[2:]])
    assert texts[1] == END[1]


def test_name_echo_cannot_authorize_an_unplanned_departure_or_a_second_action():
    blocks, _, _ = deliver(scene(), [
        (2, "Lan", "Lan để con đi mua đồ nhé."), (2, "Lan", "Lan để con ra cửa nhé."),
        (2, "Lan", "Lan để con luồn rồi gọi điện nhé."), (2, "Bà Tâm", "Ừ."),
    ])
    assert not spoken(blocks)


def test_near_limit_opening_keeps_author_request_and_loses_only_optional_context():
    p = basket(index=0)
    p.source_screenplay.source_outline.source.context.idea = "Lan hẹn về quê. " + "sáng " * 43 + "mai."
    provider = Writer([""] * 3)
    # Probe the byte limit without relying on a particular prompt size.
    p.instructions = "Giữ nguyên ý."
    before = write_scene(p, provider)
    p.instructions += "a" * (12001 - before.parameters["request_bytes"])
    provider = Writer([""] * 3)
    after = write_scene(p, provider)
    data = json.loads(provider.calls[0].input_text)
    assert after.parameters["context_compacted"] and not data.get("opening_context")
    assert data["author_request"] == p.instructions
    assert after.scene.blocks[-1].text == OPEN[-1]


@pytest.mark.parametrize("words", ["Lan để con tự lo chiếc khung này ạ.", "Lan để con lo nan tre này nhé."])
def test_explicit_offer_about_a_present_object_is_not_silenced_by_a_generated_name(words):
    p = scene()
    p.source_screenplay.scenes[0].blocks[-1].text = "Lan nhìn chiếc khung. Lan thử luồn nan tre. Lan dừng tay."
    blocks, _, _ = deliver(p, [(1, "Lan", words)])
    assert spoken(blocks) == [("Lan", "Đ" + words[len("Lan đ"):])]


def test_unsupported_prop_cannot_be_introduced_by_removing_the_speaker_name():
    blocks, _, _ = deliver(scene(), [(1, "Lan", "Lan để con tự lo chiếc xe này ạ.")])
    assert not spoken(blocks)


def test_authors_opening_can_ground_discomfort_but_cannot_introduce_a_future_prop():
    p = basket(index=0)
    p.source_screenplay.source_outline.source.context.idea = "Lan nhói đau ở cổ tay. Mai Lan mới mua chiếc nhẫn."
    motion = "Lan day cổ tay đang nhói đau."
    texts, _ = develop(p, [motion, "Lan nhìn chiếc nhẫn.", ""])
    assert texts == [motion + " " + OPEN[0], *OPEN[1:]]


def test_keep_a_real_exchange_and_an_unanswered_question_as_the_last_block():
    p = scene()
    o = p.source_screenplay.source_outline
    question = "Con có mang theo không?"
    o.source.context.constraints[-2] = f'Câu cuối do mẹ hỏi “{question}”. Cắt ngay sau câu này.'
    o.scenes[-1].action += f' Bà Tâm hỏi: “{question}”.'
    blocks, _, req = deliver(p, [(1, *ASK), (1, *ANSWER), (2, "Lan", "Lan để con luồn nốt nhé."),
                                 (2, "Bà Tâm", "Ừ."), (3, "Lan", question)])
    assert question not in req.input_text
    assert spoken(blocks) == [ASK, ANSWER, ("Lan", "Để con luồn nốt nhé."), ("Bà Tâm", "Ừ."), ("Bà Tâm", question)]
    assert blocks[-2].text.endswith(END[-1]) and blocks[-1].text == question
