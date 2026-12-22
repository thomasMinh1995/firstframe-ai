"""The same rejected answer must never become a usable Writer or Critic source."""
import json
from uuid import uuid4

import pytest
from test_draft_runs import drafting  # noqa: F401
from test_projects import payload, project_client, start_project  # noqa: F401
from test_qwen_writing_profile import FLAG, PARENT, fixtures

from app.api.routes import draft_runs
from app.application.ai_provider import MalformedProviderResponseError, ProviderTimeoutError
from app.application.workflow import create_story_generation_service

OPEN = "Mira has not decided whether to leave or stay."
BAD = "Mira decides to stay. A private marker appears on the wall."
BLOCK = "author_intent_conflict"
WARN = "writing_evidence_uncertain"


def prepare(client, providers, monkeypatch, *, idea=OPEN, wrong="middle", critic=False):
    monkeypatch.setenv(PARENT, "true")
    monkeypatch.setenv(FLAG, "true")
    fixtures(monkeypatch, providers)
    original = providers[0].request_structured
    calls = []

    def reply(request):
        calls.append(request.stage)
        if request.stage == "evaluation" and critic:
            raise ProviderTimeoutError("private diagnostic")
        result = original(request)
        output = result.output
        if request.stage == "reasoning":
            if wrong == "summary":
                output.summary = BAD
            if wrong == "notes":
                output.notes[0].content = BAD
            if wrong == "ai_suggestions":
                output.ai_suggestions = [BAD]
            if wrong == "missing_information":
                output.missing_information = [BAD]
        if request.stage == "planning":
            plan = output.story_plan
            plan.ending.final_image = OPEN
            if wrong == "middle":
                plan.middle.turning_point = BAD
            elif wrong == "merged":
                plan.middle.escalation = "Clouds cover the sky"
                plan.middle.turning_point = BAD
            elif wrong == "logline":
                plan.logline.text = BAD
            elif wrong == "beginning":
                plan.beginning.setup = BAD
            elif wrong == "ending":
                plan.ending.resolution = BAD
            elif wrong in ("twice", "once"):
                plan.logline.text = "Mira gives Sol the ticket."
                plan.beginning.setup = "The wind blows"
                plan.beginning.key_event = "Mira gives Sol the ticket."
                if wrong == "twice":
                    plan.middle.escalation = "The rain stops"
                    plan.middle.turning_point = "Mira gives Sol the ticket."
            elif wrong == "speaker":
                plan.middle.turning_point = 'Sol says “Wait.”'
            elif wrong == "silence":
                plan.middle.turning_point = 'Mira says “Stay here.”'
        return result

    monkeypatch.setattr(providers[0], "request_structured", reply)
    initial = start_project(client)
    url = "/api/projects/" + initial["id"]
    before = client.put(url, json={**payload(initial), "idea": idea, "constraints": [],
                                   "response_language": "en"}).json()
    return url, before, calls


def post(client, url, p):
    return client.post(url, json={"revision": p["revision"]})


@pytest.mark.parametrize("stream", [False, True])
@pytest.mark.parametrize("wrong", [
    "summary", "notes", "ai_suggestions", "missing_information", "beginning", "middle", "ending", "logline",
    "merged", "silence", "speaker", "twice",
])
def test_reject_before_checkpoint_and_public_response(project_client, monkeypatch, stream, wrong):  # noqa: F811
    client, provider = project_client
    idea = {"silence": "Rain falls, no dialogue.", "speaker": 'Mira must say “Wait.”',
            "twice": "Mira gives Sol the ticket once."}.get(wrong, OPEN)
    url, p, calls = prepare(client, [provider], monkeypatch, idea=idea, wrong=wrong)
    analyze = wrong in ("summary", "notes", "ai_suggestions", "missing_information")
    if not analyze:
        p = post(client, url + "/analyze", p).json()
    route = url + ("/analyze" if analyze else "/plan")
    result = post(client, route + ("/stream?checkpoints=true" if stream else ""), p)
    if stream:
        events = [json.loads(line) for line in result.text.splitlines()]
        assert not any(e["type"] == "checkpoint" for e in events)
        error = events[-1]
        assert error["type"] == "error"
    else:
        assert result.status_code == 502
        error = result.json()
    assert BAD not in result.text and error["code"] == BLOCK
    assert error["params"] == {"stage": "reasoning" if analyze else "planning",
                               "field": wrong if analyze or wrong == "logline" else "sections"}
    assert calls == (["reasoning"] if analyze else ["reasoning", "planning"])
    assert client.get(url).json() == p


def test_no_callback_or_critic_on_bad_middle_even_if_end_stays_open(project_client, monkeypatch):  # noqa: F811
    client, provider = project_client
    _, _, calls = prepare(client, [provider], monkeypatch)
    service = create_story_generation_service(provider)
    saved = []
    with pytest.raises(MalformedProviderResponseError):
        service.plan(OPEN, (), response_language="en", on_planned=saved.append)
    assert not saved and calls == ["planning"]


