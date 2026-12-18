"""A newly requested target is distinct from the language of each saved result."""
import json

import pytest
from pydantic import ValidationError
from test_projects import payload, project_client, start_project
from test_screenplays import prepare, start

from app.api.routes import projects
from app.api.schemas.projects import ProjectResponse, screenplay_content
from app.application import language
from app.application.draft_run_store import source_key

EN = "The mother waits for her son in the kitchen."


@pytest.mark.parametrize(("idea", "choice", "expected"), [
    (EN, "auto", "en"), ("Một người mẹ chờ con trong bếp.", "auto", "vi"),
    ("AI", "en", "en"), (EN, "vi", "vi"),
])
def test_canonical_code_and_prompt_name(idea, choice, expected):
    assert language.resolve_writing_target(idea, choice) == expected
    assert language.resolve_response_language(idea, choice) == {"vi": "Vietnamese", "en": "English"}[expected]


def test_unknown_auto_needs_a_choice_without_sending_any_request(project_client):
    client, provider = project_client
    p = start_project(client)
    url = "/api/projects/" + p["id"]
    for text in ("AI", "Mẹ muốn về. She waits for her son."):
        p = client.put(url, json={**payload(p), "idea": text}).json()
        assert p["writing_targets"] == {"project": None, "outline": None, "screenplay": None}
        for op in ("analyze", "clarify"):
            assert client.post(f"{url}/{op}", json={"revision": p["revision"]}).status_code == 422
        assert client.post("/api/generate", json={"idea": text}).status_code == 422
        assert client.get(url).json() == p
    assert not provider.requests


def test_confirmed_project_targets_are_read_only_and_source_specific(project_client):
    client, provider = project_client
    p = start(client, prepare(client)).json()
    url = "/api/projects/" + p["id"]
    count = len(provider.requests)
    current = client.put(url, json={**payload(p), "idea": EN}).json()
    assert current["writing_targets"] == {"project": "en", "outline": "vi", "screenplay": "vi"}
    raw = projects.get_project_store().get(p["id"])
    model = ProjectResponse.model_validate(raw)
    assert "writing_targets" not in projects.dataset_snapshot(model)
    assert "writing_targets" not in raw
    assert "response_language" not in json.loads(model.content_key())
    assert client.get(url).json() == current
    assert projects.get_project_store().get(p["id"]) == raw
    for field in ("target_language", "writing_language", "writing_targets"):
        assert client.put(url, json={**payload(current), field: "vi"}).status_code == 422
    manual = client.put(url, json={**payload(current), "response_language": "en"}).json()
    assert manual["writing_targets"] == dict.fromkeys(current["writing_targets"], "en")
    edited = client.put(url, json={**payload(manual), "title": "Legacy edit"}).json()
    assert edited["response_language"] == "en"
    assert edited["screenplay"] == p["screenplay"]
    assert len(provider.requests) == count


def test_target_at_checkpoint_and_final_is_immutable(project_client):
    client, provider = project_client
    p = start_project(client)
    url = "/api/projects/" + p["id"]
    p = client.put(url, json={**payload(p), "response_language": "en"}).json()
    p = client.post(url + "/clarify", json={"revision": p["revision"]}).json()
    assert p["analysis"]["target_language"] == "en"
    stream = client.post(url + "/plan/stream?checkpoints=true", json={"revision": p["revision"]})
    events = [json.loads(line) for line in stream.text.splitlines() if line]
    checkpoint = next(e["project"] for e in events if e["type"] == "checkpoint")
    saved = events[-1]["project"]
    for snapshot in (checkpoint, saved):
        assert snapshot["plan_generations"][-1]["target_language"] == "en"
        assert snapshot["writing_targets"]["project"] == "en"
    assert saved["feedback"]["target_language"] == "en"
    changed = client.put(url, json={**payload(saved), "response_language": "vi"}).json()
    assert changed["plan_generations"] == saved["plan_generations"]
    assert not changed["feedback_is_current"]
    again = client.post(url + "/review", json={"revision": changed["revision"]}).json()
    assert again["feedback"]["target_language"] == "vi"
    assert again["plan_generations"][-1]["feedback"]["target_language"] == "en"
    assert client.get(url).json() == again
    generated = client.post("/api/generate", json={"idea": EN}).json()
    assert generated["target_language"] == "en"
    assert {generated[key]["target_language"] for key in ("analysis", "story_plan", "evaluation")} == {"en"}


def test_reading_old_data_preserves_hashes_and_absent_fields(project_client):
    client, _ = project_client
    raw = start(client, prepare(client)).json()
    script = raw["screenplay"]
    script.pop("writing_language", None)
    raw["analysis"].pop("target_language", None)
    old = ProjectResponse.model_validate(raw)
    old_dump = old.model_dump(exclude_computed_fields=True)
    assert "writing_language" not in old_dump["screenplay"]
    assert "target_language" not in old_dump["analysis"]
    script["writing_language"] = "en"
    modern = ProjectResponse.model_validate(raw)
    assert screenplay_content(old.screenplay) == screenplay_content(modern.screenplay)
    assert source_key(old) == source_key(modern)
    for sub, key in ((script, "writing_language"), (raw["analysis"], "target_language")):
        sub[key] = "auto"
        with pytest.raises(ValidationError):
            ProjectResponse.model_validate(raw)
        sub.pop(key)
