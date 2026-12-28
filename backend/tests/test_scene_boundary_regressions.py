import pytest
from test_motion_at_cut import READY, RULE, single
from test_motion_before_contact import CUT, EFFECT, MOVE, NOTICE
from test_staging_scene_evidence import scene
from test_stopped_slider import CUT as HAND_CUT
from test_stopped_slider import FIRST, IDEA, LOCK, SECOND, STUCK

from app.application.outline_cuts import outline_cut_problem
from app.application.scene_evidence import dependency_problem
from app.application.scene_suggestions import align_generated_hand_stop


@pytest.mark.parametrize("lead,ok", [
    ("Lan nhìn bàn tay đang giữ chặt dây của ba.", True),
    ("Lan thấy ngón tay vẫn nắm dây của ông Hải.", True),
    ("Lan nhìn sang bàn tay đang giữ ngón tay trên dây hộp của ba.", True),
    ("Lan nhìn sang bàn tay đang giữ ngón tay trên dây đèn của ba.", False),
    ("Lan thấy bàn tay giữ nút của ba.", False),
    ("Lan thấy tay giữ dây của Tú.", False),
    ("Lan định nhìn tay giữ dây của ba.", False),
    ("Lan nhìn tay Tú giữ dây của ba.", False),
    ("Lan thấy tay cầm dây rồi nhìn ảnh của ba.", False),
    ("Lan dời đèn. Lan nhìn bàn tay đang giữ dây của ba.", False),
])
def test_observed_grip(lead, ok):
    rules = {"1": [CUT], "2": [NOTICE + ".", EFFECT]}
    row = scene(lead + " " + MOVE, "Lan, Ông Hải, Tú")
    assert (dependency_problem([scene("Ông Hải chờ."), row], rules, target=2) is None) == ok


@pytest.mark.parametrize("ending,ok", [
    ("", False), ("Bình nước ở trước mẹ.", False), ("An nói “Đặt bình nước trước mẹ.”", False),
    ("Bà Nhàn đặt bình nước trước mẹ.", False), (READY, True),
])
def test_divided_portion_still_needs_a_placement(ending, ok):
    steps = []
    text = "An chia nước vào hai bình và đưa một phần về phía mẹ. " + ending
    problem = outline_cut_problem(RULE, [single(text)], decisions=steps)
    assert steps and (steps[-1].verdict == "PASS") == ok
    assert bool(problem) != ok



@pytest.mark.parametrize("pause,retry,remove", [
    (HAND_CUT, True, True), ("Lan dừng tay trong chán nản.", True, True),
    (HAND_CUT, False, False), ("Lan dừng tay rồi ngồi xuống.", True, False),
    ("Hà dừng tay.", True, False), ("Lan nói “Dừng tay.”", True, False),
])
def test_isolated_premature_cut_only_after_retry(pause, retry, remove):
    text = f"{FIRST} {pause} {SECOND} {STUCK} {HAND_CUT}"
    row = scene(text, "Lan")
    align_generated_hand_stop(row, [LOCK.split("khi ")[1][:-1]], [IDEA], retry=retry)
    assert row.action == (text.replace(pause + " ", "", 1) if remove else text)


@pytest.mark.parametrize("second,ok", [("đầu khóa", True), ("quai túi", False), ("thanh trượt", False)])
def test_named_grip_and_jam_on_both_attempts(second, ok):
    action = ("Lan cầm đầu khóa và kéo lần thứ nhất. Đầu khóa mắc vào vải. Lan dừng tay. "
              f"Lan cầm {second} và kéo lần thứ hai. {second.capitalize()} vẫn mắc vào vải. Lan dừng tay.")
    row = scene(action, "Lan")
    align_generated_hand_stop(row, [LOCK.split("khi ")[1][:-1]], [IDEA], retry=True)
    assert (row.action.count("dừng tay") == 1) == ok


@pytest.mark.parametrize("lead,mode", [("An", "performed"), ("An định", "intention"), ("An không", "negative")])
def test_compound_move_keeps_its_actor_and_mode(lead, mode):
    from app.application.scene_observations import collect

    text = lead + " dịch chuyển bình nước về phía mẹ."
    move, = collect(text, 1, ("an", "mẹ"), "action", None)
    assert move.actors == ("an",) and move.mode == mode and move.item == "bình nước"
    assert text[move.offset:].startswith("dịch chuyển")


@pytest.mark.parametrize("second,bad", [
    ("An rót tiếp vào bình trống thứ hai.", True),
    ("An định rót tiếp vào bình trống thứ hai.", False),
    ("An rót tiếp vào bình trống thứ nhất.", False),
    ("An kể “An rót tiếp vào bình trống thứ hai.”", False),
    ("An rót tiếp vào bình thứ hai.", False),
])
def test_a_source_and_two_distinct_empty_destinations(second, bad):
    from app.application.scene_evidence import extra_container

    lines = ["An rót nước từ bình lớn vào bình trống thứ nhất.", second]
    assert bool(extra_container("dùng hai bình có sẵn.", lines)) == bad


def test_placement_without_required_destination_is_not_a_missing_action():
    steps = []
    text = "An dịch chuyển bình nước về phía mẹ và đặt bình nước xuống bàn."
    assert outline_cut_problem(RULE, [single(text)], decisions=steps)
    assert steps[-1].reason == "recipient" and "đặt bình nước" in steps[-1].evidence
