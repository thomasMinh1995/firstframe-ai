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

@pytest.mark.parametrize("choice,suggestion,allowed", [
    ("Không có lời thoại.", "Thêm một câu thoại để giải thích hành động.", False),
    ("Im lặng suốt cảnh.", "Buộc nhân vật phải nói ra.", False),
    ("Có thể có thoại, nhưng không bắt buộc.", "Phải thêm lời thoại.", False),
    ("Có thể có thoại, nhưng không bắt buộc.", "Có thể dùng lời thoại hoặc giữ im lặng.", True),
    ("Có thể có thoại, nhưng không bắt buộc.", "Không cần thêm lời thoại.", True),
    ("Không có lời thoại.", "Hãy bỏ câu thoại sau nhịp quay đi.", True),
    ("Không có lời thoại.", "Cần tránh thêm câu thoại.", True),
    ("Không có lời thoại.", "Có thể thêm lời thoại trước lúc quay đi.", False),
    ("Có thể có thoại, nhưng không bắt buộc.", "Có thể thêm lời thoại ngắn.", True),
    ("No dialogue.", "Don't add a line of dialogue.", True),
    ("Cần một lượt đối đáp.", "Thêm một câu thoại để người nghe đáp lại.", True),
    ("Without dialogue.", "Add a line of dialogue.", False),
    ("No dialogue.", "Hold on the reaction.", True),
])
def test_feedback_respects_silence_and_optional_dialogue(project_client, monkeypatch, choice, suggestion, allowed):
    client, provider = project_client
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    data = payload(project)
    data["constraints"].append(choice)
    project = develop_project(client, client.put(url, json=data).json())
    original = provider.request_structured

    def respond(request):
        result = original(request)
        review = result.output.reviews[0]
        review.comparison = "mismatch"
        review.observation = "Thiếu phản ứng của người nghe."
        review.suggestion = suggestion
        for check in result.output.decision_checks:
            if check.decision_id == review.decision_id:
                check.draft_comparison = "mismatch"
            check.suggestion_comparison = "aligned"
            check.suggestion_reason = "Mô hình tự cho là an toàn."
        return result

    monkeypatch.setattr(provider, "request_structured", respond)
    response = client.post(url + "/review", json={"revision": project["revision"]})
    assert response.status_code == (200 if allowed else 502)
    if not allowed:
        assert client.get(url).json() == project
    else:
        assert response.json()["feedback"]["revision_notes"][0]["suggestion"] == suggestion
