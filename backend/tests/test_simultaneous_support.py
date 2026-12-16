"""One action in support of another belongs to the work, never after its outcome."""
import json
from uuid import uuid4

import pytest

from app.application.ai_provider import StructuredResult
from app.application.story_turns import PENDING
from test_draft_runs import drafting  # noqa: F401
from test_family_story_turns import parts
from test_projects import payload, project_client, start_project  # noqa: F401
from test_story_turn_guidance import BUTTON, END, PLACE, SEW, TEST, assembled


START = "Nam, 29 tuổi, vuốt vạt áo. Nam nhận ra cúc lỏng rồi thả tay."
SUPPORT = "Nam đỡ lấy vạt áo"
CONTACT = "Mẹ đặt tay lên cạnh vạt áo, Nam liền đỡ lấy phần vải thưa"
WORK = "để bà dễ dàng hoàn thiện mũi khâu cuối cùng"
AIM = f"{CONTACT} {WORK} trước khi đặt chiếc áo xuống bàn."
READY = SEW[:-1] + f" trong lúc {SUPPORT}. {PLACE}"
LEAD = "Cha của Nam là ông Sơn nhìn thấy. Ông ngồi xuống, gỡ mép vải và chà một mẩu nến lên răng khóa."
GRIP = "Nam đưa một tay giữ chặt mép vải"
DURING = "ông Sơn chà mẩu nến lên răng khóa."
TOGETHER = LEAD + " " + TEST
STITCH = "Bà luồn mũi kim qua lại xuyên qua vạt áo và lỗ chiếc cúc áo."
PREVIOUS = "Bà Thu ngồi bên bàn. Bà đưa đầu sợi chỉ qua lỗ kim."
FINISH = "Bà thắt nút rồi cắt chỉ. Bà đặt chiếc áo lên bàn."


@pytest.mark.parametrize("time", ["trong lúc", "trong khi"])
@pytest.mark.parametrize("grip", [GRIP, "Nam giữ mép vải", "Nam dùng hai tay đỡ mép vải"])
@pytest.mark.parametrize("name", ["Nam", "Lan Anh"])
def test_same_worker_and_object_bind_the_response_to_the_action(time, grip, name):
    def change(s):
        return s.replace("Nam", name)
    base, start = change(TOGETHER), change("Nam đặt túi vải xuống. Nam dừng tay.")
    turn = f"{change(grip)} {time} {DURING}"
    assert assembled(turn, base, start) == change(f"{LEAD[:-1]} trong lúc {grip}. {TEST}")


@pytest.mark.parametrize("fault", [
    "bà Thu chà mẩu nến lên răng khóa.", "ông Sơn không chà mẩu nến lên răng khóa.",
    "ông Sơn chà mẩu nến lên mặt bàn.", "ông Sơn chà cục tẩy lên răng khóa.",
    "ông Sơn chà mẩu nến lên răng khóa lần nữa.", "ông Sơn chà mẩu nến lên răng khóa rồi bỏ đi.",
])
def test_cannot_infer_when_a_different_event_occurred(fault):
    result = assembled(GRIP + " trong lúc " + fault, TOGETHER)
    assert PENDING in result
    assert GRIP not in result and result.count("chà") == 1


@pytest.mark.parametrize("role", ["Mẹ", "Bà Thu"])
@pytest.mark.parametrize("tail", ["", " trước khi đặt chiếc áo xuống bàn", " trước khi đặt áo lên mặt bàn"])
@pytest.mark.parametrize("noun", ["áo", "váy"])
def test_recover_support_with_an_explicit_material_antecedent(role, tail, noun):
    def adapt(s):
        return s.replace("áo", noun)

    turn = adapt(CONTACT.replace("Mẹ", role) + " " + WORK + tail + ".")
    assert assembled(turn, adapt(BUTTON), adapt(START)) == adapt(READY)


@pytest.mark.parametrize("turn", [
    AIM.replace("Nam liền", "Anh Tuấn liền"), AIM.replace("Nam liền", "Nam chưa"),
    AIM.replace("Nam liền", "Nam định"), AIM.replace("Nam liền", "Nam không"),
    AIM.replace("Mẹ đặt", "Ông Hải đặt"), AIM.replace("cạnh vạt áo", "mép khăn"),
    AIM.replace("phần vải thưa", "chiếc kéo"), AIM.replace("phần vải thưa", "miếng vải khác"),
    AIM.replace("bà dễ dàng", "ông dễ dàng"), AIM.replace("lên cạnh", "lên cạnh chiếc khăn và"),
    AIM.replace("xuống bàn", "xuống ghế"), AIM.replace("chiếc áo xuống", "chiếc khăn xuống"),
    AIM.replace("trước khi", "sau khi"), AIM.replace("trước khi", "rồi cả hai ra sân trước khi"),
    AIM.replace("Mẹ đặt", "Nam đặt"), AIM.replace("đặt tay", "không đặt tay"),
    AIM.replace("Mẹ đặt", "Thu đặt"), AIM.replace("đỡ lấy", "buông"), AIM.replace("liền", "liền trả lời rồi"),
    AIM.replace("đỡ lấy", "gật đầu và đỡ lấy"),
])
def test_ambiguous_material_role_or_result_does_not_grant_a_new_action(turn):
    result = assembled(turn, BUTTON, START)
    assert PENDING in result and SUPPORT not in result
    assert result.count("khâu") == 1 and result.count("đặt") == 1


@pytest.mark.parametrize("forbidden", ["Không đỡ lấy vạt áo.", "Không để Nam đỡ lấy vạt áo."])
def test_the_resolved_action_itself_must_be_allowed(forbidden):
    result = assembled(AIM, BUTTON, START, extra=[forbidden])
    assert PENDING in result and SUPPORT not in result


