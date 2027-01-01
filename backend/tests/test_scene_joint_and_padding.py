import unicodedata

import pytest
from test_draft_runs import drafting  # noqa: F401
from test_outline_attempt_anchors import GOOD, IDEA, LOCK, SECOND, SHARED, WORK, run_outline
from test_projects import project_client  # noqa: F401
from test_staging_scene_evidence import scene, source

from app.application.outline_cuts import outline_cut_problem
from app.application.scene_development import performance_details, timed_beats


def problem(text, rule=SECOND, target=2):
    return outline_cut_problem(source(IDEA, LOCK, rule), [scene(GOOD), scene(WORK + " " + text)], target=target)


@pytest.mark.parametrize("obj", ["chiếc va-li", "vali", "quai túi", "thân ba lô", "mép vải"])
def test_wrong_trial_object_is_not_fixed_by_stating_a_successful_result(obj):
    line = f"Lan giữ quai túi. Lan và ông Hải cùng kéo thử {obj}. Khóa trượt qua chỗ mắc."
    assert "con trượt" in (problem(unicodedata.normalize("NFD", line)) or "")
    assert not problem(line, target=1)
    assert not problem(line, rule="Cảnh hai là ba giúp gỡ.")


@pytest.mark.parametrize("line", [
    "Lan giữ lấy quai va-li. Ông Hải cùng Lan kéo thử con trượt của va-li.",
    "Lan kéo chiếc túi lại gần. " + SHARED,
    "Lan nói “Đừng kéo thử chiếc túi”. " + SHARED,
    "Lan không kéo thử va-li. " + SHARED,
    SHARED,
])
def test_allow_support_and_unrelated_movement(line):
    assert not problem(line)


def test_only_repair_second_scene(drafting, monkeypatch):  # noqa: F811
    import test_outline_attempt_anchors as fixture

    monkeypatch.setattr(fixture, "PUSH", "Hai cha con kéo thử chiếc va-li. Khóa trượt qua chỗ mắc.")
    first, retry, review = run_outline(drafting, monkeypatch, GOOD, GOOD, bad_second=True)[0]
    assert first["attempt_order"][1]["joint_test"] == SHARED
    assert [t["scene"] for t in retry["repair_targets"]] == [2]
    assert review["scenes"][0]["action"] == GOOD
    assert SHARED in review["scenes"][1]["action"]


def details(lines, cast=("Lan",)):
    beats = [{"before_cast": cast, "action": "Lan giữ mép vải.", "reaction_slots": 4} for _ in lines]
    data = {"approved_beats": beats, "entry_state": "Lan giữ mép vải trên bàn.", "allowed_cast": cast}
    return [v.strip() for v in performance_details(data, lines, [])]


def test_decline_repeated_head_tilt_with_added_gaze():
    assert details(["Lan nghiêng đầu.", "Lan nghiêng đầu nhìn mép vải. Lan xoay cổ tay."]) == [
        "Lan nghiêng đầu.", "Lan xoay cổ tay."]


def test_preserve_different_actors():
    assert details(["Lan nghiêng đầu.", "An nghiêng đầu nhìn mép vải."], ("Lan", "An")) == [
        "Lan nghiêng đầu.", "An nghiêng đầu nhìn mép vải."]


def test_solo_preparation_leaves_room_for_the_attempt_and_result():
    actions = ["Lan giữ mép vải.", "Lan kéo đầu khóa.", "Khóa mắc vào vải.", "Lan dừng tay."]
    beats = timed_beats(actions, ["Lan"], 75, True, False, "")
    assert beats[1]["reaction_slots"] == 2
    assert beats[2]["reaction_slots"] == 0
    line = "Lan mím môi. Lan nghiêng đầu nhìn mép vải. Lan xoay cổ tay. Lan nhíu mày."
    data = {"approved_beats": beats, "entry_state": "", "allowed_cast": ["Lan"]}
    assert performance_details(data, ["", line, "", ""], [])[1].strip() == (
        "Lan mím môi. Lan nghiêng đầu nhìn mép vải.")
    assert [beat["action"] for beat in beats] == actions


def test_no_double_tilt_within_one_preparation():
    assert details(["Lan nghiêng đầu nhìn mép vải. Lan nghiêng đầu."]) == ["Lan nghiêng đầu nhìn mép vải."]
