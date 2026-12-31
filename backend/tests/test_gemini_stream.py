import asyncio
import json
from dataclasses import replace
from types import SimpleNamespace

import httpx
import pytest
from test_gemini_provider import KEY, MODEL, answer
from test_projects import project_client  # noqa: F401
from test_screenplay_writing import writing  # noqa: F401
from test_stream_blocks import QUERY, SCENE, SOURCE, A, D
from test_stream_protocol import frames, inputs
from test_structured_stream import generations, layers, session  # noqa: F401

from app.api.routes import screenplays
from app.api.schemas.screenplays import BlockRevisionResult
from app.application import ai_provider as ai
from app.application import stream_control as control
from app.application.stream_blocks import request_blocks
from app.infrastructure.gemini_provider import GeminiProvider

TEXT = json.dumps(SCENE, ensure_ascii=False)
QUERY = replace(QUERY, timeout_seconds=12)
V1 = answer(TEXT)
META = {k: v for k, v in V1.items() if k != "candidates"}


def event(**data):
    return b"data: " + json.dumps(data, ensure_ascii=False).encode() + b"\r\n\r\n"


def part(text, **extra):
    parts = [{"thought": True, "text": "private"}, {"text": text, "thoughtSignature": KEY}]
    return event(candidates=[dict(index=0, content={"parts": parts}, **extra)])


@pytest.fixture
def wire(monkeypatch):
    for name in ("GEMINI_STREAM", "STRUCTURED_STREAM", "STREAM_BLOCKS"):
        monkeypatch.setenv("FIRSTFRAME_" + name, "true")
    monkeypatch.setenv("FIRSTFRAME_GEMINI_PREVIEW_MODEL", MODEL)
    monkeypatch.setenv("FIRSTFRAME_ENV", "staging")
    monkeypatch.setenv("GEMINI_RUN_OUTPUT_TOKENS", "1234")
    state = SimpleNamespace(events=[], calls=[], chunks=[], status=200, closed=0,
                            provider=GeminiProvider(MODEL, KEY))

    def post(url, **kwargs):
        state.calls.append((url, kwargs["json"], kwargs["timeout"]))
        return httpx.Response(200, json=V1)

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
        assert request.method == "POST" and request.headers["x-goog-api-key"] == KEY
        state.calls.append((str(request.url), json.loads(request.content), request.extensions["timeout"]["read"]))
        return httpx.Response(state.status, stream=Body())

    monkeypatch.setattr(httpx, "post", post)
    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", send)
    return state


def invoke(wire, query=QUERY):
    return request_blocks(wire.provider, query, SOURCE, [], wire.events.append)


def test_early_sse_then_checked_result(wire, request, monkeypatch, caplog):
    monkeypatch.setenv("FIRSTFRAME_LANGFUSE_ENABLED", "true")
    monkeypatch.setenv("FIRSTFRAME_WORKFLOW_TRACING", "true")
    expected = GeminiProvider(MODEL, KEY).request_structured(QUERY)
    url, payload, timeout = wire.calls.pop()
    seen = []

    def split():
        head, tail = TEXT.split("},", 1)
        yield b": ping\n\n"
        for byte in part(head + "}").replace(b'data: {', b'data: {\ndata: '):
            yield bytes([byte])
        seen.extend(wire.events)
        yield part("," + tail, finishReason="STOP") + event(**META)

    _, run, root = request.getfixturevalue("session")
    wire.chunks = split()
    wire.provider = layers(wire.provider, run)
    result = invoke(wire)
    assert wire.calls == [(url.replace(":generateContent", ":streamGenerateContent?alt=sse"), payload, timeout)]
    assert seen == [{"index": 0, "block": A}]
    assert wire.events == [*seen, {"index": 1, "block": D}]
    assert result == expected and payload["generationConfig"]["maxOutputTokens"] == 1234
    span, = generations(root)
    assert span.ended and span.data["usage_details"] == expected.usage_details
    assert span.data["metadata"]["first_delta_ms"] >= 0
    assert wire.closed == 1
    for secret in (KEY, "private"):
        assert secret not in repr((wire.events, result, caplog.text, span.data))


