"""Optional trace spans. Full workflows emit only filtered metadata, including on loopback."""

import json
import logging
import os
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from functools import wraps
from hashlib import sha256
from threading import Thread
from typing import Any
from uuid import uuid4

from pydantic_core import to_json

from app.application.ai_provider import (
    MalformedProviderResponseError, TruncatedOutline,
    ProviderError,
    ProviderUnavailableError,
    response_schema,
    strict_json_instructions,
)
from app.application.film_duration import target_for
from app.application.generated_language import GeneratedLanguageMismatch, writing_check
from app.application.scene_timing import seconds_for
from app.application.stream_control import StreamCall, StreamLayer
from app.application.stream_operations import CancellationRequested
from app.application.trace_policy import allowed_endpoint, export_fields, exporter, workflow_enabled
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
    replays: int = 0
    result: str | None = None
    evidence: dict = field(default_factory=dict)


def prepare_plan_trace() -> PlanTrace:
    client = workflow_client()
    return PlanTrace(client, uuid4().hex) if client is not None else PlanTrace()


def tracing_enabled() -> bool:
    return os.getenv("FIRSTFRAME_LANGFUSE_ENABLED", "").lower() == "true"


def _uses_proxy(url: str) -> bool:
    from requests.utils import get_environ_proxies, select_proxy

    return bool(select_proxy(url, get_environ_proxies(url)))


def full_capture_enabled() -> bool:
    url = os.getenv("LANGFUSE_BASE_URL", "")
    return (
        tracing_enabled()
        and profile() == "local"
        and not workflow_enabled()
        and allowed_endpoint(url, local=True)
        and not _uses_proxy(url)
    )


@contextmanager
def workflow_trace(client, name, *, input=None, metadata=None):
    """Scope a prompt experiment to the configured local Langfuse session."""
    if client is None or not full_capture_enabled():
        yield None
        return
    span = _start(client, name=name, input=input, metadata=metadata or {})
    if span is None:
        yield None
        return
    token = _current_trace.set(PlanTrace(client=client, span=span))
    try:
        yield span
    except Exception as error:
        update_trace(span, level="ERROR", output={"status": "failed", **_error_details(error)})
        raise
    finally:
        _current_trace.reset(token)
        _end(span)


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

        if local and _uses_proxy(base_url):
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


def draft_trace_id(project_id, run_id):
    return sha256(f"{project_id}/{run_id}".encode()).hexdigest()[:32]


def fingerprints(**values):
    try:
        return {f"{k}_sha256": sha256(v if isinstance(v, bytes) else v.encode() if isinstance(v, str)
                else to_json(v)).hexdigest() for k, v in values.items() if v is not None}
    except Exception:  # noqa: BLE001
        return {}  # Telemetry must not invalidate a saved checkpoint.


@contextmanager
def action(name, trace_id=None, *, status="completed", attempt=None, timing=None, script=None, cast_counts=None, **values):
    parent = _current_trace.get()
    if not workflow_enabled() or not (trace_id or parent):
        yield PlanTrace()
        return
    client = parent.client if parent else workflow_client()
    if client is None:
        yield PlanTrace()
        return
    trace = PlanTrace(client, trace_id or parent.id)
    options = {} if parent else {"trace_context": {"trace_id": trace.id}}
    trace.span = _start(parent.span if parent else client, name=name, **options)
    if trace.span is None:
        yield PlanTrace()
        return
    token = _current_trace.set(trace)
    try:
        yield trace
    except CancellationRequested:
        status = "cancelled"
        raise
    except Exception as error:
        status = "blocked" if type(error).__name__ in {
            "SceneSourceConflict", "SceneCountConflict", "ScreenplayContextTooLarge"
        } or getattr(error, "status_code", None) in (409, 422) else "failed"
        raise
    finally:
        _current_trace.reset(token)
        status = trace.result or status
        metadata = {"status": status, "attempt": attempt, **fingerprints(**{**values, **trace.evidence})}
        if name == "outline_cast":
            metadata["cast_counts"] = cast_counts
        if script is not None:
            timing = script.source_outline.source.context
        if timing is not None:
            source = getattr(timing, "author_context", timing)
            if hasattr(source, "ai_context"):
                metadata.update(fingerprints(author_source_v1=source.ai_context()))
        if timing is not None and (duration := target_for(timing)):
            metadata.update(target_film_seconds=duration.target, target_min_seconds=duration.minimum,
                            target_max_seconds=duration.maximum)
            if script is not None:
                for index, scene in enumerate(script.scenes):
                    if scene.id == values.get("scene"):
                        metadata.update(scene_number=index + 1,
                                        target_scene_seconds=seconds_for(script, index, duration))
                        break
        failed = status in ("blocked", "failed", "interrupted", "partial")
        update_trace(trace.span, metadata=metadata, level="ERROR" if failed else "DEFAULT")
        _end(trace.span)


def milestone(name, trace_id=None, **fields):
    if name == "provider_replay" and (trace := _current_trace.get()):
        trace.replays += 1
    with action(name, trace_id, **fields):
        pass


