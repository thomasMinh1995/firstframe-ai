import asyncio
import json
from dataclasses import replace
from types import SimpleNamespace

import httpx
import pytest
from test_projects import project_client  # noqa: F401
from test_screenplay_writing import writing  # noqa: F401
from test_stream_blocks import QUERY, SCENE, SOURCE, A, D
from test_stream_protocol import frames, inputs

from app.api.routes import screenplays
from app.api.schemas.screenplays import BlockRevisionResult
from app.application import ai_provider as ai
from app.application import stream_control as control
from app.application.stream_blocks import request_blocks
from app.infrastructure.ollama_provider import OllamaProvider, OllamaProviderConfig

TEXT = json.dumps(SCENE, ensure_ascii=False)
QUERY = replace(QUERY, think=False, timeout_seconds=8)
PROVIDER = OllamaProvider(OllamaProviderConfig("qwen2.5:3b", context_length=8192))


def frame(text="", done=False, **extra):
    return dict(model="actual", message={"content": text, "thinking": "private"}, done=done, **extra)


def line(*args, **kwargs):
    return json.dumps(frame(*args, **kwargs), ensure_ascii=False).encode() + b"\r\n"


@pytest.fixture
def wire(monkeypatch):
    for name in ("OLLAMA_STREAM", "STRUCTURED_STREAM", "STREAM_BLOCKS"):
        monkeypatch.setenv("FIRSTFRAME_" + name, "true")
    state = SimpleNamespace(calls=[], closed=0, events=[], chunks=[], status=200)

    def post(url, *, json, timeout, trust_env):
        state.calls.append((url, json, timeout))
        return httpx.Response(200, json=frame(TEXT, True), request=httpx.Request("POST", url))

    class Body(httpx.AsyncByteStream):
        async def __aiter__(self):
            for chunk in state.chunks:
                if chunk is None:
                    await asyncio.sleep(5)
                    state.ignored_stop = True
                else:
                    yield chunk

        async def aclose(self):
            state.closed += 1

    async def send(self, request):
        assert request.method == "POST"
        state.calls.append((str(request.url), json.loads(request.content), request.extensions["timeout"]["read"]))
        return httpx.Response(state.status, stream=Body())

    monkeypatch.setattr(httpx, "post", post)
    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", send)
    return state


def invoke(wire, query=QUERY):
    return request_blocks(PROVIDER, query, SOURCE, [], wire.events.append)


def test_one_post_before_final(wire):
    expected = PROVIDER.request_structured(QUERY)
    url, payload, timeout = wire.calls.pop()
    early = []

    def fragmented():
        head, tail = TEXT.split("},", 1)
        for byte in line(head + "}"):
            yield bytes([byte])
        early.extend(wire.events)
        yield line() + line("," + tail, True, done_reason="stop")

    wire.chunks = fragmented()
    assert invoke(wire) == expected
    assert wire.calls == [(url, dict(payload, stream=True), timeout)]
    assert early == [{"index": 0, "block": A}]
    assert wire.events == [*early, {"index": 1, "block": D}]
    assert wire.closed == 1 and expected.raw_output == TEXT and expected.model == "actual"


def test_opt_in_only(wire, monkeypatch):
    assert control.supports_stream(PROVIDER, replace(QUERY, response_model=BlockRevisionResult))
    for other in (replace(QUERY, stage="screenplay_review"), replace(QUERY, response_model=type(SOURCE))):
        assert not control.supports_stream(PROVIDER, other)
    monkeypatch.delenv("FIRSTFRAME_OLLAMA_STREAM")
    assert invoke(wire).raw_output == TEXT
    assert not wire.events and len(wire.calls) == 1 and wire.calls[0][1]["stream"] is False


@pytest.mark.parametrize("tail", [
    b"", b"\xff\n", b"{bad}\n", b'{"error":"private"}\n', b'{"done":true,"done":false}\n',
    line(done=1), line(done=True)[:-2], line(done=True, done_reason="length"),
    b'{"model":"other","done":true}\n', line(done=True, done_reason="cancelled"),
    line(done=True, error="private"), line(done=True) * 2, line("!", True), line(1, True),
])
def test_retract_on_invalid_stream(wire, tail):
    wire.chunks = [line(TEXT), tail]
    with pytest.raises(ai.ProviderError, match="stream") as caught:
        invoke(wire)
    assert "private" not in str(caught.value)
    assert wire.events[-1] is None and wire.closed == len(wire.calls) == 1


