"""Cooperative stop points for handlers that commit their own result before returning."""

import logging
import os
from collections.abc import Callable
from contextlib import closing
from contextvars import ContextVar
from threading import Event, Thread
from time import monotonic
from typing import TypeVar

from app.application import ai_provider as ai
from app.application.ai_provider import StructuredProvider, StructuredRequest, StructuredResult
from app.application.project_store import ProjectConflict
from app.application.stream_operations import CancellationRequested, StreamOperations

T = TypeVar("T")
_current: ContextVar[tuple[StreamOperations, str] | None] = ContextVar("stream_control", default=None)


class StreamCancelled(Exception):
    """The worker has stopped and the store has confirmed its terminal state."""


def cancellation_point() -> None:
    current = _current.get()
    if current is None:
        return
    store, request_id = current
    status = store.get(request_id).status
    if status == "cancel_requested":
        raise CancellationRequested
    if status != "running":
        raise ProjectConflict


def request_with_cancellation(provider: StructuredProvider, request: StructuredRequest) -> StructuredResult:
    """Check each batch/attempt around the full pipeline, including its usage accounting."""
    cancellation_point()
    try:
        return provider.request_structured(request)
    finally:
        cancellation_point()


class StreamLayer:
    """Forward a single call through the same accounting path, in either wrapper order."""
    provider: StructuredProvider

    def supports_stream(self, request: StructuredRequest) -> bool:
        return supports_stream(self.provider, request)

    def request_structured(self, request: StructuredRequest, *, stream: "StreamCall | None" = None) -> StructuredResult:
        raise NotImplementedError


def supports_stream(provider: StructuredProvider, request: StructuredRequest) -> bool:
    return (os.getenv("FIRSTFRAME_STRUCTURED_STREAM", "").lower() == "true"
            and isinstance(provider, (StreamLayer, ai.StructuredStreamProvider))
            and provider.supports_stream(request) is True)


def request_streamed(provider: StructuredProvider, request: StructuredRequest,
                     on_delta: Callable[[str], None]) -> StructuredResult:
    """Opt in per call. Only capability negotiation can select the synchronous path."""
    cancellation_point()
    if not supports_stream(provider, request):
        return request_with_cancellation(provider, request)
    try:
        return StreamCall(request, on_delta).send(provider)
    finally:
        cancellation_point()


class StreamCall:
    def __init__(self, request: StructuredRequest, on_delta: Callable[[str], None]):
        self.request = request
        self.on_delta = on_delta
        self.deadline = None if request.timeout_seconds is None else monotonic() + request.timeout_seconds
        self.timing: dict[str, int] = {}

    def send(self, provider: StructuredProvider) -> StructuredResult:
        if isinstance(provider, StreamLayer):
            return provider.request_structured(self.request, stream=self)
        return send_structured(provider, self.request, stream=self)

    def _check(self) -> None:
        cancellation_point()
        if self.deadline is not None and monotonic() >= self.deadline:
            raise ai.ProviderTimeoutError("Stream deadline reached")

    def read(self, provider: StructuredProvider) -> StructuredResult:
        self._check()
        if not isinstance(provider, ai.StructuredStreamProvider):
            raise ai.ProviderRequestError("Missing stream provider")
        started = monotonic()
        try:
            with closing(provider.stream_structured(self.request)) as events:
                while True:
                    self._check()
                    try:
                        delta = next(events)
                    except StopIteration as end:
                        self._check()
                        result = end.value
                        if not isinstance(result, StructuredResult) or not isinstance(result.output, self.request.response_model):
                            raise ai.MalformedProviderResponseError("Invalid final result")
                        return result
                    arrived = monotonic()
                    self._check()
                    if type(delta) is not ai.ContentDelta or type(delta.text) is not str:
                        raise ai.MalformedProviderResponseError("Invalid stream event")
                    if delta.text:
                        if "first_delta_ms" not in self.timing:
                            self.timing["first_delta_ms"] = round((arrived - started) * 1000)
                        self.on_delta(delta.text)
        except CancellationRequested:
            raise CancellationRequested from None
        except ProjectConflict:
            raise ProjectConflict from None
        except Exception as error:  # noqa: BLE001
            if isinstance(error, (TimeoutError, ai.ProviderTimeoutError)):
                failure: ai.ProviderError = ai.ProviderTimeoutError("Stream timed out")
            elif isinstance(error, ai.ProviderRateLimitError):
                failure = ai.ProviderRateLimitError("Stream rate limited")
            elif isinstance(error, ai.ProviderUnavailableError):
                failure = ai.ProviderUnavailableError("Stream unavailable")
            elif isinstance(error, ai.MalformedProviderResponseError):
                failure = ai.MalformedProviderResponseError("Invalid structured stream")
            else:
                failure = ai.ProviderRequestError("Structured stream failed")
        # Recheck outside the handler so a late close error cannot enter the exception chain.
        self._check()
        raise failure


def send_structured(provider: StructuredProvider, request: StructuredRequest, *,
                    stream: StreamCall | None = None) -> StructuredResult:
    """Only a request-local, thread-safe close_stream can interrupt an in-flight call."""
    def invoke() -> StructuredResult:
        return stream.read(provider) if stream else provider.request_structured(request)

    current = _current.get()
    cancellation_point()
    deadline = stream.deadline if stream else None
    close = getattr(provider, "close_stream", None) if current is not None or deadline is not None else None
    if not callable(close):
        return invoke()

    done = Event()

    def watch() -> None:
        try:
            while not done.is_set():
                remaining = deadline - monotonic() if deadline is not None else 0.1
                if done.wait(max(0, min(0.1, remaining))):
                    return
                if deadline is not None and monotonic() >= deadline:
                    close()
                    return
                if current is None:
                    continue
                store, request_id = current
                status = store.get(request_id).status
                if status != "running":
                    if status == "cancel_requested" and not done.is_set():
                        close()
                    return
        except Exception:  # noqa: BLE001
            # Still wait for the provider and verify the durable fence before acknowledging.
            logging.getLogger(__name__).warning("Could not interrupt the active assistant stream")

    watcher = Thread(target=watch, daemon=True)
    watcher.start()
    try:
        return invoke()
    finally:
        done.set()
        watcher.join()


def run_cancellable(store: StreamOperations, request_id: str, worker: str, action: Callable[[], T]) -> T:
    token = _current.set((store, request_id))
    try:
        try:
            result = action()
        except CancellationRequested:
            pass
        else:
            status = store.get(request_id).status
            if status == "completed":
                return result
            if status != "cancel_requested":
                raise ProjectConflict
        # The action and its finally blocks are finished. A revoked ticket cannot acknowledge.
        store.finish(request_id, worker, "cancelled")
        raise StreamCancelled
    finally:
        _current.reset(token)
