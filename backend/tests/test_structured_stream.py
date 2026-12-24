from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from dataclasses import replace
from threading import Event
from traceback import format_exception
from types import SimpleNamespace

import pytest
from pydantic import BaseModel
from test_lf01_story_plan_tracing import Span

from app.application import ai_provider as ai
from app.application import stream_control as control
from app.application import workflow_tracing as trace
from app.application.dataset import DatasetRun, DatasetStore, RecordingProvider
from app.application.stream_operations import CancellationRequested


class Answer(BaseModel):
    text: str


request = ai.StructuredRequest("reply", "input", Answer, "screenplay_generation", 5, "writer", "strict", True)
result = ai.StructuredResult(Answer(text="final"), "fixture", "answer-1", "saved final", {"output": 3, "total": 7})


class Fake:
    metadata = ai.ProviderMetadata("gemini", "fixture", {"budget": 81})

    def __init__(self):
        self.calls = []
        self.closed = 0
        self.started, self.finish = Event(), Event()
        self.supported = True
        self.error = None

    def supports_stream(self, query):
        return self.supported and query.response_model is Answer

    def request_structured(self, query):
        self.calls.append(("sync", query))
        self.started.set()
        return result

    def stream_structured(self, query):
        self.calls.append(("stream", query))
        try:
            yield ai.ContentDelta("")
            yield ai.ContentDelta("piece-private")
            self.started.set()
            assert self.finish.wait(3)
            if self.error:
                raise self.error
            yield ai.ContentDelta("🌿")
            return result
        finally:
            self.closed += 1


