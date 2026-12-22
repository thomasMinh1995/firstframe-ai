"""Request-local progress notifications for streamed workflows."""

from collections.abc import Callable
from contextvars import ContextVar
from contextlib import contextmanager

from app.application.stream_control import cancellation_point
from app.application.stream_operations import CancellationRequested
from app.application.workflow_tracing import trace_step

progress_listener: ContextVar[Callable[[dict], None] | None] = ContextVar(
    "progress_listener", default=None
)
checkpoint_listener: ContextVar[Callable[[dict], None] | None] = ContextVar(
    "checkpoint_listener", default=None
)


def report_progress(stage: str, status: str, excerpts: tuple[int, int] | None = None) -> None:
    listener = progress_listener.get()
    if listener is not None:
        event: dict = {"type": "progress", "stage": stage, "status": status}
        if excerpts:
            event["completed_excerpts"], event["total_excerpts"] = excerpts
        listener(event)
    trace_step(f"progress.{stage}.{status}")


@contextmanager
def progress_step(stage: str, *, start_count: tuple[int, int] | None = None,
                  finish_count: tuple[int, int] | None = None):
    report_progress(stage, "active", start_count)
    try:
        yield
    except CancellationRequested:
        raise
    except Exception:
        cancellation_point()
        report_progress(stage, "failed")
        raise
    else:
        report_progress(stage, "completed", finish_count)
