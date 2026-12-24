"""Run the Responses SDK over a synthetic HTTP stream, including cancellation."""

import asyncio
import json
from dataclasses import replace
from types import SimpleNamespace

import httpx
import pytest
from openai.resources.responses import AsyncResponses
from test_openai_provider import FakeOpenAIClient, FakeResponses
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
from app.infrastructure.openai_provider import OpenAIProvider, OpenAIProviderConfig

TEXT = json.dumps(SCENE, ensure_ascii=False)
CONFIG = OpenAIProviderConfig("fixture-only", "gpt-fixture", 0.3)
WRITE = replace(QUERY, timeout_seconds=10)
LOC = {"item_id": "msg_1", "output_index": 1, "content_index": 0, "logprobs": []}
USAGE = {
    "input_tokens": 23, "output_tokens": 31, "total_tokens": 54,
    "input_tokens_details": {"cached_tokens": 0}, "output_tokens_details": {"reasoning_tokens": 7},
}


def event(kind, seq, **kwargs):
    data = json.dumps(dict(type=kind, sequence_number=seq, **kwargs), ensure_ascii=False)
    return f"event: {kind}\ndata: {data}\n\n".encode()


def delta(text=TEXT, seq=1, **kwargs):
    return event("response.output_text.delta", seq, delta=text, **{**LOC, **kwargs})


def completed(text=TEXT, *, message=None, **kwargs):
    content = {"type": "output_text", "text": text, "annotations": [], "logprobs": []}
    answer = {"type": "message", "id": "msg_1", "status": "completed", "role": "assistant", "content": [content]}
    answer.update(message or {})
    reasoning = {"type": "reasoning", "id": "reasoning", "summary": []}
    data = {
        "status": "completed", "id": "resp_qa", "model": "gpt-result", "object": "response",
        "output": [reasoning, answer], "usage": USAGE, "error": None, "incomplete_details": None, "created_at": 1,
    }
    return event("response.completed", 12, response={**data, **kwargs})


@pytest.fixture
def wire(monkeypatch):
    for flag in ("STRUCTURED_STREAM", "STREAM_BLOCKS", "OPENAI_STREAM"):
        monkeypatch.setenv("FIRSTFRAME_" + flag, "true")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://openai-qa.invalid/v1")
    usage = SimpleNamespace(**{**USAGE, "output_tokens_details": SimpleNamespace(reasoning_tokens=7)})
    sync = FakeResponses(SimpleNamespace(id="resp_qa", output_text=TEXT, model="gpt-result", usage=usage))
    provider = OpenAIProvider(CONFIG)
    monkeypatch.setattr(provider._client.responses, "create", sync.create)
    state = SimpleNamespace(provider=provider, sync=sync, chunks=[], calls=[], closed=0, events=[], code=200)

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
        headers = {"content-type": "text/event-stream", "location": "https://redirect.invalid"}
        return httpx.Response(state.code, stream=Body(), headers=headers)

    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", send)
    try:
        yield state
    finally:
        provider._client.close()


def invoke(wire, request=WRITE):
    return request_blocks(wire.provider, request, SOURCE, [], wire.events.append)


def test_sdk_early_block_then_one_final(wire, request, caplog):
    expected = wire.provider.request_structured(WRITE)
    original = wire.sync.calls.pop()
    seen = []

    def split():
        first, tail = TEXT.split("},", 1)
        yield event("response.reasoning_text.delta", 0, **LOC, delta="hidden-qa")
        for byte in delta(first + "}"):
            yield bytes([byte])
        seen.extend(wire.events)
        yield event("response.function_call_arguments.delta", 2, **LOC, delta="hidden-qa")
        yield delta("," + tail, 3) + event("response.output_text.done", 4, **LOC, text=TEXT)
        yield completed()

    _, run, root = request.getfixturevalue("session")
    wire.provider = layers(wire.provider, run)
    wire.chunks = split()
    result = invoke(wire)
    assert seen == [{"index": 0, "block": A}]
    assert wire.events == [*seen, {"index": 1, "block": D}]
    assert not wire.sync.calls and len(wire.calls) == wire.closed == 1
    call, = wire.calls
    assert str(call.url) == "https://openai-qa.invalid/v1/responses" and call.method == "POST"
    assert 0 < call.extensions["timeout"]["read"] <= original.pop("timeout") == 10
    assert json.loads(call.content) == dict(original, stream=True)
    assert original["store"] is False and "Return strict JSON only" in original["instructions"]
    assert result == expected and result.raw_output == TEXT
    assert result.usage_details == {"input": 23, "output": 31, "total": 54, "reasoning": 7}
    span, = generations(root)
    step, = run.store.records()[0]["steps"]
    assert step["status"] == "completed" and span.ended
    assert span.data["usage_details"] == result.usage_details and step["first_delta_ms"] >= 0
    assert "hidden-qa" not in repr((wire.events, result, caplog.text, span.data, step))


