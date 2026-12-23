"""A valid response from either Gemini transport can still contradict an author choice."""
import json

import httpx
import pytest
from test_draft_runs import begin, complete, drafting  # noqa: F401
from test_projects import payload, project_client, start_project  # noqa: F401

from app.api.routes import draft_runs, projects
from app.api.schemas.projects import ProjectResponse, StoryDraft
from app.application import draft_workflow, workflow
from app.application.ai_provider import ProviderMetadata, ProviderTimeoutError
from app.application.review_failure import ReviewEvidenceError
from app.infrastructure.gemini_provider import GeminiProvider
from app.infrastructure.vertex_transport import VertexTransport


def answer(body, case, english=False):
    text = body["contents"][0]["parts"][0]["text"]
    context = json.loads(text.split("Card review context (JSON data):\n", 1)[1])
    card = context["cards"][0]
    ids = [d["id"] for d in context["decisions"]]
    assert ids == ["idea", "constraint-0", "constraint-1", "constraint-2"]
    after = ["aligned"] * 4
    if case == "conflicts":
        after = ["mismatch", "aligned", "mismatch", "mismatch"]
    elif case in {"uncertain", "mismatch", "not_applicable"}:
        after[2] = case
    review = {
        "card_id": card["id"], "related_card_id": None, "decision_id": ids[1], "comparison": "mismatch",
        "observation": "Cần làm rõ bối cảnh.", "suggestion": "Giữ hành động ở quầy vé.",
    }
    if english:
        review.update(observation="The setting conflicts with the location you chose.",
                      suggestion="Keep the action at the ticket counter.")
    if case == "cards":
        review.update(
            observation=("Six cards in three acts exceed the two-scene limit." if english else
                         "Sáu thẻ ở ba phần vượt quy định hai cảnh."),
            suggestion="Merge these into two scenes." if english else "Gộp thành hai cảnh.",
        )
    elif case == "dialogue":
        review["suggestion"] = "Thêm lời thoại cho Mai."
    elif case == "cut":
        review["suggestion"] = "Thêm một cái nhìn sau câu thoại cuối."
    checks = [{
        "decision_id": key, "card_ids": [card["id"]],
        "draft_quote": "Không có trong thẻ." if case == "quote" else card["text"],
        "draft_comparison": "mismatch" if key == ids[1] else "aligned", "draft_reason": "Kiểm bản gốc.",
        "suggestion_comparison": label, "suggestion_reason": "Kiểm sau sửa.",
    } for key, label in zip(ids, after, strict=True)]
    data = {"reviews": [review], "decision_checks": checks, "passed": False, "rubric_scores": None}
    return httpx.Response(200, json={"candidates": [{"finishReason": "STOP",
        "content": {"parts": [{"text": json.dumps(data)}]}}]})


def mock_gemini(monkeypatch, backend, case, english=False):
    calls = []

    def reply(body):
        calls.append(body)
        return answer(body, case, english)

    monkeypatch.setattr(VertexTransport, "post", lambda self, model, body, timeout: reply(body))
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: reply(kw["json"]))
    options = {"vertex": VertexTransport("offline-test", "global")} if backend == "vertex" else {"api_key": "stub"}
    with monkeypatch.context() as limits:
        limits.setenv("FIRSTFRAME_ENV", "staging")
        limits.setenv("GEMINI_MAX_CALLS", "1")
        limits.setenv("GEMINI_RUN_OUTPUT_TOKENS", "4096")
        provider = GeminiProvider("gemini-3.5-flash-lite", **options)
    monkeypatch.setattr(projects, "get_story_generation_service", lambda: workflow.create_story_generation_service(provider))
    return calls


