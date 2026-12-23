"""Exercise the candidate through the public service and existing project snapshots."""
import json
import logging
from io import BytesIO
from unicodedata import normalize

import pytest
from pydantic import ValidationError
from pypdf import PdfReader
from test_generate_workflow import FakeProvider
from test_projects import payload, project_client, start_project  # noqa: F401
from test_qwen_writing_profile import FLAG, LARGE, MODELS, PARENT, SMALL, fixtures
from test_scene_outline import scene, update
from test_screenplay_pdf import exported
from test_screenplay_selection import select
from test_screenplays import block, edit, start

from app.application.ai_provider import ProviderMetadata, ProviderTimeoutError, StructuredResult
from app.application.generated_language import GeneratedLanguageMismatch
from app.application.intent_validation import IntentConflict
from app.application.workflow import create_story_generation_service
from app.core.artifacts import Constraint

IDEA = "One moment. Mira takes the ticket. Mira has not decided whether to leave or stay."
SHORT = {"title": "Blue", "logline": "Mira waits at the door and holds the ticket.",
         "beginning": "Mira takes the ticket.", "middle": "She looks at the door.",
         "last_visible_beat": "The ticket is still in her hand."}
NAMES = ["Beginning", "Middle", "Ending"]


def setup(monkeypatch, p, *, model=SMALL, enabled=True, changes=None, timeout=False):
    monkeypatch.setattr("app.application.writing_profile.CANDIDATES", {})  # isolated PR18 arm
    monkeypatch.setenv(PARENT, "true")
    monkeypatch.setenv(FLAG, str(enabled).lower())
    fixtures(monkeypatch, [p])
    p.metadata = ProviderMetadata("ollama", model)
    p.local_model_digest = lambda: MODELS[model]
    original = p.request_structured

    def respond(req):
        if req.stage == "planning" and "last_visible_beat" in req.response_model.model_fields:
            p.requests.append(req)
            if timeout:
                raise ProviderTimeoutError("timeout")
            return StructuredResult(output=req.response_model(**{**SHORT, **(changes or {})}), model=model)
        return original(req)
    monkeypatch.setattr(p, "request_structured", respond)
    return create_story_generation_service(p)


@pytest.mark.parametrize("model", [SMALL, LARGE])
@pytest.mark.parametrize("idea", [IDEA, "Trong một khoảnh khắc, Mira cầm tấm vé.", "Mira takes the ticket, then looks up.", "Mira opens the door."])
def test_three_beats_one_send_title_questions_and_cards(monkeypatch, model, idea, caplog):
    p, saved = FakeProvider(), []
    svc = setup(monkeypatch, p, model=model)
    with caplog.at_level(logging.INFO):
        result = svc.plan(idea, (), (Constraint("rule", 'Title: “Mùa Hạ”.'),), "en", saved.append, True, ("Will she go?",))
    assert [r.stage for r in p.requests] == ["planning", "evaluation"]
    plan, critic = p.requests
    assert list(plan.response_model.model_fields) == list(SHORT)
    assert "last_visible_beat" in plan.instructions and "Target response language: English" in plan.instructions
    assert "Will she go?" in plan.input_text and "Short-film domain knowledge:" not in plan.input_text
    assert "route=moment" in caplog.text and idea not in caplog.text
    assert saved == [result.story_plan] and saved[0].title == "Mùa Hạ"
    assert [s.title for s in saved[0].sections] == NAMES
    assert [s.content for s in saved[0].sections] == list(SHORT.values())[2:]
    assert all(s.content in critic.input_text for s in saved[0].sections)
    for bad in ({"middle": " "}, {"extra": "why"}, {"title": "t" * 201}, {"beginning": None}):
        with pytest.raises(ValidationError):
            plan.response_model.model_validate({**SHORT, **bad})


def test_vietnamese_output_and_neutral_open_ending(monkeypatch):
    p = FakeProvider()
    text = {"title": "Ga chiều", "logline": "Mira vẫn còn đứng chờ ở nhà ga.",
            "beginning": "Mira cầm tấm vé.", "middle": "Cô quay nhìn qua cửa.",
            "last_visible_beat": "Tấm vé vẫn còn ở trên tay cô."}
    # Inspect the plan independently of the critic's default English fixture.
    svc = setup(monkeypatch, p, changes=text)
    saved = []
    with pytest.raises(GeneratedLanguageMismatch) as rejected:
        svc.plan(IDEA, (), response_language="vi", on_planned=saved.append)
    assert rejected.value.stage == "evaluation" and len(saved) == 1
    assert saved[0].sections[-1].content == text["last_visible_beat"]
    assert "Target response language: Vietnamese" in p.requests[0].instructions


def test_explicit_override_and_answers_take_precedence(monkeypatch):
    p = FakeProvider()
    svc = setup(monkeypatch, p)
    for question in ("How many scenes?", "Thời lượng bao nhiêu giây?"):
        assert len(svc.plan(IDEA, ((question, "2"),), response_language="en").story_plan.sections) == 10
    custom = create_story_generation_service(p, prompt_overrides={"story_planner": "Use the complete plan."})
    assert len(custom.plan(IDEA, (), response_language="en").story_plan.sections) == 10
    assert "Use the complete plan." in p.requests[-2].instructions