@pytest.mark.parametrize("tail", [
    b"", b"data: {\xff}\n\n", b"data: {}\n\n", b"data: [DONE]\n\n",
    event(candidates=[{"content": {"parts": [{"text": "!", "thought": "false"}]}}]),
    event(candidates=[{"content": {"parts": [{"functionCall": {}}]}}]),
    event(candidates=[]), event(candidates=[{}, {}]), event(error={"message": KEY}),
    event(promptFeedback={"blockReason": "SAFETY"}), part("", finishReason="SAFETY"),
    part("", safetyRatings=[{"blocked": True}]), part("", finishReason="MAX_TOKENS"),
    part("", finishReason="STOP")[:-2], part("!", finishReason="STOP"),
    part("", finishReason="STOP") + event(promptFeedback={"safetyRatings": [{"blocked": True}]}),
    part("", finishReason="STOP") + event(usageMetadata=[]),
    part("", finishReason="STOP") + event(responseId="a") + event(responseId="b"),
    part("", finishReason="STOP") * 2, part("", finishReason="STOP") + part("late"),
    event(candidates=[{"index": 1, "finishReason": "STOP"}]),
])
def test_late_error_retracts_and_stops(wire, tail):
    wire.chunks = [part(TEXT), tail]
    with pytest.raises(ai.ProviderError, match="stream") as caught:
        invoke(wire)
    assert KEY not in str(caught.value) and wire.events[-1] is None
    with pytest.raises(ai.ProviderRequestError):
        invoke(wire)
    assert wire.closed == len(wire.calls) == 1


@pytest.mark.parametrize("name", ["FIRSTFRAME_GEMINI_STREAM", "FIRSTFRAME_GEMINI_PREVIEW_MODEL"])
def test_unverified_uses_progress_only(wire, monkeypatch, name):
    assert control.supports_stream(wire.provider, replace(QUERY, response_model=BlockRevisionResult))
    assert not control.supports_stream(GeminiProvider(MODEL, vertex=object()), QUERY)
    assert not control.supports_stream(wire.provider, replace(QUERY, stage="evaluation"))
    monkeypatch.setenv(name, "other")
    assert invoke(wire).raw_output == TEXT and not wire.events
    assert len(wire.calls) == 1 and wire.calls[0][0].endswith(":generateContent")


@pytest.mark.parametrize(("code", "status", "error"), [
    (429, "RESOURCE_EXHAUSTED", ai.ProviderRateLimitError),
    (503, "UNAVAILABLE", ai.ProviderUnavailableError),
    (503, "OTHER", ai.ProviderRequestError),
])
def test_http_rejection(wire, code, status, error):
    wire.chunks = [json.dumps({"error": {"code": code, "status": status}}).encode()]
    wire.status = code
    with pytest.raises(error) as caught:
        invoke(wire)
    assert type(caught.value) is error and wire.closed == len(wire.calls) == 1
    assert getattr(caught.value, "retry_not_before", None) is None


def test_deadline(wire):
    wire.chunks = [part(TEXT), None]
    with pytest.raises(ai.ProviderTimeoutError):
        invoke(wire, replace(QUERY, timeout_seconds=1))
    assert not hasattr(wire, "ignored_stop") and wire.events[-1] is None
    assert wire.closed == len(wire.calls) == 1


@pytest.mark.parametrize("ok", [True, False])
def test_assistant_route(request, monkeypatch, ok):
    client, _, project, _ = request.getfixturevalue("writing")
    wire = request.getfixturevalue("wire")
    monkeypatch.setenv("FIRSTFRAME_ENV", "local")
    monkeypatch.setenv("FIRSTFRAME_ASSISTANT_STREAM_V2", "true")
    monkeypatch.setenv("FIRSTFRAME_SCREENPLAY_PREVIEW", "true")
    monkeypatch.setattr(screenplays, "get_screenplay_provider", lambda: wire.provider)
    wire.chunks = [part(TEXT), part("", finishReason="STOP" if ok else "SAFETY")]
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
