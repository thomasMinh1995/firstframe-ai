"""Optional Story Plan tracing. Only local loopback receives full payloads."""

import json
import logging
import os
from contextvars import ContextVar
from dataclasses import dataclass
from functools import wraps
from hashlib import sha256
from threading import Thread
from typing import Any
from uuid import uuid4

from app.application.ai_provider import strict_json_instructions
from app.application.trace_policy import allowed_endpoint, export_fields, exporter
from app.runtime import profile, release

TRACE_ID_HEADER = "X-FirstFrame-Trace-Id"
logger = logging.getLogger(__name__)
_current_trace = ContextVar("story_plan_trace", default=None)
_client_to_flush = None


@dataclass
class PlanTrace:
    client: Any = None
    id: str | None = None
    span: Any = None
    critic_status: str | None = None


def prepare_plan_trace() -> PlanTrace:
    client = workflow_client()
    return PlanTrace(client, uuid4().hex) if client is not None else PlanTrace()


def tracing_enabled() -> bool:
    return os.getenv("FIRSTFRAME_LANGFUSE_ENABLED", "").lower() == "true"


def workflow_client():
    global _client_to_flush
    base_url = os.getenv("LANGFUSE_BASE_URL", "")
    if not tracing_enabled() or not all(
        os.getenv(key, "").strip() for key in ("LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY")
    ):
        return None
    try:
        env = profile()
        local = env == "local"
        if not allowed_endpoint(base_url, local):
            logger.warning("Langfuse endpoint rejected for %s", env)
            return None
        from langfuse import Langfuse
        from requests.utils import get_environ_proxies, select_proxy

        if local and select_proxy(base_url, get_environ_proxies(base_url)):
            logger.warning("Langfuse tracing requires a proxy bypass for the local endpoint")
            return None
        client = Langfuse(
            base_url=base_url,
            environment=os.getenv("LANGFUSE_TRACING_ENVIRONMENT", "firstframe-local") if local else env,
            release=(os.getenv("LANGFUSE_RELEASE") or None) if local else release(),
            span_exporter=exporter(base_url),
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
        return parent.start_observation(**export_fields(data))
    except Exception as error:  # noqa: BLE001
        logger.warning("Langfuse span creation failed: %s", type(error).__name__)
        return None


def update_trace(span, **data):
    if span is not None:
        try:
            span.update(**export_fields(data))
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


def trace_step(name, *, output=None, error=None):
    trace = _current_trace.get()
    if trace is None:
        return
    if error is not None:
        output = _error_details(error)
    _end(_start(trace.span, name=name, output=output, level="ERROR" if error else "DEFAULT"))


def trace_saved_plan(generation, *, checkpoint=False):
    trace = _current_trace.get()
    if trace is not None:
        trace.critic_status = generation.critic_status
        if checkpoint:
            trace_step("plan_checkpoint_saved", output=generation.model_dump(mode="json"))


def trace_plan_request(plan):
    @wraps(plan)
    def traced(project_id, request, *args, _trace=None, **kwargs):
        trace = _trace if _trace is not None else prepare_plan_trace()
        if trace.client is None:
            return plan(project_id, request, *args, **kwargs)
        trace.span = _start(
            trace.client, name="story_plan", trace_context={"trace_id": trace.id},
            input={"request": request.model_dump(mode="json")},
            metadata={"project_id": project_id, "source": "api"},
        )
        if trace.span is None:
            return plan(project_id, request, *args, **kwargs)
        token = _current_trace.set(trace)
        output: dict[str, Any] = {"status": "failed"}
        level = "ERROR"
        try:
            project = plan(project_id, request, *args, **kwargs)
            failed = trace.critic_status == "failed"
            output = {"status": "critic_failed" if failed else "completed", "project": project.model_dump(mode="json")}
            level = "WARNING" if failed else "DEFAULT"
            return project
        except Exception as error:
            output.update(_error_details(error.__cause__ or error))
            raise
        finally:
            output.update(plan_saved=trace.critic_status is not None, critic_status=trace.critic_status)
            _current_trace.reset(token)
            update_trace(trace.span, level=level, output=output)
            _end(trace.span)

    return traced


class TracedStoryProvider:
    def __init__(self, provider):
        self.provider = provider

    @property
    def metadata(self):
        return self.provider.metadata

    def request_structured(self, request):
        trace = _current_trace.get()
        if trace is None:
            return self.provider.request_structured(request)
        instructions = strict_json_instructions(request)
        metadata = self.metadata
        schema = request.response_model.model_json_schema()
        schema_json = json.dumps(schema, ensure_ascii=False, sort_keys=True)
        span = _start(
            trace.span,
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
                    **({"usage_details": result.usage_details} if result.usage_details else {}),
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
