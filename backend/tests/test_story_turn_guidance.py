"""An existing task can carry a change in participation without an extra scene or speech."""
from types import SimpleNamespace
from uuid import uuid4
import json

import pytest

from app.api.schemas.projects import AuthorContext
from app.application.story_turns import story_sections, PENDING
from test_draft_runs import drafting  # noqa: F401
from test_projects import payload, project_client, start_project  # noqa: F401
from test_performed_action_order import Section
from test_family_story_turns import parts


START = "Nam mang túi vải vào nhà. Cậu thử khóa, rồi dừng tay."
FIX = "Cha Nam là ông Sơn gỡ vải. Ông chà nến vào răng khóa."
TEST = "Hai cha con kéo thử, khóa trượt qua chỗ mắc."
PREP = "Sau khi được cha giúp đỡ, Nam phối hợp cùng cha cầm một đầu túi để giữ căng mặt vải"
AGAIN = "hai cha con cùng kéo thử và chiếc khóa trượt qua chỗ mắc một cách trơn tru."
END = "Mai con đi à?"
SEW = "Mẹ Nam là bà Thu ngồi xuống, xỏ chỉ và khâu cúc lại."
PLACE = "Bà đặt chiếc áo đã sửa lên bàn."
BUTTON = f"{SEW} {PLACE}"


def assembled(turn, base, first=START, *, extra=(), timed=True):
    cue = f'Bà Thu hỏi: “{END}”'
    c = AuthorContext(idea=f"{first} {base} {cue}.", clarifications=[], pending_questions=[],
                      constraints=[f'Câu thoại cuối do mẹ nói nguyên văn “{END}”. Cắt ngay sau câu này.', *extra])
    plan = SimpleNamespace(middle=SimpleNamespace(escalation="Người lớn giúp đỡ.", turning_point=turn),
                           ending=SimpleNamespace(resolution=cue, final_image=None))
    fixed = {"Beginning": first, "Middle": base}
    sections = [Section(t) for t in ("Beginning", "Middle", "Ending", "Production Notes")]
    result = story_sections(sections, plan, c, fixed, SimpleNamespace(target=150) if timed else None)
    assert result[0].content == first and result[2].content == cue
    return result[1].content


@pytest.mark.parametrize("join", [", rồi ", " rồi ", ". "])
@pytest.mark.parametrize("repeated", [AGAIN, TEST, "Hai cha con cùng kéo thử, khóa trượt qua chỗ mắc."])
def test_keep_only_the_new_preparation_before_the_existing_joint_action(join, repeated):
    assert assembled(PREP + join + repeated, FIX + " " + TEST) == f"{FIX} {PREP}. {TEST}"


@pytest.mark.parametrize("turn", ["Nam giữ căng mặt vải.", "Nam cầm mép túi cho cha.", "Nam đỡ đầu túi."])
def test_named_participant_gets_ready_before_the_joint_try(turn):
    assert assembled(turn, FIX + " " + TEST) == f"{FIX} {turn} {TEST}"


def test_different_family_and_material():
    base = "Mẹ đặt một đầu dây lên bàn. Hai mẹ con cùng nới nút, dây trượt khỏi vòng."
    action = "Thư giữ đầu dây"
    turn = action + ", rồi hai mẹ con nới nút và dây trượt khỏi vòng."
    assert assembled(turn, base, "Thư đặt bó dây xuống.") == base.replace("Hai mẹ", action + ". Hai mẹ")


@pytest.mark.parametrize("changed", [
    "Hai mẹ con kéo thử, khóa trượt qua chỗ mắc.",
    "Hai cha con kéo thử, khóa không trượt qua chỗ mắc.",
    "Hai cha con kéo thử lần nữa, khóa trượt qua chỗ mắc.",
    "Hai cha con kéo thử, dây trượt qua chỗ mắc.",
    "Hai cha con kéo thử, khóa trượt qua chỗ mắc rồi Nam bước ra.",
])
def test_conflicting_retry_result_cannot_erase_a_qualified_response(changed):
    mixed = assembled(PREP + ", rồi " + changed, FIX + " " + TEST)
    assert PENDING in mixed and mixed.count(TEST) == 1 and changed not in mixed


