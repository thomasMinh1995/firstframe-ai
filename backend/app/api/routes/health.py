import os

from fastapi import APIRouter

from app.api.schemas.health import HealthResponse
from app.application.ai_provider import MissingProviderConfigurationError
from app.infrastructure.provider_factory import create_provider
from app.runtime import profile, release

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", service="firstframe-backend")


@router.get("/api/ai/status")
def ai_status():
    """Authenticated configuration check. No inference or quota probe."""
    if profile() != "staging":
        return {"status": "not_staging"}
    if os.getenv("AI_PROVIDER", "").strip().lower() == "disabled":
        return {"status": "disabled", "release": release()}
    try:
        metadata = create_provider().metadata
    except MissingProviderConfigurationError:
        return {"status": "misconfigured"}
    status = {
        "status": "configured",
        "release": release(),
        "provider": metadata.provider,
        "model": metadata.model,
    }
    if metadata.provider == "gemini":
        status["gemini_backend"] = metadata.parameters.get("gemini_backend", "developer")
        for field in ("timeout_seconds", "max_calls", "run_output_tokens", "max_output_tokens"):
            status[field] = metadata.parameters[field]
    return status