@pytest.mark.parametrize("why", ["off", "unsupported", "client", "stage"])
def test_capability_before_send(wire, monkeypatch, why):
    query = WRITE
    if why == "off":
        monkeypatch.delenv("FIRSTFRAME_OPENAI_STREAM")
    elif why == "unsupported":
        monkeypatch.setattr(AsyncResponses, "create", lambda self, model: None)
    elif why == "client":
        wire.provider = OpenAIProvider(CONFIG, client=FakeOpenAIClient(wire.sync))
    else:
        query = replace(WRITE, stage="evaluation")
    assert not control.supports_stream(wire.provider, query)
    assert invoke(wire, query).raw_output == TEXT and not wire.events
    assert len(wire.sync.calls) == 1 and not wire.calls and "stream" not in wire.sync.calls[0]


@pytest.mark.parametrize("tail", [
    b"", event("response.output_text.done", 2, **LOC, text=TEXT),
    event("response.output_text.done", 2, **LOC, text="different") + completed(),
    event("response.refusal.delta", 2, **LOC, delta="hidden-qa") + completed(),
    event("response.refusal.done", 2, **LOC, refusal="hidden-qa") + completed(),
    event("error", 2, code="invalid", message="hidden-qa", param=None),
    event("response.failed", 2, response={"status": "failed"}),
    event("response.incomplete", 2, response={"status": "incomplete"}) + completed(),
    completed(id=""), completed(status="incomplete"), completed(incomplete_details={"reason": "max_output_tokens"}),
    completed(error={"code": "server_error", "message": "hidden-qa"}),
    completed(message={"id": ""}), event("response.created", 2, response={"id": "different"}) + completed(),
    completed("different"), completed(output=[]), completed(message={"id": "other"}),
    completed(message={"role": "user"}), completed(message={"status": "incomplete"}),
    completed(message={"content": [{"type": "refusal", "refusal": "hidden-qa"}]}),
    completed() * 2, completed() + delta("late", 13), delta(" ", 2, item_id="other") + completed(TEXT + " "),
    httpx.ReadError("hidden-qa"),
])
def test_late_failure_retracts_without_second_call(wire, tail, caplog):
    wire.chunks = [delta(), tail]
    with pytest.raises(ai.ProviderError) as exc:
        invoke(wire)
    assert wire.events == [{"index": 0, "block": A}, {"index": 1, "block": D}, None]
    assert not wire.sync.calls and len(wire.calls) == wire.closed == 1
    assert "hidden-qa" not in str(exc.value) + caplog.text


@pytest.mark.parametrize("text", ['{"scene":{}}', TEXT[:-1], TEXT.replace('"scene":', '"scene":{},"scene":')])
def test_final_must_validate(wire, text):
    wire.chunks = [delta(text), completed(text)]
    with pytest.raises(ai.MalformedProviderResponseError):
        invoke(wire)
    assert not wire.sync.calls and len(wire.calls) == wire.closed == 1


@pytest.mark.parametrize("code", [307, 401, 429, 500, 503])
def test_sdk_does_not_retry(wire, code):
    wire.code = code
    wire.chunks = [b'{"error":{"message":"hidden-qa"}}']
    with pytest.raises(ai.ProviderRequestError):
        invoke(wire)
    assert not wire.events and not wire.sync.calls and len(wire.calls) == wire.closed == 1


