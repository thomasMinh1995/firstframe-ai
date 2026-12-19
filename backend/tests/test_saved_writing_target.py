"""Manual requests bind language to the saved command, not the original outline."""
import json
from copy import deepcopy
from uuid import uuid4

import pytest

from app.api.routes import projects
from test_projects import develop_project, payload, project_client, start_project
from test_scene_suggestions import setup, suggest
from test_scene_staging import generate as stage, staging
from test_screenplays import block, edit, prepare, start
from test_screenplay_review import review, reviewing
from test_screenplay_writing import generate, writing


def save(client, p, **values):
    result = client.put("/api/projects/" + p["id"], json={**payload(p), **values})
    assert result.status_code == 200, result.text
    return result.json()


@pytest.mark.parametrize("fixture,request_fn,collection", [
    ("setup", suggest, "scene_proposals"),
    ("staging", stage, "staging_proposals"),
    ("reviewing", review, "screenplay_reviews"),
    ("writing", generate, "screenplay_proposals"),
])
def test_new_target_does_not_rewrite_a_frozen_source(request, fixture, request_fn, collection):
    client, provider, p, *_ = request.getfixturevalue(fixture)
    url = "/api/projects/" + p["id"]
    p = save(client, p, response_language="en")
    reply, body = request_fn(client, p)
    assert reply.status_code == 200, reply.text
    result = reply.json()
    proposal = result[collection][-1]
    assert proposal["target_language"] == "en"
    assert proposal["source_outline"] == p["scene_outline"]
    assert proposal["source_outline"]["source"]["response_language"] == "auto"
    assert result["screenplay"] == p["screenplay"]
    assert provider.requests
    assert all(json.loads(r.input_text)["response_language"] == "English" for r in provider.requests)
    before = len(provider.requests)
    changed = save(client, result, response_language="vi")
    path = "scene-suggestions" if fixture in {"setup", "staging"} else collection.replace("_", "-")
    replayed = client.post(url + "/" + path, json=body).json()
    assert len(provider.requests) == before
    assert replayed[collection][-1] == proposal
    assert replayed["revision"] == changed["revision"]
    assert all(not replayed[key] for key in ("applicable_scene_proposal_ids",
               "applicable_screenplay_proposal_ids", "current_screenplay_review_ids"))


def test_apply_uses_proposal_target_and_restore_preserves_every_version(writing):
    client, provider, p, _ = writing
    url = "/api/projects/" + p["id"]
    old = p["screenplay"]
    assert old["writing_language"] == "vi"
    p = save(client, p, response_language="en")
    assert p["screenplay"] == old
    provider.output.scene.heading = "INT. HALL"
    provider.output.scene.blocks[0].text = "The father leaves the letter on the desk and steps back."
    provider.output.scene.blocks[1].text = "It is all right."
    result, command = generate(client, p)
    proposed = result.json()
    path = url + "/screenplay-proposals/" + command["request_id"] + "/apply"
    changed = save(client, proposed, response_language="vi")
    assert client.post(path, json={"revision": changed["revision"]}).status_code == 409
    p = save(client, changed, response_language="en")
    preview, latest = generate(client, p)
    path = url + "/screenplay-proposals/" + latest["request_id"] + "/apply"
    new = client.post(path, json={"revision": preview.json()["revision"]}).json()
    assert new["screenplay"]["writing_language"] == "en"
    assert new["screenplay"]["source_outline"] == old["source_outline"]
    assert new["screenplay"]["scenes"][1] == old["scenes"][1]
    version = next(v for v in new["screenplay_versions"] if v["screenplay"] == old)
    restored = client.post(url + "/screenplay-versions/" + version["id"] + "/restore",
                           json={"revision": new["revision"]}).json()
    assert restored["screenplay"] == {**old, "version": new["screenplay"]["version"] + 1}
    assert len(provider.requests) == 2


def test_language_only_change_and_actual_manual_edits(project_client):
    client, provider = project_client
    p = prepare(client)
    p = save(client, p, response_language="en")
    p = start(client, p).json()
    assert p["screenplay"]["writing_language"] == "en"
    n = len(provider.requests)
    p = save(client, p, response_language="vi", **edit(p))
    assert p["screenplay"]["writing_language"] == "en"
    updated = edit(p)
    updated["screenplay"]["scenes"][0]["blocks"] = [block()]
    p = save(client, p, **updated)
    assert p["screenplay"]["writing_language"] == "vi"
    updated = edit(p)
    updated["screenplay"]["scenes"][0]["heading"] = "HALL"
    p = save(client, p, response_language="en", **updated)
    assert p["screenplay"]["writing_language"] == "en"
    p = save(client, p, response_language="auto", idea="The mother waits in the kitchen with her son.")
    assert p["writing_targets"]["project"] == "en"
    updated = edit(p)
    updated["screenplay"]["scenes"][0]["heading"] = "Bếp"
    p = save(client, p, **updated)
    assert p["screenplay"]["writing_language"] == "vi"
    assert len(provider.requests) == n


def test_ambiguous_auto_stops_before_checkpoint_but_allows_manual_edits(writing):
    client, provider, p, _ = writing
    store = projects.get_project_store()
    raw = store.get(p["id"])
    raw["screenplay"]["source_outline"]["source"]["context"]["idea"] = "AI"
    p = store.save(raw, p["revision"])
    url = "/api/projects/" + p["id"]
    p = client.get(url).json()
    assert p["writing_targets"]["screenplay"] is None
    before = deepcopy(p)
    assert generate(client, p)[0].status_code == 422
    assert client.get(url).json() == before
    revised = edit(p)
    revised["screenplay"]["scenes"][0]["blocks"] = [block()]
    assert save(client, p, **revised)["screenplay"]["writing_language"] == "vi"
    assert not provider.requests


