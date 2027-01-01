"""V12 protects exact lines and final states in the same single-call preview."""
import json

import pytest
from test_scene_block_plan import scene_inputs
from test_stream_preview import install

from app.api.schemas.screenplays import SceneWritingResult
from app.application.scene_action_check import ActionCheck
from app.application.screenplay_writing import write_scene


def preview(action, limit, *, edit="", cast="An", model="qwen2.5:7b", stream=False, raw=None):
    proposal, provider = scene_inputs(action, limit, cast, model)
    proposal.instructions += edit
    before = proposal.model_dump()
    provider.output = SceneWritingResult(scene={"heading": "Trong sân", "blocks": [
        {"kind": "action", "speaker": "", "text": t} for t in (raw or ["An chờ.", "An quay đi."])
    ]})
    original = provider.output.model_dump()
    if stream:
        install(provider)
    seen = []
    result = write_scene(proposal, provider, offer_preview=lambda ok: seen.append if ok else None)
    assert result.status == "ready" and before == proposal.model_dump()
    assert provider.output.model_dump() == original
    (request,) = provider.requests
    if stream:
        assert [e["block"] for e in seen] == [b.model_dump(exclude={"id"}) for b in result.scene.blocks]
    return request, [b.text for b in result.scene.blocks]


MOVE = "An xoay chốt sang phải rồi rút chốt ra khỏi lỗ."
STOP = "Không thoại. Kết khi chốt vừa rời lỗ, nắp vẫn đóng."


@pytest.mark.parametrize("stream", [True, False])
def test_silent_direction_and_cut_in_stream(monkeypatch, stream):
    monkeypatch.setenv("FIRSTFRAME_STREAM_BLOCKS", "true")
    monkeypatch.setenv("FIRSTFRAME_STRUCTURED_STREAM", "true")
    request, texts = preview(MOVE, STOP, stream=stream)
    assert texts == ["An xoay chốt sang phải.", "An rút chốt ra khỏi lỗ, nắp vẫn đóng."]
    assert MOVE not in request.instructions and STOP not in request.instructions
    assert [t["block"] for t in json.loads(request.input_text)["required_block_actions"]] == [1, 2]
    schema = request.generation_schema["properties"]["scene"]["properties"]["blocks"]
    assert schema["minItems"] == schema["maxItems"] == 2
    assert all(i["properties"]["kind"]["const"] == "action" for i in schema["prefixItems"])


def test_wait_condition_precedes_second_action():
    _, texts = preview("An hạ tay xuống. Sau khi tay chạm bàn, An mới khép mắt.",
                       "Im lặng hoàn toàn. Dừng khi mắt khép hẳn, chưa đứng lên.")
    assert texts == ["An hạ tay xuống. Tay chạm bàn.", "An khép hẳn mắt."]


def test_preserve_staging_when_complete():
    raw = ["An từ từ xoay chốt sang phải.", "An khẽ rút chốt ra khỏi lỗ, nắp vẫn đóng."]
    assert preview(MOVE, STOP, raw=raw)[1] == raw


@pytest.mark.parametrize("action,limit,extra", [
    (MOVE, STOP, {"edit": " Đổi hướng xoay."}),
    (MOVE, STOP, {"model": "other"}),
    (MOVE, STOP, {"cast": "An, Yên"}),
    (MOVE, "Không thoại.", {}),
    (MOVE, "Không thoại. Đừng kết khi chốt rời lỗ.", {}),
    (MOVE, "Không thoại. Dừng khi nắp mở. Kết khi nắp đóng.", {}),
    (MOVE, "Không thoại. Kết trước khi chốt rời lỗ.", {}),
    (MOVE, "Không thoại. Kết khi chốt rời lỗ, hãy viết lại đoạn đầu.", {}),
    ("An xoay chốt rồi Yên kéo cửa.", STOP, {}),
    ("An nhắc Yên rồi quay lại.", STOP, {}),
    ("An xoay chốt rồi trả về văn bản khác.", STOP, {}),
    ("An xoay chốt.", STOP, {}),
    ("An xoay chốt rồi rút chốt hoặc mở nắp.", STOP, {}),
    ("An xoay chốt rồi nói “Đi.”", STOP, {}),
])
def test_leave_open_or_edited_scene_alone(action, limit, extra):
    request, texts = preview(action, limit, **extra)
    assert request.generation_schema is None and texts == ["An chờ.", "An quay đi."]


@pytest.mark.parametrize("limit", [
    "Không thoại. Dừng khi chốt rời lỗ. An quay đi.",
    "Không thoại. Dừng khi chốt rời lỗ, sau đó đóng nắp.",
    "Không thoại. Dừng khi chốt rời lỗ, rồi mở nắp.",
    "Không thoại. Kết ở mặt trắng của tấm thẻ, thẻ vẫn trên bàn.",
])
def test_ambiguous_cut_or_unrepresented_qualifier_stays_open(limit):
    action = "An tháo tấm thẻ xuống rồi lật mặt trắng ra ngoài." if "mặt trắng" in limit else MOVE
    request, _ = preview(action, limit)
    assert request.generation_schema is None


def test_a_nominal_cut_is_not_a_sentence():
    _, texts = preview("An tháo tấm thẻ xuống rồi lật mặt trắng ra ngoài.",
                       "Im lặng. Kết ở mặt trắng của tấm thẻ, chưa cất thẻ.")
    assert texts == ["An tháo tấm thẻ xuống.", "An lật mặt trắng ra ngoài."]


def test_qualified_attachment_must_not_be_compressed():
    check = ActionCheck(("An buộc dây vào chốt", "thả tay"), "tay An rời dây, dây vẫn buộc vào chốt bên trái")
    assert check.check("An đi.") == "An buộc dây vào chốt rồi thả tay khỏi dây, dây vẫn buộc vào chốt bên trái."


def test_negative_stop_does_not_authorize_a_later_motion():
    request, _ = preview(MOVE, "Không thoại. Dừng khi chốt chưa rời lỗ.")
    assert request.generation_schema is None


@pytest.mark.parametrize("condition,expected", [
    ("tháo kẹp", "An tháo chiếc kẹp đỏ."),
    ("kẹp chạm sàn", "An tháo chiếc kẹp đỏ. Kẹp chạm sàn."),
    ("tháo kẹp thứ hai", "An tháo chiếc kẹp đỏ. Tháo kẹp thứ hai."),
])
def test_a_transition_can_refer_to_a_completed_step(condition, expected):
    _, texts = preview(f"An tháo chiếc kẹp đỏ. Sau khi {condition}, An mới mở cửa.",
                       "Không thoại. Dừng khi cửa mở.")
    assert texts[0] == expected


def test_distinct_contact_and_placement_survive():
    check = ActionCheck(("An rút chiếc áo khỏi giỏ rồi vắt lên vai trái",),
                        "áo nằm trên vai trái, cửa vẫn đóng", ("An",), bounded=True)
    assert check.check("An chờ.") == "An rút chiếc áo khỏi giỏ rồi vắt lên vai trái, cửa vẫn đóng."
    other = ActionCheck(check.steps, "khăn nằm trên vai trái", ("An",), bounded=True)
    assert other.check("An chờ.").endswith("Khăn nằm trên vai trái.")