def test_usable_plan_survives_failed_critic_with_a_separate_optional_warning(project_client, monkeypatch):  # noqa: F811
    client, provider = project_client
    url, p, calls = prepare(client, [provider], monkeypatch, wrong=None, critic=True)
    p = post(client, url + "/analyze", p).json()
    assert p["analysis"]["evidence_warning"] == WARN
    result = post(client, url + "/plan", p)
    assert result.status_code == 200 and "private diagnostic" not in result.text
    saved = client.get(url).json()
    plan = saved["plan_generations"][-1]
    assert saved["draft"] == plan["draft"] and plan["critic_status"] == "failed"
    assert plan["evidence_warning"] == WARN and calls == ["reasoning", "planning", "evaluation"]


@pytest.mark.parametrize("cancel", [False, True])
def test_resumed_draft_keeps_private_receipt_but_no_candidate_or_replay(drafting, monkeypatch, cancel):  # noqa: F811
    client, providers = drafting
    url, p, calls = prepare(client, providers, monkeypatch, idea="Mira watches a train.")
    rid = str(uuid4())
    base = url + "/draft-runs"
    run = base + "/" + rid
    body = {"revision": p["revision"], "request_id": rid}
    assert client.post(base, json=body).is_success
    saved = client.get(run).json()
    assert saved["status"] == "needs_input"
    if cancel:
        assert client.post(run + "/cancel").is_success
    response = client.post(run + "/continue", json={"answers": [OPEN, ""],
        "candidate_revision": saved["candidate_revision"]})
    if cancel:
        assert response.status_code == 409 and calls == ["reasoning"]
        return
    assert response.is_success
    reported = client.get(run)
    after = reported.json()
    assert after["status"] == "failed" and after["error_code"] == BLOCK
    assert after["continue_block_reason"] == BLOCK and not after["can_continue"]
    assert after["error_params"] == {"stage": "planning", "field": "sections"}
    items = {i["id"]: i for i in after["workflow_items"]}
    assert items["analysis"]["evidence_warning"] == WARN and items["analysis"]["error_code"] is None
    assert items["plan"]["error_code"] == BLOCK and items["plan_review"]["status"] == "pending"
    candidate = client.get(run + "/candidate")
    assert BAD not in reported.text + candidate.text and candidate.json()["project"]["draft"] is None
    receipt = draft_runs.store().get_run(p["id"], rid)["calls"][-1]
    assert BAD in json.dumps(receipt["output"])
    assert client.post(run + "/continue", json={"candidate_revision": after["candidate_revision"]}).status_code == 409
    assert client.post(base, json=body).json()["error_code"] == BLOCK
    assert calls == ["reasoning", "planning"] and not any(p.requests for p in providers[1:])
    assert client.get(url).json()["draft"] is None


def test_rejected_regeneration_does_not_replace_saved_draft(project_client, monkeypatch):  # noqa: F811
    client, provider = project_client
    url, p, calls = prepare(client, [provider], monkeypatch, critic=True)
    p = post(client, url + "/analyze", p).json()
    monkeypatch.setenv(FLAG, "false")
    prior = post(client, url + "/plan", p).json()
    assert prior["draft"] and "evidence_warning" not in prior["plan_generations"][-1]
    monkeypatch.setenv(FLAG, "true")
    assert post(client, url + "/plan?proposal_only=true", prior).status_code == 502
    assert client.get(url).json() == prior and calls[-1] == "planning"


def test_public_child_signals_are_finite_and_legacy_items_still_round_trip():
    from pydantic import ValidationError

    from app.api.schemas.draft_runs import WorkflowItem

    old = WorkflowItem(id="review", kind="review")
    assert "evidence_warning" not in old.model_dump()
    data = {**old.model_dump(), "children": [{"id": "review:a", "kind": "review_scene",
                                             "error_code": BLOCK, "status": "failed"}]}
    assert WorkflowItem.model_validate(data).children[0].error_code == BLOCK
    data["children"][0]["evidence_warning"] = "raw model text"
    with pytest.raises(ValidationError):
        WorkflowItem.model_validate(data)


def test_standalone_generation_never_calls_critic_with_rejected_text(project_client, monkeypatch):  # noqa: F811
    client, provider = project_client
    _, _, calls = prepare(client, [provider], monkeypatch)
    result = client.post("/api/generate", json={"idea": OPEN, "response_language": "en"})
    assert result.status_code == 502 and BAD not in result.text
    assert result.json()["code"] == BLOCK and calls == ["reasoning", "planning"]


def test_bad_clarification_cannot_become_a_draft_candidate(drafting, monkeypatch):  # noqa: F811
    client, providers = drafting
    url, p, calls = prepare(client, providers, monkeypatch, wrong="summary")
    rid = str(uuid4())
    run = url + "/draft-runs/" + rid
    client.post(url + "/draft-runs", json={"revision": p["revision"], "request_id": rid})
    saved = client.get(run).json()
    assert saved["status"] == "failed" and saved["error_code"] == BLOCK
    assert saved["error_params"]["stage"] == "reasoning" and not saved["can_continue"]
    assert client.get(run + "/candidate").json()["project"]["analysis"] is None
    assert calls == ["reasoning"]


def test_logline_and_event_are_separate_accounts(project_client, monkeypatch):  # noqa: F811
    client, provider = project_client
    url, p, calls = prepare(client, [provider], monkeypatch, idea="Mira gives Sol the ticket once.", wrong="once", critic=True)
    p = post(client, url + "/analyze", p).json()
    result = post(client, url + "/plan", p)
    assert result.status_code == 200 and calls == ["reasoning", "planning", "evaluation"]
    assert result.json()["draft"]["logline"] == "Mira gives Sol the ticket."
