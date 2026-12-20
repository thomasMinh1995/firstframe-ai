"""Stable diagnostics for the critic. Never publish the provider response or exception text."""
from typing import Literal, get_args

from pydantic import ValidationError

from app.application.ai_provider import (
    MalformedProviderResponseError, MissingProviderConfigurationError,
    ProviderRateLimitError, ProviderRequestError, ProviderTimeoutError, ProviderUnavailableError,
)

EvidenceCode = Literal["invalid_card", "invalid_decision", "invalid_quote", "unsafe_suggestion"]
CriticCode = Literal[EvidenceCode, "generated_language_mismatch", "invalid_schema", "timeout",
                     "configuration", "rate_limited", "unavailable", "provider_error", "unknown"]


class ReviewEvidenceError(MalformedProviderResponseError):
    def __init__(self, code: EvidenceCode, message: str):
        super().__init__(message)
        self.code = code


def plan_review_failure(error: Exception, revision: int, *, saving: bool) -> dict:
    """Private diagnostic bound to the candidate that was reviewed, never raw model text."""
    code = critic_error_code(error)
    if code not in get_args(CriticCode):
        code = "unknown"
    if saving:
        stage = "save"
    elif code in get_args(EvidenceCode):
        stage = "evidence"
    elif code == "invalid_schema":
        stage = "schema"
    elif code in ("generated_language_mismatch", "unknown"):
        stage = "evaluation"
    else:
        stage = "provider"
    return {"revision": revision, "stage": stage, "code": code}


def critic_error_code(error: Exception) -> CriticCode:
    from app.application.generated_language import GeneratedLanguageMismatch

    if isinstance(error, ReviewEvidenceError):
        return error.code
    if isinstance(error, GeneratedLanguageMismatch):
        return "generated_language_mismatch"
    if isinstance(error, MalformedProviderResponseError):
        # Dynamic ID literals can reject an unknown anchor before the evidence checks.
        cause = error.__cause__ or error.__context__
        if isinstance(cause, ValidationError):
            for item in cause.errors(include_input=False, include_context=False):
                if item["type"] != "literal_error":
                    continue
                if "decision_id" in item["loc"]:
                    return "invalid_decision"
                if {"card_id", "related_card_id", "card_ids", "evidence_card_id", "anchor"}.intersection(item["loc"]):
                    return "invalid_card"
        return "invalid_schema"
    if isinstance(error, ProviderTimeoutError):
        return "timeout"
    if isinstance(error, MissingProviderConfigurationError):
        return "configuration"
    if isinstance(error, ProviderRateLimitError):
        return "rate_limited"
    if isinstance(error, ProviderUnavailableError):
        return "unavailable"
    if isinstance(error, ProviderRequestError):
        return "provider_error"
    return "unknown"
