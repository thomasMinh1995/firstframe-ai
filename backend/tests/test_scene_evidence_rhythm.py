"""Public counterexamples for the scene, review and writing boundaries."""
import pytest
from test_attempt_obstacle_repair import ENTRY, MOVE, RESULT, repair
from test_critic_optional_advice import LINE, critic
from test_dialogue_before_action import BEGIN, FIRST, NOD, QUESTION, SOUND, setup_scene
from test_scene_joint_and_padding import details
from test_staging_scene_evidence import ASK, PREP, RULE, scene, source

from app.application.outline_cuts import outline_cut_problem
from app.application.outline_repair import retry_input
from app.application.review_failure import ReviewEvidenceError


@pytest.mark.parametrize("name,ok", [("Ông Hải", True), ("Lan", False), ("Ông Hải chưa", False)])
def test_deliberate_signal_after_music(name, ok):
    end = "Lan bấm dừng theo dấu tay của ông."
    ctx = source(ASK, PREP, RULE + " Ông đánh đàn một lần. Cảnh kết khi " + end)
    cue = f"{name} khẽ đặt ngón tay lên mặt đàn để ra hiệu dừng."
    second = scene(f"{NOD} {BEGIN} {SOUND} {cue} {end}")
    assert (not outline_cut_problem(ctx, [scene(QUESTION + " " + FIRST), second])) == ok


@pytest.mark.parametrize("reply,ok", [
    ("Bà Tâm gật đầu và đáp, Được rồi, con hô đi.", True),
    ("Bà Tâm gật đầu.", False),
    ("Bà Tâm đáp, Không, con hô đi.", False),
])
def test_spoken_count_before_lift(reply, ok):
    _, outline = setup_scene("Lan nhìn bà Tâm và nói, Mẹ giúp con nhấc khung nhé.", reply,
                             "Lan đếm đến ba.", "Hai người nhấc khung đan.")
    assert (not outline_cut_problem(outline.source.context, outline.scenes)) == ok


def test_stability_with_a_plant_name():
    cut = "Chậu hoa đã đứng vững trong phòng và hai người buông tay."
    ctx = source("Hai người chuyển chậu hoa.", "Dừng khi " + cut)
    work = "Hai người nhấc chậu hoa. Hai người đặt chậu xuống sàn. "
    assert not outline_cut_problem(ctx, [scene(work + cut)])
    assert outline_cut_problem(ctx, [scene(work + cut.replace("đã", "chưa"))])


def test_repair_replaces_bad_order_instead_of_adding_a_second_attempt():
    _, target, message = repair(ENTRY, RESULT, MOVE)
    data = {"repair_targets": [target], "handoff_feedback": message}
    retry = retry_input(data, [])
    assert "viết lại" in retry["handoff_feedback"].lower()
    assert "không chèn" in retry["handoff_feedback"].lower()
    assert data["handoff_feedback"] == message


def test_distinct_parts_of_a_prop_are_not_interchangeable():
    from app.application.scene_development import gesture_key

    assert gesture_key("Lan quan sát vải.", ["Lan"], {}) != gesture_key("Lan quan sát mép vải.", ["Lan"], {})


def test_leave_room_for_approved_action():
    lead = "Lan nghiêng đầu. Lan hạ thấp vai. Lan khom lưng."
    assert details([lead]) == ["Lan nghiêng đầu. Lan hạ thấp vai."]


@pytest.mark.parametrize("key", ["section-1", "section-0"])
def test_address_uncertainty_is_bound_to_the_actual_spoken_line(key):
    def edit(review, checks):
        review["observation"] = f"Trong thẻ {key}, chưa rõ cách xưng hô theo quy định gọi cha là “ba”."
        checks[1].update(draft_quote={"card_id": "section-1"})
    if key != "section-1":
        with pytest.raises(ReviewEvidenceError):
            critic(edit=edit)
        return
    result = critic(edit=edit)
    note, = result.revision_notes
    assert result.passed is None and not note.suggestion
    assert "section-" not in note.observation and note.targets[0].quote == LINE


@pytest.mark.parametrize("wrong", [False, True])
def test_repetition_requires_both_cited_actions(wrong):
    from test_gemini_feedback_references import evaluate

    def edit(note, row, idea, main, earlier, middle):
        first = middle if wrong else earlier
        note["observation"] = f"Nội dung lặp lại chi tiết mở hộp qua các thẻ {first} và {main}."
        row["draft_reason"] = f"Chi tiết mở hộp bị lặp lại ở cả thẻ {first} và {main}."
    if wrong:
        with pytest.raises(ReviewEvidenceError):
            evaluate(change=edit)
        return
    note, _, main, first = evaluate(change=edit)
    assert [t.target_id for t in note.targets] == [main["id"], first["id"]]
    assert "section-" not in note.observation


def test_direct_gaze_preserves_actor_and_drops_only_the_classifier():
    from app.application.scene_development import gesture_key

    def key(text):
        return gesture_key(text, ["Lan", "An"], {})

    assert key("Lan quan sát chiếc hộp.") == key("Lan quan sát hộp.")
    assert key("Lan quan sát hộp.") != key("An quan sát hộp.")
    assert key("Lan quan sát hộp.") != key("Lan quan sát nắp hộp.")


def test_named_object_at_cut_requires_a_single_explicit_alias():
    from app.application.scene_suggestions import align_generated_hand_stop

    stop = "Kệ đã đứng vững và hai người buông tay"
    action = "Kệ gỗ đã đứng vững và hai người buông tay."
    rule = "Giữ cùng kệ gỗ trong hai cảnh."

    def align(line, rules):
        row = scene(line)
        align_generated_hand_stop(row, [stop], rules, retry=True)
        return row.action

    assert align(action, [rule]) == stop + "."
    assert align(action, []) == action
    assert align(action, [rule, "Giữ cùng kệ sắt trong hai cảnh."]) == action
    for line in (action.replace("gỗ", "sắt"), action + " Lan bước ra.", action[:-1] + "?"):
        assert align(line, [rule]) == line


def test_coordinated_lift_needs_both_actors():
    def problem(other):
        _, o = setup_scene("Lan nhìn bà Tâm và nói, Mẹ giúp con nhấc khung nhé.",
                           "Bà Tâm gật đầu và đáp, Được rồi, con hô đi.",
                           "Lan đếm đến ba và hai người cùng siết tay vào vành khung.",
                           f"Bà Tâm nhấc một bên trong khi {other} đỡ bên kia qua cửa.")
        return outline_cut_problem(o.source.context, o.scenes)
    assert not problem("Lan")
    assert problem("bà Tâm")
