"""A valid response from either Gemini transport can still contradict an author choice."""
import json

import httpx
import pytest
from test_draft_runs import begin, complete, drafting  # noqa: F401
from test_projects import payload, project_client, start_project  # noqa: F401

from app.api.routes import projects
from app.application import draft_workflow, workflow
from app.application.ai_provider import ProviderTimeoutError
from app.application.review_failure import ReviewEvidenceError
from app.infrastructure.gemini_provider import GeminiProvider
from app.infrastructure.vertex_transport import VertexTransport


def answer(body, case):
    text = body["contents"][0]["parts"][0]["text"]
    context = json.loads(text.split("Card review context (JSON data):\n", 1)[1])
    card = context["cards"][0]
    ids = [d["id"] for d in context["decisions"]]
    assert ids == ["idea", "constraint-0", "constraint-1", "constraint-2"]
    after = ["aligned"] * 4
    if case == "conflicts":
        after = ["mismatch", "aligned", "mismatch", "mismatch"]
    elif case == "uncertain":
        after[2] = "uncertain"
    review = {
        "card_id": card["id"], "related_card_id": None, "decision_id": ids[1], "comparison": "mismatch",
        "observation": "Cần làm rõ bối cảnh.", "suggestion": "Giữ hành động ở quầy vé.",
    }
    checks = [{
        "decision_id": key, "card_ids": [card["id"]],
        "draft_quote": "Không có trong thẻ." if case == "quote" else card["text"],
        "draft_comparison": "mismatch" if key == ids[1] else "aligned", "draft_reason": "Kiểm bản gốc.",
        "suggestion_comparison": label, "suggestion_reason": "Kiểm sau sửa.",
    } for key, label in zip(ids, after, strict=True)]
    data = {"reviews": [review], "decision_checks": checks, "passed": False, "rubric_scores": None}
    return httpx.Response(200, json={"candidates": [{"finishReason": "STOP",
        "content": {"parts": [{"text": json.dumps(data)}]}}]})


@pytest.mark.parametrize("backend", ["vertex", "developer"])
@pytest.mark.parametrize("stream", [False, True])
@pytest.mark.parametrize("case,code", [("conflicts", "unsafe_suggestion"), ("uncertain", "unsafe_suggestion"),
                                       ("quote", "invalid_quote"), ("safe", None)])
def test_plan_suggestion(project_client, monkeypatch, backend, stream, case, code):  # noqa: F811
    client, _ = project_client
    p = start_project(client)
    url = "/api/projects/" + p["id"]
    p = client.put(url, json={**payload(p), "response_language": "vi",
        "constraints": ["Chỉ ở quầy vé", "Hai người, không thoại", "Dưới một phút"]}).json()
    for step in ("analyze", "plan"):
        p = client.post(f"{url}/{step}", json={"revision": p["revision"]}).json()
    assert p["feedback_is_current"]
    calls = []

    def reply(body):
        calls.append(body)
        return answer(body, case)

    monkeypatch.setattr(VertexTransport, "post", lambda self, model, body, timeout: reply(body))
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: reply(kw["json"]))
    options = {"vertex": VertexTransport("offline-test", "global")} if backend == "vertex" else {"api_key": "stub"}
    provider = GeminiProvider("gemini-3.5-flash-lite", **options)
    monkeypatch.setattr(projects, "get_story_generation_service", lambda: workflow.create_story_generation_service(provider))
    response = client.post(url + ("/review/stream" if stream else "/review"), json={"revision": p["revision"]})
    assert len(calls) == 1
    assert response.status_code == (200 if stream or not code else 502)
    result = json.loads(response.text.splitlines()[-1]) if stream else response.json()
    if code:
        assert result["code"] == code
        assert not stream or result["type"] == "error"
        assert "quầy vé" not in response.text and "draft_quote" not in response.text
        assert client.get(url).json() == p
    else:
        after = result["project"] if stream else result
        assert after["feedback_is_current"] and after["draft"] == p["draft"]
        assert after["revision"] > p["revision"]


@pytest.mark.parametrize("scene_failure", [False, True])
def test_unsafe_plan_warning_survives_scene_reviews(drafting, monkeypatch, scene_failure):  # noqa: F811
    client, providers, project, _, url, _ = begin(drafting)
    original = providers[0].request_structured
    attempts = []

    def respond(request):
        if request.stage == "evaluation":
            attempts.append(request.stage)
            raise ReviewEvidenceError("unsafe_suggestion", "private provider detail")
        return original(request)

    monkeypatch.setattr(providers[0], "request_structured", respond)
    if scene_failure:
        providers[3].error = ProviderTimeoutError("unrelated failure")
    run, saved = complete(client, url)
    items = {i["id"]: i for i in run["workflow_items"]}
    assert items["plan_review"]["status"] == "warning"
    assert items["plan_review"]["error_code"] == "unsafe_suggestion"
    assert items["review"]["error_code"] == ("review_unavailable" if scene_failure else None)
    assert run["review_error_code"] == "incomplete" and "private provider detail" not in str(run)
    assert saved["project"]["draft"] and saved["project"]["screenplay"]["scenes"] and not saved["plan_review"]
    assert client.get(url).json() == run and client.get(url + "/candidate").json() == saved
    assert not client.get("/api/projects/" + project["id"]).json()["draft"]
    assert attempts == ["evaluation"]


def test_only_the_typed_plan_failure_gets_the_specific_code():
    error = ReviewEvidenceError("unsafe_suggestion", "private provider detail")
    run = {"cancel_requested": True}
    assert draft_workflow._review_failure(run, error, plan=True) == ("cancelled", "cancelled")
    assert "review_error" not in run
    run["cancel_requested"] = False
    assert draft_workflow._review_failure(run, error) == ("warning", "review_unavailable")
    error = ReviewEvidenceError("invalid_decision", "unsafe_suggestion")
    assert draft_workflow._review_failure(run, error, plan=True) == ("warning", "review_unavailable")