@pytest.mark.parametrize("cancel", [True, False])
def test_stop_or_timeout_while_idle(wire, cancel):
    state = SimpleNamespace(status="running")

    def chunks():
        yield delta()
        if cancel:
            state.status = "cancel_requested"
        yield None

    wire.chunks = chunks()
    token = control._current.set((SimpleNamespace(get=lambda _: state), "id"))
    try:
        with pytest.raises(control.CancellationRequested if cancel else ai.ProviderTimeoutError):
            invoke(wire, replace(WRITE, timeout_seconds=8 if cancel else 1))
    finally:
        control._current.reset(token)
    assert wire.events[-1] is None and not hasattr(wire, "missed_stop")
    assert not wire.sync.calls and len(wire.calls) == wire.closed == 1


@pytest.mark.parametrize("ok", [True, False])
def test_openai_proposal(request, monkeypatch, ok):
    client, _, project, _ = request.getfixturevalue("writing")
    wire = request.getfixturevalue("wire")
    monkeypatch.setenv("FIRSTFRAME_ASSISTANT_STREAM_V2", "true")
    monkeypatch.setenv("FIRSTFRAME_SCREENPLAY_PREVIEW", "true")
    monkeypatch.setattr(screenplays, "get_screenplay_provider", lambda: wire.provider)
    assert control.supports_stream(wire.provider, replace(WRITE, response_model=BlockRevisionResult))
    wire.chunks = [delta(), completed() if ok else event("response.failed", 2, response={"status": "failed"})]
    url, body, query = inputs(project)
    events = frames(client.post(url, params=query + "&preview=true", json=body))
    kinds = [e["type"] for e in events]
    assert kinds.count("block_completed") == 2 and kinds.count("preview_invalidated") == int(not ok)
    assert kinds[-1] == ("result" if ok else "error")
    current = client.get(f"/api/projects/{project['id']}").json()
    assert current["screenplay"] == project["screenplay"]
    assert current["applicable_screenplay_proposal_ids"] == ([body["request_id"]] if ok else [])
    assert current["screenplay_proposals"][0]["status"] == ("ready" if ok else "failed")
    assert not wire.sync.calls and len(wire.calls) == wire.closed == 1


def test_separate_content_parts_match_without_usage(wire):
    start, end = TEXT[:30], TEXT[30:]
    content = [{"type": "output_text", "text": s, "annotations": [], "logprobs": []} for s in (start, end)]
    wire.chunks = [delta(start), delta(end, 2, content_index=1), completed(message={"content": content}, usage=None)]
    result = invoke(wire)
    assert result.usage_details is None and result.raw_output == TEXT
    assert [e["block"] for e in wire.events] == [A, D] and len(wire.calls) == wire.closed == 1


def test_wire_limit_before_first_event(wire, monkeypatch):
    monkeypatch.setattr("app.infrastructure.openai_provider.WIRE_LIMIT", 12, raising=False)
    wire.chunks = [b'data: {"type', b'"', None]
    with pytest.raises(ai.MalformedProviderResponseError):
        invoke(wire)
    assert not wire.events and not wire.sync.calls and len(wire.calls) == wire.closed == 1
    assert not hasattr(wire, "missed_stop")


def test_cancel_before_headers(wire, monkeypatch):
    state = SimpleNamespace(status="running", interrupted=False)

    async def hold(transport, request):
        wire.calls.append(request)
        state.status = "cancel_requested"
        try:
            await asyncio.sleep(5)
        except asyncio.CancelledError:
            state.interrupted = True
            raise

    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", hold)
    token = control._current.set((SimpleNamespace(get=lambda _: state), "id"))
    try:
        with pytest.raises(control.CancellationRequested):
            invoke(wire)
    finally:
        control._current.reset(token)
    assert state.interrupted and not wire.events and not wire.sync.calls and len(wire.calls) == 1
