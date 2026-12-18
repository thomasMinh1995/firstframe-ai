"""Keep the author brief, including its locks, separate from generated prose."""

import pytest
from test_generate_workflow import FakeProvider
from test_mixed_scene_cuts import IDEA, RULES, OPEN
from test_projects import payload, project_client, start_project

from app.application.ai_provider import ProviderMetadata
from app.application.workflow import create_story_generation_service
from app.core.artifacts import Constraint

VI = "Người mẹ đang chờ con trong căn bếp của gia đình."
EN = "The mother waits for her daughter in the kitchen."


@pytest.fixture(autouse=True)
def trial(monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")


@pytest.mark.parametrize("profile", ["default", "qwen", "override"])
def test_language_precedes_data_and_overrides_without_losing_source(profile):
    provider = FakeProvider()
    if profile == "qwen":
        provider.metadata = ProviderMetadata("ollama", "qwen2.5:3b")
    overrides = {"story_mentor": "Test mentor", "story_planner": "Test plan"} if profile == "override" else {}
    service = create_story_generation_service(provider, prompt_overrides=overrides)
    prompt = VI + ' Giữ nguyên tựa phim “Khi mẹ chờ con”.'
    run = service.generate(prompt, response_language="en")
    assert run.story_plan.title == "Khi mẹ chờ con"
    assert [r.stage for r in provider.requests] == ["reasoning", "planning", "evaluation"]
    for r in provider.requests[:2]:
        assert r.instructions.startswith("Target response language: English")
        assert r.input_text.startswith("Target response language: English")
        assert prompt in r.input_text
    if overrides:
        assert all(word in r.instructions for word, r in zip(overrides.values(), provider.requests))


def test_source_cuts_reach_english_planner_without_copying_vietnamese_action_into_english():
    provider = FakeProvider()
    service = create_story_generation_service(provider)
    run = service.plan(IDEA, (), tuple(Constraint(name="rule", value=x) for x in RULES), "en")
    sent = provider.requests[0].input_text
    assert all(item in sent for item in [IDEA, *RULES])
    assert "scene progression is already fixed" in sent
    assert OPEN not in " ".join(s.content for s in run.story_plan.sections)
    assert len(provider.requests) == 2


@pytest.mark.parametrize("stage,field", [
    ("analyze", "summary"), ("clarify", "missing_information"), ("analyze", "ai_suggestions"),
    ("plan", "logline"), ("plan", "sections"), ("plan", "title"), ("analyze", "notes"),
])
def test_mismatch_never_advances_the_checkpoint(project_client, stage, field):
    client, provider = project_client
    project = start_project(client)
    url = "/api/projects/" + project["id"]
    p = client.put(url, json={**payload(project), "idea": VI, "response_language": "en"}).json()
    if stage == "plan":
        p = client.post(url + "/analyze", json={"revision": p["revision"]}).json()
    before = len(provider.requests)
    original = provider.request_structured

    def respond(request):
        result = original(request)
        output = result.output
        if field == "summary":
            output.summary = VI
        elif field == "notes":
            output.notes[0].content = VI
        elif field in {"missing_information", "ai_suggestions"}:
            setattr(output, field, [VI])
        elif request.stage == "planning":
            if field == "title":
                output.story_plan.working_title.title = VI
            elif field == "logline":
                output.story_plan.logline.text = VI
            else:
                output.story_plan.ending.resolution = VI
        return result

    provider.request_structured = respond
    reply = client.post(f"{url}/{stage}", json={"revision": p["revision"]})
    assert reply.status_code == 502
    assert reply.json()["code"] == "generated_language_mismatch"
    assert VI not in reply.text
    assert client.get(url).json() == p
    assert len(provider.requests) == before + 1


def test_english_brief_can_ask_a_vietnamese_question_and_keep_english_answer(project_client):
    client, provider = project_client
    project = start_project(client)
    url = "/api/projects/" + project["id"]
    p = client.put(url, json={**payload(project), "idea": EN, "response_language": "en"}).json()
    p = client.post(url + "/analyze", json={"revision": p["revision"]}).json()
    before = p["analysis"]["missing_information"]

    def respond(req):
        provider.requests.append(req)
        from app.application.ai_provider import StructuredResult
        return StructuredResult(req.response_model(summary=VI, missing_information=["Con gái muốn chờ ai?"]), "local")

    provider.request_structured = respond
    answers = [EN] + [""] * (len(before)-1)
    p = client.put(url, json={**payload(p), "answers": answers, "response_language": "vi"}).json()
    p = client.post(url + "/clarify", json={"revision": p["revision"]}).json()
    assert p["analysis"]["missing_information"][0] == before[0]
    assert p["answers"][0] == EN
    assert p["analysis"]["missing_information"][-1] == "Con gái muốn chờ ai?"
    assert p["analysis"]["target_language"] == "vi"
    assert "Target response language: Vietnamese" in provider.requests[-1].instructions


@pytest.mark.parametrize("rule,expected", [
    ("Keep the exact film title “Rain” or “Sun”.", "Before She Leaves"),
    ("Keep the exact film title “Mẹ vẫn chờ con về”.", "Mẹ vẫn chờ con về"),
    ("Do not keep the exact film title “Mây”.", "Before She Leaves"),
    ("Có thể đặt tựa phim “Bờ đê”.", "Before She Leaves"),
    ("Giữ nguyên tựa phim “Sông”. Giữ nguyên tựa phim “Núi”.", "Before She Leaves"),
])
def test_titles_need_explicit_unambiguous_evidence(rule, expected):
    provider = FakeProvider()
    service = create_story_generation_service(provider)
    run = service.plan(EN, (), (Constraint(name="rule", value=rule),), "en")
    assert run.story_plan.title == expected
    assert rule in provider.requests[0].input_text


def test_disabled_trial_keeps_the_existing_prompt_and_accepts_legacy_results(monkeypatch):
    monkeypatch.delenv("FIRSTFRAME_BILINGUAL_AI")
    provider = FakeProvider()
    service = create_story_generation_service(provider, prompt_overrides={"story_mentor": "Legacy prompt"})
    run = service.generate(VI, response_language="vi")
    assert run.story_plan.title == "Before She Leaves"
    assert provider.requests[0].instructions == "Legacy prompt"
    assert len(provider.requests) == 3


def test_a_correct_long_final_image_cannot_hide_a_wrong_resolution():
    from app.application.generated_language import GeneratedLanguageMismatch
    provider = FakeProvider()
    service = create_story_generation_service(provider)
    original = provider.request_structured

    def different_languages(req):
        result = original(req)
        if req.stage == "planning":
            ending = result.output.story_plan.ending
            ending.resolution, ending.final_image = VI, EN * 10
        return result

    provider.request_structured = different_languages
    with pytest.raises(GeneratedLanguageMismatch):
        service.plan(EN, (), (), "en")
    assert [r.stage for r in provider.requests] == ["planning"]


def test_same_quoted_line_and_technical_term_in_a_new_english_section():
    provider = FakeProvider()
    service = create_story_generation_service(provider)
    original = provider.request_structured
    line = f'“{VI}”'

    def respond(req):
        result = original(req)
        if req.stage == "planning":
            result.output.story_plan.ending.resolution = f'The lab coach reads the sign aloud. {line}'
        return result

    provider.request_structured = respond
    run = service.plan(f'Giữ thuật ngữ lab coach và câu trích {line}', (), (), "en")
    ending = next(section.content for section in run.story_plan.sections if section.title == "Ending")
    assert "lab coach" in ending and line in ending
    assert line in provider.requests[0].input_text
