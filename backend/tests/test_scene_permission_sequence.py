"""Validate speech, consent, and completed actions independently before writing."""
import pytest

from app.application.outline_cuts import outline_cut_problem
from app.application.screenplay_composition import SceneSourceConflict
from test_dialogue_before_action import CUT, LAST, ORDER, QUESTION, SOUND, check, setup_scene
from test_performed_action_handoff import CUT as TRIAL_CUT, FINAL, HERE, TRIAL, WHO
from test_scene_dialogue_timing import deliver, spoken
from test_staging_scene_evidence import ASK, NOD, RULE, scene, source


@pytest.mark.parametrize("lead", [
    "Lan nói:", "Lan hỏi,", "Lan nhìn lên ông Hải và nói,", "Lan nhìn ông Hải rồi hỏi:",
    "Lan quay sang bố và nói", "Lan ngước nhìn ông Hải rồi khẽ hỏi,",
])
@pytest.mark.parametrize("ask", [
    "Bố cho con thu tiếng đàn nhé.", "bố cho phép con ghi âm tiếng đàn được không?",
])
def test_direct_request_before_consent(lead, ask):
    assert not check(f"{lead} {ask}")
    assert check(f"{lead} {ask} {NOD}")
    assert check(f"{lead} {ask}", ORDER.replace(NOD, ""))


@pytest.mark.parametrize("line", [
    "Lan chưa nói, bố cho con thu tiếng đàn nhé.", "Lan muốn hỏi, bố cho con thu tiếng đàn nhé.",
    "Lan định nói, bố cho con thu tiếng đàn nhé.", "Lan quay sang mẹ và hỏi, bố cho con thu nhé.",
    "Ông Hải nói, bố cho con thu nhé.", "Lan nhìn ông Hải và ông Hải nói, bố cho con thu nhé.",
    "Lan nói, mẹ cho con thu nhé.", "Lan nói, bố cho con nghe đàn nhé.",
    "Lan nói, bố đã cho con thu nhé.", "Lan nhìn ông Hải và nói, bố chưa cho con thu nhé.",
    "Lan nói, bố cho con thu hôm qua rồi.", "Lan nói, bố cho con thu âm nhạc không phải tiếng đàn.",
    "Lan nói, bố cho con thôi thu nhé.", "Lan nói, bố cho con thu nhé rồi gật đầu.",
    "Lan không hỏi: Bố cho con thu tiếng đàn nhé.", "Lan hỏi, bố cho con thu xong chưa?",
])
def test_wrong_speaker_work_or_uncertain_request_never_substitutes_for_permission(line):
    assert "Cảnh 1" in (check(line) or "")
    assert not check(line, target=2)


@pytest.mark.parametrize("intro,gesture", [
    ("Lan hỏi,", ""), ("Lan nói:", ""),
    ("Lan nhìn lên bà Tâm và nói,", "Lan nhìn lên bà Tâm."),
    ("Lan quay sang mẹ rồi khẽ hỏi,", "Lan quay sang mẹ."),
])
def test_approved_request_remains_one_turn_with_same_gesture_and_no_invented_answer(intro, gesture):
    p, _ = setup_scene(f"{intro} mẹ cho con mượn khung nhé.", limit="")
    blocks, _, _ = deliver(p, [(1, "Bà Tâm", "Được.")], [""] * 3)
    assert spoken(blocks) == [("Lan", "Mẹ cho con mượn khung nhé.")]
    if gesture:
        assert blocks[1].text == gesture
    assert blocks[-1].text == CUT


def test_a_request_cannot_overrule_silence():
    p, _ = setup_scene("Lan hỏi, mẹ cho con mượn khung nhé.", limit="Cảnh hai không có lời thoại.")
    with pytest.raises(SceneSourceConflict):
        deliver(p, [], [])


@pytest.mark.parametrize("contact", [
    "Lan chạm ngón tay vào nút ghi âm.", "Lan ấn ngón tay trỏ vào nút thu âm.",
    "Lan chạm ngón tay cái lên nút ghi âm.", "Lan bấm nút thu âm.",
])
def test_touching_record_is_the_start_not_an_extra_attempt(contact):
    assert not check(QUESTION, f"{NOD} {contact} {SOUND} {LAST}")
    assert check(QUESTION, f"{contact} {NOD} {SOUND} {LAST}")
    assert check(QUESTION, f"{NOD} {contact} Lan bắt đầu thu. {SOUND} {LAST}")
    assert check(f"{QUESTION} {contact}", target=1)
    assert not check(f"{QUESTION} {contact}", target=2)


@pytest.mark.parametrize("contact", [
    "Lan đưa ngón tay tới gần nút ghi âm.", "Lan sắp chạm ngón tay vào nút ghi âm.",
    "Lan chạm ngón tay vào màn hình.", "Lan không chạm ngón tay lên nút thu âm.",
    "Lan chờ bố chạm ngón tay vào nút thu âm.", "Lan chạm ngón tay vào nút dừng thu.",
])
def test_no_inference_from_an_unperformed_press(contact):
    assert check(QUESTION, f"{NOD} {contact} {SOUND} {LAST}")


