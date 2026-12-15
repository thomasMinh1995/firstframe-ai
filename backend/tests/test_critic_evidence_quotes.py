"""An observation may quote its cited draft, never a standalone author choice."""
import json

import pytest

from test_draft_runs import begin, complete, drafting  # noqa: F401
from test_projects import develop_project, project_client, start_project  # noqa: F401


@pytest.mark.parametrize("opening,closing", [("“", "”"), ('"', '"'), ("«", "»"), ("'", "'"), ("‘", "’")])
@pytest.mark.parametrize("source", ["real", "invented", "author_only"])
def test_critic_anchor(project_client, monkeypatch, opening, closing, source):
    client, provider = project_client
    project = develop_project(client, start_project(client))
    url = f"/api/projects/{project['id']}"
    original = provider.request_structured

    def respond(request):
        result = original(request)
        review = result.output.reviews[0]
        context = json.loads(request.input_text.split("Card review context (JSON data):\n", 1)[1])
        target = next(card["text"] for card in context["cards"] if card["id"] == review.card_id)
        quote = dict(real=target, invented="Chiếc chuông tự biến mất.", author_only="Only one apartment")[source]
        assert (quote in target) == (source == "real")
        review.observation = f"Chi tiết đang xét là {opening}{quote}{closing}."
        return result

    monkeypatch.setattr(provider, "request_structured", respond)
    response = client.post(url + "/review", json={"revision": project["revision"]})
    if source == "real":
        assert response.status_code == 200
    else:
        assert response.status_code == 502
        assert client.get(url).json() == project


@pytest.mark.parametrize("message,expected", [
    ("Don't move An's bag.", 200), ("Anh em nói 'đã xong'.", 502),
    ("Mai's case isn't open.", 200), ("Ba nhận ra ‘cậu đã đi’ rồi.", 502),
    ("Không có ‘Mai’s bag’ trong thẻ.", 502), ("He didn’t open An’s bag.", 200),
    ("He said 'Mai's case isn't open.'", 502), ("Câu 'bịa' và 'bịa nữa'.", 502),
])
def test_single_quote_and_apostrophe(project_client, monkeypatch, message, expected):
    client, provider = project_client
    project = develop_project(client, start_project(client))
    url = f"/api/projects/{project['id']}"
    original = provider.request_structured

    def respond(request):
        result = original(request)
        result.output.reviews[0].observation = message
        return result

    monkeypatch.setattr(provider, "request_structured", respond)
    assert client.post(url + "/review", json={"revision": project["revision"]}).status_code == expected


@pytest.mark.parametrize("observation", ["‘Only one apartment’", "'Chiếc chuông tự biến mất.'"])
def test_automatic_review_discards_only_the_ungrounded_note(drafting, monkeypatch, observation):
    client, providers, _, _, url, _ = begin(drafting)
    original = providers[0].request_structured
    attempts = []

    def respond(request):
        result = original(request)
        if request.stage == "evaluation":
            attempts.append(request)
            result.output.reviews[0].observation = observation
        return result

    monkeypatch.setattr(providers[0], "request_structured", respond)
    run, candidate = complete(client, url)
    assert len(attempts) == 1 and run["review_error"]
    assert observation not in json.dumps(candidate["project"]["draft"], ensure_ascii=False)
    assert all(scene["blocks"] for scene in candidate["project"]["screenplay"]["scenes"])


@pytest.mark.parametrize("message,valid", [
    ("Lan hỏi 'Ai nhận thư?' Điều này phù hợp với giới hạn 'Không lộ tên người nhận.'", True),
    ("Lan hỏi “Ai nhận thư?” theo giới hạn “Không lộ tên người nhận.”", True),
    ("Phù hợp với giới hạn 'Không lộ tên người nhận.'", False),
    ("Lan hỏi 'Ai nhận thư?' rồi nói 'Không lộ tên người nhận.'", False),
    ("Lan hỏi 'Ai nhận thư?' theo giới hạn 'Không mở thư.'", False),
    ("Lan hỏi 'Ai nhận thư?' theo giới hạn 'Chưa có ai đọc thư.'", False),
    ("Lan hỏi 'Ai nhận thư?' theo giới hạn 'Ai là người nhận?'", False),
    ("Lan hỏi 'Ai mở thư?' theo giới hạn 'Không lộ tên người nhận.'", False),
])
def test_two_sources_require_explicit_attribution_and_a_draft_quote(message, valid):
    from app.application.ai_provider import MalformedProviderResponseError
    from app.application.revision_review import CardReview, validate_feedback_for_publication

    context = {"cards": [{"id": "s", "text": "Lan hỏi “Ai nhận thư?”"}],
               "decisions": [{"id": "constraint-0", "text": "Không lộ tên người nhận."},
                             {"id": "constraint-1", "text": "Không mở thư."}],
               "open_questions": ["Ai là người nhận?"]}
    review = CardReview(card_id="s", related_card_id=None, comparison="aligned", suggestion="",
                        observation=message, decision_id="constraint-0")
    if valid:
        validate_feedback_for_publication(review, [], context)
    else:
        with pytest.raises(MalformedProviderResponseError):
            validate_feedback_for_publication(review, [], context)
