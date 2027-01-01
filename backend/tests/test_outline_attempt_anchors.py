"""Count actions on one part separately from the later shared test."""
import json
import unicodedata
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.application import outline_repair, scene_evidence
from app.application.ai_provider import StructuredResult
from app.application.outline_cuts import outline_cut_problem
from test_draft_runs import drafting  # noqa: F401
from test_projects import payload, project_client, start_project  # noqa: F401
from test_staging_scene_evidence import scene, source


INTRO = "Lan xếp đồ vào túi. Cô kéo hai lần, khóa mắc vào mép vải rồi tay cô dừng lại."
LOCK = "Cảnh một dừng khi Lan chịu dừng tay vì khóa mắc."
WORK = "Cha của Lan là ông Hải nhìn thấy. Ông ngồi xuống, gỡ mép vải và chà nến lên răng khóa."
SHARED = "Hai cha con kéo thử, khóa trượt qua chỗ mắc."
IDEA = f"{INTRO} {WORK} {SHARED}"
SECOND = "Cảnh hai là ba giúp gỡ rồi kéo thử."
GOOD = "Lan kéo đầu khóa. Khóa kẹt vào mép vải. Lan kéo đầu khóa lần thứ hai. Khóa vẫn kẹt. Lan dừng tay."
PUSH = "Lan giữ thân túi trong lúc ông Hải đẩy phần đầu khóa trượt qua đoạn vừa chà nến."


@pytest.mark.parametrize("form", ["NFC", "NFD"])
@pytest.mark.parametrize("part", ["đầu khóa", "con trượt", "thanh trượt"])
@pytest.mark.parametrize("second", ["thứ hai", "khác", "còn lại"])
def test_two_sliders_do_not_prove_two_tries(form, part, second):
    bad = f"Lan kéo {part} thứ nhất. Lan kéo {part} {second}. Khóa mắc vào vải. Lan dừng tay."
    assert outline_cut_problem(source(INTRO, LOCK), [scene(unicodedata.normalize(form, bad))])


@pytest.mark.parametrize("line", [
    GOOD, GOOD.replace("lần thứ hai", "thêm một lần nữa"), GOOD.replace("đầu khóa", "thanh trượt"),
    GOOD.replace("đầu khóa lần thứ hai", "lần thứ hai"), GOOD.replace("đầu khóa.", "đầu khóa qua răng thứ nhất."),
])
def test_ordinals_on_the_attempt_or_a_tooth_are_valid(line):
    assert outline_cut_problem(source(INTRO, LOCK), [scene(line)]) is None


@pytest.mark.parametrize("opening", [
    INTRO.replace("kéo", "giật"), INTRO.replace("hai lần", "ba lần"), INTRO.replace("vải", "áo"),
    INTRO.replace("kéo", "không kéo"), INTRO + " Túi có hai con trượt.", INTRO + " " + INTRO, "",
])
def test_disagreement_with_the_approved_opening_disables_the_expansion(opening):
    assert not scene_evidence.attempt_order([IDEA], {"2": [SECOND]}, ["Lan dừng tay vì khóa mắc"],
                                          [SimpleNamespace(title="Beginning", content=opening)])


@pytest.mark.parametrize("second", ["Cảnh hai, không để họ cùng kéo thử.", "Cảnh hai, ba chờ.", ""])
def test_an_unassigned_joint_action_does_not_lock_scene_two(second):
    assert not outline_cut_problem(source(IDEA, LOCK, second), [scene(GOOD), scene(PUSH)])


def test_author_can_request_two_different_sliders():
    line = "Lan kéo đầu khóa thứ nhất. Lan kéo đầu khóa thứ hai. Lan dừng tay."
    assert not outline_cut_problem(source("Lan chọn hai đầu khóa khác nhau.", LOCK), [scene(line)])


