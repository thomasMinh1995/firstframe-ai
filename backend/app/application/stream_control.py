"""Cooperative stop points for handlers that commit their own result before returning."""

from collections.abc import Callable
from contextvars import ContextVar
from typing import TypeVar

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