PLACED = "Lan đặt hộp nhạc đã mở xuống bàn, chưa bật nhạc."
LOCATION = source("Lan chuẩn bị hộp nhạc.", "Cảnh một kết khi " + PLACED)


@pytest.mark.parametrize("prior", [
    "Lan lấy chiếc hộp nhạc từ túi vải ra đặt lên mặt bàn.",
    "Lan nhấc hộp nhạc rồi đặt nó xuống bàn.",
    "Lan cầm chiếc hộp nhạc và đặt xuống bàn.",
    "Lan rút hộp nhạc ra rồi đặt lên bàn.",
    "Lan đặt hộp nhạc lên mặt bàn.",
])
def test_the_same_placement_cannot_precede_the_cut_even_with_an_implicit_object(prior):
    rows = [scene(f"{prior} Lan xoay nắp. {PLACED}")]
    assert "Cảnh 1" in (outline_cut_problem(LOCATION, rows) or "")


@pytest.mark.parametrize("before", [
    "Lan lấy hộp nhạc từ giỏ ra.", "Lan định lấy hộp nhạc ra đặt lên bàn.",
    "Lan chưa lấy hộp nhạc ra đặt lên bàn.", "Ông Hải lấy hộp nhạc ra đặt lên bàn.",
    "Lan lấy hộp nhạc ra đặt lên tủ.", "Lan lấy hộp gỗ ra đặt lên bàn.",
    "Lan lấy hộp nhạc rồi đặt nắp xuống bàn.", "Lan lấy hộp nhạc và nhờ bố đặt lên bàn.",
    "Lan nói: Lấy hộp nhạc ra đặt lên bàn.", "Lan lấy hộp nhạc ra đặt cạnh bàn.",
    "Lan lấy hộp nhạc từ tủ rồi đặt nó lên bàn khác.",
])
def test_a_different_placement_or_a_preparatory_motion_does_not_end_the_scene(before):
    assert not outline_cut_problem(LOCATION, [scene(f"{before} {PLACED}")])


def test_an_authentic_request_never_masks_a_repeated_cut():
    ctx = source(ASK, "Đúng hai cảnh.", "Cảnh một kết khi " + PLACED, RULE)
    first = "Lan nhìn lên ông Hải và nói, bố cho con thu tiếng đàn nhé."
    later = scene(ORDER)
    rows = [scene(f"{first} Lan lấy hộp nhạc ra đặt lên mặt bàn. {PLACED}"), later]
    assert "một lần" in (outline_cut_problem(ctx, rows, target=1) or "")
    assert not outline_cut_problem(ctx, rows, target=2)
    assert not outline_cut_problem(ctx, [scene(f"{first} {PLACED}"), later])


def test_retry_points_to_the_premature_obstacle_instead_of_the_valid_cut():
    trial, obstacle = "Bà Ngọc thử dịch hộp.", "Cành cây che trước kệ."
    ctx = source(TRIAL, TRIAL_CUT)
    wrong = scene(f"{HERE} {obstacle} {trial} {FINAL}", WHO)
    message = outline_cut_problem(ctx, [wrong])
    assert "câu 2" in message and obstacle in message and "câu 3" in message
    assert not outline_cut_problem(ctx, [scene(f"{HERE} {trial} {obstacle} {FINAL}", WHO)])


@pytest.mark.parametrize("attempt", [
    "Lan muốn nói, mẹ cho con mượn khung nhé.", "Lan nhờ bà Tâm nói, mẹ cho con mượn khung nhé.",
    "Lan nhìn bà Mai rồi nói, mẹ cho con mượn khung nhé.",
])
def test_unsaid_or_unattributed_lines_remain_unvoiced(attempt):
    p, _ = setup_scene(attempt, limit="")
    blocks, _, _ = deliver(p, [], [""] * 3)
    assert not spoken(blocks)
    assert blocks[1].text == attempt


@pytest.mark.parametrize("line", [
    "Lan nói, bố cho con thu tiền nhé.", "Lan nói, bố cho con thu xong nhé.",
    "Lan nói, bố cho con thu rồi nhé.", "Lan nói, bố cho con thu từ hôm qua nhé.",
    "Lan nói, bố cho con thu dọn bàn nhé.", "Lan nói, bố cho con thu lại tiền nhé.",
    "Lan đề nghị bố cho thu tiền.", "Lan xin bố cho con thu dọn bàn.",
    "Lan ngồi xuống. Cô nhìn ông Hải và cất lời nhờ ông cho thu tiền.",
    "Lan khẽ nhờ bố cho con ghi âm tiếng gió.",
    "Lan xin phép bố cho thu.",
])
def test_same_verb_in_a_different_task_or_finished_work_is_not_a_request(line):
    assert "Cảnh 1" in (check(line) or "")
