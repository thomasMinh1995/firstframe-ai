"""Filter workflow observations before handing them to the SDK."""

import os
import re
from urllib.parse import urlsplit

from app.runtime import profile, stage_models


def allowed_endpoint(url, local):
    if not url or re.search(r"[\x00-\x20\\?#@]", url):
        return False
    try:
        endpoint = urlsplit(url)
        host = endpoint.hostname or ""
        if endpoint.path not in ("", "/") or endpoint.port == 0 or endpoint.netloc.endswith(":"):
            return False
    except ValueError:
        return False
    if local:
        return endpoint.scheme in {"http", "https"} and host in {"127.0.0.1", "::1", "localhost"}
    return (
        endpoint.scheme == "https"
        and not host.endswith(".localhost")
        and bool(re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", host))
    )


def exporter(url):
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from requests import Session

    # A 307/308 must never forward the body to another origin.
    session = Session()
    session.max_redirects = 0
    session.trust_env = False
    session.auth = (os.environ["LANGFUSE_PUBLIC_KEY"], os.environ["LANGFUSE_SECRET_KEY"])
    return OTLPSpanExporter(
        endpoint=f"{url.rstrip('/')}/api/public/otel/v1/traces",
        headers={"x-langfuse-ingestion-version": "4"},
        timeout=2,
        session=session,
    )


WORKFLOW_STEPS = {
    "brief", "clarification", "reasoning", "plan_applied", "plan_review", "draft_run", "resume",
    "outline_proposal", "scene_generation", "staging_generation", "outline_cut_review", "cut_check",
    "outline_raw", "outline_cast", "outline_repaired", "outline_retry", "outline_ready", "outline_applied",
    "writer", "screenplay_generation", "scene_ready", "scene_applied", "feedback", "screenplay_review",
    "image", "selection", "pdf", "adopt", "provider_replay", "draft_result",
}


def workflow_enabled():
    return all(os.getenv(key, "").lower() == "true" for key in (
        "FIRSTFRAME_LANGFUSE_ENABLED", "FIRSTFRAME_WORKFLOW_TRACING"))


def export_fields(data):
    if profile() == "local" and not workflow_enabled():
        return data
    safe = {}
    name = data.get("name", "")
    if (workflow_enabled() and name in WORKFLOW_STEPS) or name in {"story_plan", "planning", "evaluation", "plan_checkpoint_saved", "plan_critic_failed"} or re.fullmatch(
        r"progress\.(planning|evaluation|plan_choices|planning_context|planning_structure|plan_checkpoint|plan_save)"
        r"\.(active|completed|failed)", name
    ):
        safe["name"] = name
    elif "name" in data:
        safe["name"] = "step"
    if data.get("level") in ("DEFAULT", "WARNING", "ERROR"):
        safe["level"] = data["level"]
    if data.get("as_type") == "generation":
        safe["as_type"] = "generation"
    trace_id = data.get("trace_context", {}).get("trace_id", "")
    if re.fullmatch("[a-f0-9]{32}", trace_id):
        safe["trace_context"] = {"trace_id": trace_id}

    meta = data.get("metadata", {})
    options = {"gemini": "GEMINI_MODEL", "ollama": "OLLAMA_MODEL", "openai": "MODEL"}
    provider = meta.get("provider")
    if provider in options:
        safe["metadata"] = {"provider": provider}
        if provider == "gemini" and meta.get("gemini_backend") == "vertex":
            safe["metadata"]["gemini_backend"] = "vertex"
        for key in ("prompt_sha256", "schema_sha256"):
            if re.fullmatch("[a-f0-9]{64}", meta.get(key, "")):
                safe["metadata"][key] = meta[key]
        allowed = {os.getenv(options[provider], "").strip()}
        allowed.update(model for kind, model in stage_models().values() if kind == provider)
        allowed.discard("")
        requested = meta.get("requested_model")
        if isinstance(requested, str) and requested in allowed:
            fields = safe["metadata"]
            fields["requested_model"] = requested
            params = meta["parameters"] if isinstance(meta.get("parameters"), dict) else {}
            values = {k: v for k, v in params.items() if k in (
                "timeout_seconds", "temperature", "num_ctx", "max_calls", "run_output_tokens", "max_output_tokens"
            ) and type(v) in (int, float) and 0 <= v <= 1e9}
            if type(params.get("think")) is bool:
                values["think"] = params["think"]
            fields["parameters"] = values
            if "actual_model" in meta:
                actual = meta["actual_model"]
                if isinstance(actual, str) and (actual in allowed or (provider in ("gemini", "openai") and
                        re.fullmatch(re.escape(requested) + r"-(?:\d{3}|\d{4}-\d{2}-\d{2})", actual))):
                    fields["actual_model"] = safe["model"] = actual
                else:
                    fields["model_status"] = "unverified"
        if isinstance(data.get("model"), str) and data["model"] in allowed:
            safe["model"] = data["model"]
    configured = os.getenv("GEMINI_MODEL", "").strip()
    model = data.get("model", "")
    if configured and re.fullmatch(re.escape(configured) + r"-(?:\d{3}|\d{4}-\d{2}-\d{2})", model):
        safe["model"] = model
    usage = data.get("usage_details")
    if isinstance(usage, dict):
        counts = {k: usage[k] for k in ("input", "output", "reasoning", "total")
                  if type(usage.get(k)) is int and usage[k] >= 0}
        if counts:
            safe["usage_details"] = counts
    out = data.get("output")
    if (isinstance(out, dict) and isinstance(out.get("plan_saved"), bool)
            and out.get("status") in ("completed", "failed", "critic_failed")
            and out.get("critic_status") in (None, "pending", "reviewed", "failed")):
        safe["output"] = {k: out.get(k) for k in ("status", "plan_saved", "critic_status")}
    if workflow_enabled():
        extra = {}
        for key in ("raw", "parsed", "value", "scene", "pdf", "selection", "images", "prompt", "schema", "input",
                    "author_source_v1", "review_binding"):
            field = f"{key}_sha256"
            if isinstance(meta.get(field), str) and re.fullmatch("[a-f0-9]{64}", meta[field]):
                extra[field] = meta[field]
        if meta.get("status") in ("completed", "failed", "blocked", "retry", "replay", "applied",
                                  "ready", "partial", "interrupted", "cancelled", "needs_input", "unverified"):
            extra["status"] = meta["status"]
        # Scene order within each row. Never accept labels, text or booleans.
        counts = meta.get("cast_counts")
        if (isinstance(counts, list) and len(counts) == 3
                and all(isinstance(row, list) and 1 <= len(row) <= 60
                        and all(type(n) is int and 0 <= n <= 1000 for n in row) for row in counts)
                and len({len(row) for row in counts}) == 1):
            extra["cast_counts"] = counts
        latency = meta.get("first_delta_ms")
        if type(latency) is int and 0 <= latency <= 86_400_000:
            extra["first_delta_ms"] = latency
        status = meta.get("http_status")
        if provider == "gemini" and meta.get("status") == "failed" and type(status) is int and status in (429, 503):
            extra["http_status"] = status
        if type(meta.get("attempt")) is int and meta["attempt"] > 0:
            extra["attempt"] = meta["attempt"]
        for key, low, high in (("target_film_seconds", 120, 420), ("target_min_seconds", 120, 420),
                               ("target_max_seconds", 120, 420), ("target_scene_seconds", 1, 420),
                               ("scene_number", 1, 60)):
            if type(meta.get(key)) is int and low <= meta[key] <= high:
                extra[key] = meta[key]
        if extra:
            safe.setdefault("metadata", {}).update(extra)
        if data.get("model") == "filipstrand/Z-Image-Turbo-mflux-4bit":
            safe["model"] = data["model"]
    return safe
