"""Gemini generateContent adapter for FirstFrame's structured requests."""

from hashlib import sha256
import math
import os
import re
from collections.abc import Generator
from contextlib import closing
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime

import httpx

from app.application.ai_provider import (
    ContentDelta,
    InvalidCompletedReview, TruncatedOutline,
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
from app.infrastructure.provider_stream import json_object, post_lines, writer_request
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


def _candidate(data):
    if data.get("error"):
        raise ValueError
    feedback = data.get("promptFeedback", {})
    if feedback.get("blockReason") or _blocked(feedback):
        raise ProviderRequestError("Gemini blocked the prompt.")
    if "candidates" not in data and data.keys() & {"usageMetadata", "promptFeedback", "modelVersion", "responseId"}:
        return None
    (candidate,) = data["candidates"]
    reason = candidate.get("finishReason")
    if _blocked(candidate) or reason in (
        "SAFETY", "BLOCKLIST", "PROHIBITED_CONTENT", "RECITATION", "SPII",
    ):
        raise ProviderRequestError("Gemini blocked the response.")
    return candidate


def _events(lines):
    data = []
    for number, line in enumerate(lines):
        if number == 0:
            line = line.removeprefix("\ufeff")
        if line == "":
            if data:
                yield json_object("\n".join(data))
                data.clear()
            continue
        name, _, value = line.partition(":")
        value = value.removeprefix(" ")
        if name == "data":
            data.append(value)
        elif name == "event" and value not in ("", "message"):
            raise ProviderRequestError("Unexpected Gemini event")
        elif name not in ("", "id", "event", "retry"):
            raise ValueError
    if data:
        raise ValueError


def _stream_text(candidate):
    index = candidate.get("index", 0)
    if type(index) is not int or index != 0:
        raise ValueError
    content = candidate.get("content", {})
    if content.get("role", "model") != "model":
        raise ValueError
    parts = content.get("parts", [])
    if not isinstance(parts, list) or (not parts and not candidate.get("finishReason")):
        raise ValueError
    for part in parts:
        if (set(part) - {"text", "thought", "thoughtSignature"}
                or type(part.get("thought", False)) is not bool or not isinstance(part.get("text"), str)):
            raise ValueError
        if not part.get("thought") and part["text"]:
            part["text"].encode("utf-8")
            yield part["text"]


def _usage(data) -> dict[str, int] | None:
    if not isinstance(data, dict):
        return None
    return {
        label: data[key] for key, label in TOKEN_FIELDS.items()
        if type(data.get(key)) is int and data[key] >= 0
    } or None


def _retry_not_before(header: str | None) -> str | None:
    now = datetime.now(UTC)
    delay = 65
    if header is not None:
        try:
            if re.fullmatch(r"[0-9]+", header):
                delay = max(delay, int(header))
            else:
                when = parsedate_to_datetime(header)
                if when.tzinfo is None:
                    return None
                delay = max(delay, (when - now).total_seconds())
        except (ValueError, TypeError, OverflowError):
            return None
    return (now + timedelta(seconds=delay)).isoformat() if delay <= 90 else None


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


@dataclass
class _Budget:
    sent: int = 0
    stopped: bool = False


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
        self._budget = _Budget()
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

    def share_budget(self, generator):
        # Both jobs are part of a single manual command, including its repair.
        self._budget = generator._budget

    @classmethod
    def from_env(cls, model: str | None = None) -> "GeminiProvider":
        load_dotenv()
        backend = os.getenv("GEMINI_BACKEND", "developer")
        if backend == "developer":
            return cls(model or required("GEMINI_MODEL"), required("GEMINI_API_KEY"))
        if backend == "vertex":
            return cls(
                model or required("GEMINI_MODEL"),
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

    def _prepare(self, request: StructuredRequest) -> tuple[dict, float]:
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
            if self._budget.stopped or self._budget.sent >= self._limits["max_calls"]:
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
            self._budget.sent += 1
            self._budget.stopped = True
        return body, timeout

    def _check_status(self, response: httpx.Response, *, stream: bool = False) -> None:
        if _confirmed_rejection(response):
            if response.status_code == 429:
                raise ProviderRateLimitError("Gemini HTTP 429.")
            error = ProviderUnavailableError("Gemini HTTP 503.")
            if self._vertex is None and not stream:
                error.retry_not_before = _retry_not_before(response.headers.get("Retry-After"))
            raise error
        if response.status_code != 200:
            raise ProviderRequestError(f"Gemini HTTP {response.status_code}.")

    def request_structured(self, request: StructuredRequest) -> StructuredResult:
        body, timeout = self._prepare(request)
        try:
            response = self._post(body, timeout)
        except httpx.TimeoutException:
            raise ProviderTimeoutError("Gemini timed out.") from None
        except httpx.RequestError:
            raise ProviderRequestError("Gemini could not be reached.") from None
        self._check_status(response)
        result = self._parse(response, request)
        self._budget.stopped = False
        return result

    def supports_stream(self, request: StructuredRequest) -> bool:
        # Explicitly qualify the deployment for provisional display. Final-only
        # moderation must stay on the progress + checked result path.
        if self._vertex is not None:
            return (isinstance(self._vertex, VertexTransport) and callable(getattr(self._vertex, "stream", None))
                    and os.getenv("FIRSTFRAME_VERTEX_STREAM") == "true"
                    and os.getenv("FIRSTFRAME_VERTEX_PREVIEW_MODEL") == self._model
                    and writer_request(request))
        return (os.getenv("FIRSTFRAME_GEMINI_STREAM") == "true"
                and os.getenv("FIRSTFRAME_GEMINI_PREVIEW_MODEL") == self._model
                and writer_request(request))

    def _stream_lines(self, body: dict, timeout: float) -> Generator[str, None, None]:
        if self._vertex is not None:
            return self._vertex.stream(self._model, body, timeout)
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self._model}:streamGenerateContent?alt=sse"
        headers = {"x-goog-api-key": self._api_key, "Accept": "text/event-stream"}
        return post_lines(url, body, timeout, headers=headers, sse=True)

    def stream_structured(self, request: StructuredRequest) -> Generator[ContentDelta, None, StructuredResult]:
        if not self.supports_stream(request):
            raise ProviderRequestError("Unsupported Gemini stream")
        body, timeout = self._prepare(request)
        meta, usage, chunks = {}, {}, []
        stopped = False
        try:
            with closing(self._stream_lines(body, timeout)) as lines:
                for data in _events(lines):
                    if "error" in data:
                        raise ValueError
                    candidate = _candidate(data)
                    for key in ("responseId", "modelVersion"):
                        if key in data and meta.setdefault(key, data[key]) != data[key]:
                            raise ValueError
                    if "usageMetadata" in data:
                        if not isinstance(data["usageMetadata"], dict):
                            raise TypeError
                        usage.update(data["usageMetadata"])
                    if candidate is None:
                        continue
                    reason = candidate.get("finishReason")
                    if stopped or reason not in (None, "STOP"):
                        raise ValueError
                    stopped = reason == "STOP"
                    for text in _stream_text(candidate):
                        chunks.append(text)
                        yield ContentDelta(text)
            if not stopped:
                raise ValueError
            answer = "".join(chunks)
            json_object(answer)
            result = self._result(request, {**meta, "usageMetadata": usage}, answer, [])
        except httpx.HTTPStatusError as error:
            self._check_status(error.response, stream=True)
            raise ProviderRequestError("Gemini stream refused") from None
        except httpx.RequestError:
            raise ProviderRequestError("Gemini could not be reached.") from None
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
            raise MalformedProviderResponseError("Invalid Gemini stream") from None
        self._budget.stopped = False
        return result

    def _parse(self, response: httpx.Response, request: StructuredRequest) -> StructuredResult:
        try:
            data = response.json()
            candidate = _candidate(data)
            if request.stage == "scene_generation" and candidate.get("finishReason") == "MAX_TOKENS":
                partial = "".join(_stream_text(candidate))
                usage = _usage(data.get("usageMetadata"))
                if partial.strip() and usage and usage.get("output"):
                    self._budget.stopped = False
                    raise TruncatedOutline(sha256(partial.encode()).hexdigest(), usage)
            if candidate.get("finishReason") != "STOP":
                raise ValueError
            parts = candidate["content"]["parts"]
            text = "".join(p["text"] for p in parts if not p.get("thought"))
        except (ValueError, KeyError, TypeError, AttributeError):
            raise MalformedProviderResponseError("Gemini returned an invalid structured response.") from None
        return self._result(request, data, text, parts)

    def _result(self, request, data, text, parts) -> StructuredResult:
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
        version = version if isinstance(version, str) and MODEL_ID.fullmatch(version) else None
        response_id = data.get("responseId")
        return StructuredResult(
            output=output,
            model=version or self._model, reported_model=version,
            response_id=response_id if isinstance(response_id, str) else None,
            raw_output=text,
            usage_details=_usage(data.get("usageMetadata")),
        )