@pytest.mark.parametrize("backend", ["vertex", "developer"])
@pytest.mark.parametrize("stream", [False, True])
@pytest.mark.parametrize("case,code", [("conflicts", "unsafe_suggestion"), ("uncertain", "unsafe_suggestion"),
                                       ("mismatch", "unsafe_suggestion"), ("not_applicable", None),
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
    calls = mock_gemini(monkeypatch, backend, case)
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


def saved_plan(english, case):
    idea = "Mai returns a ticket." if english else "Mai trả lại vé."
    scene = "Mai returns a ticket on the platform." if english else "Mai trả vé ở sân ga."
    choices = (["Stay at the ticket counter.", "No dialogue", "Under one minute."] if english else
               ["Chỉ ở quầy vé.", "Không thoại", "Dưới một phút."])
    if case == "cut":
        choices[1] = 'Câu thoại cuối là “Mẹ có ở lại không?”. Cắt ngay sau câu này.'
        scene += ' Hà hỏi: “Mẹ có ở lại không?”.'
    if case == "cards":
        choices[0] = "Exactly two scenes." if english else "Đúng hai cảnh."
    draft = StoryDraft(title="Mai", logline=idea, sections=[{"title": "Ending", "purpose": "End", "content": scene}])
    project = ProjectResponse(id="tickets", updated_at="2026-12-19", title=draft.title, idea=idea,
                              response_language="en" if english else "vi", constraints=choices, draft=draft)
    projects.get_project_store().create(project.model_dump(mode="json", exclude_computed_fields=True))
    return "/api/projects/" + project.id


@pytest.mark.parametrize("backend", ["vertex", "developer"])
@pytest.mark.parametrize("trial", ["true", "false"])
@pytest.mark.parametrize("english", [False, True])
def test_gemini_compares_before_and_after_exactly_once(project_client, monkeypatch, backend, trial, english):  # noqa: F811
    client, _ = project_client
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", trial)
    url = saved_plan(english, "safe")
    calls = mock_gemini(monkeypatch, backend, "safe", english)
    before = client.get(url).json()
    result = client.post(url + "/review", json={"revision": before["revision"]})
    assert result.status_code == 200, result.text
    assert result.json()["feedback_is_current"] and result.json()["draft"] == before["draft"]
    body, = calls
    assert body["generationConfig"]["maxOutputTokens"] == 4096
    prompt = body["systemInstruction"]["parts"][0]["text"]
    assert prompt.count("Check two states." if english else "Tách hai lần kiểm.") == 1
    assert prompt.count("AFTER it" if english else "SAU khi") == 1
    assert prompt.count("what changes and what stays" if english else "điều thay đổi và điều giữ nguyên") == 1
    assert ("A paraphrase" in prompt if english else "khác cách diễn đạt" in prompt) == (trial == "true")
    assert prompt.count("Cards are evidence" if english else "Thẻ dùng để dẫn chứng") == 1
    assert ("Keep the full -part- suffix" if english else "Giữ nguyên hậu tố -part-") in prompt


@pytest.mark.parametrize("backend", ["vertex", "developer"])
@pytest.mark.parametrize("stream", [False, True])
@pytest.mark.parametrize("english", [False, True])
def test_layout_claim_does_not_replace_saved_work(project_client, monkeypatch, backend, stream, english):
    client, _ = project_client
    url = saved_plan(english, "cards")
    before = client.get(url).json()
    calls = mock_gemini(monkeypatch, backend, "cards", english)
    response = client.post(url + ("/review/stream" if stream else "/review"), json={"revision": before["revision"]})
    assert response.status_code == (200 if stream else 502)
    result = json.loads(response.text.splitlines()[-1]) if stream else response.json()
    assert result["code"] == "invalid_decision"
    assert not stream or result["type"] == "error"
    assert len(calls) == 1 and client.get(url).json() == before


@pytest.mark.parametrize("case", ["dialogue", "cut"])
@pytest.mark.parametrize("trial", ["true", "false"])
def test_even_aligned_labels_cannot_override_the_author(project_client, monkeypatch, case, trial):  # noqa: F811
    client, _ = project_client
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", trial)
    url = saved_plan(False, case)
    calls = mock_gemini(monkeypatch, "vertex", case)
    before = client.get(url).json()
    response = client.post(url + "/review", json={"revision": before["revision"]})
    assert response.status_code == 502 and response.json()["code"] == "unsafe_suggestion"
    assert client.get(url).json() == before and len(calls) == 1


@pytest.mark.parametrize("trial", ["true", "false"])
def test_other_providers_keep_their_existing_instructions(project_client, monkeypatch, trial):  # noqa: F811
    client, provider = project_client
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", trial)
    url = saved_plan(True, "safe")
    p = client.get(url).json()
    assert client.post(url + "/review", json={"revision": p["revision"]}).status_code == 200
    request, = provider.requests
    assert request.instructions.count("Check two states.") == int(trial == "true")
    assert "what changes and what stays" not in request.instructions
    assert "Cards are evidence" not in request.instructions
    assert "gemini_plan_review" not in draft_workflow.configuration([provider])


@pytest.mark.parametrize("legacy", [True, False])
def test_stale_gemini_prompt_blocks_resume_without_sending(drafting, monkeypatch, legacy):  # noqa: F811
    _, providers = drafting
    monkeypatch.setattr(providers[0], "metadata", ProviderMetadata("gemini", "stub"))
    client, _, project, _, url, body = begin(drafting)
    store = draft_runs.store()
    candidate = client.get(url + "/candidate").json()
    counts = [len(p.requests) for p in providers]
    assert client.get(url).json()["can_continue"]
    if legacy:
        store.change(project["id"], body["request_id"], lambda run: run["config"].pop("gemini_plan_review", None))
    else:
        monkeypatch.setattr(draft_workflow, "card_review_guidance", lambda **kw: "new policy")
    state = client.get(url).json()
    assert not state["can_continue"] and state["continue_block_reason"] == "configuration_changed"
    reply = client.post(url + "/continue", json={"candidate_revision": candidate["revision"]})
    assert reply.status_code == 409
    assert [len(p.requests) for p in providers] == counts and client.get(url + "/candidate").json() == candidate


def test_fresh_draft_uses_the_same_rules_once_after_resuming(drafting, monkeypatch):  # noqa: F811
    _, providers = drafting
    monkeypatch.setattr(providers[0], "metadata", ProviderMetadata("gemini", "stub"))
    client, _, _, _, url, _ = begin(drafting)
    run, saved = complete(client, url)
    review, = [r for r in providers[0].requests if r.stage == "evaluation"]
    assert review.instructions.count("Tách hai lần kiểm.") == 1
    assert saved["plan_review"] and not run["review_error"]
    assert client.get(url).json() == run
    assert [r.stage for r in providers[0].requests].count("evaluation") == 1
