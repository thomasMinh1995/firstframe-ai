"""Names, real speech verbs and the physical facts at a cut."""
import pytest
from test_scene_block_plan import scene_inputs
from test_stream_preview import install

from app.api.schemas.screenplays import SceneWritingResult
from app.application.scene_action_check import ActionCheck
from app.application.scene_block_plan import block_order
from app.application.screenplay_writing import write_scene


@pytest.mark.parametrize("stream", [True, False])
def test_named_speaker_keeps_motion_and_locked_dialogue(monkeypatch, stream):
    action = 'Vy hỏi cần làm gì. Bảo vừa lau bàn vừa đáp đúng câu “Bảo tôi chờ.”'
    limit = "Mỗi người một câu. Kết bằng lời Bảo."
    proposal, provider = scene_inputs(action, limit, "Bảo, Vy", "qwen2.5:7b")
    motion = "Bảo đang lau bàn, mắt nhìn ra sân."
    provider.output = SceneWritingResult(scene={"heading": "Trong sân", "blocks": [
        {"kind": "dialogue", "speaker": "Vy", "text": "Làm gì đây?"},
        {"kind": "action", "speaker": "", "text": motion},
        {"kind": "dialogue", "speaker": "Bảo", "text": "Đi thôi."},
    ]})
    if stream:
        monkeypatch.setenv("FIRSTFRAME_STREAM_BLOCKS", "true")
        monkeypatch.setenv("FIRSTFRAME_STRUCTURED_STREAM", "true")
        install(provider)
    seen = []
    result = write_scene(proposal, provider, offer_preview=lambda ok: seen.append if ok else None)
    assert result.status == "ready" and len(provider.requests) == 1
    assert [b.text for b in result.scene.blocks] == ["Làm gì đây?", motion, "Bảo tôi chờ."]
    if stream:
        assert [e["block"] for e in seen] == [b.model_dump(exclude={"id"}) for b in result.scene.blocks]


@pytest.mark.parametrize("steps,cut,expected", [
    (("Vy thả tay",), "bàn tay Vy rời lan can", "Vy thả tay khỏi lan can."),
    (("Minh Anh siết nút", "thả tay"), "tay Minh Anh rời dây, nút vẫn chặt",
     "Minh Anh siết nút rồi thả tay khỏi dây, nút vẫn chặt."),
    (("Vy đặt chân trái lên bậc thứ hai",), "chân trái chạm bậc, đèn vẫn sáng",
     "Vy đặt chân trái lên bậc thứ hai, đèn vẫn sáng."),
    (("Vy đặt sách xuống kệ đầu tiên",), "sách chạm kệ", "Vy đặt sách xuống kệ đầu tiên."),
    (("Vy thả tay",), "tay Hải rời dây", "Vy thả tay. Tay Hải rời dây."),
    (("Vy giữ dây", "Hải thả tay"), "tay Vy rời dây", "Vy giữ dây. Hải thả tay. Tay Vy rời dây."),
    (("Vy thả tay",), "tay trái Vy rời dây", "Vy thả tay. Tay trái Vy rời dây."),
    (("Vy đặt chân phải lên bậc thứ ba",), "chân trái chạm bậc",
     "Vy đặt chân phải lên bậc thứ ba. Chân trái chạm bậc."),
    (("Vy đặt chân lên bậc thứ ba",), "chân chạm bậc thứ hai",
     "Vy đặt chân lên bậc thứ ba. Chân chạm bậc thứ hai."),
    (("Vy đặt bút lên bàn phím",), "bút chạm bàn", "Vy đặt bút lên bàn phím. Bút chạm bàn."),
])
def test_only_merge_a_proven_cut(steps, cut, expected):
    check = ActionCheck(steps, cut)
    assert check.check("Vy quay đi.") == expected
    assert check.check(expected) == expected


def test_speech_verb_in_action_with_same_name_must_still_be_removed():
    check = ActionCheck(("Bảo vẫn đang lau bàn",), "", ("Bảo", "Vy"))
    assert check.check("Bảo đang lau bàn, bảo Vy ra ngoài.") == "Bảo vẫn đang lau bàn."


def test_short_name_must_not_capture_another_person():
    check = ActionCheck(("Vy Anh buộc dây", "thả tay"), "tay Vy rời dây")
    assert check.check("Thiếu.") == "Vy Anh buộc dây rồi thả tay. Tay Vy rời dây."


def test_punctuation_inside_first_locked_line_separates_turns():
    action = 'Vy hỏi đúng câu “Ai gọi?” Bảo vừa lau bàn vừa đáp là tôi.'
    assert block_order(action, "Mỗi người một câu. Kết ở lời đáp.", ["Vy", "Bảo"]) == ("Vy", "", "Bảo")
