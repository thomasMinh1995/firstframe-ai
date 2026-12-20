"""The optional Qwen policy may not weaken existing draft recovery or change V1."""

import json
import sys
from dataclasses import FrozenInstanceError
from uuid import uuid4

import httpx
import pytest
from test_draft_runs import begin, drafting  # noqa: F401
from test_projects import payload, project_client, start_project  # noqa: F401

from app.api.routes import draft_runs
from app.application import draft_workflow, workflow
from app.application.ai_provider import ProviderMetadata
from app.infrastructure.ollama_provider import OllamaProvider, OllamaProviderConfig
from scripts import check_writing_language as bench
from scripts.qwen_profiles import MODELS

FLAG = "FIRSTFRAME_QWEN_WRITING_V2"
PARENT = "FIRSTFRAME_BILINGUAL_AI"
SMALL, LARGE = "qwen2.5:3b", "qwen2.5:7b"


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_ENV", "local")
    monkeypatch.setenv(PARENT, "true")
    monkeypatch.setenv(FLAG, "true")
    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", lambda *a: pytest.fail("network"))


@pytest.mark.parametrize("model", [SMALL, LARGE])
@pytest.mark.parametrize(
    "parent,child", [(False, False), (True, False), (False, True), (True, True)]
)
def test_profile_selection_and_v1_bytes(monkeypatch, model, parent, child):
    provider = OllamaProvider(OllamaProviderConfig(model))
    calls = []

    def tags(url, **options):
        assert url == "http://127.0.0.1:11434/api/tags" and not options["trust_env"]
        calls.append(url)
        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            json={"models": [{"name": model, "digest": MODELS[model]}]},
        )

    monkeypatch.setattr(httpx, "get", tags)
    monkeypatch.setenv(PARENT, str(parent).lower())
    monkeypatch.delenv(FLAG)
    original = draft_workflow.configuration([provider] * 4)
    assert "qwen_writing" not in original
    monkeypatch.setenv(FLAG, str(child).lower())
    config = draft_workflow.configuration([provider] * 4)
    service = workflow.create_story_generation_service(provider)
    assert json.loads(json.dumps(config)) == config
    selected = config.pop("qwen_writing", None)
    assert json.dumps(config) == json.dumps(original)
    if parent and child:
        assert selected and selected["model"] == model and selected["digest"] == MODELS[model]
        assert len(selected["schema_hash"]) == len(selected["policy_hash"]) == 64
        assert selected["variant"] == ("ollama-qwen2.5-3b" if model == SMALL else None)
        assert len(calls) == 2  # One identity check per command, never four per draft.
        monkeypatch.setenv(FLAG, "false")
        assert service.writing_profile.version == "v2"
        with pytest.raises(FrozenInstanceError):
            service.writing_profile.version = "v1"
    else:
        assert not calls and selected is None and service.writing_profile is None


@pytest.mark.parametrize(
    "reason", ["model", "provider", "endpoint", "mixture", "staging", "digest"]
)
def test_unsupported_profiles_do_not_leak(monkeypatch, reason):
    provider = OllamaProvider(OllamaProviderConfig(SMALL))
    providers = [provider] * 4
    if reason == "model":
        providers = [OllamaProvider(OllamaProviderConfig("other"))] * 4
    elif reason == "endpoint":
        providers = [OllamaProvider(OllamaProviderConfig(SMALL, "http://example.test"))] * 4
    elif reason == "mixture":
        providers[-1] = OllamaProvider(OllamaProviderConfig(LARGE))
    elif reason == "provider":

        class Gemini:
            metadata = ProviderMetadata("gemini", SMALL)

        providers = [Gemini()] * 4
    elif reason == "staging":
        monkeypatch.setenv("FIRSTFRAME_ENV", "staging")
    elif reason == "digest":
        monkeypatch.setattr(provider, "local_model_digest", lambda: "other", raising=False)
    observed = draft_workflow.configuration(providers)
    assert "qwen_writing" not in observed
    monkeypatch.delenv(FLAG)
    assert observed == draft_workflow.configuration(providers)
    assert ("gemini_plan_review" in observed) == (reason == "provider")


def fixtures(monkeypatch, providers):
    for p in providers:
        monkeypatch.setattr(p, "metadata", ProviderMetadata("ollama", SMALL))
        monkeypatch.setattr(p, "local_ollama", True, raising=False)
        monkeypatch.setattr(p, "local_model_digest", lambda: MODELS[SMALL], raising=False)


