from dataclasses import replace
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient
from test_gemini_provider import KEY, MODEL, REVIEW, configured  # noqa: F401
from test_langfuse_export import langfuse, project_client, staging  # noqa: F401

from app.application.ai_provider import MissingProviderConfigurationError, ProviderRequestError
from app.application.draft_workflow import RecordedProvider
from app.infrastructure.provider_factory import create_provider
from app.main import create_app


@pytest.fixture
def limited(configured, monkeypatch):  # noqa: F811
    monkeypatch.setenv("GEMINI_TIMEOUT_SECONDS", "45")
    monkeypatch.setenv("GEMINI_MAX_CALLS", "2")
    monkeypatch.setenv("GEMINI_RUN_OUTPUT_TOKENS", "4001")
    return configured


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("GEMINI_MAX_CALLS", "0"),
        ("GEMINI_MAX_CALLS", "33"),
        ("GEMINI_TIMEOUT_SECONDS", "nan"),
        ("GEMINI_TIMEOUT_SECONDS", "181"),
        ("GEMINI_RUN_OUTPUT_TOKENS", "1"),
        ("GEMINI_RUN_OUTPUT_TOKENS", "999999"),
    ],
)
def test_bad_limit_fails_closed(limited, monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(MissingProviderConfigurationError, match=name):
        create_provider()
    assert not limited


def test_manual_limits_and_shorter_step_deadline(limited):
    provider = create_provider()
    for seconds in (None, 1.5):
        provider.request_structured(replace(REVIEW, timeout_seconds=seconds))
    with pytest.raises(ProviderRequestError):
        provider.request_structured(REVIEW)
    assert [args["timeout"] for _, args in limited] == [45, 1.5]
    assert [args["json"]["generationConfig"]["maxOutputTokens"] for _, args in limited] == [
        2000,
        2000,
    ]


def test_restart_and_other_steps_share_one_draft_budget(limited):
    run = {"calls": [], "cancel_requested": False, "sending": False}
    store = SimpleNamespace(get_run=lambda *_: run, change=lambda _p, _r, apply: apply(run))

    def send(request):
        return RecordedProvider(create_provider(), store, "p", "r").request_structured(request)

    assert send(REVIEW).output == send(REVIEW).output
    send(replace(REVIEW, stage="screenplay_generation"))
    run["sending"] = False
    with pytest.raises(ProviderRequestError):
        send(replace(REVIEW, stage="screenplay_review"))
    assert len(limited) == len(run["calls"]) == 2
    assert not run["sending"] and KEY not in str(run)


def test_interrupted_draft_cannot_send_a_different_stage_after_restart(limited):
    run = {"calls": [{"key": "uncertain"}], "cancel_requested": False, "sending": False}
    store = SimpleNamespace(get_run=lambda *_: run, change=lambda _p, _r, apply: apply(run))
    provider = RecordedProvider(create_provider(), store, "p", "r")
    with pytest.raises(ProviderRequestError):
        provider.request_structured(REVIEW)
    assert not limited and len(run["calls"]) == 1 and not run["sending"]


def test_no_further_requests_after_failure(limited, monkeypatch):
    def reject(*args, **kwargs):
        limited.append(True)
        return httpx.Response(429, text=KEY)

    monkeypatch.setattr(httpx, "post", reject)
    provider = create_provider()
    with pytest.raises(ProviderRequestError, match="429"):
        provider.request_structured(REVIEW)
    with pytest.raises(ProviderRequestError):
        provider.request_structured(REVIEW)
    assert len(limited) == 1


def test_authenticated_status_never_calls_provider(limited, monkeypatch):
    client = TestClient(create_app())
    url = "/api/ai/status"
    monkeypatch.setenv("AUTH_MODE", "google")
    assert client.get(url).status_code == 401
    monkeypatch.setenv("AUTH_MODE", "local")
    result = client.get(url)
    assert result.status_code == 200 and KEY not in result.text
    status = result.json()
    assert status["status"] == "configured" and status["model"] == MODEL
    assert status["release"] == "a" * 40 and status["max_calls"] == 2
    monkeypatch.delenv("GEMINI_API_KEY")
    assert client.get(url).json()["status"] == "misconfigured"
    monkeypatch.setenv("AI_PROVIDER", "disabled")
    assert client.get(url).json()["status"] == "disabled"
    with pytest.raises(MissingProviderConfigurationError, match="disabled"):
        create_provider()
    assert client.get("/health").json() == {"status": "ok", "service": "firstframe-backend"}
    assert not limited


def test_deploy_filters_key_and_rejects_bad_limits():
    import os
    import subprocess
    from pathlib import Path

    script = Path(__file__).resolve().parents[2] / "deploy/staging/runtime.sh"
    data = {
        "STAGING_AI_PROVIDER": "gemini",
        "GEMINI_MODEL": MODEL,
        "GEMINI_API_KEY": KEY,
        "GEMINI_TIMEOUT_SECONDS": "180",
        "GEMINI_MAX_CALLS": "1",
        "GEMINI_RUN_OUTPUT_TOKENS": "1024",
    }

    def prepare(**overrides):
        return subprocess.run(
            ["bash", str(script)],
            capture_output=True,
            text=True,
            check=False,
            env={"PATH": os.environ["PATH"], **data, **overrides},
        )

    off = prepare(STAGING_AI_PROVIDER="disabled")
    assert off.returncode == 0 and KEY not in off.stdout + off.stderr
    active = prepare()
    assert active.returncode == 0 and KEY in active.stdout and KEY not in active.stderr
    for invalid in (
        {"STAGING_AI_PROVIDER": "bad"},
        {"GEMINI_API_KEY": ""},
        {"GEMINI_API_KEY": KEY + "\nX=1"},
        {"GEMINI_RUN_OUTPUT_TOKENS": "0"},
        {"GEMINI_MAX_CALLS": "00"},
        {"GEMINI_MODEL": "gemini-$(echo bad)"},
        {"GEMINI_TIMEOUT_SECONDS": "181"},
    ):
        result = prepare(**invalid)
        assert result.returncode and KEY not in result.stdout + result.stderr


def test_staging_plan_https_target_release_and_error(limited, monkeypatch, staging, project_client):  # noqa: F811
    from test_gemini_provider import answer
    from test_lf01_story_plan_tracing import events_of, ready, start_stream

    from app.application.workflow import _PlanningOutput
    from app.application.workflow_tracing import TRACE_ID_HEADER

    client, fake = project_client
    project = ready(client)
    monkeypatch.setattr("app.application.workflow.create_provider", create_provider)

    def post(url, **kwargs):
        limited.append((url, kwargs))
        if len(limited) == 1:
            output = fake.request_structured(replace(REVIEW, response_model=_PlanningOutput)).output
            response = answer(output.model_dump_json())
            response["modelVersion"] = MODEL + "-001"
            return httpx.Response(200, json=response)
        return httpx.Response(429, text=KEY)

    monkeypatch.setattr(httpx, "post", post)
    response = start_stream(client, project)
    assert events_of(response)[-1]["type"] == "result"
    assert len(limited) == 2 and all(
        url.startswith("https://generativelanguage.googleapis.com/") for url, _ in limited
    )
    sink, (cfg,) = staging
    assert cfg["release"] == "a" * 40 and cfg["environment"] == "staging"
    (root,) = sink.children
    assert root.data["trace_context"]["trace_id"] == response.headers[TRACE_ID_HEADER]
    assert root.data["output"]["plan_saved"] and root.data["output"]["status"] == "critic_failed"
    steps = {obs.data["name"]: obs.data for obs in root.children}
    assert (
        steps["planning"]["usage_details"]["total"] == 111
        and steps["planning"]["model"] == MODEL + "-001"
    )
    assert KEY not in str(steps) and project["idea"] not in str(steps)