@pytest.mark.parametrize("turn", [None, " ", "Nam cãi nhau với cha rồi rời nhà.", f'Nam hỏi: “{END}”'])
def test_open_decisions_are_not_completed_by_the_assembler(turn):
    mixed = assembled(turn, FIX + " " + TEST)
    assert PENDING in mixed and mixed.startswith(FIX + " " + TEST)


def test_no_response_insertion_if_the_author_prohibits_it():
    mixed = assembled(PREP + ", rồi " + AGAIN, FIX + " " + TEST, extra=["Không giữ căng mặt vải."])
    assert PENDING in mixed and PREP not in mixed


@pytest.mark.parametrize("action", [
    "Nam giữ vạt áo sát mặt bàn.", "Nam khẽ đỡ mép áo.", "Nam ghì nhẹ nẹp áo.",
    "Nam giữ một bên vạt áo cho mẹ.", "Nam chủ động giữ mép áo.", "Nam dùng hai tay giữ vạt áo.",
])
def test_contact_during_work_cannot_follow_the_result(action):
    first = "Nam xếp áo lên bàn. Nam dừng tay."
    assert assembled(action, BUTTON, first) == f"{SEW[:-1]} trong lúc {action} {PLACE}"


@pytest.mark.parametrize("first", [
    "Nam, 31 tuổi, đi làm xa. Nam vuốt vạt áo.", "Áo để trên bàn. Nam nhìn chiếc cúc.",
])
def test_establishing_shot_and_age_are_not_part_of_the_recipients_name(first):
    assert "trong lúc Nam giữ vạt áo." in assembled("Nam giữ vạt áo.", BUTTON, first)


@pytest.mark.parametrize("bad", [
    "Nam cầm một chiếc khăn.", "Nam đỡ chân bàn.", "Nam giữ hộp quà cho cha.",
    "Nam cầm chiếc áo khác.", "Bà An giữ mép túi.", "Nam không giữ mặt vải.",
])
def test_dont_move_a_response_on_the_strength_of_common_words(bad):
    base = "Ông Sơn ngồi cạnh bàn. Ông dùng một mẩu nến để chà lên khóa. " + TEST
    assert assembled(bad, base) == base + " " + bad


@pytest.mark.parametrize("bad", [
    "Nam cầm một cuốn sách", "Ông Thanh giữ mặt vải", "Nam cầm đầu túi rồi rời nhà",
    "Nam không giữ mặt vải", "Nam đã cất chiếc túi", "Nam chưa đụng vào chiếc túi",
])
def test_an_unverified_setup_with_repeated_result_needs_review(bad):
    middle = assembled(bad + ", rồi " + AGAIN, FIX + " " + TEST)
    assert PENDING in middle and bad not in middle


@pytest.mark.parametrize("work", ["Bà xỏ chỉ nhưng chưa khâu.", "Bà đã khâu xong.", "Nam định khâu áo."])
def test_there_must_be_ongoing_work_to_support(work):
    base = work + " " + PLACE
    assert assembled("Nam đỡ vạt áo.", base, "Nam xếp áo.") == base + " Nam đỡ vạt áo."


def test_support_on_another_prop_in_another_family():
    first = "Linh cầm chiếc quạt giấy."
    base = "Ông Tú buộc lại nan quạt. Ông hạ chiếc quạt xuống ghế."
    turn = "Linh giữ mép quạt."
    assert assembled(turn, base, first) == base.replace("quạt. Ông", "quạt trong lúc Linh giữ mép quạt. Ông")