@pytest.mark.parametrize("length", [599, 600, 601])
def test_nfc_length_boundary(monkeypatch, length):
    p = FakeProvider()
    idea = normalize("NFD", IDEA + "é" * (length - len(IDEA)))
    run = setup(monkeypatch, p).plan(idea, (), response_language="en")
    assert len(run.story_plan.sections) == (3 if length <= 600 else 10)
    assert idea in p.requests[0].input_text


@pytest.mark.parametrize("rule", [
    "Scene 1. Wait. Scene 2. Stay.", "Ba cảnh.", "A 90-second film.", "Phim dài hai phút.",
    "Cut to black.", "Chuyển cảnh.", "INT. ROOM - DAY", "Two locations.", "At home and at school.", "Several years later.", "A three-act plot.",
    "Ở ga tàu rồi đến bệnh viện.", "Include the visual style and cast list.", "Cần có chủ đề.",
    "Write the production notes.", "Please. " * 95,
])
def test_any_explicit_requirement_keeps_full_path(monkeypatch, rule, caplog):
    p = FakeProvider()
    with caplog.at_level(logging.INFO):
        run = setup(monkeypatch, p).plan(IDEA, (("More?", rule),), response_language="en")
    assert len(run.story_plan.sections) == 10 and [r.stage for r in p.requests].count("planning") == 1
    assert "route=full reason=" in caplog.text and rule not in caplog.text


@pytest.mark.parametrize("idea,enabled", [(IDEA, False), ("Maybe a story about a family.", True)])
def test_compatibility_and_ambiguous_briefs(monkeypatch, idea, enabled):
    p = FakeProvider()
    run = setup(monkeypatch, p, enabled=enabled).plan(idea, (), response_language="en")
    assert len(run.story_plan.sections) == 10 and list(p.requests[0].response_model.model_fields) == ["story_plan"]


@pytest.mark.parametrize("changes,timeout,exc", [
    ({}, True, ProviderTimeoutError), ({"middle": "Mira decides to stay."}, False, IntentConflict),
    ({"logline": "Cô đặt tay lên bàn rồi đứng dậy."}, False, GeneratedLanguageMismatch),
    ({"last_visible_beat": "Mira decides to leave."}, False, IntentConflict),
])
def test_no_fallback_or_checkpoint(monkeypatch, changes, timeout, exc):
    p, saved = FakeProvider(), []
    with pytest.raises(exc):
        setup(monkeypatch, p, changes=changes, timeout=timeout).plan(
            IDEA, (), response_language="en", on_planned=saved.append)
    assert [r.stage for r in p.requests] == ["planning"] and not saved


def test_round_trip_through_review_history_outline_selection_and_pdf(project_client, monkeypatch):  # noqa: F811
    client, p = project_client
    setup(monkeypatch, p)
    project = start_project(client)
    url = "/api/projects/" + project["id"]
    before = client.put(url, json={**payload(project), "idea": IDEA, "constraints": [], "response_language": "en"}).json()
    analyzed = client.post(url + "/analyze", json={"revision": before["revision"]}).json()
    stream = client.post(url + "/plan/stream?checkpoints=true", json={"revision": analyzed["revision"]})
    events = [json.loads(line) for line in stream.text.splitlines()]
    saved = events[-1]["project"]
    original = saved["draft"]
    assert [s["title"] for s in original["sections"]] == NAMES
    assert next(e for e in events if e["type"] == "checkpoint")["project"]["draft"] == original
    assert saved["feedback_is_current"]
    body = payload(saved)
    body["draft"]["sections"][2]["content"] = "The ticket folds in her hand."
    changed = client.put(url, json={**body, "response_language": "en"}).json()
    reviewed = client.post(url + "/review", json={"revision": changed["revision"]}).json()
    assert reviewed["feedback_source"]["draft"] == body["draft"]
    assert body["draft"]["sections"][2]["content"] in p.requests[-1].input_text
    old = next(v for v in reviewed["versions"] if v["draft"] == original)
    restored = client.put(url, json={**payload(reviewed), "response_language": "en", "draft": original, "restore_draft_id": old["id"]}).json()
    assert restored["draft"] == original and not restored["feedback_is_current"]
    outline = client.post(url + "/scene-outline", json={"revision": restored["revision"], "source_version_id": "current"}).json()
    data = update(outline, [{**scene("Station"), "action": SHORT["middle"]}])
    ready = client.put(url, json={**data, "response_language": "en"}).json()
    writing = edit(start(client, ready).json())
    writing["screenplay"]["scenes"][0]["blocks"] = [block(text=SHORT["last_visible_beat"])]
    chosen = select(client, client.put(url, json={**writing, "response_language": "en"}).json())[0].json()
    assert chosen["screenplay_handoff"]["screenplay"]["source_outline"]["source"]["draft"] == original
    pdf = PdfReader(BytesIO(exported(client, chosen).content))
    assert pdf.metadata.title == SHORT["title"] and SHORT["last_visible_beat"] in pdf.pages[0].extract_text()
    assert client.get(url).json() == chosen and len(p.requests) == 4
