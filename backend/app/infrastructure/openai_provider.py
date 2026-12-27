import inspect
import json
import logging
import math
import os
from collections.abc import Generator
from contextlib import closing
from dataclasses import dataclass
from json import JSONDecodeError

import httpx
import openai
from openai import APIConnectionError, APIError, APITimeoutError, OpenAI, OpenAIError
from pydantic import ValidationError

from app.application.ai_provider import (
    ContentDelta,
    MalformedProviderResponseError,
    MissingProviderConfigurationError,
    ProviderMetadata,
    ProviderRequestError,
    ProviderTimeoutError,
    StructuredRequest,
    StructuredResult,
    strict_json_instructions,
)
from app.application.stream_control import cancellation_point
from app.infrastructure.provider_stream import WIRE_LIMIT, iter_stream, json_object, writer_request
from app.runtime import load_dotenv

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class OpenAIProviderConfig:
    api_key: str
    model: str
    temperature: float
    timeout_seconds: float = 45.0


def _usage(response) -> dict[str, int] | None:
    usage = getattr(response, "usage", None)
    details = getattr(usage, "output_tokens_details", None)
    values = {key: getattr(usage, key + "_tokens", None) for key in ("input", "output", "total")}
    values["reasoning"] = getattr(details, "reasoning_tokens", None)
    return {k: v for k, v in values.items() if type(v) is int and v >= 0} or None


class _BoundedBody(httpx.AsyncByteStream):
    """Limit bytes before the SDK buffers even the first SSE event."""

    def __init__(self, body: httpx.AsyncByteStream):
        self.body = body

    async def __aiter__(self):
        remaining = WIRE_LIMIT
        async for data in self.body:
            remaining -= len(data)
            if remaining < 0:
                raise ValueError("Oversized Responses stream")
            yield data

    async def aclose(self):
        await self.body.aclose()


async def _limit_body(response: httpx.Response) -> None:
    if response.headers.get("content-encoding", "identity").lower() != "identity":
        raise ProviderRequestError("Unexpected Responses encoding")
    response.stream = _BoundedBody(response.stream)


def _final_parts(response):
    if (response.status != "completed" or response.error is not None
            or response.incomplete_details is not None):
        raise ValueError
    for index, item in enumerate(response.output):
        if item.type == "reasoning":
            continue
        if (item.type != "message" or item.status != "completed"
                or item.role != "assistant" or not item.content):
            raise ValueError
        for pos, part in enumerate(item.content):
            if part.type != "output_text":
                raise ValueError
            yield (index, item.id, pos), part.text


def _checked_deltas(events, request: StructuredRequest, model: str) -> Generator[ContentDelta, None, StructuredResult]:
    # Multiple text parts are legal. Match each to the final message in wire order.
    parts: dict[tuple[int, str, int], list[str]] = {}
    done = set()
    completed = response_id = None
    for event in events:
        kind = event.type
        if completed is not None or kind.startswith("response.refusal."):
            raise ValueError
        if kind in ("error", "response.failed", "response.incomplete", "response.cancelled"):
            raise ValueError
        if kind in ("response.created", "response.in_progress", "response.completed"):
            response = event.response
            if not isinstance(response.id, str) or not response.id.strip():
                raise ValueError
            if response_id is not None and response_id != response.id:
                raise ValueError
            response_id = response.id
            if kind == "response.completed":
                completed = response
        elif kind in ("response.output_text.delta", "response.output_text.done"):
            key = (event.output_index, event.item_id, event.content_index)
            if not event.item_id or key in done or (key in parts and key != next(reversed(parts))):
                raise ValueError
            if kind == "response.output_text.done":
                if event.text != "".join(parts[key]):
                    raise ValueError
                done.add(key)
            else:
                event.delta.encode("utf-8")
                parts.setdefault(key, []).append(event.delta)
                yield ContentDelta(event.delta)

    # The completion is authoritative. Never append text from a summary event.
    received = [(key, "".join(chunks)) for key, chunks in parts.items()]
    if not received or completed is None or received != list(_final_parts(completed)):
        raise ValueError
    raw = "".join(text for _, text in received).strip()
    output = request.response_model.model_validate(json_object(raw))
    return StructuredResult(output, completed.model or model, response_id, raw, _usage(completed), reported_model=completed.model)


