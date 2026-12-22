"""Exercise the real outline adapters with a versioned synthetic provider."""
import json
from uuid import uuid4

import pytest
from test_draft_runs import drafting  # noqa: F401
from test_intent_checkpoint import BAD, BLOCK, OPEN, WARN, prepare
from test_projects import project_client  # noqa: F401
from test_qwen_writing_profile import FLAG, PARENT, fixtures
from test_scene_outline import scene, update
from test_scene_suggestions import setup, suggest  # noqa: F401

from app.api.routes import projects
from app.api.schemas.scenes import Scene
from app.application import draft_workflow, scene_suggestions

GIVE = "Mira gives Sol the ticket."
ONCE = "Mira gives Sol the ticket once."
WAIT = "Mira waits at the station."


def arrange(setup, monkeypatch, idea, rows, *, old=(), plan=None, author=False):  # noqa: F811
    client, provider, p = setup
    monkeypatch.setenv(PARENT, "true")
    monkeypatch.setenv(FLAG, "true")
    fixtures(monkeypatch, [provider])
    store = projects.get_project_store()
    raw = store.get(p["id"])
    url = "/api/projects/" + p["id"]
    raw["response_language"] = "en"
    outline = raw["scene_outline"]
    outline["scenes"] = [{**scene(), "action": text} for text in old]
    source = outline["source"]
    source["context"] = {"idea": idea, "constraints": [], "clarifications": [], "pending_questions": []}
    if plan:
        source["draft"]["sections"][0]["content"] = plan
        source["draft_provenance"] = {"section:0:content": {"origin": "author_input" if author else "ai_proposal"}}
    store.save(raw, raw["revision"])
    provider.count = len(rows)
    original = provider.request_structured

    def reply(req):
        result = original(req)
        for row, values in zip(result.output.scenes, rows, strict=True):
            row.title, row.action, row.purpose, row.transition = "Waiting", WAIT, "", ""
            for k, value in values.items():
                setattr(row, k, value)
        return result

    monkeypatch.setattr(provider, "request_structured", reply)
    return client, provider, url, client.get(url).json()


@pytest.mark.parametrize("author", [False, True])
def test_check_story_snapshot_before_generation(setup, monkeypatch, author):  # noqa: F811
    client, provider, url, p = arrange(setup, monkeypatch, OPEN, [{}], plan=BAD, author=author)
    response, body = suggest(client, p)
    if author:
        assert response.is_success and len(provider.requests) == 1
        return
    assert not provider.requests and response.status_code == 502
    assert response.json()["code"] == BLOCK and response.json()["params"]["stage"] == "planning"
    saved = client.get(url).json()
    assert saved["scene_outline"] == p["scene_outline"]
    assert not saved["applicable_scene_proposal_ids"] and saved["scene_proposals"][-1]["status"] == "failed"
    assert client.post(url + "/scene-suggestions", json=body).is_success and not provider.requests


@pytest.mark.parametrize("idea,rows,number,field", [
    (ONCE, [{"action": GIVE}, {"action": GIVE}], 2, "action"),
    (ONCE, [{"action": GIVE, "transition": GIVE}], 1, "transition"),
    (OPEN, [{}, {"transition": BAD}], 2, "transition"),
    (OPEN, [{"goal": BAD}], 1, "goal"),
    (OPEN, [{"purpose": BAD}], 1, "purpose"),
    ("Scene 1: Mira waits. Scene 2: " + GIVE, [{"action": GIVE}, {}], 1, "action"),
    ("No dialogue.", [{"action": 'Mira says “Wait.”'}], 1, "action"),
])
def test_check_each_candidate_in_order_with_no_hidden_retry(setup, monkeypatch, idea, rows, number, field):  # noqa: F811
    client, provider, url, p = arrange(setup, monkeypatch, idea, rows)
    result, _ = suggest(client, p)
    assert result.status_code == 502 and len(provider.requests) == 1
    assert result.json()["code"] == BLOCK
    assert result.json()["params"] == {"stage": "scene_generation", "field": field, "scene": number}
    saved = client.get(url).json()
    assert saved["scene_proposals"][-1]["error_params"] == result.json()["params"]
    assert not saved["scene_proposals"][-1]["scenes"] and not saved["applicable_scene_proposal_ids"]
    assert saved["scene_outline"] == p["scene_outline"]


