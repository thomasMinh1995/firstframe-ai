import json

import pytest

from app.api.schemas.screenplays import SceneWritingResult
from app.application.ai_provider import StructuredRequest
from app.infrastructure.ollama_provider import OllamaProvider, OllamaProviderConfig


def test_schema_is_opt_in():
    req = StructuredRequest("Write", "{}", SceneWritingResult)
    assert req.output_schema() == SceneWritingResult.model_json_schema()
    from app.application.scene_block_plan import planned_request, with_required_actions

    provider = OllamaProvider(OllamaProviderConfig(model="qwen2.5:7b"))
    ordered = planned_request(req, ("", "Vy"))
    data = [{"block": 1, "actions": ["Vy vẫn đang quét lá"]}]
    ordered = with_required_actions(ordered, data)
    assert json.loads(ordered.input_text)["required_block_actions"] == data
    assert "Vy vẫn đang quét lá" not in ordered.instructions
    for stream in (True, False):
        schema = provider._body(ordered, stream=stream)["format"]
        blocks = schema["properties"]["scene"]["properties"]["blocks"]
        assert blocks["minItems"] == blocks["maxItems"] == 2
        assert [item["properties"]["speaker"]["const"] for item in blocks["prefixItems"]] == ["", "Vy"]
        assert provider._body(req, stream=stream)["format"] == SceneWritingResult.model_json_schema()
    assert "prefixItems" not in json.dumps(SceneWritingResult.model_json_schema())


@pytest.mark.parametrize("name", ["Bảo", "Minh Bảo", "Mời"])
def test_cast_member_can_ask_and_act_after_an_answer(name):
    from app.application.scene_block_plan import block_order, required_actions

    action = f"{name} hỏi mấy giờ. Vy vừa gấp áo vừa đáp là ba giờ. Dứt lời, {name} đóng sách."
    limits = "Mỗi người một câu. Dừng khi sách đóng."
    cast = ["Vy", name]
    order = block_order(action, limits, cast)
    assert order == (name, "", "Vy", "")
    assert required_actions(action, limits, cast, order)[1]["actions"] == [f"{name} đóng sách"]


@pytest.mark.parametrize("who,other", [("Bảo", "Vy"), ("Vy", "Bảo")])
def test_name_does_not_hide_a_real_verb(who, other):
    from app.application.scene_block_plan import block_order, required_actions

    action = f"{who} vừa lau bàn vừa bảo {other} ra ngoài."
    limits = f"{who} nói một câu. Kết bằng lời {who}."
    cast = ["Bảo", "Vy"]
    order = block_order(action, limits, cast)
    assert order == ("", who)
    assert required_actions(action, limits, cast, order) == [
        {"block": 1, "actions": [f"{who} vẫn đang lau bàn"]}
    ]


@pytest.mark.parametrize("action", [
    "Vy và Bảo vừa lau bàn vừa nói chuyện.",
    "Vy vừa lau bàn vừa bảo Bảo đáp lại.",
    "Vy vừa lau bàn vừa định bảo Bảo ra ngoài.",
])
def test_unclear_or_intended_turn_is_not_planned(action):
    from app.application.scene_block_plan import block_order

    assert block_order(action, "Mỗi người một câu. Kết bằng lời Vy.", ["Vy", "Bảo"]) is None


@pytest.mark.parametrize("goal,line,want", [
    ("là không", "Không rồi, Hà.", "Không, Hà."),
    ("là không", "Không rồi!", "Không!"),
    ("là rồi", "Là rồi.", "Rồi."),
    ("là rồi", "Đã rồi.", "Rồi."),
    ("rằng chưa", "Rằng chưa.", "Chưa."),
    ("là không", "Không rồi, nếu mưa.", "Không rồi, nếu mưa."),
    ("là chưa", "Chưa đâu, Hà ạ.", "Chưa đâu, Hà ạ."),
    ("là không", "Không rồi. Nhưng để mai nhé.", "Không rồi. Nhưng để mai nhé."),
    ("đúng câu “Đã rồi.”", "Rồi.", "Đã rồi."),
    ("là rồi", "Xong rồi!", "Xong rồi!"),
    ("là rồi", "Đã rồi à?", "Đã rồi à?"),
])
def test_only_repair_a_bare_reported_reply(goal, line, want):
    from app.application.scene_dialogue_check import DialogueCheck

    check = DialogueCheck("Yên", "đáp", goal, True, False)
    assert check.check(line) == want
    assert check.check(want) == want


@pytest.mark.parametrize("line,want", [
    ("Tàu đến bao giờ?", "Bao giờ tàu đến?"),
    ("Tàu đến bao giờ, anh?", "Tàu đến bao giờ, anh?"),
    ("Tàu rời bến bao giờ?", "Tàu rời bến bao giờ?"),
    ("Khi nào tàu đến?", "Khi nào tàu đến?"),
])
def test_do_not_reorder_an_unrelated_question(line, want):
    from app.application.scene_dialogue_check import DialogueCheck

    check = DialogueCheck("Yên", "hỏi", "bao giờ tàu đến", True, False)
    assert check.check(line) == want