def trace_step(name, *, output=None, error=None):
    trace = _current_trace.get()
    if trace is None or (workflow_enabled() and name.startswith("progress.")):
        return
    if error is not None:
        output = _error_details(error)
    _end(_start(trace.span, name=name, output=output, level="ERROR" if error else "DEFAULT"))


def trace_saved_plan(generation, *, checkpoint=False):
    trace = _current_trace.get()
    if trace is not None:
        trace.critic_status = generation.critic_status
        if checkpoint:
            if workflow_enabled():
                milestone("plan_checkpoint_saved", timing=getattr(generation, "context", None),
                          value=getattr(generation, "draft", generation))
            else:
                trace_step("plan_checkpoint_saved", output=generation.model_dump(mode="json"))


def trace_plan_request(plan, *, prepare=None):
    @wraps(plan)
    def traced(project_id, request, *args, _trace=None, **kwargs):
        trace = _trace or (prepare(project_id) if prepare else prepare_plan_trace())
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


class TracedStoryProvider(StreamLayer):
    def __init__(self, provider, scene=None):
        self.provider = provider
        self.scene = scene

    @property
    def metadata(self):
        return self.provider.metadata

    def request_structured(self, request, *, stream: StreamCall | None = None):
        try:
            return self._request(request, stream)
        except GeneratedLanguageMismatch:
            raise  # The field check already counted this failure.
        except (ProviderError, InterruptedError) as error:
            if isinstance(error, InterruptedError):
                outcome = "interrupted"
            elif isinstance(error, MalformedProviderResponseError):
                outcome = "invalid_schema"
            else:
                outcome = "provider_error"
            writing_check(request.stage, outcome)
            raise

    def _request(self, request, stream):
        def send():
            return stream.send(self.provider) if stream else self.provider.request_structured(request)

        trace = _current_trace.get()
        if trace is None:
            return send()
        instructions = strict_json_instructions(request)
        metadata = self.metadata
        schema = response_schema(request, metadata.provider)
        previous = trace.replays
        schema_json = json.dumps(schema, ensure_ascii=False, sort_keys=True)
        linked = workflow_enabled()
        keys = fingerprints(input=request.input_text, scene=self.scene, prompt=instructions, schema=schema_json) if linked else {}
        if linked:
            params = dict(metadata.parameters)
            if request.timeout_seconds is not None and "timeout_seconds" in params:
                params["timeout_seconds"] = min(params["timeout_seconds"], request.timeout_seconds)
            if metadata.provider == "ollama":
                if request.stage == "screenplay_review" or request.prompt_name == "card_review_compact_vi":
                    params["temperature"] = 0.0
                if request.think is not None:
                    params["think"] = request.think
            if metadata.provider in ("gemini", "ollama") and request.stage in ("screenplay_generation", "screenplay_review"):
                from app.application.screenplay_context import SCREENPLAY_OUTPUT_TOKENS
                params.setdefault("max_output_tokens", SCREENPLAY_OUTPUT_TOKENS)
            keys.update(requested_model=metadata.model, parameters=params)
        if metadata.provider == "gemini" and metadata.parameters.get("gemini_backend") == "vertex":
            keys["gemini_backend"] = "vertex"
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
                **keys,
                "prompt_variant": request.prompt_variant,
                "prompt_sha256": sha256(instructions.encode()).hexdigest(),
                "schema_sha256": sha256(schema_json.encode()).hexdigest(),
            },
        )
        try:
            result = send()
            if span is not None:
                update_trace(
                    span,
                    model=result.model,
                    **({"metadata": {"provider": metadata.provider, **keys,
                        "actual_model": getattr(result, "reported_model", None),
                        "status": "replay" if previous != trace.replays else "completed",
                        **(stream.timing if stream else {}),
                        **(fingerprints(raw=result.raw_output, parsed=result.output) if linked else {})}}
                       if linked or stream else {}),
                    **({"usage_details": result.usage_details} if result.usage_details else {}),
                    output={
                        "parsed_output": result.output.model_dump(mode="json"),
                        "raw_output": result.raw_output,
                        "response_id": result.response_id,
                    },
                )
            return result
        except CancellationRequested:
            update_trace(span, metadata={"status": "cancelled", **(stream.timing if stream else {})})
            raise
        except Exception as error:
            if isinstance(error, TruncatedOutline):
                update_trace(span, level="ERROR", usage_details=error.usage,
                             output={"error_type": type(error).__name__},
                             metadata={**keys, "status": "failed", "provider": metadata.provider, "raw_sha256": error.digest})
                raise
            update_trace(span, level="ERROR", output={"error_type": type(error).__name__} if stream else _error_details(error),
                         **({"metadata": {**keys, "status": "failed", "provider": metadata.provider,
                             **(stream.timing if stream else {}),
                             **({"http_status": error.http_status} if isinstance(error, ProviderUnavailableError) else {}),
                             **(fingerprints(raw=getattr(error, "raw_output", None)) if linked else {})}}
                            if linked or stream else {}))
            raise
        finally:
            _end(span)
