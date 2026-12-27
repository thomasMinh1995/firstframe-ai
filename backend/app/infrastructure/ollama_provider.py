import logging
import math
import os
from collections.abc import Generator
from contextlib import closing
from dataclasses import dataclass

import httpx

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
from app.application.screenplay_context import SCREENPLAY_OUTPUT_TOKENS
from app.infrastructure.provider_stream import json_object, post_lines, writer_request
from app.runtime import load_dotenv

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class OllamaProviderConfig:
    model: str
    base_url: str = "http://127.0.0.1:11434"
    temperature: float = 0.3
    timeout_seconds: float = 180.0
    context_length: int = 16384


class OllamaProvider:
    """Run the same structured workflow against Ollama's native local API."""

    def __init__(self, config: OllamaProviderConfig) -> None:
        self._config = config

    @property
    def metadata(self) -> ProviderMetadata:
        return ProviderMetadata(
            "ollama",
            self._config.model,
            {
                "temperature": self._config.temperature,
                "timeout_seconds": self._config.timeout_seconds,
                "num_ctx": self._config.context_length,
                "screenplay_review_temperature": 0.0,
                **({"card_review_compact_vi_temperature": 0.0} if self._config.model == "qwen3.5:9b-q4_K_M" else {}),
            },
        )

    @property
    def local_ollama(self) -> bool:
        return self._config.base_url.rstrip("/") == "http://127.0.0.1:11434"

    def local_model_digest(self) -> str | None:
        if not self.local_ollama:
            return None
        try:
            response = httpx.get("http://127.0.0.1:11434/api/tags", timeout=3.0, trust_env=False)
            entries = response.raise_for_status().json()["models"]
            matches = [m["digest"] for m in entries if m["name"] == self._config.model]
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            return None
        return matches[0] if len(matches) == 1 else None

    @classmethod
    def from_env(cls, model: str | None = None) -> "OllamaProvider":
        load_dotenv()
        model = model or os.getenv("OLLAMA_MODEL", "qwen2.5:3b").strip() or "qwen2.5:3b"
        base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").strip().rstrip("/")
        try:
            url = httpx.URL(base_url)
            temperature = float(os.getenv("TEMPERATURE", "0.3"))
            timeout = float(os.getenv("OLLAMA_TIMEOUT_SECONDS", "180"))
            context_length = int(os.getenv("OLLAMA_CONTEXT_LENGTH", "16384"))
            if (
                url.scheme not in {"http", "https"}
                or not url.host
                or not math.isfinite(temperature)
                or temperature < 0
                or not math.isfinite(timeout)
                or timeout <= 0
                or context_length <= 0
            ):
                raise ValueError("Invalid Ollama configuration.")
        except (ValueError, httpx.InvalidURL) as error:
            raise MissingProviderConfigurationError("Invalid Ollama configuration.") from error
        return cls(OllamaProviderConfig(model, base_url, temperature, timeout, context_length))

    def _body(self, request: StructuredRequest, *, stream: bool) -> dict:
        logger.info("Sending structured Ollama request with model=%s", self._config.model)
        options = {"temperature": self._config.temperature, "num_ctx": self._config.context_length}
        if request.stage == "screenplay_review" or request.prompt_name == "card_review_compact_vi":
            options["temperature"] = 0.0
        if request.stage in {"screenplay_review", "screenplay_generation"}:
            options["num_predict"] = SCREENPLAY_OUTPUT_TOKENS
        return {
            "model": self._config.model,
            "messages": [
                {"role": "system", "content": strict_json_instructions(request)},
                {"role": "user", "content": request.input_text},
            ],
            "stream": stream,
            **({"think": request.think} if request.think is not None else {}),
            "format": request.response_model.model_json_schema(),
            "options": options,
        }

    def _timeout(self, request: StructuredRequest) -> float:
        if request.timeout_seconds is None:
            return self._config.timeout_seconds
        if not math.isfinite(request.timeout_seconds) or request.timeout_seconds <= 0:
            raise ProviderTimeoutError("Ollama deadline elapsed.")
        return min(self._config.timeout_seconds, request.timeout_seconds)

    def request_structured(self, request: StructuredRequest) -> StructuredResult:
        try:
            response = httpx.post(
                f"{self._config.base_url}/api/chat",
                json=self._body(request, stream=False),
                timeout=self._timeout(request),
                trust_env=False,
            )
            response.raise_for_status()
        except httpx.TimeoutException as error:
            raise ProviderTimeoutError("Ollama timed out.") from error
        except httpx.HTTPStatusError as error:
            logger.warning("Ollama request failed status=%s", error.response.status_code)
            if error.response.status_code == 404:
                raise MissingProviderConfigurationError(
                    "The configured Ollama model is not installed."
                ) from error
            raise ProviderRequestError("Ollama request failed.") from error
        except httpx.RequestError as error:
            logger.warning("Ollama request failed exception_class=%s", type(error).__name__)
            raise ProviderRequestError("Ollama could not be reached.") from error

        content = None
        try:
            payload = response.json()
            if (
                not isinstance(payload, dict)
                or payload.get("done") is not True
                or payload.get("error")
            ):
                raise ValueError("Ollama did not complete the response.")
            message = payload.get("message")
            content = message.get("content") if isinstance(message, dict) else None
            if not isinstance(content, str) or not content.strip():
                raise ValueError("Ollama returned no text.")
            if payload.get("done_reason") == "length":
                raise ValueError("Ollama response was truncated.")
            return self._result(request, payload, content)
        except ValueError as error:
            logger.warning("Ollama output validation failed model=%s", self._config.model)
            raise MalformedProviderResponseError(
                "Ollama returned an invalid structured response.",
                raw_output=content if isinstance(content, str) else None,
            ) from error

    def supports_stream(self, request: StructuredRequest) -> bool:
        return (os.getenv("FIRSTFRAME_OLLAMA_STREAM") == "true"
                and writer_request(request))

    def stream_structured(self, request: StructuredRequest) -> Generator[ContentDelta, None, StructuredResult]:
        if not self.supports_stream(request):
            raise ProviderRequestError("Unsupported Ollama stream")
        url = f"{self._config.base_url}/api/chat"
        chunks: list[str] = []
        done = False
        actual = None
        try:
            with closing(post_lines(url, self._body(request, stream=True), self._timeout(request))) as lines:
                for line in lines:
                    if not line.strip():
                        continue
                    payload = json_object(line)
                    if done or "error" in payload or type(payload.get("done")) is not bool:
                        raise ValueError
                    done = payload["done"]
                    reason = payload.get("done_reason")
                    if reason is not None and (not done or reason != "stop"):
                        raise ValueError
                    model = payload.get("model")
                    if model:
                        if not isinstance(model, str) or (actual and actual != model):
                            raise ValueError
                        actual = model
                    message = payload.get("message", {} if done else None)
                    if message.get("role", "assistant") != "assistant" or message.get("tool_calls"):
                        raise ValueError
                    if "content" not in message and (done or isinstance(message.get("thinking"), str)):
                        continue
                    text = message["content"]
                    if not isinstance(text, str):
                        raise TypeError
                    if text:
                        text.encode("utf-8")
                        chunks.append(text)
                        yield ContentDelta(text)
            if not done:
                raise ValueError
            content = "".join(chunks)
            json_object(content)
            return self._result(request, {"model": actual}, content)
        except (ValueError, KeyError, AttributeError, TypeError, RecursionError):
            raise MalformedProviderResponseError("Invalid Ollama stream") from None
        except httpx.HTTPStatusError as error:
            if error.response.status_code == 404:
                raise MissingProviderConfigurationError("The configured Ollama model is not installed.") from None
            raise ProviderRequestError("Ollama stream refused") from None
        except httpx.RequestError:
            raise ProviderRequestError("Ollama could not be reached.") from None

    def _result(self, request, payload, content) -> StructuredResult:
        output = request.response_model.model_validate_json(content)
        actual_model = payload.get("model")
        return StructuredResult(
            output=output,
            reported_model=actual_model if isinstance(actual_model, str) else None,
            model=actual_model
            if isinstance(actual_model, str) and actual_model
            else self._config.model,
            raw_output=content,
        )