@pytest.mark.parametrize("change", ["disable", "enable", "digest", "guidance", "schema"])
def test_checkpoint_policy_change_never_calls_again(drafting, monkeypatch, change):  # noqa: F811
    client, providers = drafting
    fixtures(monkeypatch, providers)
    if change == "enable":
        monkeypatch.delenv(FLAG)
    project = start_project(client)
    base = "/api/projects/" + project["id"]
    project = client.put(base, json={**payload(project), "response_language": "en"}).json()
    run_id = str(uuid4())
    url = base + "/draft-runs/" + run_id
    cmd = {"request_id": run_id, "revision": project["revision"]}
    assert client.post(base + "/draft-runs", json=cmd).status_code == 200
    assert client.get(url).json()["status"] == "needs_input"
    c = client.get(url + "/candidate").json()
    assert sum(len(p.requests) for p in providers) == 1
    if change == "schema":
        monkeypatch.setattr(
            workflow._PlanningOutput, "model_json_schema", lambda: {"type": "number"}
        )
    elif change == "guidance":
        monkeypatch.setattr(workflow, "card_review_guidance", lambda **kw: "changed")
    elif change == "digest":
        monkeypatch.setattr(providers[0], "local_model_digest", lambda: "replacement")
    else:
        monkeypatch.setenv(FLAG, "true" if change == "enable" else "false")
    assert client.get(url).json()["continue_block_reason"] == "configuration_changed"
    assert (
        client.post(url + "/continue", json={"candidate_revision": c["revision"]}).status_code
        == 409
    )
    assert c == client.get(url + "/candidate").json()
    assert sum(len(p.requests) for p in providers) == 1
    assert len(draft_runs.store().get_run(project["id"], run_id)["calls"]) == 1


def test_queued_worker_does_not_send(drafting, monkeypatch):  # noqa: F811
    fixtures(monkeypatch, drafting[1])
    queue = []
    monkeypatch.setattr(draft_workflow, "launch", lambda *args: queue.append(args))
    client, providers, _, _, url, _ = begin(drafting)
    monkeypatch.delenv(FLAG)
    draft_workflow.execute(*queue[0])
    assert client.get(url).json()["continue_block_reason"] == "configuration_changed"
    assert not any(p.requests for p in providers)


def test_runner_requires_explicit_profile_and_does_not_cross_replay(tmp_path, monkeypatch):
    case = next(c for c in bench.cases() if c["route"] == "manual")
    legacy = bench.run(case, tmp_path / "old", "fake", 1, bilingual=True)
    assert legacy["profile"] == "v1" and "qwen_writing" not in legacy["config"]
    with pytest.raises(ValueError):
        bench.run(case, tmp_path / "bad", "fake", 1, profile="v2")
    with pytest.raises(ValueError):
        bench.run(
            case, tmp_path / "wrong", "replay", 1, tmp_path / "old", profile="v2", bilingual=True
        )
    out = tmp_path / "out"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "bench",
            "--bilingual",
            "--model",
            LARGE,
            "--profile",
            "v2",
            "--mode",
            "fake",
            "--out",
            str(out),
            "--case",
            case["id"],
            "--max-calls",
            "1",
        ],
    )
    bench.main()
    saved = json.loads((out / case["id"] / "report.json").read_text())
    assert saved["profile"] == "v2" and not saved["real_calls"]
    assert saved["config"]["qwen_writing"]["digest"] == MODELS[LARGE]
    assert {s["profile"] for s in saved["steps"]} == {"v2"}
    saved["config"]["qwen_writing"]["rules_version"] = 0
    (out / case["id"] / "report.json").write_text(json.dumps(saved))
    with pytest.raises(ValueError):
        bench.run(
            case,
            tmp_path / "changed",
            "replay",
            1,
            out / case["id"],
            profile="v2",
            bilingual=True,
            model=LARGE,
        )


@pytest.mark.parametrize("error", ["network", "bad_json", "missing", "duplicate"])
def test_cannot_select_v2_without_identity(monkeypatch, error):
    def tags(url, **kw):
        if error == "network":
            raise httpx.ReadTimeout("unavailable")
        entry = {"name": SMALL, "digest": MODELS[SMALL]}
        body = (
            "?"
            if error == "bad_json"
            else json.dumps({"models": [entry, entry] if error == "duplicate" else []})
        )
        return httpx.Response(200, request=httpx.Request("GET", url), text=body)

    monkeypatch.setattr(httpx, "get", tags)
    provider = OllamaProvider(OllamaProviderConfig(SMALL))
    assert "qwen_writing" not in draft_workflow.configuration([provider] * 4)


def test_runner_never_silently_scores_v1_as_v2(tmp_path, monkeypatch):
    from app.application import writing_profile

    assert writing_profile.DIGESTS == MODELS
    monkeypatch.setattr(writing_profile, "select", lambda *a, **kw: None)
    with pytest.raises(ValueError, match="effective"):
        bench.run(next(bench.cases()), tmp_path / "none", "fake", 1, bilingual=True, profile="v2")
