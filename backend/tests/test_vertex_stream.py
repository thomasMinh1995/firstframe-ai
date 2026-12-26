"""Vertex SSE uses ADC and the same checked Writer stream as Gemini Developer."""

import asyncio
import json
import logging
from dataclasses import replace
from datetime import datetime
from types import SimpleNamespace

import httpx
import pytest
from google.auth.exceptions import RefreshError
from test_gemini_provider import KEY, MODEL, configured  # noqa: F401
from test_gemini_stream import META, QUERY, TEXT, V1, event, invoke, part
from test_projects import project_client  # noqa: F401
from test_screenplay_writing import writing  # noqa: F401
from test_stream_blocks import A, D
from test_stream_protocol import frames, inputs
from test_structured_stream import generations, layers, session  # noqa: F401
from test_vertex_transport import PROJECT, TOKEN, vertex, wire  # noqa: F401

from app.api.routes import screenplays
from app.api.schemas.screenplays import BlockRevisionResult
from app.application import ai_provider as ai
from app.application import stream_control as control
from app.infrastructure.gemini_provider import GeminiProvider

PROMPT = "private-writer-input"
WRITE = replace(QUERY, input_text=PROMPT)
COMPLETE = part(TEXT, finishReason="STOP") + event(**META)


@pytest.fixture
def stream(request, monkeypatch):
    state = request.getfixturevalue("wire")
    for flag in ("STRUCTURED_STREAM", "STREAM_BLOCKS", "VERTEX_STREAM"):
        monkeypatch.setenv("FIRSTFRAME_" + flag, "true")
    monkeypatch.setenv("FIRSTFRAME_VERTEX_PREVIEW_MODEL", MODEL)
    state.provider, state.response, state.events = vertex(), V1, []
    state.chunks, state.closed = [COMPLETE], 0

    class Body(httpx.AsyncByteStream):
        async def __aiter__(self):
            for chunk in state.chunks:
                if isinstance(chunk, Exception):
                    raise chunk
                if chunk is None:
                    await asyncio.sleep(5)
                    state.missed_stop = True
                else:
                    yield chunk

        async def aclose(self):
            state.closed += 1

    async def send(self, request):
        state.calls.append(request)
        return httpx.Response(state.status, stream=Body(), headers={"location": "https://example.invalid"})

    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", send)
    yield state
    assert not state.developer


def test_early_vertex_block_and_usage(stream, request, caplog, monkeypatch):
    caplog.set_level(logging.INFO)
    monkeypatch.setenv("FIRSTFRAME_LANGFUSE_ENABLED", "true")
    monkeypatch.setenv("FIRSTFRAME_WORKFLOW_TRACING", "true")
    expected = vertex().request_structured(WRITE)
    original = stream.calls.pop()
    seen = []

    def split():
        first, tail = TEXT.split("},", 1)
        for byte in part(first + "}"):
            yield bytes([byte])
        seen.extend(stream.events)
        yield part("," + tail, finishReason="STOP") + event(**META)

    stream.chunks = split()
    _, run, root = request.getfixturevalue("session")
    stream.provider = layers(stream.provider, run)
    result = invoke(stream, WRITE)
    call, = stream.calls
    assert str(call.url) == str(original.url).replace(":generateContent", ":streamGenerateContent?alt=sse")
    assert call.method == "POST" and call.content == original.content
    assert call.headers["authorization"] == f"Bearer {TOKEN}1"
    assert call.headers["accept"] == "text/event-stream" and "x-goog-api-key" not in call.headers
    assert seen == [{"index": 0, "block": A}]
    assert stream.events == [*seen, {"index": 1, "block": D}]
    assert stream.closed == 1 and result == expected
    span, = generations(root)
    assert span.ended and span.data["usage_details"] == expected.usage_details
    assert span.data["metadata"]["first_delta_ms"] >= 0
    for secret in (PROJECT, TOKEN, KEY, PROMPT):
        assert secret not in caplog.text + repr((stream.events, span.data))


@pytest.mark.parametrize("reason", ["flag", "unverified", "model", "transport"])
def test_developer_flags_never_enable_vertex(stream, reason, monkeypatch):
    assert control.supports_stream(stream.provider, replace(WRITE, response_model=BlockRevisionResult))
    assert not control.supports_stream(stream.provider, replace(WRITE, stage="evaluation"))
    assert not control.supports_stream(GeminiProvider(MODEL, KEY), WRITE)
    monkeypatch.setenv("FIRSTFRAME_GEMINI_STREAM", "true")
    monkeypatch.setenv("FIRSTFRAME_GEMINI_PREVIEW_MODEL", MODEL)
    if reason == "flag":
        monkeypatch.delenv("FIRSTFRAME_VERTEX_STREAM")
    elif reason == "transport":
        stream.provider = GeminiProvider(MODEL, vertex=SimpleNamespace(post=stream.provider._vertex.post))
    else:
        monkeypatch.setenv("FIRSTFRAME_VERTEX_PREVIEW_MODEL", "" if reason == "unverified" else MODEL + "-other")
    assert not control.supports_stream(stream.provider, WRITE)
    assert not stream.discovery
    assert invoke(stream, WRITE).raw_output == TEXT
    call, = stream.calls
    assert str(call.url).endswith(":generateContent") and not stream.events


