"""Saved draft commands keep their target even across tabs and process restarts."""
import json
from uuid import uuid4

import pytest
from test_draft_runs import begin, complete, drafting
from test_projects import payload, project_client, start_project

from app.api.routes import draft_runs


def test_continuation_uses_original_target_after_edit_in_another_tab(drafting):
    client, providers, p, collection, url, body = begin(drafting)
    run = client.get(url).json()
    assert run["status"] == "needs_input" and run["target_language"] == "vi"
    project_url = "/api/projects/" + p["id"]
    edited = client.put(project_url, json={**payload(p), "response_language": "en"}).json()
    ready, candidate = complete(client, url)
    assert ready["target_language"] == "vi"
    draft = candidate["project"]
    assert draft["analysis"]["target_language"] == draft["screenplay"]["writing_language"] == "vi"
    assert draft["writing_targets"]["screenplay"] == "vi"
    assert draft["screenplay_reviews"] and all(r["target_language"] == "vi" for r in draft["screenplay_reviews"])
    assert all("Target response language: Vietnamese" in r.input_text for r in providers[0].requests)
    for provider in providers[1:]:
        assert provider.requests
        assert all(json.loads(r.input_text)["response_language"] == "Vietnamese" for r in provider.requests)
    before = [len(provider.requests) for provider in providers]
    assert client.post(collection, json=body).json()["target_language"] == "vi"
    assert client.post(url + "/adopt", json={"revision": edited["revision"],
        "candidate_revision": candidate["revision"]}).status_code == 409
    assert [len(provider.requests) for provider in providers] == before
    assert client.get(project_url).json() == edited


def test_adopt_records_the_saved_target_not_the_literal_auto(drafting):
    client, _, project, _, url, body = begin(drafting)
    run, c = complete(client, url)
    raw = draft_runs.store().get_run(project["id"], body["request_id"])
    assert raw["target_language"] == "vi"
    assert "writing_targets" not in raw["candidate"]
    assert raw["candidate"]["response_language"] == "auto"
    assert raw["config"]["writing_target_policy"]
    saved = client.post(url + "/adopt", json={"revision": project["revision"],
                                              "candidate_revision": c["revision"]}).json()
    assert saved["response_language"] == "auto"
    assert saved["screenplay"]["writing_language"] == run["target_language"]
    assert saved["screenplay"]["source_outline"]["source"]["response_language"] == "auto"


@pytest.mark.parametrize("same_config", [True, False])
def test_legacy_run_needs_compatible_config_and_original_source(drafting, same_config):
    client, providers, p, _, url, body = begin(drafting)
    store = draft_runs.store()

    def legacy(run):
        run.pop("target_language", None)
        if not same_config:
            run["config"].pop("writing_target_policy", None)

    store.change(p["id"], body["request_id"], legacy)
    original = client.get(url + "/candidate").json()
    current = client.put("/api/projects/" + p["id"], json={**payload(p), "response_language": "en"}).json()
    assert current["response_language"] == "en"
    state = client.get(url).json()
    assert "target_language" not in store.get_run(p["id"], body["request_id"])
    if same_config:
        assert state["target_language"] == "vi"
        assert complete(client, url)[0]["target_language"] == "vi"
    else:
        assert state["continue_block_reason"] == "configuration_changed"
        count = sum(len(provider.requests) for provider in providers)
        result = client.post(url + "/continue", json={"candidate_revision": original["revision"],
                             "answers": [""] * len(original["project"]["answers"])})
        assert result.status_code == 409
        assert sum(len(provider.requests) for provider in providers) == count
        assert client.get(url + "/candidate").json() == original


def test_foreign_candidate_language_is_not_adopted(drafting):
    client, _, p, _, url, body = begin(drafting)
    _, candidate = complete(client, url)
    store = draft_runs.store()
    store.change(p["id"], body["request_id"],
                 lambda r: r["candidate"]["screenplay"].update(writing_language="en"))
    response = client.post(url + "/adopt", json={"revision": p["revision"],
                                                 "candidate_revision": candidate["revision"]})
    assert response.status_code == 409
    assert client.get("/api/projects/" + p["id"]).json() == p


def test_queued_worker_stops_before_any_call_if_its_policy_has_changed(drafting, monkeypatch):
    from app.application import draft_workflow

    queued = []
    monkeypatch.setattr(draft_workflow, "launch", lambda *args: queued.append(args))
    client, providers, p, _, url, command = begin(drafting)
    store = draft_runs.store()
    store.change(p["id"], command["request_id"], lambda r: r["config"].update(writing_target_policy="old"))
    draft_workflow.execute(*queued[0])
    after = client.get(url).json()
    assert after["continue_block_reason"] == "configuration_changed"
    assert all(not provider.requests for provider in providers)
    assert not store.get_run(p["id"], command["request_id"])["calls"]
    assert client.get("/api/projects/" + p["id"]).json() == p


def test_unknown_auto_allocates_no_run_then_explicit_target_survives_answer_edits(drafting):
    client, providers = drafting
    p = start_project(client)
    base = "/api/projects/" + p["id"]
    url = base + "/draft-runs"
    p = client.put(base, json={**payload(p), "idea": "AI"}).json()
    request_id = str(uuid4())
    body = {"request_id": request_id, "revision": p["revision"]}
    unresolved = client.post(url, json=body)
    assert unresolved.status_code == 422 and unresolved.json()["code"] == "response_language_required"
    assert client.get(url).json() == [] and all(not provider.requests for provider in providers)
    p = client.put(base, json={**payload(p), "response_language": "en"}).json()
    command = {**body, "revision": p["revision"]}
    assert client.post(url, json={**command, "target_language": "vi"}).status_code == 422
    assert client.post(url, json=command).json()["target_language"] == "en"
    run = url + "/" + request_id
    snapshot = client.get(run + "/candidate").json()
    edited = client.put(run + "/candidate", json={"revision": snapshot["revision"],
        "answers": ["Giữ nguyên."] * len(snapshot["project"]["answers"])})
    assert edited.status_code == 200, edited.text
    assert client.put(base, json={**payload(p), "response_language": "vi"}).status_code == 200
    assert client.post(run + "/continue", json={"candidate_revision": edited.json()["revision"]}).status_code == 200
    state = client.get(run).json()
    assert state["status"] == "ready" and state["target_language"] == "en"
    project = client.get(run + "/candidate").json()["project"]
    assert project["screenplay"]["writing_language"] == "en"
    assert all("Target response language: English" in r.input_text for r in providers[0].requests)
    for provider in providers[1:]:
        assert provider.requests and all(json.loads(r.input_text)["response_language"] == "English"
                                         for r in provider.requests)


@pytest.mark.parametrize("changed", [{"idea": "AI"}, {"revision": 999}, {"id": "other-project"},
                                     {"idea": "This is a different story about the young mother."}])
def test_legacy_candidate_without_an_identifiable_source_never_resumes(drafting, changed):
    client, providers, p, _, url, body = begin(drafting)
    store = draft_runs.store()

    def corrupt(run):
        run.pop("target_language", None)
        run["candidate"].update(changed)

    store.change(p["id"], body["request_id"], corrupt)
    state = client.get(url).json()
    assert not state.get("target_language") and state["continue_block_reason"] == "configuration_changed"
    calls = [len(provider.requests) for provider in providers]
    reply = client.post(url + "/continue", json={"candidate_revision": state["candidate_revision"]})
    assert reply.status_code == 409 and [len(provider.requests) for provider in providers] == calls
    assert client.get("/api/projects/" + p["id"]).json() == p
