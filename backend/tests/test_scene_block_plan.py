"""Verify the block order sent to the model and the unchanged preview contract."""
import json

import pytest
from test_screenplay_composition import saved
from test_screenplay_writing import WritingProvider

from app.api.schemas.screenplays import SceneWritingResult
from app.application.ai_provider import ProviderMetadata
from app.application.screenplay_writing import write_scene
from app.infrastructure.ollama_provider import OllamaProvider, OllamaProviderConfig


def scene_inputs(action, limit, cast, model):
    proposal = saved("quiet-open-ending")
    script = proposal.source_screenplay
    outline = script.source_outline
    script.scenes = script.scenes[:1]
    target = script.scenes[0]
    target.blocks = []
    target.heading = "Trong sân"
    proposal.target_scene_id = target.id
    outline.scenes = outline.scenes[:1]
    source = outline.scenes[0]
    source.characters, source.action, source.keep_or_avoid = cast, action, limit
    source.viewer_intent = "Vy muốn giúp."
    outline.source.context.idea = action
    outline.source.context.constraints = [limit]
    outline.source.draft.title = "Trong sân"
    outline.source.draft.logline = action
    outline.source.draft.sections = []
    proposal.instructions = limit
    provider = WritingProvider()
    provider.metadata = ProviderMetadata("ollama", model, {"num_ctx": 16384})
    return proposal, provider


def scene_request(action, limit, *, cast="Hải, Vy", model="qwen2.5:7b"):
    proposal, provider = scene_inputs(action, limit, cast, model)
    provider.output = SceneWritingResult(scene={"heading": proposal.source_screenplay.scenes[0].heading, "blocks": [
        {"kind": "action", "speaker": "", "text": "Vy vẫn quét lá."},
        {"kind": "dialogue", "speaker": "Vy", "text": "Hải cần giúp không?"},
    ]})
    before = proposal.model_dump(mode="json")
    preview = write_scene(proposal, provider)
    assert proposal.model_dump(mode="json") == before
    assert preview.status == "ready"
    assert [b.kind for b in preview.scene.blocks] == ["action", "dialogue"]
    (req,) = provider.requests
    assert req.response_model is SceneWritingResult
    assert json.loads(req.input_text)["source_scene"]["action"] == action
    return req


@pytest.mark.parametrize(
    "action,limit,order",
    [
        ("Vy vừa quét lá vừa hỏi Hải cần giúp không.", "Một câu hỏi của Vy. Dừng trước phản ứng của Hải.", ["", "Vy"]),
        ("Vy vừa quét lá vừa gọi Hải. Dứt lời Vy dựng chổi.", "Chỉ Vy nói một câu. Kết khi chổi chạm tường.", ["", "Vy", ""]),
        ("Vy hỏi còn lâu không. Hải vẫn quét lá trong lúc đáp là không.", "Mỗi người một câu. Kết ở lời Hải.", ["Vy", "", "Hải"]),
        ("Hải hỏi có mệt không. Vy vừa quét vừa đáp. Dứt lời Vy dựng chổi.", "Mỗi người một câu. Cắt khi chổi chạm tường.", ["Hải", "", "Vy", ""]),
    ],
)
def test_order_before_wording_for_ollama(action, limit, order):
    req = scene_request(action, limit)
    provider = OllamaProvider(OllamaProviderConfig(model="qwen2.5:7b"))
    body = provider._body(req, stream=False)
    assert provider._body(req, stream=True)["format"] == body["format"]
    blocks = body["format"]["properties"]["scene"]["properties"]["blocks"]
    assert blocks["minItems"] == blocks["maxItems"] == len(order)
    for item, name in zip(blocks["prefixItems"], order, strict=True):
        props = item["properties"]
        assert props["kind"]["const"] == ("dialogue" if name else "action")
        assert props["speaker"]["const"] == name
    assert action not in body["messages"][0]["content"]
    assert body["messages"][1]["content"] == req.input_text
    assert "prefixItems" not in json.dumps(SceneWritingResult.model_json_schema())


