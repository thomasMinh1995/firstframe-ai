"""Gemini generateContent adapter for FirstFrame's structured requests."""

import math
import os
import re

import httpx

from app.application.ai_provider import (
    InvalidCompletedReview,
    MalformedProviderResponseError,
    MissingProviderConfigurationError,
    ProviderMetadata,
    ProviderRateLimitError,
    ProviderRequestError,
    ProviderTimeoutError,
    ProviderUnavailableError,
    StructuredRequest,
    StructuredResult,
    response_schema,
    strict_json_instructions,
)
from app.application.screenplay_context import SCREENPLAY_OUTPUT_TOKENS
from app.infrastructure.vertex_transport import VertexTransport
from app.runtime import load_dotenv, profile, required

TIMEOUT = 180.0
MODEL_ID = re.compile(r"gemini-[a-zA-Z0-9][a-zA-Z0-9._-]{0,126}")
TOKEN_FIELDS = {
    "promptTokenCount": "input",
    "candidatesTokenCount": "output",
    "thoughtsTokenCount": "reasoning",
    "totalTokenCount": "total",
}


def _blocked(item) -> bool:
    return any(rating.get("blocked") for rating in item.get("safetyRatings", []))


def _usage(data) -> dict[str, int] | None:
    if not isinstance(data, dict):
        return None
    return {
        label: data[key] for key, label in TOKEN_FIELDS.items()
        if type(data.get(key)) is int and data[key] >= 0
    } or None


def _confirmed_rejection(response: httpx.Response) -> bool:
    # A proxy status, an inconsistent body or any generation data leaves the outcome unknown.
    expected = {429: "RESOURCE_EXHAUSTED", 503: "UNAVAILABLE"}.get(response.status_code)
    if not expected:
        return False

    def error_object(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs) or obj.keys() & {"candidates", "usageMetadata", "promptFeedback"}:
            raise ValueError("Ambiguous Gemini refusal.")
        return obj

    try:
        data = response.json(object_pairs_hook=error_object)
    except (ValueError, RecursionError):
        return False
    if not isinstance(data, dict) or set(data) != {"error"}:
        return False
    error = data["error"]
    return (isinstance(error, dict) and set(error) <= {"code", "status", "message", "details"}
            and type(error.get("code")) is int and error["code"] == response.status_code
            and error.get("status") == expected and isinstance(error.get("message", ""), str)
            and isinstance(error.get("details", []), list)
            and all(isinstance(d, dict) and isinstance(d.get("@type"), str) and d["@type"].strip()
                    for d in error.get("details", [])))


def _limit(name: str, default: int, maximum: int) -> int:
    value = os.getenv(name, str(default))
    if not re.fullmatch(r"[1-9][0-9]{0,5}", value) or not 1 <= int(value) <= maximum:
        raise MissingProviderConfigurationError(f"Invalid {name}.")
    return int(value)