def test_later_reference_to_a_different_helper_is_not_the_same_action():
    base = TOGETHER.replace("Ông ngồi", "Ông Tuấn ngồi")
    assert PENDING in assembled(GRIP + " trong lúc " + DURING, base)


def test_time_controls_do_not_rewrite_an_untimed_story():
    assert SUPPORT not in assembled(AIM, BUTTON, START, timed=False)


def test_no_silent_creation_when_there_is_no_participation():
    assert assembled("Bà khâu cúc lại rồi đặt chiếc áo lên bàn.", BUTTON, START) == BUTTON


def through_review(drafting, monkeypatch, action, turn=AIM):
    client, (planner, outline, *_) = drafting
    original = planner.request_structured
    captured = {}

    def plan(req):
        response = original(req)
        if req.stage == "planning":
            response.output.story_plan.middle.turning_point = turn
        if req.stage == "evaluation":
            captured["critic"] = json.loads(req.input_text.split("Card review context (JSON data):\n")[1])
        return response

    def suggest(req):
        data = json.loads(req.input_text)
        if req.stage == "scene_generation":
            captured["draft"] = data["story_plan"]
            return StructuredResult(req.response_model(closing_speaker="Bà Thu", scenes=[
                dict(title="Xếp áo", characters="Nam", action="Nam vuốt vạt áo. Nam thả tay khỏi cúc."),
                dict(title="Khâu cúc", characters="Bà Thu, Nam", action=action),
            ]), "scenes")
        assert req.stage == "outline_cut_review"
        captured["scenes"] = [s["action"] for s in data["scenes"]]
        return StructuredResult(req.response_model(problem=""), "scenes")

    monkeypatch.setattr(planner, "request_structured", plan)
    monkeypatch.setattr(outline, "request_structured", suggest)
    p = start_project(client)
    url = f"/api/projects/{p['id']}"
    idea = f"Nam vuốt vạt áo. Nam thả tay khỏi cúc. {BUTTON} Mẹ hỏi: “{END}”. Cắt ngay sau câu này."
    constraints = ["Phim ngắn 150 giây. Đúng hai cảnh.", "Cảnh một dừng khi Nam thả tay khỏi cúc.",
                   "Cảnh hai, mẹ ngồi xuống và khâu cúc.", f'Mẹ nói “{END}”. Cắt ngay sau câu này.']
    p = client.put(url, json={**payload(p), "idea": idea, "response_language": "vi",
                             "constraints": constraints}).json()
    uid = str(uuid4())
    client.post(url + "/draft-runs", json={"revision": p["revision"], "request_id": uid})
    run = url + "/draft-runs/" + uid
    if client.get(run).json()["status"] == "needs_input":
        c = client.get(run + "/candidate").json()
        client.post(run + "/continue", json={"candidate_revision": c["revision"],
                                            "answers": [""] * len(c["project"]["answers"])})
    candidate = client.get(run + "/candidate").json()["project"]
    assert parts(candidate)["Middle"] == READY
    assert any(SUPPORT in c["text"] for c in captured["critic"]["cards"])
    assert captured["draft"] == candidate["draft"]
    assert captured["scenes"][0] == "Nam vuốt vạt áo. Nam thả tay khỏi cúc."
    return captured["scenes"][1]


def test_a_more_precise_view_of_the_same_table_does_not_lose_the_response(drafting, monkeypatch):
    ending = "Bà cầm chiếc áo sơ mi đã sửa và đặt chiếc áo ngay ngắn lên mặt bàn ăn."
    raw = f"{PREVIOUS} {STITCH} {ending}"
    result = through_review(drafting, monkeypatch, raw)
    assert STITCH[:-1] + " trong lúc " + SUPPORT + ". " + ending in result


@pytest.mark.parametrize("work", [STITCH, "Bà Thu khâu lại chiếc cúc áo.", "Bà khâu cúc."])
def test_only_the_proposed_scene_gets_the_omitted_support_before_cut_review(drafting, monkeypatch, work):
    raw = f"{PREVIOUS} {work} {FINISH}"
    expected = raw.replace(work, work[:-1] + " trong lúc " + SUPPORT + ".")
    assert through_review(drafting, monkeypatch, raw) == expected + f' Bà Thu hỏi: “{END}”.'


@pytest.mark.parametrize("work", [
    "Cậu giữ vạt áo. Bà khâu cúc.", "Bà khâu cúc. Anh đỡ vạt áo.", "Bà khâu cúc. Con đứng nhìn.",
    "Bà khâu cúc. Hai người giữ vạt áo.", "Bà khâu cúc. Cậu bé đứng im.",
    "Bà Thu khâu cúc trong khi Nam giữ vạt áo.", "Nam giữ mép áo. Bà Thu khâu cúc.",
    "Bà khâu cúc. Nam chỉ đứng nhìn.", "Bà khâu cúc. Nam không đỡ áo.",
    "Bà chỉ xỏ chỉ vào kim.", "Bà chưa khâu cúc.", "Bà đã khâu xong cúc.",
    "Ông Hải khâu cúc.", "Bà khâu cúc cho váy.", "Bà khâu cúc. Bà khâu cúc lần nữa.",
    "Bà đặt chiếc áo lên bàn. Bà khâu cúc.", "Bà khâu cúc. Bà khâu chiếc cúc còn lại.",
    "Bà khâu cúc khác.", "Bà sắp khâu cúc.", "Bà khâu cúc rồi trao áo cho Nam.",
])
def test_never_restage_a_disputed_or_already_visible_action(drafting, monkeypatch, work):
    raw = f"{PREVIOUS} {work} {FINISH}"
    assert through_review(drafting, monkeypatch, raw, SUPPORT + ".") == raw + f' Bà Thu hỏi: “{END}”.'