def test_old_client_apply_and_undo_restore_the_text_language(writing):
    from test_screenplay_writing import adopt

    client, provider, p, _ = writing
    url = "/api/projects/" + p["id"]
    p = save(client, p, response_language="en")
    provider.output.scene.heading = "INT. HALL"
    provider.output.scene.blocks[0].text = "He sets the sealed envelope down and steps away."
    provider.output.scene.blocks[1].text = "Give me some time."
    result, body = generate(client, p)
    proposed = result.json()
    request = adopt(proposed, proposed["screenplay_proposals"][-1])
    assert "response_language" not in request
    applied = client.put(url, json=request)
    assert applied.status_code == 200, applied.text
    after = applied.json()
    assert after["response_language"] == after["screenplay"]["writing_language"] == "en"
    undone = client.post(url + "/screenplay-proposals/" + body["request_id"] + "/undo",
                         json={"revision": after["revision"]}).json()
    assert undone["screenplay"]["scenes"] == p["screenplay"]["scenes"]
    assert undone["screenplay"]["writing_language"] == "vi"
    assert undone["response_language"] == "en"


def test_late_response_is_bound_to_the_original_request_not_the_active_tab(writing):
    client, provider, p, _ = writing
    url = "/api/projects/" + p["id"]
    p = save(client, p, response_language="vi")

    def other_tab():
        pending = client.get(url).json()
        assert pending["screenplay_proposals"][-1]["target_language"] == "vi"
        save(client, pending, response_language="en")

    provider.hook = other_tab
    result, command = generate(client, p)
    after = result.json()
    assert after["response_language"] == "en"
    assert after["screenplay_proposals"][-1]["target_language"] == "vi"
    assert not after["applicable_screenplay_proposal_ids"]
    assert after["screenplay"] == p["screenplay"]
    path = url + "/screenplay-proposals/" + command["request_id"] + "/apply"
    assert client.post(path, json={"revision": after["revision"]}).status_code == 409
    assert len(provider.requests) == 1


def test_adoption_compares_target_independently_of_content_key(writing):
    client, provider, p, _ = writing
    ready = generate(client, p)[0].json()
    url = "/api/projects/" + ready["id"]
    store = projects.get_project_store()
    raw = store.get(ready["id"])
    raw["screenplay_proposals"][-1]["target_language"] = "en"
    store.save(raw, ready["revision"])
    changed = client.get(url).json()
    assert not changed["applicable_screenplay_proposal_ids"]
    path = url + "/screenplay-proposals/" + raw["screenplay_proposals"][-1]["id"] + "/apply"
    assert client.post(path, json={"revision": changed["revision"]}).status_code == 409
    assert len(provider.requests) == 1


def test_old_english_source_stream_keeps_idea_and_uses_saved_vietnamese(writing):
    client, provider, p, _ = writing
    url = "/api/projects/" + p["id"]

    def english_source(raw):
        source = raw["screenplay"]["source_outline"]["source"]
        source["response_language"] = "en"
        source["context"]["idea"] = "A father leaves a letter on the table for his daughter."

    projects.get_project_store().update(p["id"], english_source)
    before = client.get(url).json()
    assert before["writing_targets"] == {"project": "vi", "outline": "vi", "screenplay": "en"}
    p = save(client, before, response_language="vi")
    reply = client.post(url + "/screenplay-proposals/stream", json={
        "revision": p["revision"], "request_id": str(uuid4()),
        "target_scene_id": p["screenplay"]["scenes"][0]["id"],
    })
    event = json.loads(reply.text.strip().splitlines()[-1])
    assert event["type"] == "result", event
    proposal = event["project"]["screenplay_proposals"][-1]
    assert proposal["target_language"] == "vi"
    assert proposal["source_screenplay"] == before["screenplay"]
    sent = json.loads(provider.requests[0].input_text)
    assert sent["response_language"] == "Vietnamese"
    assert sent["author_intent"]["idea"] == before["screenplay"]["source_outline"]["source"]["context"]["idea"]


def test_block_identity_change_does_not_relabel_the_screenplay(writing):
    client, _, p, _ = writing
    changes = edit(p)
    changes["screenplay"]["scenes"][0]["blocks"] = [block()]
    p = save(client, p, **changes)
    changes = edit(p)
    changes["screenplay"]["scenes"][0]["blocks"][0]["id"] = str(uuid4())
    result = save(client, p, response_language="en", **changes)
    assert result["screenplay"]["writing_language"] == "vi"
    assert result["writing_targets"]["screenplay"] == "en"


@pytest.mark.parametrize("wrong", ["proposal", "feedback"])
def test_unchanged_content_key_is_insufficient_for_foreign_plan_or_feedback(project_client, wrong):
    client, _ = project_client
    p = develop_project(client, start_project(client))
    url = "/api/projects/" + p["id"]
    current = client.post(url + "/plan?proposal_only=true", json={"revision": p["revision"]}).json()
    proposal = current["plan_generations"][-1]["id"]
    assert proposal in current["applicable_plan_ids"] and current["feedback_is_current"]

    def mismatch(raw):
        generation = raw["plan_generations"][-1]
        (generation if wrong == "proposal" else generation["feedback"])["target_language"] = "en"
        raw["feedback"]["target_language"] = "en"

    projects.get_project_store().update(p["id"], mismatch)
    updated = client.get(url).json()
    assert not updated["feedback_is_current"]
    assert proposal not in updated["applicable_plan_ids"]
    response = client.post(url + "/plans/" + proposal + "/accept", json={"revision": updated["revision"]})
    assert response.status_code == 409
    assert client.get(url).json() == updated