@pytest.mark.parametrize("mode", ["develop", "append"])
def test_one_scene_sees_its_own_requirements_and_checks_neighbours(setup, monkeypatch, mode):  # noqa: F811
    index = 2 if mode == "develop" else 3
    idea = f"Scene 1: Sol counts clouds. Scene {index}: {OPEN}"
    client, provider, _, p = arrange(setup, monkeypatch, idea, [{"action": BAD}], old=[WAIT, WAIT])
    target = p["scene_outline"]["scenes"][-1]["id"]
    result, _ = suggest(client, p, mode, target)
    assert len(provider.requests) == 1
    data = json.loads(provider.requests[0].input_text)
    assert "Sol counts clouds" not in str(data) and OPEN in str(data)
    assert result.status_code == 502 and result.json()["params"]["scene"] == index


@pytest.mark.parametrize("mode", ["develop", "append"])
def test_one_scene_cannot_duplicate_an_earlier_transfer(setup, monkeypatch, mode):  # noqa: F811
    client, provider, _, p = arrange(setup, monkeypatch, ONCE, [{"action": GIVE}], old=[GIVE, WAIT])
    target = p["scene_outline"]["scenes"][1 if mode == "develop" else 0]["id"]
    result, _ = suggest(client, p, mode, target)
    assert result.status_code == 502 and result.json()["params"]["scene"] == 2
    assert len(provider.requests) == 1


def test_check_after_cut_repair_before_review_and_preview(setup, monkeypatch):  # noqa: F811
    client, provider, url, p = arrange(setup, monkeypatch, OPEN, [{}])
    monkeypatch.setattr(scene_suggestions, "action_cuts", lambda *a, **k: {"1": [WAIT]})

    def corrupt(candidates, *args, **kwargs):
        candidates[0].action = BAD

    monkeypatch.setattr(scene_suggestions, "repair_action_cuts", corrupt)
    result, _ = suggest(client, p)
    assert result.status_code == 502 and result.json()["code"] == BLOCK
    assert len(provider.requests) == 1 and not client.get(url).json()["applicable_scene_proposal_ids"]


@pytest.mark.parametrize("field", ["action", "transition"])
def test_adoption_rechecks_each_unchanged_field_but_keeps_author_edits(setup, monkeypatch, field):  # noqa: F811
    client, provider, url, p = arrange(setup, monkeypatch, OPEN, [{}, {}])
    result, _ = suggest(client, p)
    assert result.is_success
    store = projects.get_project_store()
    raw = store.get(p["id"])
    proposal = raw["scene_proposals"][-1]
    if field == "action":
        proposal["scenes"][1]["action"] = BAD
    else:
        proposal["transitions"][proposal["scenes"][1]["id"]] = BAD
    store.save(raw, raw["revision"])
    current = client.get(url).json()
    scenes = proposal["scenes"]
    scenes[0]["action"] = "My own revision."
    choice = {**update(current, scenes), "scene_proposal_id": proposal["id"]}
    rejected = client.put(url, json=choice)
    assert rejected.status_code == 502 and rejected.json()["params"]["scene"] == 2
    assert client.get(url).json() == current
    scenes[1]["action"] = "  Mira decides to leave.  "
    saved = client.put(url, json=choice).json()
    assert saved["scene_outline"]["scenes"] == scenes and saved["scene_versions"]
    assert BAD in str(saved["scene_proposals"][-1])
    assert len(provider.requests) == 1 and client.get(url).json() == saved


def test_warning_on_valid_timeline_and_stale_preview_cannot_replace_an_edit(setup, monkeypatch):  # noqa: F811
    client, provider, url, p = arrange(setup, monkeypatch, ONCE, [{"action": GIVE, "goal": GIVE}, {}])
    result, _ = suggest(client, p)
    ready = result.json()
    proposal = ready["scene_proposals"][-1]
    assert proposal["evidence_warning"] == WARN and proposal["parameters"]["qwen_writing_rules"]
    edited = client.put(url, json=update(ready, [scene()])).json()
    choice = {**update(edited, proposal["scenes"]), "scene_proposal_id": proposal["id"]}
    assert client.put(url, json=choice).status_code == 409 and client.get(url).json() == edited
    assert len(provider.requests) == 1


