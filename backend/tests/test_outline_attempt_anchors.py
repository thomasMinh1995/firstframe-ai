"""Count actions on one part separately from the later shared test."""
import json
import unicodedata
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.application import scene_evidence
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


@pytest.mark.parametrize("bad_second", [False, True])
def test_new_draft_gives_ordered_attempts_to_both_requests_and_preserves_only_valid_scenes(
        drafting, monkeypatch, bad_second):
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
        left = GOOD if retry else GOOD.replace("đầu khóa lần thứ hai", "đầu khóa thứ hai")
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