@pytest.fixture
def session(tmp_path, monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_STRUCTURED_STREAM", "true")
    run = DatasetRun(DatasetStore(tmp_path), "write", {"revision": 1})
    root = Span()
    token = trace._current_trace.set(trace.PlanTrace(span=root))
    try:
        yield Fake(), run, root
    finally:
        trace._current_trace.reset(token)


def layers(provider, run, reverse=False):
    if reverse:
        return RecordingProvider(trace.TracedStoryProvider(provider), run)
    return trace.TracedStoryProvider(RecordingProvider(provider, run))


def generations(root):
    return [child for child in root.children if child.data.get("as_type") == "generation"]


def invoke(provider, callback, query=request):
    return control.request_streamed(provider, query, callback)


@pytest.mark.parametrize("reverse", [False, True])
def test_early_text_then_exactly_one_final(session, reverse, caplog):
    fake, run, root = session
    seen = []
    provider = layers(fake, run, reverse)
    with ThreadPoolExecutor(1) as pool:
        pending = pool.submit(copy_context().run, invoke, provider, seen.append)
        try:
            assert fake.started.wait(2)
            assert seen == ["piece-private"]
            assert not pending.done()
            assert run.record["steps"][0]["status"] == "running"
        finally:
            fake.finish.set()
        assert pending.result(3) is result
    assert seen == ["piece-private", "🌿"]
    assert fake.calls == [("stream", request)] and fake.calls[0][1] is request
    assert fake.closed == 1
    step, = run.store.records()[0]["steps"]
    span, = generations(root)
    assert span.ended and span.data["usage_details"] == result.usage_details
    assert step["status"] == span.data["metadata"]["status"] == "completed"
    assert 0 <= step["first_delta_ms"] == span.data["metadata"]["first_delta_ms"]
    assert step["output"] == span.data["output"]["parsed_output"] == {"text": "final"}
    assert step["raw_output"] == span.data["output"]["raw_output"] == "saved final"
    assert "piece-private" not in repr((step, span.data, caplog.text))


@pytest.mark.parametrize("mode", ["unsupported", "off", "legacy"])
def test_sync_once(session, monkeypatch, mode):
    fake, run, root = session
    if mode == "unsupported":
        fake.supported = False
    if mode == "off":
        monkeypatch.delenv("FIRSTFRAME_STRUCTURED_STREAM")
    provider = layers(fake, run)
    answer = provider.request_structured(request) if mode == "legacy" else invoke(provider, pytest.fail)
    assert answer is result and fake.calls == [("sync", request)]
    assert len(run.record["steps"]) == len(generations(root)) == 1
    assert "first_delta_ms" not in run.record["steps"][0]


@pytest.mark.parametrize("mode", ["provider", "callback", "timeout", "cancel", "private", "bad_final"])
def test_interrupts_do_not_replay_or_expose_fragments(session, mode, caplog):
    fake, run, root = session
    fake.finish.set()
    state = SimpleNamespace(status="running")
    token = control._current.set((SimpleNamespace(get=lambda _: state), "operation"))
    seen = []

    def callback(text):
        seen.append(text)
        if mode == "callback":
            raise ValueError(text)
        if mode == "cancel":
            state.status = "cancel_requested"

    if mode == "provider":
        fake.error = ai.MalformedProviderResponseError("piece-private", raw_output="hidden-thought")
    if mode == "timeout":
        fake.error = TimeoutError("piece-private")
    if mode in ("private", "bad_final"):
        def broken(query):
            fake.calls.append(("stream", query))
            try:
                if mode == "private":
                    yield {"reasoning": "hidden-thought"}
                return None
            finally:
                fake.closed += 1
        fake.stream_structured = broken
    expected = {"cancel": CancellationRequested, "timeout": ai.ProviderTimeoutError}.get(mode, ai.ProviderError)
    try:
        with pytest.raises(expected) as caught:
            invoke(layers(fake, run), callback)
    finally:
        control._current.reset(token)
    assert seen == ([] if mode in ("private", "bad_final") else ["piece-private"])
    assert fake.closed == 1 and fake.calls == [("stream", request)]
    step, = run.store.records()[0]["steps"]
    span, = generations(root)
    status = "cancelled" if mode == "cancel" else "failed"
    assert span.ended and span.data["metadata"]["status"] == step["status"] == status
    assert "usage_details" not in span.data
    evidence = repr((step, span.data, caught.value, caplog.text))
    assert "hidden-thought" not in evidence and "piece-private" not in evidence


def test_stop_before_dispatch(session):
    fake, run, root = session
    store = SimpleNamespace(get=lambda _: SimpleNamespace(status="cancel_requested"))
    token = control._current.set((store, "operation"))
    try:
        with pytest.raises(CancellationRequested):
            invoke(layers(fake, run), pytest.fail)
    finally:
        control._current.reset(token)
    assert not fake.calls and not run.record["steps"] and not generations(root)


@pytest.mark.parametrize("cancel", [True, False])
@pytest.mark.parametrize("wire_error", [False, True])
def test_blocked_read_is_interrupted_at_deadline_or_stop(session, cancel, wire_error, monkeypatch):
    fake, run, root = session
    state = SimpleNamespace(status="running")
    token = control._current.set((SimpleNamespace(get=lambda _: state), "operation")) if cancel else None
    interrupts = []

    def close():
        interrupts.append(True)
        fake.finish.set()

    fake.error = ValueError("fragment-after-close") if wire_error else None
    fake.close_stream = close
    clock = [0.0]
    monkeypatch.setattr(control, "monotonic", lambda: clock[0])
    seen = []
    try:
        with ThreadPoolExecutor(1) as pool:
            pending = pool.submit(copy_context().run, invoke, layers(fake, run, True), seen.append, request)
            try:
                assert fake.started.wait(2)
                if cancel:
                    state.status = "cancel_requested"
                else:
                    clock[0] = request.timeout_seconds
                with pytest.raises(CancellationRequested if cancel else ai.ProviderTimeoutError) as stopped:
                    pending.result(2)
                assert "fragment-after-close" not in "".join(format_exception(stopped.value))
            finally:
                fake.finish.set()
    finally:
        if token is not None:
            control._current.reset(token)
    assert interrupts == [True] and fake.closed == 1 and generations(root)[0].ended
    assert seen == ["piece-private"] and fake.calls == [("stream", request)]
    assert run.record["steps"][0]["status"] == ("cancelled" if cancel else "failed")


def test_plain_provider_no_run_no_trace_and_no_deadline(session):
    fake, _, _ = session
    token = trace._current_trace.set(None)
    try:
        legacy = SimpleNamespace(request_structured=fake.request_structured, metadata=fake.metadata)
        assert invoke(layers(legacy, None), pytest.fail) is result
        fake.finish.set()
        bare = replace(request, timeout_seconds=None)
        pieces = []
        assert invoke(layers(fake, None), pieces.append, bare) is result
        assert pieces == ["piece-private", "🌿"]
        assert fake.calls == [("sync", request), ("stream", bare)]
    finally:
        trace._current_trace.reset(token)


def test_expired_budget_cannot_dispatch(session):
    fake, run, _ = session
    with pytest.raises(ai.ProviderTimeoutError):
        invoke(layers(fake, run), pytest.fail, replace(request, timeout_seconds=0))
    assert not fake.calls


def test_export_only_numeric_first_delta_and_one_usage(session, monkeypatch):
    fake, run, root = session
    monkeypatch.setenv("FIRSTFRAME_LANGFUSE_ENABLED", "true")
    monkeypatch.setenv("FIRSTFRAME_WORKFLOW_TRACING", "true")
    fake.finish.set()
    assert invoke(layers(fake, run), lambda _: None) is result
    span, = generations(root)
    safe = span.data
    assert safe["metadata"]["first_delta_ms"] == run.record["steps"][0]["first_delta_ms"]
    assert safe["usage_details"] == result.usage_details
    assert not {"input", "output"} & safe.keys()
    for value in [-1, True, "hidden-thought"]:
        assert "first_delta_ms" not in trace.export_fields({"metadata": {"first_delta_ms": value}}).get("metadata", {})


def test_provider_rejection_keeps_code_without_sensitive_payload(session):
    fake, run, root = session
    fake.finish.set()
    fake.error = ai.ProviderRateLimitError("piece-private")
    with pytest.raises(ai.ProviderRateLimitError):
        invoke(layers(fake, run), lambda _: None)
    span, = generations(root)
    assert span.data["metadata"]["http_status"] == 429
    assert fake.calls == [("stream", request)] and fake.closed == 1
    assert "piece-private" not in repr((span.data, run.record))
