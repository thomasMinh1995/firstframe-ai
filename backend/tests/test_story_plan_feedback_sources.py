import json

import pytest

from test_projects import develop_project, payload, project_client, start_project


@pytest.mark.parametrize("endpoint", ["/plan", "/review"])
def test_unanswered_questions_reach_story_plan_critic(project_client, endpoint):
    client, provider = project_client
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    project = client.post(url + "/analyze", json={"revision": project["revision"]}).json()
    answered, pending = project["analysis"]["missing_information"]
    edited = {**payload(project), "answers": ["Cô đi ngày mai.", ""]}
    saved = client.put(url, json=edited).json()
    planned = client.post(url + "/plan", json={"revision": saved["revision"]})
    assert planned.status_code == 200, planned.status_code
    response = (client.post(url + "/review", json={"revision": planned.json()["revision"]})
                if endpoint == "/review" else planned)
    assert response.status_code == 200, response.status_code
    request = provider.requests[-1]
    assert request.stage == "evaluation"
    context = json.loads(request.input_text.split("Card review context (JSON data):\n", 1)[1])
    assert context.get("open_questions") == [pending]
    answered_items = [d for d in context["decisions"] if "question" in d]
    assert [(d["question"], d["text"]) for d in answered_items] == [(answered, "Cô đi ngày mai.")]
    assert response.json()["feedback_source"]["context"]["pending_questions"][0]["question"] == pending


@pytest.mark.parametrize(("case", "status"), [
    ("invented_quote", 502), ("author_only_quote", 502), ("foreign_card_quote", 502),
    ("target_quote", 200), ("uncertainty_as_weakness", 502),
    ("claim_without_violation_or_pair", 502), ("adjacent_pair", 200),
    ("choose_for_author", 502), ("neutral", 200), ("neutral_question", 200),
])
def test_review_publishes_only_supported_feedback(project_client, monkeypatch, case, status):
    client, provider = project_client
    project = develop_project(client, start_project(client))
    url = f"/api/projects/{project['id']}"
    original = provider.request_structured
    calls_before = len(provider.requests)

    def respond(request):
        result = original(request)
        review = result.output.reviews[0]
        context = json.loads(request.input_text.split("Card review context (JSON data):\n", 1)[1])
        selected = next(check for check in result.output.decision_checks
                        if check.decision_id == review.decision_id)
        if case.endswith("_quote"):
            target = next(card["text"] for card in context["cards"] if card["id"] == review.card_id)
            quote = {
                "invented_quote": "Chiếc chuông tự biến mất.",
                "author_only_quote": "Only one apartment",
                "foreign_card_quote": next(card["text"] for card in context["cards"]
                                           if card["id"] not in (review.card_id, review.related_card_id)
                                           and card["text"] not in target),
                "target_quote": target,
            }[case]
            review.observation = f"Chi tiết đang xét là “{quote}”."
        elif case in {"neutral", "neutral_question", "choose_for_author"}:
            review.comparison = "uncertain"
            selected.draft_comparison = "uncertain"
            if case != "neutral":
                review.suggestion = ("Bạn muốn dừng ở đâu?" if case == "neutral_question"
                                     else "Hãy chốt luôn kết thúc có hậu.")
                for check in result.output.decision_checks:
                    check.suggestion_comparison = "aligned"
        else:
            review.comparison = "mismatch"
            review.related_card_id = None
            review.observation = "Bản thảo vượt ngoài ý đồ đã chọn."
            review.suggestion = "Cân nhắc giữ lại điểm dừng."
            for check in result.output.decision_checks:
                check.suggestion_comparison = "aligned"
            if case == "uncertainty_as_weakness":
                selected.draft_comparison = "uncertain"
            if case == "adjacent_pair":
                order = [card for passage in context["passages"] for card in passage["card_ids"]]
                index = order.index(review.card_id)
                review.related_card_id = order[index + 1] if index + 1 < len(order) else order[index - 1]
        return result

    monkeypatch.setattr(provider, "request_structured", respond)
    response = client.post(url + "/review", json={"revision": project["revision"]})
    assert len(provider.requests) == calls_before + 1
    assert response.status_code == status
    reopened = client.get(url).json()
    if status == 502:
        assert reopened == project
    else:
        assert reopened["draft"] == project["draft"]
        assert reopened["feedback_source"]["draft"] == project["draft"]
        if case.startswith("neutral"):
            assert reopened["feedback"]["passed"] is None
            assert not any(item["severity"] == "warning" for item in reopened["feedback"]["findings"])