class GeminiProvider:
    def __init__(
        self, model: str, api_key: str | None = None, *, vertex: VertexTransport | None = None
    ):
        if not MODEL_ID.fullmatch(model):
            raise MissingProviderConfigurationError("Invalid GEMINI_MODEL.")
        if vertex is not None and api_key is not None:
            raise MissingProviderConfigurationError("Vertex AI requires ADC only.")
        if vertex is None and not re.fullmatch(r"[A-Za-z0-9_.-]+", api_key or ""):
            raise MissingProviderConfigurationError("Invalid GEMINI_API_KEY.")
        self._model = model
        self._api_key = api_key
        self._vertex = vertex
        self._timeout = TIMEOUT
        self._limits: dict[str, int] = {}
        self._sent = 0
        self._stopped = False
        if profile() == "staging":
            self._timeout = _limit("GEMINI_TIMEOUT_SECONDS", 180, 180)
            calls = _limit("GEMINI_MAX_CALLS", 1, 32)
            tokens = _limit(
                "GEMINI_RUN_OUTPUT_TOKENS", SCREENPLAY_OUTPUT_TOKENS, 32 * SCREENPLAY_OUTPUT_TOKENS
            )
            if tokens < calls:
                raise MissingProviderConfigurationError(
                    "GEMINI_RUN_OUTPUT_TOKENS must cover every call."
                )
            # Reserve a fixed share even when usage is absent, interrupted or replayed.
            self._limits = {
                "max_calls": calls,
                "run_output_tokens": tokens,
                "max_output_tokens": min(tokens // calls, SCREENPLAY_OUTPUT_TOKENS),
            }

    @classmethod
    def from_env(cls) -> "GeminiProvider":
        load_dotenv()
        backend = os.getenv("GEMINI_BACKEND", "developer")
        if backend == "developer":
            return cls(required("GEMINI_MODEL"), required("GEMINI_API_KEY"))
        if backend == "vertex":
            return cls(
                required("GEMINI_MODEL"),
                vertex=VertexTransport(os.getenv("VERTEX_PROJECT_ID", ""), os.getenv("VERTEX_LOCATION", "")),
            )
        raise MissingProviderConfigurationError("GEMINI_BACKEND must be developer or vertex.")

    @property
    def metadata(self) -> ProviderMetadata:
        parameters: dict[str, object] = {"timeout_seconds": self._timeout, **self._limits}
        # Drafts compare the full configuration. Preserve the original Developer shape.
        if self._vertex is not None:
            parameters["gemini_backend"] = "vertex"
        return ProviderMetadata("gemini", self._model, parameters)

    def _post(self, body: dict, timeout: float) -> httpx.Response:
        if self._vertex is not None:
            return self._vertex.post(self._model, body, timeout)
        assert self._api_key is not None
        return httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{self._model}:generateContent",
            headers={"x-goog-api-key": self._api_key},
            json=body,
            timeout=timeout,
            follow_redirects=False,
            trust_env=False,
        )

    def request_structured(self, request: StructuredRequest) -> StructuredResult:
        timeout = self._timeout
        if request.timeout_seconds is not None:
            if not math.isfinite(request.timeout_seconds) or request.timeout_seconds <= 0:
                raise ProviderTimeoutError("Gemini request deadline elapsed.")
            timeout = min(timeout, request.timeout_seconds)
        config: dict[str, object] = {
            "responseMimeType": "application/json",
            "responseJsonSchema": response_schema(request, "gemini"),
        }
        if self._limits:
            if self._stopped or self._sent >= self._limits["max_calls"]:
                raise ProviderRequestError("Gemini run stopped or call limit reached.")
            config["maxOutputTokens"] = self._limits["max_output_tokens"]
        elif request.stage in {"screenplay_generation", "screenplay_review"}:
            config["maxOutputTokens"] = SCREENPLAY_OUTPUT_TOKENS
        body = {
            "systemInstruction": {"parts": [{"text": strict_json_instructions(request)}]},
            "contents": [{"role": "user", "parts": [{"text": request.input_text}]}],
            "generationConfig": config,
        }
        if self._limits:
            self._sent += 1
            self._stopped = True
        try:
            response = self._post(body, timeout)
        except httpx.TimeoutException:
            raise ProviderTimeoutError("Gemini timed out.") from None
        except httpx.RequestError:
            raise ProviderRequestError("Gemini could not be reached.") from None
        if _confirmed_rejection(response):
            if response.status_code == 429:
                raise ProviderRateLimitError("Gemini HTTP 429.")
            raise ProviderUnavailableError("Gemini HTTP 503.")
        if response.status_code != 200:
            raise ProviderRequestError(f"Gemini HTTP {response.status_code}.")
        result = self._parse(response, request)
        self._stopped = False
        return result

    def _parse(self, response: httpx.Response, request: StructuredRequest) -> StructuredResult:
        try:
            data = response.json()
            if data.get("error"):
                raise ValueError
            feedback = data.get("promptFeedback", {})
            if feedback.get("blockReason") or _blocked(feedback):
                raise ProviderRequestError("Gemini blocked the prompt.")
            (candidate,) = data["candidates"]
            reason = candidate.get("finishReason")
            if _blocked(candidate) or reason in (
                "SAFETY", "BLOCKLIST", "PROHIBITED_CONTENT", "RECITATION", "SPII",
            ):
                raise ProviderRequestError("Gemini blocked the response.")
            if reason != "STOP":
                raise ValueError
            parts = candidate["content"]["parts"]
            text = "".join(p["text"] for p in parts if not p.get("thought"))
        except (ValueError, KeyError, TypeError, AttributeError):
            raise MalformedProviderResponseError("Gemini returned an invalid structured response.") from None
        try:
            output = request.response_model.model_validate_json(text)
        except (ValueError, KeyError, TypeError, AttributeError):
            # A single, unblocked STOP with text only. Keep this adapter stopped.
            # Drafting can proceed on an independent provider, never retry the review.
            if (request.stage == "evaluation" and text.strip() and isinstance(parts, list)
                    and all(set(p) <= {"text", "thought", "thoughtSignature"}
                            and isinstance(p.get("text"), str) and isinstance(p.get("thought", False), bool)
                            for p in parts)):
                raise InvalidCompletedReview(
                    "Gemini returned an invalid structured review.", raw_output=text
                ) from None
            raise MalformedProviderResponseError(
                "Gemini returned an invalid structured response.", raw_output=text
            ) from None
        version = data.get("modelVersion")
        response_id = data.get("responseId")
        return StructuredResult(
            output=output,
            model=version if isinstance(version, str) and MODEL_ID.fullmatch(version) else self._model,
            response_id=response_id if isinstance(response_id, str) else None,
            raw_output=text,
            usage_details=_usage(data.get("usageMetadata")),
        )
