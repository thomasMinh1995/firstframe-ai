import json
from uuid import uuid4

import httpx
import pytest

from app.api.routes import projects
from app.api.schemas.screenplays import SceneWritingResult
from app.application.ai_provider import (
    MalformedProviderResponseError, ProviderMetadata, StructuredRequest, StructuredResult,
)
from app.application.screenplay_context import request_context_size
from app.infrastructure.provider_factory import create_provider
from test_gemini_provider import answer, configured  # noqa: F401
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_scene_evidence import check


def test_gemini_writer_bound_is_local(configured, monkeypatch):
    req = StructuredRequest("Write", "scene", SceneWritingResult, "screenplay_generation")
    captured = []
    blocks = [{"kind": "action", "text": "Lan ngồi xuống."}]

    def send(url, **kw):
        captured.append(kw["json"]["generationConfig"]["responseJsonSchema"])
        return httpx.Response(200, json=answer(json.dumps({"scene": {"heading": "Bếp", "blocks": blocks}})))

    monkeypatch.setattr(httpx, "post", send)
    provider = create_provider()
    assert provider.request_structured(req).output.scene.blocks[0].text == "Lan ngồi xuống."
    expected = SceneWritingResult.model_json_schema()
    assert expected["$defs"]["WrittenScene"]["properties"]["blocks"].pop("maxItems") == 200
    assert captured == [expected]
    blocks *= 201
    with pytest.raises(MalformedProviderResponseError):
        create_provider().request_structured(req)


def test_gemini_budget_includes_wire_schema(configured):
    provider = create_provider()
    request = StructuredRequest("Write", "Bếp", SceneWritingResult, "screenplay_generation")
    size, budget = request_context_size(request, provider)
    assert size > len(request.input_text.encode()) + 2000
    assert budget == 12000


def test_stop_motion_and_actor_in_compound_sentence():
    rule = ("Cảnh một kết khi Mai dừng dịch cuốn sổ. "
            "Cảnh hai, Lan chuyển máy sang trái rồi kéo ghế.")
    first = "Mai dịch chuyển cuốn sổ. Mai dừng dịch cuốn sổ."
    second = "Lan nhấc máy khỏi bàn. Lan cầm cạnh ghế và kéo ghế."
    assert not check(rule, first, second)
    assert check(rule, first, second.replace("Lan cầm", "Nam cầm"))
    assert check(rule, first, second.replace("và kéo", "và chưa kéo"))


def test_duplicate_cut_without_tone_marks():
    rule = "Cảnh một kết khi cô đặt hộp cạnh bàn."
    assert check(rule, "Lan ha tay va dat hop xuong canh ban. Cô đặt hộp cạnh bàn.")
    assert not check(rule, "Lan chưa đặt hộp cạnh bàn. Cô đặt hộp cạnh bàn.")


def test_hand_stop_equivalent_at_end_only():
    rule = "Cảnh một dừng khi Mai dừng tay."
    assert not check(rule, "Mai khựng tay lại và dừng hẳn.")
    assert check(rule, "Mai khựng tay lại. Mai nhìn lên.")


def test_retry_preserves_good_neighbors_and_transition(project_client, monkeypatch):
    client, _ = project_client
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    project = client.put(url, json={**payload(project), "response_language": "vi",
        "idea": "Lan chờ mẹ cho phép.",
        "constraints": ["Đúng ba cảnh.", "Cảnh một kết khi Lan hạ tay.",
                        "Cảnh hai chỉ mở cửa sau khi mẹ đồng ý. Cảnh kết khi Lan bước ra.",
                        "Cảnh ba kết khi chuông vang lên."]}).json()
    project = develop_project(client, project)
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "scenes")
            retry = "handoff_feedback" in json.loads(request.input_text)
            actions = (["Lan biến mất.", "Mẹ đồng ý. Lan mở cửa. Lan bước ra.", "Chuông vỡ."]
                       if retry else ["Lan hạ tay.", "Lan bước ra.", "Lan nhấn nút. Chuông vang lên."])
            scenes = [dict(title="Nhà", action=a, characters="Lan, Mẹ") for a in actions]
            scenes[0]["transition"] = "Bị sửa." if retry else "Nối sang cửa."
            return StructuredResult(request.response_model(scenes=scenes), "scenes")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    result = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert result.status_code == 200, result.text
    saved = result.json()["scene_proposals"][-1]
    assert saved["transitions"][saved["scenes"][0]["id"]] == "Nối sang cửa."
    assert [s["action"] for s in saved["scenes"]] == [
        "Lan hạ tay.", "Mẹ đồng ý. Lan mở cửa. Lan bước ra.", "Lan nhấn nút. Chuông vang lên."]


def test_compound_object_can_leave_the_table():
    rule = "Cảnh hai, Lan chuyển máy khỏi bàn rồi kéo ghế."
    assert not check(rule, "Mai nhìn.", "Lan nhấc máy tính khỏi bàn. Lan kéo ghế.")
    assert check(rule, "Mai nhìn.", "Lan nhấc máy tính. Lan kéo ghế.")


def test_hand_stop_must_be_performed():
    assert check("Cảnh một dừng khi Mai dừng tay.", "Mai chưa dừng tay.")


def test_do_not_transfer_the_hand_stop_or_count_extra_attempts():
    rule = "Nam kéo hai lần. Cảnh một dừng khi Nam dừng tay."
    assert check(rule, "Nam kéo cần. Nam kéo lần nữa. Mai dừng tay.")
    assert check(rule, "Nam kéo cần. Nam giật nhẹ cần. Nam kéo mạnh. Nam khựng tay lại.")
    assert not check(rule, "Nam kéo cần. Nam kéo lần nữa. Nam dừng tay.")
    assert not check(rule, "Nam kéo hai lần. Anh dừng tay.")


def test_reject_unaccented_development_before_an_accented_cut():
    assert check("Cảnh một kết khi Lan ngồi xuống.",
                 "Lan buoc vao bep va nhin ve phia cua so. Lan ngồi xuống.")


def test_retry_reports_all_bad_scenes(project_client, monkeypatch):
    from test_outline_cut_handoff import brief
    client, _ = project_client
    url, project = brief(client)
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()
    feedback = []

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "scenes")
            data = json.loads(request.input_text)
            if "handoff_feedback" in data:
                feedback.append(data["handoff_feedback"])
            actions = ["Hà buông tay khỏi chén." if feedback else "Hà nhìn chén.", "Bà Lan ngồi xuống."]
            scenes = [dict(title="Bếp", action=a, characters=name)
                      for a, name in zip(actions, ["Hà", "Bà Lan"])]
            return StructuredResult(request.response_model(
                closing_speaker="Bà Lan" if feedback else "Mẹ", scenes=scenes), "scenes")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    result = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert result.status_code == 200, result.text
    assert "Cảnh 1" in feedback[0] and "closing_speaker" in feedback[0]