@pytest.mark.parametrize("part", ["phần đầu khóa", "con trượt", "nhẹ cái thanh trượt"])
def test_push_cannot_replace_a_shared_pull_when_preserving_a_scene(part):
    right = scene(WORK + " " + PUSH.replace("phần đầu khóa", part))
    ctx = source(IDEA, LOCK, SECOND)
    assert outline_cut_problem(ctx, [scene(GOOD), right], target=2)
    assert not outline_cut_problem(ctx, [scene(GOOD), right], target=1)


@pytest.mark.parametrize("line", [
    SHARED, "Lan giữ mép vải trong lúc ông Hải kéo thử con trượt.",
    "Ông Hải đẩy chiếc ghế lại gần. " + SHARED, "Ông Hải không đẩy con trượt. " + SHARED,
    "Ông Hải nói “Đẩy đầu khóa”. " + SHARED,
])
def test_allow_concurrent_support_and_distinct_objects(line):
    assert outline_cut_problem(source(IDEA, LOCK, SECOND), [scene(GOOD), scene(WORK + " " + line)]) is None


def test_no_new_shared_requirement_when_author_explicitly_wants_a_push():
    ctx = source(IDEA.replace(SHARED, PUSH), LOCK, "Cảnh hai là ba đẩy đầu khóa.")
    assert not outline_cut_problem(ctx, [scene(GOOD), scene(WORK + " " + PUSH)])


def run_outline(drafting, monkeypatch, initial, repaired, bad_second=False):
    client, (planner, outline, *_) = drafting
    original = planner.request_structured
    requests = []

    def plan(req):
        result = original(req)
        if req.stage == "planning":
            result.output.story_plan.middle.turning_point = "Lan giữ mép vải."
        return result

    def propose(req):
        data = json.loads(req.input_text)
        if req.stage == "outline_cut_review":
            requests.append(data)
            return StructuredResult(req.response_model(problem=""), "scenes")
        assert req.stage == "scene_generation"
        retry = bool(requests)
        requests.append(data)
        left = repaired if retry else initial
        right = WORK + " " + (PUSH if not retry and bad_second else SHARED)
        return StructuredResult(req.response_model(closing_speaker="Ông Hải", scenes=[
            dict(title="Tự thử", characters="Lan", action=left),
            dict(title="Cùng làm", characters="Ông Hải, Lan", action=right),
        ]), "scenes")

    monkeypatch.setattr(planner, "request_structured", plan)
    monkeypatch.setattr(outline, "request_structured", propose)
    p = start_project(client)
    url = f"/api/projects/{p['id']}"
    idea = IDEA + " Ông Hải hỏi Lan: “Con đi lúc nào?”. Cắt ngay sau câu hỏi."
    locks = ["Phim ngắn 150 giây. Đúng hai cảnh.", LOCK, SECOND,
             "Câu thoại cuối do ba nói nguyên văn “Con đi lúc nào?”. Cắt ngay sau câu này."]
    p = client.put(url, json={**payload(p), "idea": idea, "response_language": "vi",
                             "constraints": locks}).json()
    uid = str(uuid4())
    client.post(url + "/draft-runs", json={"revision": p["revision"], "request_id": uid})
    run = url + "/draft-runs/" + uid
    if client.get(run).json()["status"] == "needs_input":
        c = client.get(run + "/candidate").json()
        client.post(run + "/continue", json={"candidate_revision": c["revision"],
                                            "answers": [""] * len(c["project"]["answers"])})
    return requests, client.get(run).json()


@pytest.mark.parametrize("bad_second", [False, True])
def test_new_draft_gives_ordered_attempts_to_both_requests_and_preserves_only_valid_scenes(
        drafting, monkeypatch, bad_second):
    initial = GOOD.replace("đầu khóa lần thứ hai", "đầu khóa thứ hai")
    requests, _ = run_outline(drafting, monkeypatch, initial, GOOD, bad_second)
    assert "pull_attempts" not in requests[1]["repair_targets"][0]
    assert len(requests) == 3
    data, retry, review = requests
    assert data["attempt_order"] == retry["attempt_order"]
    first, second = data["attempt_order"]
    assert first["scene"] == 1 and first["actor"] == "Lan" and len(first["attempts"]) == 2
    assert first["last"] == "Lan dừng tay." and "cùng" in first["attempts"][1]
    assert second == {"scene": 2, "joint_test": SHARED}
    assert retry.get("preserve_scenes", []) == ([] if bad_second else [2])
    assert review["scenes"][0]["action"] == GOOD
    assert SHARED in review["scenes"][1]["action"] and PUSH not in review["scenes"][1]["action"]


