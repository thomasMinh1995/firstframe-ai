"""Cooperative stop points for handlers that commit their own result before returning."""

import logging
from collections.abc import Callable
from contextvars import ContextVar
from threading import Event, Thread
from typing import TypeVar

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


def send_structured(provider: StructuredProvider, request: StructuredRequest) -> StructuredResult:
    """Only a request-local, thread-safe close_stream can interrupt an in-flight call."""
    current = _current.get()
    cancellation_point()
    close = getattr(provider, "close_stream", None) if current is not None else None
    if current is None or not callable(close):
        return provider.request_structured(request)

    store, request_id = current
    done = Event()

    def watch() -> None:
        try:
            while not done.wait(0.1):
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
        return provider.request_structured(request)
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
