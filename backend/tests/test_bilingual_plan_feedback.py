"""A rejected critic cannot erase the safe checkpoint or hide unsupported advice."""
import json

import pytest
from test_projects import payload, project_client, start_project

from app.application.ai_provider import (
    MalformedProviderResponseError, MissingProviderConfigurationError, ProviderRateLimitError,
    ProviderTimeoutError, ProviderRequestError, ProviderUnavailableError,
)

PRIVATE = "Cô ấy đặt lá thư lên bàn rồi chờ con về trong căn bếp."


def prepared(pair, monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    client, provider = pair
    p = start_project(client)
    url = "/api/projects/" + p["id"]
    p = client.put(url, json={**payload(p), "response_language": "en"}).json()
    p = client.post(url + "/analyze", json={"revision": p["revision"]}).json()
    return client, provider, url, p


@pytest.mark.parametrize("failure,expected", [
    (ProviderTimeoutError, "timeout"), (MissingProviderConfigurationError, "configuration"),
    (ProviderRateLimitError, "rate_limited"), (MalformedProviderResponseError, "invalid_schema"),
    (ProviderRequestError, "provider_error"), (ProviderUnavailableError, "unavailable"),
    ("schema_card", "invalid_card"), ("schema_decision", "invalid_decision"),
    ("unsafe", "unsafe_suggestion"), ("unused", "unsafe_suggestion"),
    ("duplicate", "invalid_decision"), ("bad_id", "invalid_card"), ("quote", "invalid_quote"),
    ("wrong_language", "generated_language_mismatch"), ("sample", "generated_language_mismatch"),
])
def test_critic_problem_is_specific_and_preserves_the_checkpoint(project_client, monkeypatch, failure, expected):
    client, provider, url, project = prepared(project_client, monkeypatch)
    original = provider.request_structured
    calls = []

    def respond(req):
        calls.append(req.stage)
        if req.stage == "evaluation" and isinstance(failure, type):
            raise failure(PRIVATE)
        result = original(req)
        if req.stage == "evaluation":
            review, = result.output.reviews
            checks = result.output.decision_checks
            if failure in {"schema_card", "schema_decision"}:
                data = result.output.model_dump()
                data["reviews"][0][failure[7:] + "_id"] = PRIVATE
                try:
                    req.response_model.model_validate(data)
                except ValueError as error:
                    raise MalformedProviderResponseError(PRIVATE) from error
            if failure in {"unsafe", "unused"}:
                if failure == "unsafe":
                    review.suggestion = "Add an extra action at the end."
                checks[0].suggestion_comparison = "mismatch"
            elif failure == "duplicate":
                checks[-1].decision_id = checks[0].decision_id
            elif failure == "bad_id":
                checks[0].card_ids = ["unknown"]
            elif failure == "quote":
                checks[0].draft_quote = PRIVATE
            elif failure == "sample":
                review.comparison = "uncertain"
                review.suggestion = (
                    "Would you keep the scene as it is until she takes the letter off the table, "
                    f'or would you have her say “{PRIVATE}” when she comes back into the room?'
                )
                for check in checks:
                    check.draft_comparison = "uncertain"
                    check.suggestion_comparison = "aligned"
            elif failure == "wrong_language":
                review.observation = PRIVATE
        return result

    provider.request_structured = respond
    response = client.post(url + "/plan/stream?checkpoints=true", json={"revision": project["revision"]})
    events = [json.loads(x) for x in response.text.splitlines() if x]
    checkpoint = next(e["project"] for e in events if e["type"] == "checkpoint")
    assert events[-1]["type"] == "result"
    after = events[-1]["project"]
    generation = after["plan_generations"][-1]
    assert generation["critic_status"] == "failed"
    assert generation["critic_error_code"] == expected
    assert generation["draft"] == checkpoint["draft"] == after["draft"]
    assert not after["feedback"] and PRIVATE not in response.text
    assert client.get(url).json() == after and calls == ["planning", "evaluation"]
    provider.request_structured = original
    reviewed = client.post(url + "/review", json={"revision": after["revision"]}).json()
    assert reviewed["draft"] == after["draft"] and reviewed["feedback_is_current"]
    assert reviewed["feedback"]["target_language"] == "en"
    assert reviewed["plan_generations"] == after["plan_generations"]
    assert "AFTER" in provider.requests[-1].instructions
    assert provider.requests[-1].instructions.startswith("Target response language: English")


def test_new_sample_does_not_pass_as_a_source_quote_when_reviewing_again(project_client, monkeypatch):
    client, provider, url, p = prepared(project_client, monkeypatch)
    p = client.post(url + "/plan", json={"revision": p["revision"]}).json()
    original = provider.request_structured

    def wrong(req):
        result = original(req)
        result.output.reviews[0].observation = f'“{PRIVATE}”'
        return result

    provider.request_structured = wrong
    response = client.post(url + "/review", json={"revision": p["revision"]})
    assert response.status_code == 502
    assert response.json()["code"] == "invalid_quote"
    assert client.get(url).json() == p
    assert len(provider.requests) == 4


@pytest.mark.parametrize("target,wrong", [
    ("en", PRIVATE), ("vi", "She puts the letter on the table and waits in the kitchen."),
])
def test_check_a_new_sample_even_inside_quotes(monkeypatch, target, wrong):
    from test_generate_workflow import FakeProvider
    from app.application.generated_language import GeneratedLanguageMismatch
    from app.application.workflow import create_story_generation_service
    from app.core.artifacts import PlanSection

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    provider = FakeProvider()
    original = provider.request_structured
    section = PlanSection(section_id="end", title="Ending", purpose="Image", content=wrong)
    sample = wrong

    def reply(req):
        result = original(req)
        output = result.output
        output.strengths = [f'“{wrong}”']
        output.weaknesses = []
        output.suggestions = [f'“{sample}”']
        return result

    provider.request_structured = reply
    service = create_story_generation_service(provider)
    service.review("A", "B", "C", (section,), "{}", target)
    sample = wrong + " " + wrong
    with pytest.raises(GeneratedLanguageMismatch) as failure:
        service.review("A", "B", "C", (section,), "{}", target)
    assert failure.value.field == "suggestions"
    language = "English" if target == "en" else "Vietnamese"
    assert all(r.instructions.startswith(f"Target response language: {language}") for r in provider.requests)
    assert len(provider.requests) == 2


def test_english_question_about_two_conflicting_vietnamese_choices(monkeypatch):
    from test_generate_workflow import FakeProvider
    from app.application.revision_review import review_context
    from app.application.workflow import create_story_generation_service
    from app.core.artifacts import PlanSection

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    provider = FakeProvider()
    service = create_story_generation_service(provider)
    scene = "Hà đã thắp đèn."
    choices = ["Phim dừng trước khi Hà thắp đèn.", "Phim kết thúc khi Hà đã thắp đèn."]
    section = PlanSection(section_id="end", title="Ending", purpose="Image", content=scene)
    draft = {"title": "A", "logline": "B", "sections": [dict(title="Ending", content=scene)]}
    author = {"idea": "C", "constraints": choices, "clarifications": []}
    context = review_context(draft, None, author, False)
    output = service.review("C", "A", "B", (section,), json.dumps(author), "en", context)
    assert not provider.requests
    note, = output.revision_notes
    assert note.suggestion == "Which cutoff would you like to keep?"
    assert all(choice in note.observation for choice in choices)


@pytest.mark.parametrize("english,attribution,ok", [
    (True, "following the constraint", True),
    (True, "and says", False),
    (False, "theo giới hạn", True),
])
def test_exact_foreign_constraint_needs_a_cited_card_first(monkeypatch, english, attribution, ok):
    from test_generate_workflow import FakeProvider
    from app.application.revision_review import review_context
    from app.application.review_failure import ReviewEvidenceError
    from app.application.workflow import create_story_generation_service
    from app.core.artifacts import PlanSection

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    provider = FakeProvider()
    service = create_story_generation_service(provider)
    rule = PRIVATE if english else "She puts the letter on the table and waits in the kitchen."
    draft = {"title": "A", "logline": "B", "sections": [dict(title="Ending", content="Lan.")]}
    section = PlanSection(section_id="end", title="Ending", purpose="Image", content="Lan.")
    author = {"idea": "C", "constraints": [rule], "clarifications": []}
    context = review_context(draft, None, author, not english)
    original = provider.request_structured

    def cite(req):
        result = original(req)
        result.output.reviews[0].observation = f'“Lan.” {attribution} “{rule}”'
        return result

    provider.request_structured = cite
    args = ("C", "A", "B", (section,), json.dumps(author), "en" if english else "vi", context)
    if ok:
        assert any(rule in item.message for item in service.review(*args).findings)
    else:
        with pytest.raises(ReviewEvidenceError, match="outside its cited draft"):
            service.review(*args)
