import json
import re
from dataclasses import replace

import pytest
from test_lf01_story_plan_tracing import (
    events_of,
    langfuse,  # noqa: F401
    project_client,  # noqa: F401
    ready,
    start_stream,
)

from app.application import workflow_tracing as tracing
from app.application.ai_provider import MalformedProviderResponseError, ProviderMetadata

ORIGIN = "https://traces.qa.example:9443"
MARKERS = ("token-QA-339", "qa339@example.invalid", "PRIVATE-QA-339")


@pytest.fixture
def staging(monkeypatch, langfuse):  # noqa: F811
    monkeypatch.setenv("FIRSTFRAME_ENV", "staging")
    monkeypatch.setenv("FIRSTFRAME_RELEASE", "a" * 40)
    monkeypatch.setenv("LANGFUSE_BASE_URL", ORIGIN)
    monkeypatch.setenv("LANGFUSE_TRACING_ENVIRONMENT", "not-staging")
    monkeypatch.setenv("no_proxy", "*")
    monkeypatch.setattr(tracing, "_client_to_flush", None)
    return langfuse


@pytest.mark.parametrize("url", [
    "http://traces.qa.example", "http://127.0.0.1:3210", "https://localhost",
    "https://[::1]", "https://user@traces.qa.example", "https://localhost:bad",
    "https://traces.qa.example/#foo", "https://traces.qa.example?query",
    "https://traces.qa.example/other", "https://traces.qa.example\\@localhost",
])
def test_wrong_endpoint(monkeypatch, staging, url):
    monkeypatch.setenv("LANGFUSE_BASE_URL", url)
    assert not tracing.prepare_plan_trace().id
    assert not staging[1]


def test_only_safe_fields_reach_sdk(project_client, monkeypatch, staging):  # noqa: F811
    client, provider = project_client
    project = ready(client)
    provider.metadata = ProviderMetadata("gemini", "gemini-test", {"nested": MARKERS})
    original = provider.request_structured

    def respond(request):
        if request.stage == "evaluation":
            raise MalformedProviderResponseError(MARKERS[1], raw_output=MARKERS[2])
        return replace(original(request), raw_output=MARKERS[0], response_id=MARKERS[1])

    monkeypatch.setattr(provider, "request_structured", respond)
    response = start_stream(client, project)
    assert events_of(response)[-1]["type"] == "result"
    header = response.headers.get(tracing.TRACE_ID_HEADER)
    assert header
    sink, (opts,) = staging
    assert opts["environment"] == "staging" and opts["release"] == "a" * 40
    assert opts["base_url"] == ORIGIN
    (root,) = sink.children
    assert root.data["trace_context"]["trace_id"] == header
    assert root.data["output"]["status"] == "critic_failed"
    assert root.data["output"]["plan_saved"] is True
    steps = {child.data["name"]: child.data for child in root.children}
    assert steps["evaluation"]["level"] == "ERROR"
    assert steps["planning"]["metadata"]["provider"] == "gemini"
    assert re.fullmatch("[a-f0-9]{64}", steps["planning"]["metadata"]["prompt_sha256"])
    exported = json.dumps([root.data, steps], ensure_ascii=False)
    for private in (*MARKERS, project["idea"], project["id"], "raw_output", "input", "draft"):
        assert private not in exported


@pytest.mark.parametrize("mode", ["disabled", "outage", "missing_key", "invalid_release"])
def test_checkpoint_without_export(project_client, monkeypatch, staging, mode, caplog):  # noqa: F811
    client, _ = project_client
    project = ready(client)
    if mode == "disabled":
        monkeypatch.setenv("FIRSTFRAME_LANGFUSE_ENABLED", "false")
    elif mode == "missing_key":
        monkeypatch.delenv("LANGFUSE_SECRET_KEY")
    elif mode == "invalid_release":
        monkeypatch.setenv("FIRSTFRAME_RELEASE", "not-a-sha")
    else:
        def fail(**_):
            raise ConnectionError(MARKERS[0])

        monkeypatch.setattr(staging[0], "start_observation", fail)
    response = start_stream(client, project)
    events = events_of(response)
    assert events[-1]["type"] == "result" and any(e["type"] == "checkpoint" for e in events)
    assert client.get(f"/api/projects/{project['id']}").json()["plan_generations"]
    assert MARKERS[0] not in caplog.text
    if mode == "outage":
        assert "ConnectionError" in caplog.text
    else:
        assert tracing.TRACE_ID_HEADER not in response.headers


def test_check_requires_complete_readback():
    from types import SimpleNamespace

    from scripts.langfuse_smoke import verified

    rows = [
        SimpleNamespace(name=n, trace_id="id", release="sha", environment="staging",
                        model_dump_json=lambda: "{}")
        for n in ("story_plan", "planning", "plan_checkpoint_saved", "plan_critic_failed")
    ]
    assert verified(rows, "id", "sha")
    assert not verified(rows, "wrong", "sha")
    assert not verified(rows, "id", "wrong")
    assert not verified(rows[:-1], "id", "sha")
    rows[0].environment = "local"
    assert not verified(rows, "id", "sha")
    rows[0].environment = "staging"
    for marker in MARKERS:
        rows[0].model_dump_json = lambda m=marker: m
        with pytest.raises(ValueError, match="Unexpected marker"):
            verified(rows, "id", "sha")


def test_real_exporter_stops_redirects(monkeypatch, staging):
    from requests import Response
    from requests.adapters import HTTPAdapter

    seen = []

    def send(self, request, **kwargs):
        seen.append(request.url)
        response = Response()
        response.status_code = 307
        response.headers["Location"] = "https://other.example/"
        response._content = b""
        response.request = request
        response.url = request.url
        return response

    monkeypatch.setattr(HTTPAdapter, "send", send)
    sender = tracing.exporter(ORIGIN)
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import SimpleSpanProcessor

    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(sender))
    provider.get_tracer("QA").start_span("qa").end()
    provider.shutdown()
    assert seen == [ORIGIN + "/api/public/otel/v1/traces"]


def test_unknown_fields_and_labels_do_not_leak(staging):
    unsafe = dict.fromkeys(("name", "as_type", "level", "model"), MARKERS[0])
    unsafe["metadata"] = {"provider": "gemini", "prompt_sha256": MARKERS[1], "schema_sha256": "a" * 64}
    unsafe["trace_context"] = {"trace_id": MARKERS[0]}
    unsafe["output"] = {"status": MARKERS[1], "plan_saved": MARKERS[0], "critic_status": MARKERS[2]}
    safe = tracing.export_fields(unsafe)
    assert safe["metadata"]["schema_sha256"] == "a" * 64
    for marker in MARKERS:
        assert marker not in json.dumps(safe)


def test_only_numeric_token_counts_reach_langfuse(staging):
    counts = {"input": 52, "output": 59, "total": 111, "reasoning": 0}
    fields = tracing.export_fields({"usage_details": {**counts, MARKERS[0]: 1, "raw": MARKERS[1]}})
    assert fields == {"usage_details": counts}
    assert tracing.export_fields(
        {"usage_details": {"input": -1, "output": False, "total": MARKERS[2]}}
    ) == {}


def test_pin_gemini_version_to_configured_model(monkeypatch, staging):
    model = "gemini-3.5-flash-lite"
    monkeypatch.setenv("GEMINI_MODEL", model)
    version = {"model": model + "-001"}
    assert tracing.export_fields(version) == version
    for unsafe in (model + "-" + MARKERS[0], "different-001", MARKERS[1]):
        assert tracing.export_fields({"model": unsafe}) == {}
