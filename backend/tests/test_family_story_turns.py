"""A visible change belongs to the approved plan, before the ending."""
import json
from uuid import uuid4

import pytest

from app.api.routes import projects
from test_draft_runs import drafting
from test_projects import develop_project, payload, project_client, start_project
from test_scene_suggestions import SceneProvider, StructuredResult

CHOICE = "Cha tự mở thư."
REPLY = "Thấy tay cha run, Lan ghé sát để cùng đọc."
SILENT = "Lan im lặng, kéo đèn về phía tay cha."
LOCKS = ["Đúng hai cảnh.", "Cảnh một kết khi Lan đặt thư xuống bàn.",
         "Cảnh hai, cha tự mở thư. Cắt ở tiếng giấy bật lên."]
GOAL = "Lan muốn trao lại lá thư cho cha. Cha ngại đọc thư một mình."


def instrument(provider, monkeypatch, turn, ending=None):
    original = provider.request_structured

    def respond(request):
        answer = original(request)
        if request.stage == "planning":
            story = answer.output.story_plan
            story.middle.escalation = CHOICE
            story.middle.turning_point = turn
            story.production_notes.notes = "Chỉ một cảnh duy nhất. Dùng đèn bàn."
            if ending:
                story.ending.resolution, story.ending.final_image = ending
        return answer

    monkeypatch.setattr(provider, "request_structured", respond)


def create(client, constraints=LOCKS, seconds=240):
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    brief = {**payload(project), "idea": GOAL, "constraints": [f"Phim ngắn {seconds} giây.", *constraints],
             "response_language": "vi"}
    return url, client.put(url, json=brief).json()


def parts(p):
    return {s["title"]: s["content"] for s in p["draft"]["sections"]}


@pytest.mark.parametrize("turn", [SILENT, "Lan thấy tay cha run nên đưa đèn tới gần cha."])
def test_locked_turn_goes_to_review_and_outline_once(project_client, monkeypatch, turn):
    client, provider = project_client
    instrument(provider, monkeypatch, turn)
    url, p = create(client)
    p = develop_project(client, p)
    part = parts(p)
    assert part["Middle"].count(turn) == 1 and "cha tự mở thư" in part["Middle"]
    assert part["Ending"] == "Cắt ở tiếng giấy bật lên."
    assert "một cảnh duy nhất" not in part["Production Notes"]
    evaluation = next(x.input_text for x in provider.requests if x.stage == "evaluation")
    assert turn in evaluation and "một cảnh duy nhất" not in evaluation
    outline = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    assert outline["scene_outline"]["source"]["draft"] == p["draft"]
    class Proposed(SceneProvider):
        def request_structured(self, request):
            self.requests.append(request)
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "fake")
            return StructuredResult(request.response_model(scenes=[
                {"title": "Bàn", "action": "Lan đặt thư xuống bàn.", "characters": "Lan"},
                {"title": "Đèn", "action": f"Cha tự mở thư. {turn} Tiếng giấy bật lên.", "characters": "Cha, Lan"},
            ]), "fake")

    scene = Proposed()
    monkeypatch.setattr(projects, "get_scene_provider", lambda: scene)
    result = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list"})
    assert result.status_code == 200, result.text
    assert json.loads(scene.requests[0].input_text)["story_plan"] == p["draft"]


def test_open_scene_count_and_image_before_last_question(project_client, monkeypatch):
    client, provider = project_client
    quote = "Con đọc cùng ba nhé?"
    question = f"Cha hỏi “{quote}”"
    image = "Lan vẫn giữ tay trên mép bàn."
    instrument(provider, monkeypatch, REPLY, (question, image))
    url, p = create(client, [question + ". Cắt ngay sau câu này.", image])
    p = develop_project(client, p)
    prompt = next(r for r in provider.requests if r.stage == "planning").input_text
    assert "middle.escalation" in prompt and "null" in prompt and "final_image" in prompt
    assert parts(p)["Middle"].endswith(REPLY)
    assert parts(p)["Ending"].index(image) < parts(p)["Ending"].index(quote)


@pytest.mark.parametrize("turn", [None, "  ", CHOICE, "Lan cãi nhau với cha rồi rời nhà.",
                                   "Cảnh ba, Lan gọi thêm bạn.", "Lan nghe tiếng giấy bật lên rồi cười."])
