"""Optional full-payload tracing for Story plan on a local Langfuse instance."""

import json
import logging
import os
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from functools import wraps
from hashlib import sha256
from threading import Thread
from typing import Any
from urllib.parse import urlsplit
from uuid import uuid4

from pydantic import BaseModel

from app.application.ai_provider import strict_json_instructions

TRACE_ID_HEADER = "X-FirstFrame-Trace-Id"
logger = logging.getLogger(__name__)
_current_trace = ContextVar("story_plan_trace", default=None)
_client_to_flush = None


@dataclass(frozen=True)
class PlanTrace:
    client: Any = None
    id: str | None = None


def prepare_plan_trace() -> PlanTrace:
    client = local_client()
    return PlanTrace(client, uuid4().hex) if client is not None else PlanTrace()


def full_capture_enabled(base_url: str) -> bool:
    if os.getenv("FIRSTFRAME_LANGFUSE_ENABLED", "").lower() != "true":
        return False
    try:
        endpoint = urlsplit(base_url)
    except ValueError:
        return False
    return (
        endpoint.scheme in {"http", "https"}
        and endpoint.hostname in {"127.0.0.1", "::1", "localhost"}
        and endpoint.username is None
    )


def local_client():
    global _client_to_flush
    base_url = os.getenv("LANGFUSE_BASE_URL", "")
    if not full_capture_enabled(base_url) or not all(
        os.getenv(key) for key in ("LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY")
    ):
        return None
    try:
        from langfuse import Langfuse
        from requests.utils import get_environ_proxies, select_proxy

        if select_proxy(base_url, get_environ_proxies(base_url)):
            logger.warning("Langfuse tracing requires a proxy bypass for the local endpoint")
            return None
        client = Langfuse(
            base_url=base_url,
            environment=os.getenv("LANGFUSE_TRACING_ENVIRONMENT", "firstframe-local"),
            release=os.getenv("LANGFUSE_RELEASE") or None,
            sample_rate=1.0,
            timeout=2,
            tracing_enabled=True,
        )
        _client_to_flush = client
        return client
    except Exception as error:  # noqa: BLE001
        logger.warning("Langfuse initialization failed: %s", type(error).__name__)
        return None


def flush_workflow_traces():
    global _client_to_flush
    client = _client_to_flush
    _client_to_flush = None
    if client is None:
        return

    def flush():
        try:
            client.flush()
        except Exception as error:  # noqa: BLE001
            logger.warning("Langfuse flush failed: %s", type(error).__name__)

    worker = Thread(target=flush, daemon=True, name="firstframe-langfuse-flush")
    worker.start()
    worker.join(timeout=2)


def _start(parent, **data):
    try:
        return parent.start_observation(**data)
    except Exception as error:  # noqa: BLE001
        logger.warning("Langfuse span creation failed: %s", type(error).__name__)
        return None


def update_trace(span, **data):
    if span is not None:
        try:
            span.update(**data)
        except Exception as error:  # noqa: BLE001
            logger.warning("Langfuse span update failed: %s", type(error).__name__)


def _end(span):
    if span is not None:
        try:
            span.end()
        except Exception as error:  # noqa: BLE001
            logger.warning("Langfuse span close failed: %s", type(error).__name__)


def _error_details(error):
    return {
        "error_type": type(error).__name__,
        "message": str(error),
        "raw_output": getattr(error, "raw_output", None),
    }


@contextmanager
def workflow_trace(client, *, input, metadata, trace_id):
    span = _start(client, name="story_plan", input=input, metadata=metadata, trace_context={"trace_id": trace_id})
    token = _current_trace.set(span)
    try:
        yield span
    except Exception as error:
        update_trace(span, level="ERROR", output={"status": "failed", **_error_details(error)})
        raise
    finally:
        _current_trace.reset(token)
        _end(span)


def trace_step(name, *, output=None, error=None):
    parent = _current_trace.get()
    if parent is None:
        return
    if error is not None:
        output = _error_details(error)
    elif isinstance(output, BaseModel):
        output = output.model_dump(mode="json")
    _end(_start(parent, name=name, output=output, level="ERROR" if error else "DEFAULT"))


def trace_plan_request(plan):
    @wraps(plan)
    def traced(project_id, request, *args, _trace=None, **kwargs):
        trace = _trace if _trace is not None else prepare_plan_trace()
        if trace.client is None:
            return plan(project_id, request, *args, **kwargs)
        with workflow_trace(
            trace.client,
            trace_id=trace.id,
            input={"request": request.model_dump(mode="json")},
            metadata={"project_id": project_id, "source": "api"},
        ) as span:
            project = plan(project_id, request, *args, **kwargs)
            if span is not None:
                generation = next(reversed(project.plan_generations), None)
                failed = generation is not None and generation.critic_status == "failed"
                update_trace(
                    span,
                    level="WARNING" if failed else "DEFAULT",
                    output={
                        "status": "critic_failed" if failed else "completed",
                        "plan_saved": generation is not None,
                        "critic_status": generation.critic_status if generation else None,
                        "project": project.model_dump(mode="json"),
                    },
                )
            return project

    return traced


class TracedStoryProvider:
    def __init__(self, provider):
        self.provider = provider

    @property
    def metadata(self):
        return self.provider.metadata

    def request_structured(self, request):
        parent = _current_trace.get()
        if parent is None:
            return self.provider.request_structured(request)
        instructions = strict_json_instructions(request)
        metadata = self.metadata
        schema = request.response_model.model_json_schema()
        schema_json = json.dumps(schema, ensure_ascii=False, sort_keys=True)
        span = _start(
            parent,
            name=request.stage,
            as_type="generation",
            model=metadata.model,
            input={
                "system_prompt": instructions,
                "model_input": request.input_text,
                "response_schema": schema,
            },
            metadata={
                "provider": metadata.provider,
                "parameters": metadata.parameters,
                "request_timeout_seconds": request.timeout_seconds,
                "prompt_name": request.prompt_name,
                "prompt_variant": request.prompt_variant,
                "prompt_sha256": sha256(instructions.encode()).hexdigest(),
                "schema_sha256": sha256(schema_json.encode()).hexdigest(),
            },
        )
        try:
            result = self.provider.request_structured(request)
            if span is not None:
                update_trace(
                    span,
                    model=result.model,
                    output={
                        "parsed_output": result.output.model_dump(mode="json"),
                        "raw_output": result.raw_output,
                        "response_id": result.response_id,
                    },
                )
            return result
        except Exception as error:
            update_trace(span, level="ERROR", output=_error_details(error))
            raise
        finally:
            _end(span)