class OpenAIProvider:
    """Thin OpenAI adapter for structured provider calls.

    This adapter owns OpenAI client interaction only. It does not know about the
    Harness workflow, domain plugins, prompts, or story-development business rules.
    """

    def __init__(self, config: OpenAIProviderConfig, client: OpenAI | None = None) -> None:
        self._config = config
        self._owns_client = client is None
        self._client = client or OpenAI(api_key=config.api_key, timeout=config.timeout_seconds)

    @property
    def metadata(self) -> ProviderMetadata:
        return ProviderMetadata(
            "openai",
            self._config.model,
            {
                "temperature": self._config.temperature,
                "timeout_seconds": self._config.timeout_seconds,
            },
        )

    @classmethod
    def from_env(cls, model: str | None = None) -> "OpenAIProvider":
        load_dotenv()
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key:
            raise MissingProviderConfigurationError("OPENAI_API_KEY is required.")

        model = model or os.getenv("MODEL", "gpt-5.5").strip() or "gpt-5.5"
        raw_temperature = os.getenv("TEMPERATURE", "0.3").strip() or "0.3"

        try:
            temperature = float(raw_temperature)
        except ValueError as error:
            raise MissingProviderConfigurationError("TEMPERATURE must be a number.") from error

        return cls(
            OpenAIProviderConfig(
                api_key=api_key,
                model=model,
                temperature=temperature,
            )
        )

    def supports_stream(self, request: StructuredRequest) -> bool:
        if not (self._owns_client and os.getenv("FIRSTFRAME_OPENAI_STREAM") == "true"
                and writer_request(request) and callable(getattr(openai, "AsyncOpenAI", None))):
            return False
        try:
            from openai.resources.responses import AsyncResponses

            return "stream" in inspect.signature(AsyncResponses.create).parameters
        except (ImportError, AttributeError, TypeError, ValueError):
            return False

    def _parameters(self, request: StructuredRequest) -> dict:
        return {
            "model": self._config.model, "instructions": strict_json_instructions(request),
            "input": request.input_text, "store": False, "temperature": self._config.temperature,
        }

    async def _events(self, request: StructuredRequest, timeout: float):
        async with (
            httpx.AsyncClient(timeout=timeout, trust_env=False, headers={"Accept-Encoding": "identity"},
                              event_hooks={"response": [_limit_body]}) as http,
            openai.AsyncOpenAI(api_key=self._config.api_key, base_url=str(self._client.base_url),
                               http_client=http, timeout=timeout, max_retries=0) as client,
        ):
            cancellation_point()
            async with await client.responses.create(**self._parameters(request), timeout=timeout, stream=True) as stream:
                async for event in stream:
                    yield event

    def stream_structured(self, request: StructuredRequest) -> Generator[ContentDelta, None, StructuredResult]:
        if not self.supports_stream(request):
            raise ProviderRequestError("Unsupported Responses stream")
        timeout = self._config.timeout_seconds
        if request.timeout_seconds is not None:
            timeout = min(request.timeout_seconds, timeout)
        if not math.isfinite(timeout) or timeout <= 0:
            raise ProviderTimeoutError("Responses deadline elapsed")
        try:
            with closing(iter_stream(self._events(request, timeout), timeout)) as events:
                return (yield from _checked_deltas(events, request, self._config.model))
        except APITimeoutError:
            raise ProviderTimeoutError("Responses stream timed out") from None
        except (OpenAIError, httpx.RequestError):
            raise ProviderRequestError("Responses stream failed") from None
        except (ValueError, TypeError, AttributeError, KeyError, RecursionError):
            raise MalformedProviderResponseError("Invalid Responses stream") from None

    def request_structured(self, request: StructuredRequest) -> StructuredResult:
        provider_method = "responses.create"
        logger.info(
            "Sending structured OpenAI request with model=%s method=%s",
            self._config.model,
            provider_method,
        )
        try:
            response = self._client.responses.create(
                **self._parameters(request),
                **({"timeout": min(self._config.timeout_seconds, request.timeout_seconds)} if request.timeout_seconds is not None else {}),
            )
        except APITimeoutError as error:
            _log_provider_exception(provider_method, self._config.model, error)
            raise ProviderTimeoutError("The AI provider timed out.") from error
        except APIConnectionError as error:
            _log_provider_exception(provider_method, self._config.model, error)
            raise ProviderRequestError("The AI provider could not be reached.") from error
        except (APIError, OpenAIError) as error:
            _log_provider_exception(provider_method, self._config.model, error)
            raise ProviderRequestError("The AI provider request failed.") from error

        raw_output = _extract_output_text(response)
        if raw_output is None:
            logger.warning(
                "OpenAI structured output missing text model=%s method=%s",
                self._config.model,
                provider_method,
            )
            raise MalformedProviderResponseError(
                "The AI provider returned an invalid structured response."
            )

        try:
            payload = json.loads(raw_output)
            parsed_output = request.response_model.model_validate(payload)
        except (JSONDecodeError, ValidationError, TypeError) as error:
            logger.warning(
                "OpenAI structured output validation failed model=%s method=%s "
                "exception_class=%s exception_message=%s raw_output_preview=%s",
                self._config.model,
                provider_method,
                error.__class__.__name__,
                str(error),
                _safe_preview(raw_output),
            )
            raise MalformedProviderResponseError(
                "The AI provider returned an invalid structured response.", raw_output=raw_output
            ) from error

        actual_model = getattr(response, "model", None)
        return StructuredResult(
            output=parsed_output,
            reported_model=actual_model if isinstance(actual_model, str) else None,
            model=actual_model
            if isinstance(actual_model, str) and actual_model
            else self._config.model,
            response_id=getattr(response, "id", None),
            raw_output=raw_output,
            usage_details=_usage(response),
        )


def _extract_output_text(response: object) -> str | None:
    output_text = getattr(response, "output_text", None)
    if isinstance(output_text, str) and output_text.strip():
        return output_text.strip()

    output = getattr(response, "output", None)
    if not isinstance(output, list):
        return None

    chunks: list[str] = []
    for item in output:
        content = getattr(item, "content", None)
        if not isinstance(content, list):
            continue
        for content_item in content:
            text = getattr(content_item, "text", None)
            if isinstance(text, str):
                chunks.append(text)

    combined = "".join(chunks).strip()
    return combined or None


def _log_provider_exception(method: str, model: str, error: Exception) -> None:
    logger.warning(
        "OpenAI provider request failed model=%s method=%s exception_class=%s exception_message=%s",
        model,
        method,
        error.__class__.__name__,
        str(error),
    )


def _safe_preview(raw_output: str, limit: int = 500) -> str:
    compact = raw_output.replace("\n", "\\n")
    if len(compact) <= limit:
        return compact
    return f"{compact[:limit]}..."