@pytest.mark.parametrize(
    "action,limit,cast,model",
    [
        ("Vy vừa quét lá vừa hỏi.", "Một câu của Vy. Kết ở lời Vy.", "Hải, Vy", "other"),
        ("Vy vừa quét lá vừa hỏi.", "Không thoại. Cắt khi lá rơi.", "Hải, Vy", "qwen2.5:7b"),
        ("Vy vừa quét lá vừa hỏi.", "Một câu của Vy. Kết ở lời Vy.", "Vy, Hải, Tú", "qwen2.5:7b"),
        ("Cô vừa quét vừa hỏi.", "Một câu hỏi. Kết ở lời hỏi.", "Hải, Vy", "qwen2.5:7b"),
        ("Vy vừa quét vừa hỏi. Hải đáp. Vy hỏi tiếp.", "Mỗi người một câu. Kết ở lời Vy.", "Hải, Vy", "qwen2.5:7b"),
        ("Vy vừa quét vừa hỏi.", "Hai người trò chuyện tự do.", "Hải, Vy", "qwen2.5:7b"),
    ],
)
def test_no_plan_when_unresolved(action, limit, cast, model):
    req = scene_request(action, limit, cast=cast, model=model)
    assert getattr(req, "generation_schema", None) is None


@pytest.mark.parametrize(
    "instruction",
    [
        "Chỉ Hải nói một câu. Kết ở lời Hải.",
        "Một câu của Vy. Vy không nói. Dừng trước phản ứng của Hải.",
        "Một câu của Vy. Dừng trước phản ứng của Hải. Kết khi Vy ngừng quét.",
        "Một câu của Vy. Không dừng trước phản ứng của Hải.",
    ],
)
def test_conflicting_edits_leave_order_open(instruction):
    req = scene_request("Vy vừa quét lá vừa hỏi Hải còn đợi không.", instruction)
    assert req.generation_schema is None


@pytest.mark.parametrize(
    "action,limit,during,after,stop",
    [
        ("Vy vừa quét sân vừa dặn Hải đi chậm. Nghe xong Hải mới bước xuống thềm.",
         "Chỉ Vy nói một câu. Dừng khi chân Hải chạm thềm.",
         "Vy vẫn đang quét sân", ["Hải bước xuống thềm"], "chân Hải chạm thềm"),
        ("Hải hỏi còn lâu không. Vy vẫn nhặt lá trong lúc đáp là không. Dứt lời Vy gập túi rồi đặt lên ghế.",
         "Mỗi người một câu. Cắt lúc túi chạm ghế.",
         "Vy vẫn đang nhặt lá", ["Vy gập túi", "đặt lên ghế"], "túi chạm ghế"),
        ("Hải hỏi Vy đợi ai. Tay Vy vẫn xoay bút trong lúc Vy đáp đúng câu “Bạn tôi.” Dứt lời Vy cất bút.",
         "Mỗi người một câu. Kết khi bút vào hộp.", "Vy vẫn đang xoay bút", ["Vy cất bút"], "bút vào hộp"),
        ("Vy vừa gấp giấy vừa gọi Hải. Nói xong Vy dán nhãn mới lên bìa.",
         "Một câu của Vy. Dừng khi nhãn phẳng.", "Vy vẫn đang gấp giấy", ["Vy dán nhãn mới lên bìa"], "nhãn phẳng"),
        ("Hải hỏi có đợi không. Vy đáp đúng câu “Có.” trong khi tiếp tục xếp sách.",
         "Mỗi người một lượt. Kết bằng câu trả lời của Vy.", "Vy vẫn đang xếp sách", [], None),
        ("Trong lúc xoay chậu, Vy mời Hải ngồi.", "Một lời mời của Vy. Cắt trước phản ứng của Hải.",
         "Vy vẫn đang xoay chậu", [], None),
        ("Hải vừa lau bàn vừa bảo Vy đợi. Vy đứng yên. Sau đó Hải cất khăn.",
         "Hải nói một câu. Dừng khi khăn vào ngăn kéo.",
         "Hải vẫn đang lau bàn", ["Vy đứng yên", "Hải cất khăn"], "khăn vào ngăn kéo"),
        ("Vy vừa kéo dây vừa gọi Hải một lần. Nói xong Vy mới buông dây.",
         "Chỉ Vy lên tiếng. Kết khi dây chạm đất.", "Vy vẫn đang kéo dây", ["Vy buông dây"], "dây chạm đất"),
    ],
)
def test_required_actions_are_attached_to_the_correct_blocks(action, limit, during, after, stop):
    req = scene_request(action, limit)
    data = json.loads(req.input_text)
    tasks = data["required_block_actions"]
    items = req.generation_schema["properties"]["scene"]["properties"]["blocks"]["prefixItems"]
    indices = [i for i, item in enumerate(items, 1) if item["properties"]["kind"]["const"] == "action"]
    assert [t["block"] for t in tasks] == indices
    assert tasks[0]["actions"] == [during]
    assert len(tasks) == 1 + bool(after)
    if after:
        assert tasks[-1]["actions"] == after
        assert tasks[-1]["stop"] == stop
    assert during not in req.instructions
    assert data["author_request"] == limit