GRIP = "Lan nắm tay kéo khóa túi lên phía trên rồi khóa mắc vào mép vải."
AGAIN = "Lan kéo lại tay kéo khóa túi dọc theo đường viền rồi khóa vẫn mắc vào mép vải."
UNCLEAR = AGAIN.replace("Lan kéo lại tay kéo khóa túi", "Lan nắm tay kéo khóa túi kéo lại")


@pytest.mark.parametrize("line,count", [
    (AGAIN, 1), (UNCLEAR, 0),
    ("Lan chưa kéo con trượt.", 0), ("Lan định kéo con trượt.", 0),
    ("Ông Hải kéo con trượt.", 0), ("Lan kéo con trượt ba lần.", 3),
])
def test_retry_reports_recognized_motions_without_counting_the_grip(drafting, monkeypatch, line, count):
    initial = f"{GRIP} {line} Lan dừng tay."
    requests, _ = run_outline(drafting, monkeypatch, initial, GOOD)
    first, retry, review = requests
    assert "repair_targets" not in first
    assert retry["attempt_order"] == first["attempt_order"]
    assert retry["preserve_scenes"] == [2]
    target, = retry["repair_targets"]
    assert target["scene"] == 1
    assert target["pull_attempts"] == {"actor": "Lan", "recognized": count, "required": 2}
    opening = first["attempt_order"][0]
    assert retry["handoff_feedback"].endswith(" ".join([*opening["attempts"], opening["last"]]))
    assert "Lan kéo con trượt" in retry["handoff_feedback"]
    assert "nắm" in retry["handoff_feedback"] and "vẫn mắc" in retry["handoff_feedback"]
    assert review["scenes"][0]["action"] == GOOD
    assert SHARED in review["scenes"][1]["action"]


@pytest.mark.parametrize("repair", [
    f"{GRIP} {UNCLEAR} Lan dừng tay.",
    GOOD.replace("đầu khóa", "túi"),
    GOOD.replace("Lan kéo đầu khóa lần thứ hai", "Ông Hải kéo đầu khóa lần thứ hai"),
])
def test_failed_retry_stops_before_review_or_writer(drafting, monkeypatch, repair):
    requests, info = run_outline(drafting, monkeypatch, f"{GRIP} {AGAIN} Lan dừng tay.", repair)
    assert len(requests) == 2
    assert info["continue_block_reason"] == "outline_rejected"
    assert info["completed_scenes"] == 0


def test_retry_requires_both_a_confirmed_order_and_an_unresolved_first_scene():
    scenes = [scene(GRIP), scene(SHARED)]
    data = dict(handoff_feedback="Giữ đúng mốc.", repair_targets=[dict(scene=1)])
    assert outline_repair.retry_input(data, scenes) == data
    order = scene_evidence.attempt_order([IDEA], {"2": [SECOND]}, ["Lan dừng tay vì khóa mắc"],
                                         [SimpleNamespace(title="Beginning", content=INTRO)])
    assert order
    other = dict(data, attempt_order=order, repair_targets=[dict(scene=2)])
    assert outline_repair.retry_input(other, scenes) == other
    original = dict(data, attempt_order=order)
    retry = outline_repair.retry_input(original, scenes)
    assert retry["repair_targets"][0]["pull_attempts"]["recognized"] == 0
    assert original["handoff_feedback"] == "Giữ đúng mốc."
    assert original["repair_targets"] == [dict(scene=1)]
