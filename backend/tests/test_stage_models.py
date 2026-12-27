from dataclasses import replace
from uuid import uuid4

import pytest
from test_gemini_provider import KEY, MODEL, REVIEW, configured
from test_langfuse_export import langfuse, staging
from test_outline_cut_handoff import brief, project_client
from test_staging_gemini import limited
from test_workflow_trace import events, sink

from app.api.routes import draft_runs, projects, screenplays, screenplay_reviews
from app.api.routes.health import ai_status
from app.application import draft_progress, draft_workflow, workflow
from app.application.ai_provider import MissingProviderConfigurationError, ProviderRequestError, StructuredResult
from app.application.workflow_tracing import TracedStoryProvider, action, export_fields
from app.infrastructure.gemini_provider import GeminiProvider

ENV = "FIRSTFRAME_STAGE_MODELS"
ROUTES = ("planner=gemini:gemini-plan,scene_generation=gemini:gemini-scenes,"
          "outline_cut_review=gemini:gemini-fixture,writer=gemini:gemini-write,critic=gemini:gemini-check")


def test_default_and_routes(limited, monkeypatch):
    old = draft_workflow.configuration(draft_runs.providers())
    assert [p["model"] for p in old["providers"]] == [MODEL] * 4
    monkeypatch.setenv(ENV, ROUTES)
    manual = [workflow.create_provider(), projects.get_scene_provider(), screenplays.get_screenplay_provider(),
              screenplay_reviews.get_review_provider()]
    providers = draft_runs.providers()
    assert [p.metadata for p in providers[:4]] == [p.metadata for p in manual]
    assert [p.metadata.model for p in providers] == [
        "gemini-plan", "gemini-scenes", "gemini-write", "gemini-check", "gemini-fixture"]
    monkeypatch.delenv(ENV)
    assert draft_workflow.configuration(draft_runs.providers()) == old
    assert not limited


@pytest.mark.parametrize("bad", ["planner=gemini:", "scene=gemini:gemini-a", "critic=other:x",
    "writer=gemini:gemini-x,writer=gemini:gemini-y", "writer=ollama:qwen", "writer=gemini:bad",
    "writer=gemini:gemini-x\n", "writer=gemini:gemini-x,"])
def test_bad_routes_fail_before_send(limited, monkeypatch, bad):
    monkeypatch.setenv(ENV, bad)
    with pytest.raises(MissingProviderConfigurationError, match=ENV):
        draft_runs.providers()
    assert ai_status()["status"] == "misconfigured" and not limited