@pytest.mark.parametrize("action", [
    "Vy vừa hỏi Hải vừa đáp thay Hải.",
    "Vy vừa nhặt lá vừa hỏi Hải có mệt không. Hải chưa đáp.",
    "Hải và Vy vừa đi vừa hỏi.",
])
def test_uncertain_performance_does_not_assign_new_actions(action):
    req = scene_request(action, "Một câu hỏi. Dừng trước phản ứng của Hải.")
    assert "required_block_actions" not in json.loads(req.input_text)


def test_required_action_data_yields_to_the_existing_context_budget(monkeypatch):
    from app.application import screenplay_writing

    measure = screenplay_writing.request_context_size
    checked = []

    def limited(request, provider):
        if "required_block_actions" in json.loads(request.input_text):
            checked.append(True)
            return 12001, 12000
        return measure(request, provider)

    monkeypatch.setattr(screenplay_writing, "request_context_size", limited)
    req = scene_request("Vy vừa quét vừa hỏi Hải.", "Một câu của Vy. Kết ở lời Vy.")
    assert checked and req.generation_schema
    assert "required_block_actions" not in json.loads(req.input_text)


def test_action_payload_keeps_user_text_out_of_system_instructions():
    req = scene_request("Vy vừa đọc dòng chữ XYZ123 vừa hỏi Hải.", "Một câu của Vy. Kết ở lời Vy.")
    assert "XYZ123" in json.loads(req.input_text)["required_block_actions"][0]["actions"][0]
    assert "XYZ123" not in req.instructions + json.dumps(req.generation_schema)


HANDOFF = "Vy vừa lau bàn vừa dặn Hải cất cốc. Nghe xong Hải nhấc cốc rồi đặt lên kệ."
CUT = "Một câu của Vy. Dừng khi đáy cốc chạm kệ, cửa tủ vẫn mở."
MOTION = "Vy vẫn đang lau bàn."
LINE = "Cất cốc đi, Hải."
FINISH = "Hải nhấc cốc rồi đặt lên kệ. Đáy cốc chạm kệ, cửa tủ vẫn mở."


def checked_preview(final, motion=MOTION, *, action=HANDOFF, limit=CUT, edit="", stream=False):
    proposal, provider = scene_inputs(action, limit, "Hải, Vy", "qwen2.5:7b")
    proposal.instructions += edit
    provider.output = SceneWritingResult(scene={"heading": "Trong bếp", "blocks": [
        {"kind": "action", "speaker": "", "text": motion},
        {"kind": "dialogue", "speaker": "Vy", "text": LINE},
        {"kind": "action", "speaker": "", "text": final},
    ]})
    events = []
    if stream:
        from test_stream_preview import install
        install(provider)
    original = provider.output.model_dump()
    preview = write_scene(proposal, provider, offer_preview=lambda direct: events.append if direct else None)
    assert original == provider.output.model_dump()
    assert len(provider.requests) == 1 and not proposal.source_screenplay.scenes[0].blocks
    assert preview.status == "ready"
    if stream:
        assert [e["block"] for e in events] == [b.model_dump(exclude={"id"}) for b in preview.scene.blocks]
    assert preview.scene.blocks[1].text == LINE
    return preview.scene.blocks


@pytest.mark.parametrize("incomplete", [
    "Hải nhấc cốc.",
    "Hải đặt lên kệ. Đáy cốc chạm kệ, cửa tủ vẫn mở.",
    "Hải đặt lên kệ rồi nhấc cốc. Đáy cốc chạm kệ, cửa tủ vẫn mở.",
    "Vy nhấc cốc rồi đặt lên kệ. Đáy cốc chạm kệ, cửa tủ vẫn mở.",
    "Hải chưa nhấc cốc rồi đặt lên kệ. Đáy cốc chạm kệ, cửa tủ vẫn mở.",
    "Hải nhấc cốc rồi đặt lên kệ. Đáy cốc chạm kệ.",
    "Hải nhấc cốc rồi đặt lên kệ. Đáy cốc chạm kệ, cửa tủ khép lại.",
    FINISH + " Hải đi ra cửa.",
])
def test_restore_each_required_action_and_entire_terminal_state(incomplete):
    assert checked_preview(incomplete)[-1].text == FINISH


