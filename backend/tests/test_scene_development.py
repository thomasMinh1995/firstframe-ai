import json
from uuid import uuid4

import pytest

from app.api.schemas.screenplays import ScriptBlock
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.screenplay_composition import SceneSourceConflict
from app.application.screenplay_writing import write_scene
from test_multiscene_writing import proposal
from test_screenplay_composition import Unchecked

OPEN = ["Lan ngồi bên khung đan.", "Lan thử luồn nan tre.", "Lan dừng tay."]
END = ["Bà Tâm đến cạnh Lan.", "Bà Tâm giữ một đầu nan tre.", "Lan luồn nan qua khe.",
       "Bà Tâm buông tay."]
BEFORE = ["Lan nhìn vết gấp trên nan tre.", "Lan xoa vệt đỏ trên đầu ngón tay.",
          "Lan nhìn theo ngón tay bà Tâm. Bà Tâm nghiêng đầu nhìn khe hẹp.",
          "Bà Tâm nhìn sang Lan."]


def basket(index=1, duration="2–3 phút", origin="ai_proposal"):
    p = proposal(dict(
        title="Đan rổ", idea="Lan tập đan rổ cùng mẹ là bà Tâm.", language="vi", origin=origin,
        constraints=[f"Phim {duration}, đúng hai cảnh.", "Cảnh một chỉ có Lan và dừng khi Lan dừng tay.",
                     "Dừng khi bà Tâm buông tay.", "Không có lời thoại."],
        scenes=[dict(title="Lúng túng", characters="Lan", action=" ".join(OPEN)),
                dict(title="Hai đầu nan", characters="Lan, Bà Tâm", action=" ".join(END))],
    ), index)
    if index:
        p.source_screenplay.scenes[0].blocks = [
            ScriptBlock(id=str(uuid4()), kind="action", text="Lan thử luồn nan tre. Lan dừng tay.")]
    return p


class Writer:
    metadata = ProviderMetadata("gemini", "test", {})

    def __init__(self, lead, **extra):
        self.calls, self.lead, self.extra = [], lead, extra

    def request_structured(self, request):
        self.calls.append(request)
        beats = json.loads(request.input_text).get("approved_beats")
        data = (dict(details=["look"] * len(beats), lead_ins=self.lead, **self.extra) if beats else
                dict(scene=dict(heading="Cũ", blocks=[dict(kind="action", text="Hết cảnh.")])))
        return StructuredResult(output=Unchecked(data=data), model="test")


def develop(p, lead):
    provider = Writer(lead)
    before = p.model_dump()
    result = write_scene(p, provider)
    assert p.model_dump() == before
    request, = provider.calls
    assert request.stage == "screenplay_generation"
    data = json.loads(request.input_text)
    assert "lead_ins" in request.response_model.model_json_schema()["properties"]
    assert "dialogue" not in request.response_model.model_fields
    assert result.parameters["request_bytes"] <= 12000
    return [b.text for b in result.scene.blocks], data


@pytest.mark.parametrize("duration,target", [("2 phút", 120), ("121 giây", 121), ("2–3 phút", 150), ("3 phút", 180)])
@pytest.mark.parametrize("origin", ["author_input", "ai_proposal"])
def test_time_goes_to_playable_reactions_before_each_cut(duration, target, origin):
    total = 0
    for index, actions in enumerate([OPEN, END]):
        p = basket(index, duration, origin)
        lead = BEFORE if index else ["Lan nhìn nan tre.", "Lan miết đầu ngón tay.", "Lan mím môi."]
        texts, request = develop(p, lead)
        assert texts == [detail + " " + action for detail, action in zip(lead, actions, strict=True)]
        beats = request["approved_beats"]
        assert beats[0]["phase"] == ("development" if index else "opening")
        assert beats[-1]["phase"] == ("end" if index else "development")
        assert all(b["seconds"] > 0 for b in beats)
        assert sum(b["seconds"] for b in beats) == request["target_scene_seconds"]
        assert beats[-1]["seconds"] < beats[1]["seconds"]
        total += request["target_scene_seconds"]
        if index:
            assert request["entry_state"].endswith("Lan dừng tay.")
            assert "Bà Tâm" not in beats[0]["before_cast"]
            assert set(beats[1]["before_cast"]) == {"Lan", "Bà Tâm"}
        else:
            assert "Bà Tâm" not in request["entry_state"]
    assert total == target


@pytest.mark.parametrize("wrong", [
    "Lan luồn nan qua khe.", "Lan nhìn xuống rồi dừng tay.", "Lan nhìn lên khi bà Tâm buông tay.",
    "Lan nhìn Dũng.", "Bà Tâm nghiêng đầu.", "Khách qua đường nhìn sang Lan.",
    "Lan nói: Để con.", "Lan thầm nghĩ về ngày mai.", "Lan nhìn lên rồi cắt ngay.",
    "Lan nhìn sang bên rồi bước ra sân.", "Lan chờ 12 giây.", "Lan bật máy.",
    "Lan nhìn lên rồi đặt chiếc rổ xuống.", "Lan miết nan tre rồi gật đầu đồng ý.",
    "Lan nhìn tờ tiền.", "Lan nhìn tay mẹ “Xong rồi.”", "Lan nhìn mãi" * 120,
])
def test_bad_optional_lead_cannot_replace_a_beat_or_invalidate_other_beats(wrong):
    texts, _ = develop(basket(), [wrong, *BEFORE[1:]])
    assert texts[0] == END[0]
    assert texts[1:] == [detail + " " + action for detail, action in zip(BEFORE[1:], END[1:], strict=True)]


