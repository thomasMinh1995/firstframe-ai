"""Terminal language errors are safe to display. They never trigger automatic resends."""
import json
from uuid import uuid4

import pytest
from test_draft_runs import drafting
from test_projects import payload, project_client, start_project
from test_scene_outline import update
from test_scene_staging import generate as stage, staging, use_payload
from test_scene_suggestions import setup, suggest
from test_screenplay_writing import adopt, generate, writing

from app.api.routes import draft_runs


@pytest.mark.parametrize("step", ["analysis", "outline"])
def test_draft_mismatch_preserves_checkpoint_and_requires_a_deliberate_restart(drafting, monkeypatch, step):
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    client, providers = drafting
    p = start_project(client)
    base = "/api/projects/" + p["id"]
    # Mentor fixture answers in English. The outline fixture answers in Vietnamese.
    target = "vi" if step == "analysis" else "en"
    p = client.put(base, json={**payload(p), "response_language": target}).json()
    rid = str(uuid4())
    url = base + "/draft-runs/" + rid
    cmd = {"request_id": rid, "revision": p["revision"]}
    r = client.post(base + "/draft-runs", json=cmd)
    assert r.status_code == 200, r.text
    if step == "outline":
        assert client.get(url).json()["status"] == "needs_input"
        c = client.get(url + "/candidate").json()
        resumed = client.post(url + "/continue", json={"candidate_revision": c["revision"],
                                                      "answers": [""] * len(c["project"]["answers"])})
        assert resumed.status_code == 200
    state = client.get(url).json()
    assert state["status"] == ("failed" if step == "analysis" else "partial")
    assert state["error_code"] == "generated_language_mismatch"
    assert not state["can_continue"] and state["continue_block_reason"] == state["error_code"]
    assert not state["sending"] and state["provider_rejection"] is None
    assert any(item["error_code"] == state["error_code"] for item in state["workflow_items"])
    candidate = client.get(url + "/candidate").json()
    assert bool(candidate["project"]["draft"]) == (step == "outline")
    outline = candidate["project"]["scene_outline"]
    if step == "outline":
        assert outline["source"]["draft"] == candidate["project"]["draft"] and not outline["scenes"]
    else:
        assert outline is None
    before = [len(provider.requests) for provider in providers]
    assert before == ([1, 0, 0, 0] if step == "analysis" else [3, 1, 0, 0])
    assert client.post(url + "/continue", json={"candidate_revision": candidate["revision"]}).status_code == 409
    assert client.post(base + "/draft-runs", json=cmd).json()["error_code"] == state["error_code"]
    assert [len(provider.requests) for provider in providers] == before
    assert client.get(base).json() == p
    assert client.get(url + "/candidate").json() == candidate
    raw = draft_runs.store().get_run(p["id"], rid)
    assert raw["target_language"] == target
    assert not any(phrase in json.dumps(state, ensure_ascii=False)
                   for phrase in ("The idea has a clear emotional center.", "Cha đặt lá thư.", p["idea"]))


def test_language_telemetry_never_includes_the_project_or_generated_text(project_client, monkeypatch, caplog):
    import logging
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    client, _ = project_client
    p = start_project(client)
    with caplog.at_level(logging.INFO):
        r = client.post("/api/projects/" + p["id"] + "/analyze", json={"revision": p["revision"]})
    assert r.status_code == 502
    lines = [record.getMessage() for record in caplog.records if "generated_language_mismatch" in record.getMessage()]
    assert lines and "reasoning" in lines[0]
    assert all(p["idea"] not in text and p["id"] not in text and "emotional center" not in text for text in lines)