@pytest.mark.parametrize("model", ["qwen2.5:7b", "qwen3.5:9b-q4_K_M"])
@pytest.mark.parametrize("conflict", [True, False])
def test_qwen_checks_author_conflict_before_recommending_an_edit(conflict, model, monkeypatch):
    from test_ollama_provider import install_response
    from app.application.dataset_corrections import validate_corrections
    from app.application.revision_review import review_context
    from app.application.workflow import create_story_generation_service
    from app.core.artifacts import PlanSection
    from app.infrastructure.ollama_provider import OllamaProvider, OllamaProviderConfig

    scene = "Hà kéo rèm rồi buộc rèm lại."
    author = {"idea": "Hai người chờ.", "clarifications": [],
              "constraints": ["Phim dừng trước khi Hà kéo rèm."]}
    if conflict:
        author["constraints"].append("Phim kết thúc khi Hà đã kéo và buộc rèm.")
    draft = {"title": "Chờ", "logline": "Hai người chờ.",
             "sections": [{"title": "Ending", "purpose": "", "content": scene}]}
    context = review_context(draft, None, author, True)
    correction = "Bỏ hành động kéo rèm, giữ điểm cắt mà tác giả chọn."
    data = {
        "draft_checks": {
            "idea": {"draft_comparison": "not_applicable", "card_ids": [],
             "evidence_card_id": None, "draft_reason": "Chi tiết không ảnh hưởng tiền đề."},
            "constraint-0": {"draft_comparison": "mismatch", "card_ids": ["section-0"],
                             "evidence_card_id": "section-0", "draft_reason": "Hà đã kéo rèm, vượt điểm cắt đã nêu."},
        },
        "assessment": {
            "anchor": "section-0", "decision_id": "constraint-0",
            "comparison": "mismatch", "observation": "Hà đã kéo rèm sau điểm cắt đã chọn.",
            "suggestion": correction,
            "edit_checks": {
                "idea": {"effect": "unaffected",
                         "suggestion_reason": "Bỏ một động tác không đổi tiền đề."},
                "constraint-0": {"effect": "preserves_choice",
                                 "suggestion_reason": "Dừng trước hành động mà tác giả muốn để sau điểm cắt."},
            },
        },
    }

    class Qwen(OllamaProvider):
        requests = []

        def request_structured(self, request):
            self.requests.append(request)
            assert not conflict, "Do not ask the critic to choose between opposite cut points."
            assert request.response_model.__name__ == "OrderedStoryReview"
            with pytest.raises(ValueError):
                request.response_model.model_validate({
                    **data, "assessment": {**data["assessment"], "suggestion": ""},
                })
            with pytest.raises(ValueError):
                request.response_model.model_validate({
                    **data, "assessment": {**data["assessment"], "edit_checks": {}},
                })
            return super().request_structured(request)

    calls = install_response(monkeypatch, {"done": True, "message": {"content": json.dumps(data)}})
    provider = Qwen(OllamaProviderConfig(model=model))
    evaluation = create_story_generation_service(provider).review(
        author["idea"], draft["title"], draft["logline"],
        (PlanSection(section_id="section-0", **draft["sections"][0]),),
        json.dumps(author), response_language="vi", review_context=context,
    )
    note, = evaluation.revision_notes
    assert note.targets[0].quote == scene
    if conflict:
        assert evaluation.passed is None and not provider.requests and not calls
        assert note.suggestion.endswith("?") and "Giới hạn 1" in note.observation and "Giới hạn 2" in note.observation
        return
    assert evaluation.passed is False and note.suggestion == correction
    request, = provider.requests
    (_, options), = calls
    assert options["json"].get("think") is (False if model == "qwen3.5:9b-q4_K_M" else None)
    schema = request.response_model.model_json_schema()
    fields = schema["$defs"]
    assert list(fields["DraftChecks"]["properties"]) == ["constraint-0", "idea"]
    assert list(fields["EditChecks"]["properties"]) == ["constraint-0", "idea"]
    assert next(iter(fields["_EditCheck"]["properties"])) == "suggestion_reason"
    step = dict(stage="evaluation", status="completed", output={},
                request=dict(response_schema=schema, input_text=request.input_text))
    assert validate_corrections(dict(status="completed", steps=[step]), {"0": data}) == {"0": data}