def test_refreshes_only_expired_token(stream, monkeypatch):
    monkeypatch.setenv("GEMINI_MAX_CALLS", "3")
    stream.provider = vertex()
    invoke(stream)
    invoke(stream)
    stream.credentials.expiry = datetime(2000, 1, 1)
    invoke(stream)
    assert [r.headers["authorization"] for r in stream.calls] == [f"Bearer {TOKEN}{n}" for n in (1, 1, 2)]
    assert stream.closed == 3 and len(stream.discovery) == 1


@pytest.mark.parametrize("mode", ["slow", "expired", "auth", "stop"])
def test_one_deadline_including_adc(stream, mode, monkeypatch, caplog):
    state = SimpleNamespace(now=1.0, status="running")
    monkeypatch.setattr("app.infrastructure.vertex_transport.monotonic", lambda: state.now)
    refresh = stream.credentials.refresh

    def delay(request):
        if mode == "auth":
            raise RefreshError(TOKEN)
        if mode == "stop":
            state.status = "cancel_requested"
        state.now += 3 if mode == "expired" else 1
        refresh(request)

    monkeypatch.setattr(stream.credentials, "refresh", delay)
    token = control._current.set((SimpleNamespace(get=lambda _: state), "id"))
    try:
        query = replace(WRITE, timeout_seconds=2)
        if mode == "slow":
            assert invoke(stream, query).raw_output == TEXT
            call, = stream.calls
            assert 0 < call.extensions["timeout"]["read"] <= 1 and stream.closed == 1
        else:
            error = {"expired": ai.ProviderTimeoutError, "auth": ai.ProviderRequestError,
                     "stop": control.CancellationRequested}[mode]
            with pytest.raises(error) as caught:
                invoke(stream, query)
            assert not stream.calls and TOKEN not in str(caught.value) + caplog.text
    finally:
        control._current.reset(token)


@pytest.mark.parametrize("code,status,error", [
    (307, "", ai.ProviderRequestError), (401, "", ai.ProviderRequestError),
    (403, "", ai.ProviderRequestError), (429, "RESOURCE_EXHAUSTED", ai.ProviderRateLimitError),
    (429, "", ai.ProviderRequestError), (500, "", ai.ProviderRequestError),
    (503, "UNAVAILABLE", ai.ProviderUnavailableError), (503, "", ai.ProviderRequestError),
])
def test_no_redirect_retry_or_secret_in_logs(stream, code, status, error, caplog):
    caplog.set_level(logging.INFO)
    stream.status = code
    stream.chunks = [json.dumps({"error": {"code": code, "status": status, "message": TOKEN}}).encode()]
    with pytest.raises(error) as caught:
        invoke(stream, WRITE)
    assert type(caught.value) is error
    for secret in (PROJECT, TOKEN, PROMPT):
        assert secret not in str(caught.value) + caplog.text
    with pytest.raises(ai.ProviderRequestError):
        invoke(stream, WRITE)
    assert len(stream.calls) == stream.closed == 1


@pytest.mark.parametrize("mode,error", [
    ("cancel", control.CancellationRequested), ("silent", ai.ProviderTimeoutError),
    ("disconnect", ai.ProviderRequestError), ("eof", ai.MalformedProviderResponseError),
    ("blocked", ai.ProviderRequestError), ("timeout", ai.ProviderTimeoutError),
])
def test_retract_and_close(stream, mode, error):
    state = SimpleNamespace(status="running")

    def chunks():
        yield part(TEXT)
        if mode == "cancel":
            state.status = "cancel_requested"
        yield {"disconnect": httpx.ReadError(TOKEN), "eof": b"", "timeout": httpx.ReadTimeout(TOKEN),
               "blocked": part("", finishReason="SAFETY")}.get(mode)

    stream.chunks = chunks()
    token = control._current.set((SimpleNamespace(get=lambda _: state), "id"))
    try:
        with pytest.raises(error):
            invoke(stream, replace(WRITE, timeout_seconds=1 if mode == "silent" else 8))
    finally:
        control._current.reset(token)
    assert not hasattr(stream, "missed_stop")
    assert stream.events == [{"index": 0, "block": A}, {"index": 1, "block": D}, None]
    assert len(stream.calls) == stream.closed == 1