@pytest.mark.parametrize("turn", [
    "Nam giữ vạt áo sau khi mẹ đặt áo xuống.", "Nam cầm chiếc ly.", "Bà Thu giữ vạt áo.",
    "Nam giữ lại chiếc áo đã sửa.", "Nam giữ im lặng.", "Nam không giữ vạt áo.",
    "Nam nhìn chiếc áo đã sửa.", "Nam đỡ áo rồi gấp lại.", "Hà giữ vạt áo.",
    "Nam cầm mép áo khác.", "Nam giữ tay mẹ.", "Nam định giữ vạt áo.",
])
def test_a_different_or_later_response_is_not_pulled_backwards(turn):
    assert assembled(turn, BUTTON, "Nam vuốt vạt áo.") == BUTTON + " " + turn


def test_only_reposition_a_grip_on_the_workpiece_when_it_is_the_same_item():
    first = "Nam xếp áo trắng."
    wrong = "Nam giữ vạt áo đen."
    assert assembled(wrong, BUTTON.replace("áo đã sửa", "áo trắng"), first).endswith(" " + wrong)


def test_an_explicit_response_to_a_placement_stays_after_the_placement():
    turn = PLACE + " Nam đỡ vạt áo."
    assert assembled(turn, BUTTON, "Nam vuốt vạt áo.") == BUTTON + " Nam đỡ vạt áo."


def test_keep_untimed_order_when_no_temporal_relation_is_given():
    turn = "Nam đỡ vạt áo."
    assert assembled(turn, BUTTON, "Nam vuốt vạt áo.", timed=False) == BUTTON + " " + turn


@pytest.mark.parametrize("turn,expect", [
    ("Nam giữ vạt áo.", "khâu cúc lại trong lúc Nam giữ vạt áo."),
    (None, PENDING),
])
def test_planner_supplies_a_silent_choice_to_the_saved_draft_and_handoff(drafting, monkeypatch, turn, expect):
    client, engines = drafting
    planner, outline = engines[:2]
    original = planner.request_structured

    def respond(req):
        response = original(req)
        if req.stage == "planning":
            response.output.story_plan.middle.turning_point = turn
        return response

    monkeypatch.setattr(planner, "request_structured", respond)
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    idea = f"Nam vuốt vạt áo. Nam thả tay khỏi cúc. {BUTTON} Mẹ hỏi: “{END}”. Cắt ngay sau câu này."
    rules = ["Phim ngắn 150 giây. Đúng hai cảnh.", "Cảnh một dừng khi Nam thả tay khỏi cúc.",
             "Cảnh hai, mẹ ngồi xuống và khâu cúc.", f'Mẹ nói “{END}”. Cắt ngay sau câu này.']
    p = client.put(url, json={**payload(project), "idea": idea, "response_language": "vi",
                             "constraints": rules}).json()
    uid = str(uuid4())
    client.post(url + "/draft-runs", json={"revision": p["revision"], "request_id": uid})
    run = url + "/draft-runs/" + uid
    if client.get(run).json()["status"] == "needs_input":
        c = client.get(run + "/candidate").json()
        client.post(run + "/continue", json={"candidate_revision": c["revision"],
                                             "answers": [""] * len(c["project"]["answers"])})
    candidate = client.get(run + "/candidate").json()["project"]
    assert expect in parts(candidate)["Middle"]
    request, = [r for r in planner.requests if r.stage == "planning"]
    assert "turning_point" in request.input_text and "shared task" in request.instructions
    assert "null only" in request.instructions and "before placing" in request.instructions
    assert "150 seconds" in request.input_text
    assert "without a preamble" in request.instructions
    assert "Cần tác giả" not in request.input_text and "Nam giữ vạt áo." not in request.input_text
    if turn:
        evaluation, = [r for r in planner.requests if r.stage == "evaluation"]
        context = json.loads(evaluation.input_text.split("Card review context (JSON data):\n")[1])
        assert any(expect in c["text"] for c in context["cards"])
        assert json.loads(outline.requests[0].input_text)["story_plan"] == candidate["draft"]
        assert "simultaneous" in outline.requests[0].instructions
        assert parts(candidate)["Ending"].endswith(f'“{END}”')
    else:
        assert not outline.requests and not any(r.stage == "evaluation" for r in planner.requests)
