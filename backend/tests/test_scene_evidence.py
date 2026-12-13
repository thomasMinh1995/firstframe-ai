from types import SimpleNamespace

import pytest

from app.application.outline_cuts import outline_cut_problem
from app.application.scene_suggestions import OutlineCutReview


def check(rule, *actions, target=None):
    context = SimpleNamespace(idea=rule, constraints=[], clarifications=[])
    scenes = [SimpleNamespace(action=a, characters="Mai, Nam", goal="") for a in actions]
    return outline_cut_problem(context, scenes, target=target)


PAIR = "Cảnh hai, Mai chuyển hộp ra sân rồi kéo xe vào."
VALID = "Mai dời hộp. Mai kéo xe."


@pytest.mark.parametrize("action", [
    "Nam chuyển hộp. Mai kéo xe.", "Mai kéo xe. Mai chuyển hộp.",
    "Mai chuyển hộp. Mai kéo xe. Mai kéo xe.", "Mai chưa chuyển hộp. Mai kéo xe.",
    "Mai nói: “Mai chuyển hộp.” Mai kéo xe.",
])
def test_order_and_actor(action):
    assert "Cảnh 2" in check(PAIR, "Nam nhìn.", action)


def test_early_even_when_editing_previous_scene():
    issue = check(PAIR, "Mai kéo xe.", VALID, target=1)
    assert "Cảnh 1" in issue and "Mai kéo xe" in issue and PAIR in issue
    assert not check(PAIR, "Mai chuẩn bị kéo xe.", VALID)
    assert not check(PAIR, "Nam kéo xe.", "Mai chuyển hộp rồi kéo xe.")


def test_after_and_cut():
    rule = "Cảnh một chỉ mở cửa sau khi Nam đồng ý. Cảnh kết khi Mai bước ra."
    end = "Mai bước ra."
    for text in ["Nam đồng ý.", "Mai mở cửa. Nam đồng ý.", "Mai đồng ý. Mai mở cửa."]:
        assert "Cảnh 1" in check(rule, text + " " + end)
    assert not check(rule, "Nam gật đầu. Mai mở cửa. " + end)


def test_stop_needs_motion_by_same_actor():
    end = "Mai dừng dịch tấm bảng."
    rule = "Cảnh một kết khi " + end
    assert check(rule, "Nam dịch bảng. " + end)
    assert check(rule, "Mai dịch bàn. " + end)
    assert not check(rule, "Mai đẩy bảng. " + end)


def test_partial_evidence_is_not_a_sentence():
    rule = "Cảnh một kết khi Mai đặt hoa."
    scene = SimpleNamespace(action="Mai chưa đặt hoa.", characters="Mai", goal="")
    review = OutlineCutReview(scene=1, requirement=rule, evidence="đặt hoa", problem="Sớm")
    assert not review.grounded_problem([scene], {"1": [rule]})


def test_transition_cannot_complete_next_action():
    ctx = SimpleNamespace(idea=PAIR, constraints=[], clarifications=[])
    scenes = [SimpleNamespace(action="Mai nhìn.", id="a"), SimpleNamespace(action=VALID, id="b")]
    assert "nhịp nối" in outline_cut_problem(ctx, scenes, transitions={"a": "Mai kéo xe."})
    assert not outline_cut_problem(ctx, scenes, transitions={"a": "Mai định kéo xe."})


def test_explicit_negative_and_joined_actions():
    rule = "Cảnh một kết khi Mai dừng dịch bảng."
    assert check(rule, "Mai chưa dịch bảng. Mai dừng dịch bảng.")
    assert not check(PAIR, "Mai nhìn.", "Mai chuyển hộp, rồi kéo xe.")


def test_prerequisite_is_a_performed_event():
    rule = "Cảnh một chỉ mở cửa sau khi Nam đồng ý."
    assert check(rule, "Nam chưa đồng ý. Mai mở cửa.")
    assert not check(rule, "Nam đồng ý. Mai mở cửa.")
    assert not check(rule, "Nam đồng ý. Mai mở cửa. Mai mở cửa.")
    once = rule.replace("mở cửa", "mở cửa một lần")
    assert check(once, "Nam đồng ý. Mai mở cửa. Mai mở cửa.")
    assert not check(once, "Nam đồng ý. Mai mở cửa.")


def test_goal_is_not_evidence_of_a_performed_event():
    rule = "Cảnh một kết khi Mai đặt hoa."
    scene = SimpleNamespace(action="Mai đặt hoa.", characters="Mai", goal="Mai rời phòng.")
    review = OutlineCutReview(scene=1, requirement=rule, evidence=scene.goal, problem="Sau mốc.")
    assert not review.grounded_problem([scene], {"1": [rule]})