def test_mixed_local_and_inherited_checker(limited, monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_ENV", "local")
    monkeypatch.setenv(ENV, "scene_generation=ollama:qwen2.5:7b,writer=openai:gpt-test")
    monkeypatch.setenv("OPENAI_API_KEY", KEY)
    providers = draft_runs.providers()
    assert [(p.metadata.provider, p.metadata.model) for p in providers] == [
        ("gemini", MODEL), ("ollama", "qwen2.5:7b"), ("openai", "gpt-test"), ("gemini", MODEL), ("gemini", MODEL)]
    assert not limited


def test_cut_only_change_blocks_resume_and_unknown_stays_blocked(limited, monkeypatch):
    config = draft_workflow.configuration
    old = config(draft_runs.providers())
    monkeypatch.setenv(ENV, "outline_cut_review=gemini:gemini-review")
    new = config(draft_runs.providers())
    run = dict(config=old, adopted_revision=None, cancel_requested=False, status="interrupted",
               calls=[dict(stage="outline_cut_review")])
    assert draft_progress.continuation_block(run, new) == "configuration_changed"
    assert draft_progress.continuation_block(run, old) == "unknown_result"
    assert not limited


def test_trace_and_shared_manual_limit(limited, monkeypatch, sink):
    monkeypatch.setenv(ENV, ROUTES)
    gen, check = draft_runs.providers()[1::3]
    tid = uuid4().hex
    with action("draft_run", tid):
        TracedStoryProvider(gen).request_structured(replace(REVIEW, stage="scene_generation"))
        TracedStoryProvider(check).request_structured(replace(REVIEW, timeout_seconds=2.5))
    with pytest.raises(ProviderRequestError):
        gen.request_structured(REVIEW)
    rows = [e for e in events(sink, tid) if e.get("as_type") == "generation"]
    assert [r["metadata"]["requested_model"] for r in rows] == ["gemini-scenes", "gemini-fixture"]
    assert rows[0]["metadata"]["model_status"] == "unverified"
    assert rows[1]["model"] == "gemini-fixture-001"
    assert rows[1]["metadata"]["actual_model"] == rows[1]["model"]
    assert rows[1]["metadata"]["parameters"]["timeout_seconds"] == 2.5
    assert rows[1]["metadata"]["parameters"]["max_output_tokens"] == 2000
    assert len(limited) == 2 and KEY not in str(rows)
    assert "gemini-fixture" in limited[1][0]
    unsafe = export_fields(dict(model=KEY, metadata=dict(provider="gemini", requested_model=KEY,
        actual_model=KEY, parameters=dict(timeout_seconds=KEY, temperature=float("nan"), secret=KEY))))
    assert KEY not in str(unsafe) and "nan" not in str(unsafe)
    unsafe = export_fields({"metadata": {"provider": "gemini", "requested_model": "gemini-fixture",
        "parameters": {"timeout_seconds": KEY, "temperature": float("inf")}, "actual_model": KEY}})
    assert unsafe["metadata"]["parameters"] == {} and KEY not in str(unsafe)


@pytest.mark.parametrize("automatic", [False, True])
def test_repair_then_separate_check(project_client, limited, monkeypatch, automatic):
    client, _ = project_client
    url, draft = brief(client)
    saved = client.post(url + "/scene-outline", json={"revision": draft["revision"]}).json()
    monkeypatch.setenv(ENV, ROUTES)
    calls = []

    def send(self, request):
        calls.append((request.stage, self.metadata.model))
        if request.stage != "scene_generation":
            raise ProviderRequestError("stop at check")
        end = "Hà buông tay khỏi chén" + (" rồi nhìn mẹ." if len(calls) == 1 else ".")
        return StructuredResult(request.response_model(closing_speaker="Bà Lan", scenes=[
            {"title": "Bếp", "characters": "Hà", "action": end},
            {"title": "Hỏi", "characters": "Hà, Bà Lan", "action": "Bà Lan hỏi: “Mai con đi à?”."},
        ]), self.metadata.model)

    def resume(store, project_id, run_id, providers):
        store.change(project_id, run_id, lambda run: run.update(candidate=saved, step="outline"))
        draft_workflow.execute(store, project_id, run_id, providers)

    monkeypatch.setenv("GEMINI_MAX_CALLS", "3")
    monkeypatch.setattr(GeminiProvider, "request_structured", send)
    monkeypatch.setattr(draft_workflow, "launch", resume)
    body = {"revision": saved["revision"], "request_id": str(uuid4())}
    if automatic:
        assert client.post(url + "/draft-runs", json=body).status_code == 200
        run = url + "/draft-runs/" + body["request_id"]
        snapshot = client.get(run + "/candidate").json()
        assert client.get(run).json()["continue_block_reason"] == "unknown_result"
        monkeypatch.setenv(ENV, ROUTES.replace("gemini-fixture", "gemini-other"))
        assert client.get(run).json()["continue_block_reason"] == "configuration_changed"
        assert client.post(run + "/continue", json={"candidate_revision": snapshot["revision"]}).status_code == 409
        assert client.get(run + "/candidate").json() == snapshot
    else:
        client.post(url + "/scene-suggestions", json={**body, "mode": "list"})
    assert calls == [("scene_generation", "gemini-scenes")] * 2 + [("outline_cut_review", "gemini-fixture")]
    assert not limited


def test_unreported_model_does_not_become_an_observed_version(limited, monkeypatch, sink):
    import httpx
    from test_gemini_provider import answer
    data = answer()
    data.pop("modelVersion")
    monkeypatch.setattr(httpx, "post", lambda *_a, **_kw: httpx.Response(200, json=data))
    tid = uuid4().hex
    with action("draft_run", tid):
        TracedStoryProvider(projects.get_scene_provider()).request_structured(REVIEW)
    meta = next(e["metadata"] for e in events(sink, tid) if e["name"] == REVIEW.stage)
    assert meta["requested_model"] == MODEL and "actual_model" not in meta
    assert meta["model_status"] == "unverified"


@pytest.mark.parametrize("index,stage", list(enumerate(
    ("planner", "scene_generation", "writer", "critic", "outline_cut_review"))))
def test_change_exactly_one_step(limited, monkeypatch, index, stage):
    monkeypatch.setenv(ENV, stage + "=gemini:gemini-test")
    providers = draft_runs.providers()
    selected = [p.metadata.model for p in providers[:4]] + [providers[4 if len(providers) == 5 else 1].metadata.model]
    expected = [MODEL] * 5
    expected[index] = "gemini-test"
    assert selected == expected
    assert ai_status()["stage_models"] == {stage: "gemini-test"}
    assert not limited


def test_bad_stage_is_actionable_and_redacted(project_client, limited, monkeypatch):
    from test_projects import start_project
    client, _ = project_client
    draft = start_project(client)
    monkeypatch.setattr(draft_workflow, "launch", lambda *args: None)
    monkeypatch.setenv(ENV, "writer=bad:" + KEY)
    response = client.post(f"/api/projects/{draft['id']}/draft-runs",
                           json={"revision": draft["revision"], "request_id": str(uuid4())})
    assert response.status_code == 503
    assert ENV in response.text and KEY not in response.text and not limited


def test_mixed_local_profiles_use_the_same_policy(limited, monkeypatch):
    from app.application import writing_profile
    monkeypatch.setenv("FIRSTFRAME_ENV", "local")
    monkeypatch.setenv("AI_PROVIDER", "ollama")
    monkeypatch.setenv("OLLAMA_MODEL", "qwen2.5:3b")
    monkeypatch.setenv("FIRSTFRAME_QWEN_WRITING_V2", "true")
    monkeypatch.setenv(ENV, "outline_cut_review=gemini:gemini-review")
    gen = projects.get_scene_provider()
    monkeypatch.setattr(type(gen), "local_model_digest", lambda _: writing_profile.DIGESTS["qwen2.5:3b"])
    assert writing_profile.select([gen], bilingual=True) is None
    assert writing_profile.select(draft_runs.providers(), bilingual=True) is None
