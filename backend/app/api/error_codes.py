"""Localizable API error metadata, independent of client locale and user text."""
from fastapi import HTTPException as RouteError
from fastapi.encoders import jsonable_encoder
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.application.ai_provider import MissingProviderConfigurationError
from app.application.intent_validation import CONFLICT, IntentConflict
from app.application.language import LanguageSelectionRequired
from app.application.generated_language import GeneratedLanguageMismatch
from app.application.review_failure import ReviewEvidenceError


STATUS_CODES = {
    400: "invalid_request",
    401: "sign_in_required",
    403: "access_denied",
    404: "not_found",
    409: "conflict",
    413: "request_too_large",
    422: "invalid_request",
    429: "rate_limited",
    502: "invalid_provider_response",
    503: "temporarily_unavailable",
    504: "provider_timeout",
}


class CodedError(RouteError):
    """A route can supply a stable, public code while retaining legacy detail."""

    def __init__(self, status: int, code: str, detail: str, *, params: dict | None = None):
        super().__init__(status, detail)
        self.code = code
        self.params = params


def error_payload(error: HTTPException) -> dict:
    cause = error.__cause__
    if error.status_code == 502 and isinstance(cause, IntentConflict):
        return {"code": CONFLICT, "detail": str(cause), "params": cause.params}
    if error.status_code == 502 and isinstance(cause, GeneratedLanguageMismatch):
        return {
            "code": "generated_language_mismatch",
            "detail": "Generated text does not match the requested language.",
            "params": {"stage": cause.stage, "target": cause.target, "field": cause.field,
                       **({"scene": cause.scene} if cause.scene is not None else {})},
        }
    if error.status_code == 502 and isinstance(cause, ReviewEvidenceError):
        return {"code": cause.code, "detail": "Review evidence or advice is invalid."}
    code = STATUS_CODES.get(error.status_code, "request_failed")
    if isinstance(error, CodedError):
        code = error.code
    elif isinstance(error.__cause__, LanguageSelectionRequired):
        code = "response_language_required"
    elif isinstance(error.__cause__, MissingProviderConfigurationError):
        code = "provider_not_configured"
    elif isinstance(error.detail, dict) and error.detail.get("code") == "active_draft_run":
        code = "active_draft_run"
    result = {"detail": error.detail, "code": code}
    if isinstance(error, CodedError) and error.params is not None:
        result["params"] = error.params
    retry = (error.headers or {}).get("Retry-After", "")
    if retry.isascii() and retry.isdigit() and len(retry) <= 6:
        result["params"] = {"retry_after": int(retry)}
    return result


async def http_error(request: Request, exc: HTTPException):
    if exc.status_code < 400:
        return await http_exception_handler(request, exc)
    payload = error_payload(exc)
    # Standalone generate clients compare the complete legacy provider error JSON.
    if request.url.path == "/api/generate" and exc.status_code in (502, 503, 504) and payload["code"] != CONFLICT:
        response = await http_exception_handler(request, exc)
        response.headers["X-FirstFrame-Error"] = payload["code"]
        return response
    return JSONResponse(payload, status_code=exc.status_code, headers=exc.headers)


async def validation_error(_: Request, exc: RequestValidationError):
    return JSONResponse({"code": "invalid_request", "detail": jsonable_encoder(exc.errors())},
                        status_code=422)