def test_safe_sentence_survives_bad_neighbor_but_is_not_padded_or_repeated():
    texts, _ = develop(basket(), [BEFORE[0], BEFORE[0], BEFORE[2] + " Bà Tâm thả tay.", BEFORE[3]])
    assert texts[1] == END[1]
    assert texts[2] == BEFORE[2] + " " + END[2]
    assert texts[-1] == BEFORE[3] + " " + END[-1]


@pytest.mark.parametrize("lead", [[BEFORE[2]], [*BEFORE, BEFORE[0]]])
def test_misaligned_details_are_never_shifted_to_another_action(lead):
    texts, _ = develop(basket(), lead)
    assert texts == END


def test_same_release_in_synopsis_and_constraint_is_still_an_approved_stop():
    p = basket()
    context = p.source_screenplay.source_outline.source.context
    context.idea = "Lan tập đan rổ. Sang cảnh hai, mẹ giữ nan. Cắt khi bà Tâm buông tay khỏi nan tre."
    texts, _ = develop(p, BEFORE)
    assert texts[2:] == [BEFORE[2] + " " + END[2], BEFORE[3] + " " + END[3]]


@pytest.mark.parametrize("wrong", [
    "Lan nhìn bà tâm.", "Lan nhìn bà hàng xóm.", "Lan nhìn mẹ.", "Lan nhìn người thợ.",
    "Lan nhìn ra sau, chạy về phòng.", "Lan mỉm cười, ra hiệu cho qua.",
    "Lan nhìn xuống rồi rút nan ra.", "Lan mím môi và kể chuyện cũ.", "Lan nhìn thẳng, cười rồi xin phép.",
    "Lan nhìn vào chảo dầu.", "Lan nhìn nan tre.\\nGhi chú quay cận.",
])
def test_keep_new_people_unrelated_objects_and_side_effects_out_of_reactions(wrong):
    texts, _ = develop(basket(), [wrong, *BEFORE[1:]])
    assert texts[0] == END[0]
    assert texts[1].startswith(BEFORE[1])


def test_reserved_quote_cannot_leak_into_physical_business():
    p = basket()
    outline = p.source_screenplay.source_outline
    final = "Để mẹ chỉ con?"
    outline.source.context.constraints[-2:] = [f'Bà hỏi “{final}”. Cắt ngay sau câu này.']
    outline.scenes[1].action += f' Bà Tâm hỏi: “{final}”.'
    result = write_scene(p, Writer([*BEFORE[:3], "Lan nhìn, để mẹ chỉ con."]))
    blocks = result.scene.blocks
    assert blocks[-1].speaker == "Bà Tâm" and blocks[-1].text == final
    assert blocks[-2].text == END[-1]
    assert blocks[2].text == BEFORE[2] + " " + END[2]


def test_keep_reported_speech_in_a_dialogue_block_at_an_ai_hand_cut():
    p = basket()
    source = p.source_screenplay.source_outline
    source.source.context.constraints[-1] = "Lan nhờ mẹ trước khi mẹ giữ nan."
    source.scenes[-1].action = source.scenes[-1].action.replace(
        END[0], END[0] + " Lan nói: Mẹ giữ giúp con.")
    blocks = write_scene(p, Writer([])).scene.blocks
    assert [(b.speaker, b.text) for b in blocks if b.kind == "dialogue"] == [("Lan", "Mẹ giữ giúp con.")]
    assert blocks[0].text.endswith(END[0]) and blocks[2].text.endswith(END[1])
    assert blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("lead", ["Lan nhìn nan tre rồi kéo ghế.", "Lan ngước mắt, bật cười và gật đầu.",
                                   "Lan nhìn xuống rồi viết lên giấy.", "Lan nghe tiếng chuông cửa reo.",
                                   "Lan nhìn một lượt rồi quay lưng bỏ về.", "Lan nhìn lên và chào ông Tư."])
def test_optional_reactions_cannot_tell_a_new_event(lead):
    texts, _ = develop(basket(), [lead, *BEFORE[1:]])
    assert texts[0] == END[0]


def test_keep_the_action_before_an_existing_utterance():
    p = basket()
    source = p.source_screenplay.source_outline
    source.source.context.constraints[-1] = "Lan nhờ mẹ trước khi mẹ giữ nan."
    source.scenes[-1].action = source.scenes[-1].action.replace(
        END[0], END[0] + " Lan nhìn bà Tâm rồi nói: Mẹ giữ giúp con.")
    blocks = write_scene(p, Writer([])).scene.blocks
    assert len(blocks) == 6
    assert blocks[1].text.endswith("Lan nhìn bà Tâm.")
    assert blocks[2].kind == "dialogue" and blocks[2].speaker == "Lan"
    assert blocks[2].text == "Mẹ giữ giúp con."
    assert blocks[3].text.endswith(END[1]) and blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("speaker,silent", [("Lan", True), ("Ai đó", False), ("Lan và bà Tâm", False)])
def test_ambiguous_or_prohibited_speech_never_passes_as_action(speaker, silent):
    p = basket()
    source = p.source_screenplay.source_outline
    if not silent:
        source.source.context.constraints.pop()
    source.scenes[-1].action = source.scenes[-1].action.replace(
        END[0], f"{END[0]} {speaker} nói: Chậm thôi.")
    provider = Writer([])
    with pytest.raises(SceneSourceConflict):
        write_scene(p, provider)
    assert not provider.calls