def test_check_again_before_draft_copy_even_if_adapter_misses_it(drafting, monkeypatch):  # noqa: F811
    client, providers = drafting
    url, p, _ = prepare(client, providers, monkeypatch, wrong=None)

    def corrupt(proposal, *args, **kwargs):
        return proposal.model_copy(update={"scenes": [Scene(id=str(uuid4()), action=BAD)]})

    monkeypatch.setattr(draft_workflow, "suggest_scenes", corrupt)
    base = url + "/draft-runs"
    rid = str(uuid4())
    client.post(base, json={"revision": p["revision"], "request_id": rid})
    path = base + "/" + rid
    old = client.get(path).json()
    client.post(path + "/continue", json={"candidate_revision": old["candidate_revision"], "answers": ["", ""]})
    after = client.get(path).json()
    assert after["error_code"] == BLOCK and not after["can_continue"]
    assert after["step"] == "outline" and after["status"] == "partial"
    candidate = client.get(path + "/candidate").json()["project"]
    assert candidate["draft"] and not candidate["scene_outline"]["scenes"] and candidate["screenplay"] is None
    assert not providers[2].requests


def test_v1_keeps_the_original_contract_and_no_extra_calls(setup, monkeypatch):  # noqa: F811
    client, provider, _, p = arrange(setup, monkeypatch, OPEN, [{"action": BAD}])
    monkeypatch.setenv(FLAG, "false")
    result, _ = suggest(client, p)
    saved = result.json()["scene_proposals"][-1]
    assert len(provider.requests) == 1 and saved["scenes"][0]["action"] == BAD
    assert "qwen_writing_rules" not in saved["parameters"] and "evidence_warning" not in saved


def test_an_oversize_required_brief_is_not_truncated_or_sent(setup, monkeypatch):  # noqa: F811
    client, provider, _, p = arrange(setup, monkeypatch, "At the station. " * 900 + OPEN, [{}])
    result, _ = suggest(client, p)
    assert result.status_code == 422 and "chưa gửi AI" in result.text and not provider.requests


def test_adoption_cannot_relabel_generated_text_with_a_fresh_id(setup, monkeypatch):  # noqa: F811
    client, _, url, p = arrange(setup, monkeypatch, OPEN, [{}])
    ready = suggest(client, p)[0].json()
    proposal = ready["scene_proposals"][-1]
    choice = {**update(ready, [{**proposal["scenes"][0], "id": str(uuid4())}]), "scene_proposal_id": proposal["id"]}
    assert client.put(url, json=choice).status_code == 409
    assert client.get(url).json() == ready
    choice.pop("scene_proposal_id")
    assert client.put(url, json=choice).is_success


def test_outline_retry_consumes_the_same_journey_budget(setup, monkeypatch, tmp_path):  # noqa: F811
    from scripts.check_writing_language import Capture

    client, _, _, p = arrange(setup, monkeypatch, OPEN, [{}])
    report = {"steps": [], "profile_model": "qwen2.5:3b", "mode": "replay", "legacy_replay": True, "budget": 1}
    replay = tmp_path / "inputs"
    replay.mkdir()
    (replay / "step-0.json").write_text(json.dumps({
        "stage": "scene_generation", "schema": "SceneSuggestionResult",
        "output": {"scenes": [{"title": "Station", "action": WAIT}]},
    }))
    capture = Capture(report, tmp_path, replay)
    monkeypatch.setattr(projects, "get_scene_provider", lambda: capture)
    monkeypatch.setattr(scene_suggestions, "outline_cut_problem", lambda *a, **kw: "Repair the stop.")
    result, _ = suggest(client, p)
    assert result.status_code == 504 and report["budget_reached"]
    assert [step["stage"] for step in report["steps"]] == ["scene_generation"]
