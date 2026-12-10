"""Request-local progress notifications for streamed workflows."""

from collections.abc import Callable
from contextvars import ContextVar
from contextlib import contextmanager

from app.application.workflow_tracing import trace_step

progress_listener: ContextVar[Callable[[dict], None] | None] = ContextVar(
    "progress_listener", default=None
)
checkpoint_listener: ContextVar[Callable[[dict], None] | None] = ContextVar(
    "checkpoint_listener", default=None
)


def report_progress(stage: str, status: str) -> None:
    listener = progress_listener.get()
    if listener is not None:
        listener({"type": "progress", "stage": stage, "status": status})
    trace_step(f"progress.{stage}.{status}")


@contextmanager
def progress_step(stage: str):
    report_progress(stage, "active")
    try:
        yield
    except Exception:
        report_progress(stage, "failed")
        raise
    else:
        report_progress(stage, "completed")