@pytest.mark.parametrize("ok", [True, False])
def test_vertex_proposal(request, monkeypatch, ok):
    client, _, project, _ = request.getfixturevalue("writing")
    stream = request.getfixturevalue("stream")
    monkeypatch.setenv("FIRSTFRAME_ENV", "local")
    monkeypatch.setenv("FIRSTFRAME_ASSISTANT_STREAM_V2", "true")
    monkeypatch.setenv("FIRSTFRAME_SCREENPLAY_PREVIEW", "true")
    monkeypatch.setattr(screenplays, "get_screenplay_provider", lambda: stream.provider)
    stream.chunks = [part(TEXT), part("", finishReason="STOP" if ok else "SAFETY")]
    url, body, query = inputs(project)
    events = frames(client.post(url, params=query + "&preview=true", json=body))
    kinds = [e["type"] for e in events]
    assert kinds.count("block_completed") == 2 and kinds.count("preview_invalidated") == int(not ok)
    assert kinds[-1] == ("result" if ok else "error")
    current = client.get(f"/api/projects/{project['id']}").json()
    assert current["screenplay"] == project["screenplay"]
    assert current["applicable_screenplay_proposal_ids"] == ([body["request_id"]] if ok else [])
    assert current["screenplay_proposals"][0]["status"] == ("ready" if ok else "failed")
    assert len(stream.calls) == stream.closed == 1


@pytest.mark.parametrize("when", ["before_headers", "partial_line"])
def test_stop_in_flight_cancels_transport(stream, monkeypatch, when):
    state = SimpleNamespace(status="running", interrupted=False)
    handle = httpx.AsyncHTTPTransport.handle_async_request

    async def hold(transport, request):
        if when == "partial_line":
            return await handle(transport, request)
        stream.calls.append(request)
        state.status = "cancel_requested"
        try:
            await asyncio.sleep(5)
        except asyncio.CancelledError:
            state.interrupted = True
            raise

    def partial_line():
        yield b'data: {"candidates":'
        state.status = "cancel_requested"
        yield None

    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", hold)
    stream.chunks = partial_line()
    token = control._current.set((SimpleNamespace(get=lambda _: state), "id"))
    try:
        with pytest.raises(control.CancellationRequested):
            invoke(stream, WRITE)
    finally:
        control._current.reset(token)
    assert state.interrupted is (when == "before_headers")
    assert stream.closed == int(when == "partial_line")
    assert len(stream.calls) == 1 and not stream.events and not hasattr(stream, "missed_stop")


def test_writer_cancel_closes_vertex_before_ack_and_survives_lost_response(request, monkeypatch):
    """Exercise the real API, operation fence and adapter with an offline HTTP transport."""
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    client, _, project, _ = request.getfixturevalue("writing")
    stream = request.getfixturevalue("stream")
    for flag in ("ASSISTANT_STREAM_V2", "SCREENPLAY_PREVIEW", "STREAM_CANCEL", "STREAM_RECOVERY"):
        monkeypatch.setenv("FIRSTFRAME_" + flag, "true")
    monkeypatch.setenv("FIRSTFRAME_ENV", "local")
    monkeypatch.setattr(screenplays, "get_screenplay_provider", lambda: stream.provider)
    waiting = Event()
    closed_at_ack = []
    finish = control.StreamOperations.finish

    def observe(self, rid, worker, status, **kwargs):
        if status == "cancelled":
            closed_at_ack.append(stream.closed)
        return finish(self, rid, worker, status, **kwargs)

    def blocked():
        yield part(TEXT)
        waiting.set()
        yield None  # HTTP body blocks until interrupted or the fixture deadline expires.
        yield part("", finishReason="STOP")

    monkeypatch.setattr(control.StreamOperations, "finish", observe)
    stream.chunks = blocked()
    url, body, query = inputs(project)
    root = f"/api/projects/{project['id']}"
    op = f"{root}/operations/{body['request_id']}"
    with ThreadPoolExecutor(max_workers=1) as pool:
        response = pool.submit(client.post, url, params=query + "&preview=true", json=body)
        assert waiting.wait(5)
        assert client.post(op + "/cancel").status_code == 200  # lose the body
        events = frames(response.result(timeout=8))
    assert events[-1]["type"] == "cancelled"
    assert not hasattr(stream, "missed_stop")
    assert closed_at_ack == [1]
    snapshot = client.get(op + "?snapshot=true").json()
    assert snapshot["status"] == "cancelled" and snapshot["result_id"] is None
    assert frames(client.get(op + "/events"))[-1] == dict(snapshot, type="operation_state", sequence=1)
    saved = client.get(root).json()
    assert saved["screenplay"] == project["screenplay"]
    assert saved["applicable_screenplay_proposal_ids"] == []
    item, = saved["screenplay_proposals"]
    assert item["status"] == "discarded" and item.get("scene") is None
    assert len(stream.calls) == stream.closed == 1
