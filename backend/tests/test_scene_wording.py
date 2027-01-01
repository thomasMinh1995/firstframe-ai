"""V10 checks use only source facts, on both complete and streaming responses."""
import pytest
from test_scene_block_plan import scene_inputs

from app.api.schemas.screenplays import SceneWritingResult
from app.application.scene_action_check import ActionCheck
from app.application.screenplay_writing import write_scene


def exchange(action, keep, texts, *, edit="", stream=False):
    proposal, provider = scene_inputs(action, keep, "Vy, Hải", "qwen2.5:7b")
    proposal.instructions += edit
    provider.output = SceneWritingResult(scene={"heading": "Trong nhà", "blocks": [
        {"kind": "dialogue" if name else "action", "speaker": name, "text": text} for name, text in texts
    ]})
    before = provider.output.model_dump()
    if stream:
        from test_stream_preview import install
        install(provider)
    seen = []
    result = write_scene(proposal, provider, offer_preview=lambda ok: seen.append if ok else None)
    assert before == provider.output.model_dump()
    assert len(provider.requests) == 1 and result.status == "ready"
    if stream:
        assert [e["block"] for e in seen] == [b.model_dump(exclude={"id"}) for b in result.scene.blocks]
    return [b.text for b in result.scene.blocks if b.kind == "dialogue"]


ASK = "Vy hỏi Hải tìm gì. Hải vừa lục túi vừa đáp "
LIMIT = "Mỗi người một câu. Kết bằng lời đáp của Hải."