def test_check_ongoing_action_and_stream_matches_saved_preview(monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_STREAM_BLOCKS", "true")
    monkeypatch.setenv("FIRSTFRAME_STRUCTURED_STREAM", "true")
    blocks = checked_preview("Hải nhìn Vy.", "Vy ngừng lau bàn.", stream=True)
    assert [b.text for b in blocks] == [MOTION, LINE, FINISH]


def test_preserve_faithful_staging_and_do_not_copy_negative_directives():
    motion = "Vy vẫn đang lau bàn, mắt nhìn ra sân."
    final = "Hải nhấc cốc rồi đặt lên kệ. Đáy cốc chạm kệ, cửa tủ vẫn mở."
    blocks = checked_preview(final, motion)
    assert [b.text for b in blocks] == [motion, LINE, final]
    limit = "Một câu của Vy. Cắt khi đáy cốc chạm kệ, không thêm lời."
    assert checked_preview("Hải đứng yên.", limit=limit)[-1].text == FINISH.split(",")[0] + "."


def test_new_author_instruction_wins_over_outline():
    revised = "Hải giữ cốc trong tay."
    assert checked_preview(revised, edit=" Bỏ động tác đặt lên kệ.")[-1].text == revised


@pytest.mark.parametrize("bad", [
    "Hải nhấc cốc rồi Vy đặt lên kệ. Đáy cốc chạm kệ, cửa tủ vẫn mở.",
    "Hải nhấc cốc rồi đặt lên kệ. Hải đóng tủ. Đáy cốc chạm kệ, cửa tủ vẫn mở.",
    "Hải nhấc cốc rồi đặt lên kệ. Chưa thấy đáy cốc chạm kệ, cửa tủ vẫn mở.",
])
def test_do_not_accept_conflicting_clauses_with_all_keywords(bad):
    assert checked_preview(bad)[-1].text == FINISH


def test_keep_valid_performance_details_when_no_action_is_missing():
    motion = "Vy vẫn lau bàn, mắt dõi theo Hải."
    assert checked_preview(FINISH, motion)[0].text == motion


def test_must_perform_repeated_action_twice():
    action = "Vy vừa lau bàn vừa dặn Hải thử chuông. Nghe xong Hải gõ chuông rồi gõ chuông."
    limit = "Một câu của Vy. Dừng khi chuông rung lần hai."
    final = checked_preview("Hải gõ chuông. Chuông rung lần hai.", action=action, limit=limit)[-1]
    assert final.text.count("gõ chuông") == 2


def test_keep_qualifier_if_it_does_not_use_still():
    limit = "Một câu của Vy. Dừng khi đáy cốc chạm kệ, cửa tủ mở."
    assert checked_preview("Hải cầm cốc.", limit=limit)[-1].text == FINISH.replace("vẫn ", "")


def test_spoken_cut_has_no_new_action_after_dialogue():
    proposal, provider = scene_inputs(
        "Vy vừa tết dây vừa hỏi Hải có đi không.", "Một câu hỏi của Vy. Dừng trước phản ứng của Hải.",
        "Vy, Hải", "qwen2.5:7b",
    )
    provider.output = SceneWritingResult(scene={"heading": "Trong sân", "blocks": [
        {"kind": "action", "speaker": "", "text": "Vy quay đi."},
        {"kind": "dialogue", "speaker": "Vy", "text": "Hải có đi không?"},
    ]})
    assert [b.text for b in write_scene(proposal, provider).scene.blocks] == [
        "Vy vẫn đang tết dây.", "Hải có đi không?",
    ]


def test_do_not_repeat_state_already_in_final_step():
    action = "Vy vừa lau bàn vừa dặn Hải cất cốc. Nghe xong Hải đặt cốc lên kệ."
    limit = "Một câu của Vy. Dừng khi cốc lên kệ, cửa tủ vẫn mở."
    assert checked_preview("Hải đứng yên.", action=action, limit=limit)[-1].text == (
        "Hải đặt cốc lên kệ, cửa tủ vẫn mở."
    )


def test_skip_ambiguous_edit_or_direction_in_action_plan():
    action = HANDOFF + " Giữ nhịp chậm."
    final = "Hải nhấc cốc, đặt lên kệ, đáy cốc chạm kệ, cửa tủ vẫn mở."
    assert checked_preview(final, action=action)[-1].text == final