@pytest.mark.parametrize("cancel", [True, False])
def test_interrupt_silent_body(wire, cancel):
    state = SimpleNamespace(status="running")
    token = control._current.set((SimpleNamespace(get=lambda _: state), "id"))

    def paused():
        yield line(TEXT)
        if cancel:
            state.status = "cancel_requested"
        yield None

    wire.chunks = paused()
    try:
        with pytest.raises(control.CancellationRequested if cancel else ai.ProviderTimeoutError):
            invoke(wire, replace(QUERY, timeout_seconds=8 if cancel else 1))
    finally:
        control._current.reset(token)
    assert not hasattr(wire, "ignored_stop")
    assert wire.events[-1] is None and wire.closed == len(wire.calls) == 1


def test_http_error(wire):
    wire.status = 500
    with pytest.raises(ai.ProviderRequestError):
        invoke(wire)
    assert not wire.events and wire.closed == len(wire.calls) == 1


@pytest.mark.parametrize("ok", [True, False])
def test_assistant_route(request, monkeypatch, ok):
    client, _, project, _ = request.getfixturevalue("writing")
    wire = request.getfixturevalue("wire")
    monkeypatch.setenv("FIRSTFRAME_ENV", "local")
    monkeypatch.setenv("FIRSTFRAME_ASSISTANT_STREAM_V2", "true")
    monkeypatch.setenv("FIRSTFRAME_SCREENPLAY_PREVIEW", "true")
    monkeypatch.setattr(screenplays, "get_screenplay_provider", lambda: OllamaProvider(OllamaProviderConfig("qwen2.5:3b")))
    wire.chunks = [line(TEXT), line(done=True) if ok else b'{"error":"private"}\n']
    url, body, query = inputs(project)
    events = frames(client.post(url, params=query + "&preview=true", json=body))
    types = [e["type"] for e in events]
    assert types.count("block_completed") == 2
    assert types.count("preview_invalidated") == int(not ok)
    assert types[-1] == ("result" if ok else "error")
    assert not any(secret in repr(events) for secret in ("private", "thought", "thinking"))
    current = client.get(f"/api/projects/{project['id']}").json()
    assert current["screenplay"] == project["screenplay"]
    proposal, = current["screenplay_proposals"]
    assert proposal["status"] == ("ready" if ok else "failed")
    assert current["applicable_screenplay_proposal_ids"] == ([body["request_id"]] if ok else [])
    assert len(wire.calls) == wire.closed == 1


def test_busy_thinking_cannot_hide_stop(wire):
    state = SimpleNamespace(status="running")
    token = control._current.set((SimpleNamespace(get=lambda _: state), "id"))

    def thinking():
        state.status = "cancel_requested"
        yield line()
        wire.ignored_stop = True

    wire.chunks = thinking()
    try:
        with pytest.raises(control.CancellationRequested):
            invoke(wire)
    finally:
        control._current.reset(token)
    assert not wire.events and not hasattr(wire, "ignored_stop")
    assert len(wire.calls) == wire.closed == 1


def test_metadata_only_terminal(wire):
    wire.chunks = [b'{"message":{"thinking":"private"},"done":false}\n', line(TEXT),
                   b'{"done":true,"done_reason":"stop"}\n']
    result = invoke(wire)
    assert result.model == "actual" and result.raw_output == TEXT
    assert [event["block"] for event in wire.events] == [A, D]
    assert wire.closed == len(wire.calls) == 1


def test_wire_limit_before_newline(wire, monkeypatch):
    monkeypatch.setattr("app.infrastructure.provider_stream.WIRE_LIMIT", 8)
    wire.chunks = [b"12345678", b"9", None]
    with pytest.raises(ai.MalformedProviderResponseError):
        invoke(wire)
    assert not wire.events and not hasattr(wire, "ignored_stop")
    assert len(wire.calls) == wire.closed == 1
