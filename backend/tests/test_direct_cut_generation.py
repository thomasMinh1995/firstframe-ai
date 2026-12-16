"""A hard cut cannot double as a second entrance for the next scene."""
import json
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.api.routes import projects
from app.application.ai_provider import ProviderMetadata, StructuredResult, response_schema, strict_json_instructions
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401


STOP = "Cảnh một dừng khi Hà buông tay khỏi chén."
END = "Cảnh hai mẹ hỏi “Mai con đi à?”. Cắt ngay sau câu này."
ENTER = "Bà Lan bước đến gần và ngồi xuống cạnh Hà."
LAST = "Bà Lan hỏi: “Mai con đi à?”."
FIRST = "Hà buông tay khỏi chén."


def run(project_client, monkeypatch, *, provider="gemini", stop=STOP, end=END,
        count="Đúng hai cảnh.", leaked="", bad_action=False):
    client, _ = project_client
    p = start_project(client)
    url = f"/api/projects/{p['id']}"
    p = client.put(url, json={**payload(p), "response_language": "vi",
        "idea": "Phim ngắn trong bếp khoảng 2–3 phút. " + stop + " " + end,
        "constraints": [count, "Cảnh một chỉ có Hà."]}).json()
    plan = develop_project(client, p)
    outline = client.post(url + "/scene-outline", json={"revision": plan["revision"]}).json()
    log = []

    class Provider:
        metadata = ProviderMetadata(provider, "qa", {})

        def request_structured(self, request):
            log.append(request)
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "qa")
            schema = response_schema(request, provider)
            props = schema["$defs"][schema["properties"]["scenes"]["items"]["$ref"].split("/")[-1]]["properties"]
            opening = {"title": "Trong bếp", "characters": "Hà", "action": FIRST}
            ending = {"title": "Bên nhau", "characters": "Bà Lan, Hà", "action": ENTER}
            if leaked and len(log) == 1 and "transition" in props:
                opening["transition"] = leaked
            if bad_action:
                ending["action"] += " " + LAST + " Hà trả lời."
            data = {"scenes": [opening, ending]}
            if count == "Đúng ba cảnh.":
                data["scenes"].insert(1, {"title": "Chờ mẹ", "characters": "Hà", "action": "Hà nhìn ra sân."})
            if "closing_speaker" in schema["properties"]:
                data["closing_speaker"] = "Bà Lan"
            return StructuredResult(request.response_model.model_validate(data), "qa")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    result = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list"})
    assert log
    return result, log


@pytest.mark.parametrize("link", [
    "Bà Lan bước tới quan sát Hà.", "Bà Lan ngồi xuống cạnh Hà.", "Hà quay đi.",
    "Bà Lan bước đến gần và ngồi xuống cạnh Hà.", "Hà chưa trả lời.",
])
def test_gemini_is_not_asked_to_stage_an_extra_beat(project_client, monkeypatch, link):
    result, log = run(project_client, monkeypatch, leaked=link)
    assert [x.stage for x in log] == ["scene_generation", "outline_cut_review"]
    assert result.status_code == 200
    req, review = log
    assert '"transition": {' not in strict_json_instructions(req)
    assert "omit transition" in req.instructions.lower()
    schema = response_schema(req, "gemini")
    assert "transition" not in json.dumps(schema)
    assert schema["properties"]["scenes"]["minItems"] == schema["properties"]["scenes"]["maxItems"] == 2
    assert "closing_speaker" in schema["required"]
    proposal = result.json()["scene_proposals"][-1]
    assert proposal["prompt_version"] == "scene-suggestions-v4-direct-cuts"
    assert not any(proposal["transitions"].values())
    assert [s["action"] for s in proposal["scenes"]] == [FIRST, ENTER + " " + LAST]
    assert all(not item.get("transition") for item in json.loads(review.input_text)["scenes"])


@pytest.mark.parametrize("options", [
    {"provider": "ollama"}, {"provider": "fake"}, {"stop": ""}, {"end": ""},
    {"count": "Từ hai đến ba cảnh."}, {"count": "Đúng ba cảnh.", "end": END.replace("hai", "ba")},
])
def test_other_models_and_open_or_variable_boundaries_keep_the_field(project_client, monkeypatch, options):
    _, log = run(project_client, monkeypatch, **options)
    assert '"transition": {' in strict_json_instructions(log[0])
    assert "omit transition" not in log[0].instructions.lower()


def test_unsolicited_action_cannot_sneak_back_as_an_optional_transition(project_client, monkeypatch):
    _, log = run(project_client, monkeypatch)
    req = log[0]
    data = {"closing_speaker": "Bà Lan", "scenes": [
        {"title": "A", "action": FIRST, "transition": ENTER}, {"title": "B", "action": ENTER}]}
    with pytest.raises(ValidationError):
        req.response_model.model_validate(data)
    data["scenes"][0]["transition"] = ""
    assert req.response_model.model_validate(data).scenes[0].transition == ""


def test_real_action_after_the_last_question_remains_blocked(project_client, monkeypatch):
    result, log = run(project_client, monkeypatch, bad_action=True)
    assert result.status_code == 422
    assert [x.stage for x in log] == ["scene_generation", "scene_generation"]
    assert "Cảnh 2" in json.loads(log[1].input_text)["handoff_feedback"]
