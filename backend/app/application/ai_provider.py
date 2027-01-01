import json
from collections.abc import Generator
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

from pydantic import BaseModel


class ProviderError(Exception):
    """Base class for provider-independent failures."""


class MissingProviderConfigurationError(ProviderError):
    """Required provider configuration or a local model is missing."""


class ProviderTimeoutError(ProviderError):
    """The provider request timed out."""


class ProviderRequestError(ProviderError):
    """The provider request failed."""


class ProviderUnavailableError(ProviderRequestError):
    """The provider explicitly declined the request without producing a result."""
    rejection = "unavailable"
    http_status = 503
    retry_not_before: str | None = None


class ProviderRateLimitError(ProviderUnavailableError):
    """A structured refusal due to quota, not permission to retry automatically."""
    rejection = "rate_limited"
    http_status = 429


class MalformedProviderResponseError(ProviderError):
    """The provider did not return the requested structured shape."""

    def __init__(self, message: str, *, raw_output: str | None = None) -> None:
        super().__init__(message)
        self.raw_output = raw_output


class TruncatedOutline(MalformedProviderResponseError):
    def __init__(self, digest, usage):
        super().__init__("Gemini MAX_TOKENS")
        self.digest, self.usage = digest, usage


class InvalidCompletedReview(MalformedProviderResponseError):
    """The optional Critic returned a complete answer that failed schema validation."""


@dataclass(frozen=True)
class ProviderMetadata:
    provider: str
    model: str
    parameters: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class StructuredRequest:
    instructions: str
    input_text: str
    response_model: type[BaseModel]
    stage: str = ""
    timeout_seconds: float | None = None
    prompt_name: str | None = None
    prompt_variant: str | None = None
    think: bool | None = None
    # Optional stricter generation shape. The public validation model stays unchanged.
    generation_schema: dict[str, Any] | None = None

    def output_schema(self) -> dict[str, Any]:
        return self.generation_schema or self.response_model.model_json_schema()


@dataclass(frozen=True)
class StructuredResult:
    output: BaseModel
    model: str
    response_id: str | None = None
    raw_output: str | None = None
    usage_details: dict[str, int] | None = None
    reported_model: str | None = None  # model can fall back to the requested ID


class StructuredProvider(Protocol):
    @property
    def metadata(self) -> ProviderMetadata: ...

    def request_structured(self, request: StructuredRequest) -> StructuredResult: ...


@dataclass(frozen=True, repr=False)
class ContentDelta:
    """Answer text for an internal parser. Never include reasoning or protocol fields."""
    text: str


@runtime_checkable
class StructuredStreamProvider(StructuredProvider, Protocol):
    def supports_stream(self, request: StructuredRequest) -> bool: ...

    def stream_structured(self, request: StructuredRequest) -> Generator[ContentDelta, None, StructuredResult]:
        """Yield answer fragments, return the validated result once, and honor the request timeout."""
        ...


def response_schema(request: StructuredRequest, provider: str) -> dict[str, Any]:
    schema = request.response_model.model_json_schema()
    if provider == "gemini" and request.stage == "screenplay_generation":
        # Gemini expands the action/dialogue union up to maxItems and rejects
        # this constraint. Keep the original prompt and local Pydantic limit.
        blocks = schema.get("$defs", {}).get("WrittenScene", {}).get("properties", {}).get("blocks", {})
        blocks.pop("maxItems", None)
    return schema


def strict_json_instructions(request: StructuredRequest) -> str:
    return (
        f"{request.instructions}\n\n"
        "Return strict JSON only. Do not wrap the response in markdown. Do not include "
        "explanatory text before or after the JSON. The JSON must conform to this schema:\n"
        f"{json.dumps(request.output_schema(), ensure_ascii=False)}"
    )
