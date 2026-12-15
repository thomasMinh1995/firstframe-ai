import json
import unicodedata
from uuid import uuid4

import pytest

from app.api.routes import projects
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import outline_cut_problem
from test_outline_cut_handoff import brief, project_client  # noqa: F401
from test_staging_scene_evidence import scene, source


@pytest.mark.parametrize("tail", [
    " rồi đứng lặng lẽ nhìn xuống chiếc túi.", ", nhìn xuống.", ", Lan nhìn lại.",
    " và thở dài.", " và dừng tay thêm lần nữa.", ". Lan nhìn xuống.",
])
@pytest.mark.parametrize("form", ["NFC", "NFD"])
def test_stop_then_reaction_reports_line_and_offending_tail(form, tail):
    action = "Lan kéo hai lần. Lan dừng tay" + tail
    issue = outline_cut_problem(source("Lan kéo hai lần. Cảnh một kết khi Lan dừng tay."),
                                [scene(unicodedata.normalize(form, action))])
    assert issue and "Cảnh 1" in issue and "câu 2" in issue
    assert tail.lstrip(" ,.").rstrip(".") in issue


@pytest.mark.parametrize("end", [
    "Lan dừng tay.", "Lan dừng tay, khay vẫn nằm nguyên.", "Lan dừng tay vì nan bị kẹt.",
    "Lan nhìn xuống rồi dừng tay.", "Lan dừng tay, mắt vẫn nhìn vào khay.",
])
def test_concurrent_state_and_earlier_gaze_do_not_trigger_retry(end):
    assert not outline_cut_problem(source("Cảnh một kết khi Lan dừng tay."), [scene(end)])


def test_wrong_kind_of_hand_stop_still_explains_tail():
    text = "Lan buông tay khỏi cần khóa rồi đứng lặng lẽ nhìn xuống chiếc túi."
    issue = outline_cut_problem(source("Cảnh một dừng khi Lan chịu dừng tay vì khóa mắc."),
                               [scene(unicodedata.normalize("NFD", text))])
    assert "Lan chịu dừng tay" in issue and "đứng lặng lẽ nhìn xuống chiếc túi" in issue


@pytest.mark.parametrize("repeat", [False, True])
def test_send_targeted_feedback_once_then_stop(project_client, monkeypatch, repeat):
    client, _ = project_client
    url, draft = brief(client)
    outline = client.post(url + "/scene-outline", json={"revision": draft["revision"]}).json()
    calls = []

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "test")
            calls.append(json.loads(request.input_text))
            action = "Hà buông tay khỏi chén."
            if len(calls) == 1 or repeat:
                action = unicodedata.normalize("NFD" if len(calls) == 1 else "NFC",
                                               "Hà buông tay khỏi chén rồi nhìn mẹ.")
            return StructuredResult(request.response_model(closing_speaker="Bà Lan", scenes=[
                {"title": "Bếp", "characters": "Hà", "action": action},
                {"title": "Hỏi", "characters": "Hà, Bà Lan", "action": "Bà Lan hỏi: “Mai con đi à?”."},
            ]), "test")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    result = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list"})
    assert len(calls) == 2 and "handoff_feedback" not in calls[0]
    feedback = calls[1]["handoff_feedback"]
    assert "câu 1" in feedback and "nhìn mẹ" in feedback and "Hà buông tay khỏi chén" in feedback
    if repeat:
        assert result.status_code == 422 and "lặp lại" in result.json()["detail"]
    else:
        assert result.status_code == 200
        assert result.json()["scene_proposals"][-1]["scenes"][0]["action"] == "Hà buông tay khỏi chén."


@pytest.mark.parametrize("second,ok", [
    ("dùng tay kia kéo mạnh lần thứ hai", True),
    ("dùng tay còn lại kéo dây lần nữa", True),
    ("chưa dùng tay kia kéo", False),
    ("ông Hải dùng tay kia kéo", False),
    ("dùng tay kia giữ khóa kéo", False),
    ("dùng tay kia kéo hai lần", False),
])
def test_retry_counts_the_same_actors_other_hand(second, ok):
    action = f"Lan kéo dây. Lan giữ túi bằng một tay rồi {second}. Lan dừng tay."
    ctx = source("Lan kéo hai lần. Cảnh một dừng khi Lan dừng tay.")
    assert (outline_cut_problem(ctx, [scene(unicodedata.normalize("NFD", action))]) is None) is ok


def test_flexible_whitespace_and_wrong_actor_with_modifier():
    ctx = source("Cảnh một kết khi Lan dừng tay.")
    assert not outline_cut_problem(ctx, [scene("Lan dừng  tay.")])
    assert outline_cut_problem(ctx, [scene("Lan dừng  tay và nhìn xuống.")])
    assert outline_cut_problem(ctx, [scene("Ông Hải nhẹ nhàng dừng tay.")])