@pytest.mark.parametrize("step", ["write", "review", "plan_review"])
def test_late_failure_keeps_the_last_good_scene_or_completed_draft(drafting, monkeypatch, step):
    from app.application.screenplay_review import PRESENTATION

    client, providers = drafting
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")

    def localize(provider):
        from copy import deepcopy
        original = provider.request_structured

        def answer(request):
            result = deepcopy(original(request))
            if request.stage == "evaluation":
                result.output.reviews[0].observation = "Cô nhìn qua cửa sổ rồi trở về căn bếp của mình."
            if request.stage == "scene_generation":
                for scene in result.output.scenes:
                    scene.title = "Kitchen"
                    scene.action = "The father waits in the kitchen."
                    scene.purpose, scene.transition = "Keep the pause.", "Cut to the door."
            if request.stage == "screenplay_generation" and (step != "write" or len(provider.requests) == 1):
                scene = result.output.scene
                scene.heading = "INT. KITCHEN"
                scene.blocks[0].text = "The father watches the door."
                scene.blocks[1].speaker, scene.blocks[1].text = "Daughter", "I am here, Dad."
            return result

        monkeypatch.setattr(provider, "request_structured", answer)

    if step == "plan_review":
        localize(providers[0])
    localize(providers[1])
    localize(providers[2])
    if step == "review":
        monkeypatch.setitem(PRESENTATION["English"], "reference", PRESENTATION["Vietnamese"]["reference"])
    p = start_project(client)
    base = "/api/projects/" + p["id"]
    p = client.put(base, json={**payload(p), "response_language": "en"}).json()
    rid = str(uuid4())
    url = base + "/draft-runs/" + rid
    cmd = {"revision": p["revision"], "request_id": rid}
    client.post(base + "/draft-runs", json=cmd).raise_for_status()
    c = client.get(url + "/candidate").json()
    client.post(url + "/continue", json={"candidate_revision": c["revision"],
                                        "answers": [""] * len(c["project"]["answers"])}).raise_for_status()
    state = client.get(url).json()
    candidate = client.get(url + "/candidate").json()
    scenes = candidate["project"]["screenplay"]["scenes"]
    assert scenes[0]["blocks"][0]["text"] == "The father watches the door."
    if step == "plan_review":
        assert candidate["project"]["screenplay_reviews"]
        assert not draft_runs.store().get_run(p["id"], rid).get("plan_review_result")
    else:
        assert not candidate["project"]["screenplay_reviews"]
    if step == "write":
        assert state["status"] == "partial" and state["completed_scenes"] == 1
        assert state["error_code"] == "generated_language_mismatch"
        assert not scenes[1]["blocks"] and not providers[3].requests
        assert not state["can_continue"] and state["continue_block_reason"] == state["error_code"]
    else:
        assert state["status"] == "ready" and all(s["blocks"] for s in scenes)
        assert state["review_error_code"] == "generated_language_mismatch"
        warning = next(i for i in state["workflow_items"] if i["id"] == step)
        assert warning["status"] == "warning" and warning["error_code"] == state["review_error_code"]
    counts = [len(p.requests) for p in providers]
    assert client.post(url + "/continue", json={"candidate_revision": candidate["revision"]}).status_code == 409
    assert [len(p.requests) for p in providers] == counts
    assert client.get(base).json() == p


def test_aggregate_signal_counts_are_distinct_and_redacted(caplog, monkeypatch):
    import logging
    from types import SimpleNamespace

    from app.application.ai_provider import MalformedProviderResponseError, ProviderTimeoutError
    from app.application.generated_language import check_generated
    from app.application.workflow_tracing import TracedStoryProvider

    secret = "RestrictedLine"
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    caplog.set_level(logging.INFO)
    check_generated("en", "planning", {secret: [secret], "logline": ["She walks in the garden."]})
    for error in (MalformedProviderResponseError(secret, raw_output=secret),
                  ProviderTimeoutError(secret), InterruptedError(secret)):
        def fail(request):
            raise error

        provider = TracedStoryProvider(SimpleNamespace(request_structured=fail))
        with pytest.raises(type(error)):
            provider.request_structured(SimpleNamespace(stage="planning", input_text=secret))
    lines = [r.getMessage() for r in caplog.records if "writing_check" in r.getMessage()]
    assert all(secret not in line and "garden" not in line for line in lines)
    for code in ("insufficient_evidence", "matched", "invalid_schema", "provider_error", "interrupted"):
        assert sum(code in line and "planning" in line for line in lines) == 1
    caplog.clear()
    monkeypatch.delenv("FIRSTFRAME_BILINGUAL_AI")
    check_generated("vi", "reasoning", {"summary": [secret]})
    assert not any("writing_check" in r.getMessage() for r in caplog.records)