def test_expansion_needs_author_before_outline(project_client, monkeypatch, turn):
    client, provider = project_client
    instrument(provider, monkeypatch, turn)
    url, p = create(client, seconds=420)
    p = develop_project(client, p)
    middle = parts(p)["Middle"]
    assert "Cần tác giả duyệt" in middle and "cha tự mở thư" in middle
    assert not turn or not turn.strip() or turn not in middle
    res = client.post(url + "/scene-outline", json={"revision": p["revision"]})
    assert res.status_code == 422 and "tác giả" in res.text
    edit = payload(p)
    next(s for s in edit["draft"]["sections"] if s["title"] == "Middle")["content"] = SILENT
    updated = client.put(url, json=edit).json()
    assert client.post(url + "/scene-outline", json={"revision": updated["revision"]}).status_code == 200


def test_sparse_automatic_candidate_preserves_plan_before_outline(drafting, monkeypatch):
    client, providers = drafting
    instrument(providers[0], monkeypatch, None)
    url, p = create(client, [], seconds=420)
    uid = str(uuid4())
    client.post(url + "/draft-runs", json={"revision": p["revision"], "request_id": uid})
    run = url + "/draft-runs/" + uid
    if client.get(run).json()["status"] == "needs_input":
        c = client.get(run + "/candidate").json()
        client.post(run + "/continue", json={"candidate_revision": c["revision"],
                                             "answers": [""] * len(c["project"]["answers"])})
    result = client.get(run).json()
    assert result["status"] == "partial" and "tác giả" in result["error"]
    candidate = client.get(run + "/candidate").json()["project"]
    assert "Cần tác giả duyệt" in parts(candidate)["Middle"]
    assert not providers[1].requests and not providers[2].requests


def test_middle_scene_has_its_own_cut(project_client, monkeypatch):
    client, provider = project_client
    instrument(provider, monkeypatch, SILENT)
    url, p = create(client, ["Đúng ba cảnh.", LOCKS[1],
        "Cảnh hai, cha tự mở thư. Cảnh kết khi cha vuốt mép giấy.",
        "Cảnh ba, hai cha con đọc. Cảnh kết khi Lan tắt đèn."])
    middle = parts(develop_project(client, p))["Middle"]
    assert middle.index(CHOICE.lower()) < middle.index(SILENT) < middle.index("cha vuốt mép giấy")


def test_locked_question_cannot_grow_a_reply(project_client, monkeypatch):
    client, provider = project_client
    question = "Cha hỏi “Con đọc cùng ba nhé?”"
    instrument(provider, monkeypatch, REPLY, ("Cha ngẩng lên.", question + " Lan gật đầu."))
    url, p = create(client, [question + ". Cắt ngay sau câu này."])
    end = parts(develop_project(client, p))["Ending"]
    assert end.endswith("nhé?”") and "Lan gật đầu" not in end


@pytest.mark.parametrize("turn,expected", [
    ("Lan bắt đầu lắng nghe và bấm dừng theo đúng dấu tay của cha.", "Lan bắt đầu lắng nghe."),
    ("Lan đưa máy tới gần cha rồi kéo ghế về phía bàn để nhường lối cho cha.", "để nhường lối cho cha."),
])
def test_describing_the_same_action_is_not_a_second_performance(project_client, monkeypatch, turn, expected):
    client, provider = project_client
    instrument(provider, monkeypatch, turn)
    url, p = create(client, ["Đúng ba cảnh.", LOCKS[1],
        "Cảnh hai, Lan đưa máy gần cha rồi kéo ghế về phía bàn. Cảnh kết khi Lan bấm dừng theo dấu tay của cha.",
        "Cảnh ba, hai cha con đọc. Cảnh kết khi Lan tắt đèn."])
    middle = parts(develop_project(client, p))["Middle"]
    assert middle.count("bấm dừng") == middle.count("kéo ghế") == 1
    assert expected in middle and middle.index(expected) < middle.index("bấm dừng")


@pytest.mark.parametrize("ending", [("Lan hỏi “Con đọc cùng ba nhé?”", None),
                                     ("Lan gật đầu.", "Cha hỏi “Con đọc cùng ba nhé?”")])
def test_author_speaker_and_unanswered_question_win(project_client, monkeypatch, ending):
    client, provider = project_client
    question = "Cha hỏi “Con đọc cùng ba nhé?”"
    instrument(provider, monkeypatch, REPLY, ending)
    url, p = create(client, [question + ". Cắt ngay sau câu này. Lan chưa trả lời."])
    end = parts(develop_project(client, p))["Ending"]
    assert end == question


def test_negative_constraint_never_becomes_an_image(project_client, monkeypatch):
    client, provider = project_client
    question = "Cha hỏi “Con đọc cùng ba nhé?”"
    instrument(provider, monkeypatch, REPLY, (question, "Lan vẫn giữ tay trên bàn."))
    url, p = create(client, [question + ". Cắt ngay sau câu này.", "Không để Lan vẫn giữ tay trên bàn."])
    assert parts(develop_project(client, p))["Ending"] == question
