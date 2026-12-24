"""Exercise the selected candidate through the same four providers as the saved draft."""
from dataclasses import asdict

from uuid import uuid4

import pytest
from test_screenplay_revisions import setup_blocks
from test_screenplay_writing import writing  # noqa: F401
from test_draft_runs import drafting  # noqa: F401
from test_projects import project_client  # noqa: F401
from test_qwen_writing_profile import FLAG, LARGE, MODELS, PARENT, SMALL, fixtures

from app.application import draft_workflow, workflow
from app.application.ai_provider import ProviderMetadata
from scripts import qwen_probes as probes


def enable(monkeypatch, providers, model):
    monkeypatch.setenv("FIRSTFRAME_ENV", "local")
    monkeypatch.setenv(PARENT, "true")
    monkeypatch.setenv(FLAG, "true")
    fixtures(monkeypatch, providers)
    for provider in providers:
        provider.metadata = ProviderMetadata("ollama", model)
        provider.local_model_digest = lambda: MODELS[model]


@pytest.mark.parametrize("model", [SMALL, LARGE])
def test_locked_request_and_rollback(drafting, model, monkeypatch):
    _, providers = drafting
    enable(monkeypatch, providers, model)
    config = draft_workflow.configuration(providers)
    saved = config["qwen_writing"]
    assert saved["candidate"] == ("full" if model == SMALL else "full-guided-scene")
    service = workflow.create_story_generation_service(providers[0])
    assert asdict(service.writing_profile) == saved
    monkeypatch.setenv(FLAG, "false")
    assert "qwen_writing" not in draft_workflow.configuration(providers)
    queued = workflow.create_story_generation_service(providers[0], draft_config=config)
    assert asdict(queued.writing_profile) == saved
    assert workflow.create_story_generation_service(providers[0]).writing_profile is None


@pytest.mark.parametrize("model", [SMALL, LARGE])
@pytest.mark.parametrize("key", ["L1-vi-en", "L2-en-vi"])
def test_actual_contracts(drafting, model, key, monkeypatch):
    _, providers = drafting
    enable(monkeypatch, providers, model)
    p = providers[0]
    p.request_structured = probes.capture
    service = workflow.create_story_generation_service(p)
    sample = next(s for s in probes.cases() if s["id"] == key)
    with pytest.raises(probes.Captured) as exc:
        service.plan(sample["idea"], (), response_language=sample["target"])
    plan = exc.value.args[0]
    assert plan.response_model is workflow._PlanningOutput
    assert probes.GUIDE in plan.instructions
    with pytest.raises(probes.Captured) as exc:
        probes.critic(key, service)
    review = exc.value.args[0]
    assert "story_evidence" not in review.input_text
    assert "beats" not in str(review.response_model.model_json_schema())
    for task in ("scene", "line"):
        with pytest.raises(probes.Captured) as exc:
            probes.write_scene(probes.writer(key, task), p)
        req = exc.value.args[0]
        if task == "scene" and req.response_model.__name__.endswith("Composition"):
            assert model == LARGE and probes.GUIDE not in req.instructions
            # Reproduce only the shared scene contract measured by PR18.
            with monkeypatch.context() as scope:
                scope.setattr("app.application.screenplay_writing.can_compose", lambda *a, **kw: False)
                with pytest.raises(probes.Captured) as exc:
                    probes.write_scene(probes.writer(key, task), p)
                req = exc.value.args[0]
            assert req.response_model.__name__ == "SceneWritingResult"
        assert (probes.GUIDE in req.instructions) == (model == LARGE and task == "scene")
        if task == "line":
            assert "replacements" in req.response_model.model_fields


@pytest.mark.parametrize("model", [SMALL, LARGE])
@pytest.mark.parametrize("changed", ["Con chưa biết.", "Con chưa quyết định.", "Một lời thoại dài hơn lời thoại cũ."])
def test_block_response_still_checks_the_line(writing, monkeypatch, model, changed):
    client, provider, project = setup_blocks(writing, monkeypatch)
    enable(monkeypatch, [provider], model)
    original = provider.request_structured

    def respond(req):
        result = original(req)
        result.output.replacements[0].replacement.text = changed
        return result

    provider.request_structured = respond
    base = "/api/projects/" + project["id"]
    scene = project["screenplay"]["scenes"][0]
    body = dict(revision=project["revision"], request_id=str(uuid4()), target_scene_id=scene["id"],
                instructions="Nói ngắn hơn.", scope="blocks", dialogue_only=True, block_ids=[scene["blocks"][1]["id"]])
    response = client.post(base + "/screenplay-proposals", json=body)
    assert len(provider.requests) == 1
    monkeypatch.setenv(FLAG, "false")
    current = client.get(base).json()
    assert current["screenplay"] == project["screenplay"]
    if changed == "Con chưa biết.":
        assert response.status_code == 200
        p = current["screenplay_proposals"][-1]
        assert p["scene"]["blocks"][1]["text"] == changed
        assert p["id"] in current["applicable_screenplay_proposal_ids"]
    else:
        assert response.status_code >= 400
        assert not current["applicable_screenplay_proposal_ids"]
    assert len(provider.requests) == 1