def test_question_intent_and_locked_answer_in_stream(monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_STREAM_BLOCKS", "true")
    monkeypatch.setenv("FIRSTFRAME_STRUCTURED_STREAM", "true")
    result = exchange(ASK + "đúng câu “Kính của tôi.”", LIMIT, [
        ("Vy", "Em hỏi anh đã tìm gì chưa?"), ("", "Hải vẫn lục túi."), ("Hải", "Kính!"),
    ], stream=True)
    assert result == ["Hải tìm gì?", "Kính của tôi."]


@pytest.mark.parametrize("goal, answer, expected", [
    ("là chưa.", "Chưa, Vy ạ. Đợi chút.", "Chưa, Vy ạ."),
    ("là chưa.", "Rồi.", "Chưa."),
    ("rằng còn hai ngày.", "Còn ba ngày.", "Còn hai ngày."),
    ("rằng còn hai ngày.", "Vẫn còn 2 ngày nữa.", "Vẫn còn 2 ngày nữa."),
    ("rằng chưa biết.", "Chưa biết. Mai sẽ rõ.", "Chưa biết."),
    ("đúng câu “Đợi tôi... nhé!”", "Đợi tôi.", "Đợi tôi... nhé!"),
])
def test_explicit_answer_content(goal, answer, expected):
    result = exchange("Vy hỏi bao giờ xong. Hải vừa vẽ vừa đáp " + goal, LIMIT,
                      [("Vy", "Bao giờ xong?"), ("", "Hải vẫn vẽ."), ("Hải", answer)])
    assert result == ["Bao giờ xong?", expected]


@pytest.mark.parametrize("line, expected", [
    ("Hai.", "Một, hai, ba."), ("Ba... hai... một...", "Ba... hai... một..."), ("1, 2, 3!", "1, 2, 3!"),
])
def test_count_is_not_a_sentence_limit(line, expected):
    assert exchange("Vy vừa gõ bàn vừa đếm thành tiếng đúng ba số.",
                    "Vy nói một lượt. Kết ở lời Vy.", [("", "Vy vẫn gõ bàn."), ("Vy", line)]) == [expected]


def test_do_not_change_a_new_edit_or_free_turn():
    texts = [("Vy", "Hải tìm gì?"), ("", "Hải đang lục túi."), ("Hải", "Tôi chưa biết. Cứ đợi đã.")]
    assert exchange(ASK + "rằng chưa biết.", LIMIT.replace("một câu", "một lượt"), texts)[1] == texts[-1][1]
    assert exchange(ASK + "đúng câu “Kính.”", LIMIT, texts, edit=" Thay lời đáp.")[1] == texts[-1][1]


@pytest.mark.parametrize("goal, line, want", [
    ("đúng câu “Có.” hoặc “Chưa.”", "Chưa.", "Chưa."),
    ("rằng không.", "Có.", "Không."),
    ("rằng còn ba tuần.", "Còn hai ngày.", "Còn hai ngày."),
    ("là còn.", "Còn. Nhưng không dùng được.", "Còn. Nhưng không dùng được."),
    ("là chưa.", "Chưa. Tôi đang làm đây.", "Chưa."),
    ("rằng chưa biết.", "Đợi chút. Tôi chưa biết.", "Đợi chút. Tôi chưa biết."),
])
def test_dialogue_does_not_guess_when_constraint_is_ambiguous(goal, line, want):
    result = exchange("Vy hỏi kết quả thế nào. Hải vừa vẽ vừa đáp " + goal, LIMIT,
                      [("Vy", "Kết quả thế nào?"), ("", "Hải vẫn vẽ."), ("Hải", line)])
    assert result[1] == want


def test_only_fix_a_line_in_its_assigned_slot():
    assert exchange(ASK + "đúng câu “Chìa của tôi.”", LIMIT,
                    [("Vy", "Hải tìm gì?"), ("", "Hải vẫn lục túi."), ("Vy", "Gì thế?")])[-1] == "Gì thế?"


@pytest.mark.parametrize("raw", [
    "Vy đặt sách lên ghế. Vy rời đi.",
    "Vy không đặt sách lên ghế.",
    "Vy đặt sách lên ghế rồi kéo rèm.",
    "Vy đặt sách lên ghế, đèn đã tắt.",
])
def test_equivalence_never_extends_the_cut(raw):
    check = ActionCheck(("Vy đặt sách lên ghế",), "sách nằm trên ghế, đèn vẫn sáng")
    assert check.check(raw) == "Vy đặt sách lên ghế, đèn vẫn sáng."


@pytest.mark.parametrize("step, stop, expected", [
    ("Hải nhấc tay phải", "tay phải rời bàn", "Hải nhấc tay phải khỏi bàn."),
    ("Vy gấp đôi bản vẽ", "bản vẽ gấp đôi", "Vy gấp đôi bản vẽ."),
    ("Hải bẻ đôi thỏi sáp", "thỏi sáp gãy đôi", "Hải bẻ đôi thỏi sáp."),
    ("Vy gấp đôi thư rồi đặt dưới quyển sách", "lá thư nằm dưới sách", "Vy gấp đôi thư rồi đặt dưới quyển sách."),
    ("Vy đặt bút xuống kệ", "đầu bút chạm kệ", "Vy đặt bút xuống kệ. Đầu bút chạm kệ."),
])
def test_motion_and_cut_can_share_one_clause(step, stop, expected):
    assert ActionCheck(tuple(step.split(" rồi ")), stop).check("Thiếu động tác.") == expected


def test_keep_an_uninterrupted_gesture_but_not_an_ended_one():
    check = ActionCheck(("Hải vẫn đang xoay vòng tay",), "")
    detail = "Hải xoay vòng tay, mắt dõi theo Vy."
    assert check.check(detail) == detail
    assert check.check("Hải xoay vòng tay xong.") == "Hải vẫn đang xoay vòng tay."


def test_count_preserves_explicit_countdown_direction():
    assert exchange("Vy vừa gõ bàn vừa đếm thành tiếng đúng ba số.",
                    "Vy nói một lượt. Đếm ngược. Kết ở lời Vy.",
                    [("", "Vy vẫn gõ bàn."), ("Vy", "Ba.")]) == ["Ba, hai, một."]


def test_keep_an_explicitly_requested_modifier_on_the_action():
    check = ActionCheck(("Vy nhẹ nhàng đặt bút lên bàn",), "bút nằm trên bàn")
    assert check.check("Vy đặt bút lên bàn.") == "Vy nhẹ nhàng đặt bút lên bàn."


def test_alternate_wording_does_not_override_an_explicit_stop():
    check = ActionCheck(("Vy đặt bút lên bàn",), "bút nằm trên bàn, nắp vẫn mở")
    assert check.check("Vy khẽ đặt bút lên bàn. Nắp vẫn mở.") == "Vy khẽ đặt bút lên bàn. Nắp vẫn mở."