@pytest.mark.parametrize("kind", ["setup", "staging", "writing"])
def test_trial_checks_pending_untouched_ai_fields_but_allows_author_edits(request, kind, monkeypatch):
    # A saved choice can predate the output check. Both POST and legacy PUT must be safe.
    client, provider, p, *_ = request.getfixturevalue(kind)
    base = "/api/projects/" + p["id"]
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "false")
    wrong = "The father puts the letter on the table and waits for his daughter."
    if kind == "setup":
        p = client.put(base, json={**payload(p), "response_language": "en"}).json()
        saved = suggest(client, p)[0].json()
        proposal = saved["scene_proposals"][-1]
        body = {**update(saved, proposal["scenes"]), "scene_proposal_id": proposal["id"]}
    elif kind == "staging":
        provider.bad = lambda ideas, _: ideas[0].update(suggestion=wrong)
        saved = stage(client, p)[0].json()
        proposal = saved["staging_proposals"][-1]
        idea = proposal["staging_ideas"][0]
        body = use_payload(saved, proposal, idea, wrong)
    else:
        provider.output.scene.blocks[0].text = wrong
        saved = generate(client, p)[0].json()
        proposal = saved["screenplay_proposals"][-1]
        body = adopt(saved, proposal)
    assert proposal["status"] == "ready"
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    failed = client.put(base, json=body)
    assert failed.status_code == 502
    assert failed.json()["code"] == "generated_language_mismatch"
    assert failed.json()["params"]["scene"] == 1
    assert client.get(base).json() == saved
    if kind == "writing":
        path = base + "/screenplay-proposals/" + proposal["id"] + "/apply"
        assert client.post(path, json={"revision": saved["revision"]}).status_code == 502
        assert client.get(base).json() == saved
        body["screenplay"]["scenes"][0]["blocks"][0]["text"] = "He keeps the letter on the table."
        body["screenplay_proposal_previews"] = {proposal["id"]: body["screenplay"]["scenes"][0]}
    elif kind == "staging":
        body = use_payload(saved, proposal, idea, "He takes a step to the side.")
    else:
        for scene in body["scene_outline"]["scenes"]:
            scene.update(action="The father waits for his daughter.", purpose="Leave the ending open.")
    assert client.put(base, json=body).status_code == 200
    assert len(provider.requests) == 1


def test_editing_just_the_speaker_does_not_bypass_an_unchanged_wrong_line(writing, monkeypatch):
    client, provider, p, _ = writing
    base = "/api/projects/" + p["id"]
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "false")
    provider.output.scene.blocks[1].text = "I will bring the letter to the house."
    saved = generate(client, p)[0].json()
    proposal = saved["screenplay_proposals"][-1]
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    path = base + "/screenplay-proposals/" + proposal["id"] + "/apply"
    scene = proposal["scene"]
    scene["blocks"][1]["speaker"] = "Lan"
    response = client.post(path, json={"revision": saved["revision"], "scene": scene})
    assert response.status_code == 502
    assert response.json()["params"]["field"] == "dialogue"
    assert client.get(base).json()["screenplay"] == p["screenplay"]
    assert len(provider.requests) == 1


def test_timeout_counts_an_interrupted_run_separately_from_the_call(drafting, monkeypatch, caplog):
    from app.application.ai_provider import ProviderTimeoutError
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    client, providers = drafting
    p = start_project(client)
    url = "/api/projects/" + p["id"] + "/draft-runs"
    rid = str(uuid4())

    def timeout(request):
        raise ProviderTimeoutError("Private provider message")

    monkeypatch.setattr(providers[0], "request_structured", timeout)
    caplog.set_level("INFO")
    client.post(url, json={"revision": p["revision"], "request_id": rid}).raise_for_status()
    state = client.get(url + "/" + rid).json()
    assert state["status"] == "interrupted" and state["continue_block_reason"] == "unknown_result"
    lines = [r.getMessage() for r in caplog.records if "writing_check" in r.getMessage()]
    assert sum("reasoning" in s and "provider_error" in s for s in lines) == 1
    assert sum("draft_run" in s and "interrupted" in s for s in lines) == 1
    assert all(p["id"] not in s and "Private" not in s and rid not in s for s in lines)
