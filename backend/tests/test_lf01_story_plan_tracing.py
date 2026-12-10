import asyncio
import json
import re
import sys
from hashlib import sha256
from types import SimpleNamespace

import pytest
from test_plan_recovery import ready
from test_projects import payload, project_client  # noqa: F401

from app.application.ai_provider import MalformedProviderResponseError, ProviderTimeoutError


class Span:
    def __init__(self, **data):
        self.data = data
        self.children = []
        self.ended = False

    def start_observation(self, **data):
        child = Span(**data)
        self.children.append(child)
        return child

    def update(self, **data):
        self.data.update(data)

    def end(self):
        self.ended = True


@pytest.fixture
def langfuse(monkeypatch):
    client = Span()
    options = []

    def create_client(**settings):
        with pytest.raises(RuntimeError):
            asyncio.get_running_loop()
        options.append(settings)
        return client

    monkeypatch.setitem(sys.modules, "langfuse", SimpleNamespace(Langfuse=create_client))
    monkeypatch.setenv("FIRSTFRAME_LANGFUSE_ENABLED", "true")
    monkeypatch.setenv("LANGFUSE_BASE_URL", "http://127.0.0.1:3210")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", "pk-lf-offline")
    monkeypatch.setenv("LANGFUSE_SECRET_KEY", "sk-lf-offline")
    monkeypatch.setenv("LANGFUSE_RELEASE", "test-build-sha")
    return client, options


def start_stream(client, project):
    return client.post(
        f"/api/projects/{project['id']}/plan/stream?checkpoints=true&proposal_only=true",
        headers={"Origin": "http://localhost:3000"},
        json={"revision": project["revision"]},
    )


def events_of(response):
    assert response.status_code == 200
    return [json.loads(line) for line in response.text.splitlines() if line.strip()]


def test_plan_stream_logs_critic_failure(project_client, monkeypatch, langfuse):  # noqa: F811
    client, provider = project_client
    project = ready(client)
    monkeypatch.setenv("DATASET_RECORDING", "off")
    original = provider.request_structured

    def respond(request):
        if request.stage == "evaluation":
            raise MalformedProviderResponseError("critic detail", raw_output="invalid response")
        return original(request)

    monkeypatch.setattr(provider, "request_structured", respond)
    response = start_stream(client, project)
    header = response.headers.get("X-FirstFrame-Trace-Id", "")
    assert re.fullmatch(r"[a-f0-9]{32}", header)
    assert "x-firstframe-trace-id" in response.headers["access-control-expose-headers"].lower()
    events = events_of(response)
    assert events[-1]["type"] == "result"
    assert any(event["type"] == "checkpoint" for event in events)
    sink, settings = langfuse
    (root,) = sink.children
    assert settings[0]["release"] == "test-build-sha"
    assert root.data["trace_context"]["trace_id"] == header
    assert root.data["output"]["status"] == "critic_failed"
    assert root.data["output"]["plan_saved"] is True
    assert root.data["output"]["critic_status"] == "failed"
    assert root.ended and all(span.ended for span in root.children)
    steps = {span.data["name"]: span.data for span in root.children}
    assert project["idea"] in steps["planning"]["input"]["model_input"]
    assert steps["planning"]["metadata"]["prompt_name"] == "story_planner"
    assert steps["planning"]["metadata"]["prompt_variant"] == "default"
    schema = steps["planning"]["input"]["response_schema"]
    serialized = json.dumps(schema, ensure_ascii=False, sort_keys=True).encode()
    assert steps["planning"]["metadata"]["schema_sha256"] == sha256(serialized).hexdigest()
    assert steps["plan_checkpoint_saved"]["output"]["draft"]
    assert steps["evaluation"]["output"]["raw_output"] == "invalid response"


@pytest.mark.parametrize("after_checkpoint", [False, True])
def test_plan_stream_reports_checkpoint_state_on_error(
    project_client, monkeypatch, langfuse, after_checkpoint,  # noqa: F811
):
    client, provider = project_client
    project = ready(client)
    original = provider.request_structured
    url = f"/api/projects/{project['id']}"

    def respond(request):
        if after_checkpoint and request.stage == "planning":
            return original(request)
        if after_checkpoint:
            latest = payload(client.get(url).json())
            latest["idea"] += " Edited in another tab."
            assert client.put(url, json=latest).status_code == 200
        raise ProviderTimeoutError("planner timeout")

    monkeypatch.setattr(provider, "request_structured", respond)
    response = start_stream(client, project)
    events = events_of(response)
    assert events[-1]["type"] == "error"
    assert any(event["type"] == "checkpoint" for event in events) is after_checkpoint
    assert bool(client.get(url).json()["plan_generations"]) is after_checkpoint
    (root,) = langfuse[0].children
    assert root.data["trace_context"]["trace_id"] == response.headers["X-FirstFrame-Trace-Id"]
    assert root.data["output"]["status"] == "failed"
    assert root.data["output"]["plan_saved"] is after_checkpoint
    assert root.data["output"]["critic_status"] == ("pending" if after_checkpoint else None)
    assert next(span for span in root.children if span.data["name"] == "planning").ended


@pytest.mark.parametrize("condition", ["disabled", "nonlocal", "proxy", "unavailable"])
def test_tracing_unavailable_leaves_plan_usable(project_client, monkeypatch, langfuse, condition):  # noqa: F811
    client, _ = project_client
    project = ready(client)
    if condition == "disabled":
        monkeypatch.setenv("FIRSTFRAME_LANGFUSE_ENABLED", "false")
    elif condition == "nonlocal":
        monkeypatch.setenv("LANGFUSE_BASE_URL", "https://example.com")
    elif condition == "proxy":
        monkeypatch.setenv("http_proxy", "http://192.0.2.1:8080")
        monkeypatch.setenv("no_proxy", "example.invalid")
    else:

        def fail(**_settings):
            raise RuntimeError("exporter unavailable")

        monkeypatch.setattr(sys.modules["langfuse"], "Langfuse", fail)

    response = start_stream(client, project)
    result = events_of(response)[-1]
    assert result["type"] == "result"
    assert result["project"]["plan_generations"][-1]["critic_status"] == "reviewed"
    assert "X-FirstFrame-Trace-Id" not in response.headers
    assert not langfuse[1]


def test_exporter_errors_preserve_save_and_event_order(project_client, monkeypatch, langfuse, caplog):  # noqa: F811
    client, provider = project_client
    project = ready(client)
    provider.requests.clear()

    def fail(_span, **_data):
        raise RuntimeError("secret test payload")

    monkeypatch.setattr(Span, "update", fail)
    response = start_stream(client, project)
    assert re.fullmatch("[a-f0-9]{32}", response.headers["X-FirstFrame-Trace-Id"])
    events = events_of(response)
    assert [event["type"] for event in events if event["type"] in {"checkpoint", "result"}] == [
        "checkpoint",
        "result",
    ]
    assert [request.stage for request in provider.requests] == ["planning", "evaluation"]
    result = events[-1]["project"]
    stored = client.get(f"/api/projects/{project['id']}").json()
    assert stored == result
    assert result["plan_generations"][-1]["applied_revision"] is None
    assert result["plan_generations"][-1]["critic_status"] == "reviewed"
    assert langfuse[0].children[0].ended
    assert "secret test payload" not in caplog.text
