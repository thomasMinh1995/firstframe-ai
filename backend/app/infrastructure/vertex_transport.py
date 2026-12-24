"""Gemini on Vertex AI using the caller's Application Default Credentials."""

import re
from collections.abc import Generator
from time import monotonic

import google.auth
import httpx
import requests
from google.auth.credentials import Credentials
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request

from app.application.ai_provider import (
    MissingProviderConfigurationError,
    ProviderRequestError,
    ProviderTimeoutError,
)
from app.application.stream_control import cancellation_point
from app.infrastructure.provider_stream import post_lines


def _remaining(deadline: float) -> float:
    seconds = deadline - monotonic()
    if seconds <= 0:
        raise ProviderTimeoutError("Gemini request deadline elapsed.")
    return seconds


class VertexTransport:
    def __init__(self, project: str, location: str):
        if not re.fullmatch(r"[a-z][a-z0-9-]{4,28}[a-z0-9]", project):
            raise MissingProviderConfigurationError("Invalid VERTEX_PROJECT_ID.")
        if location != "global":
            raise MissingProviderConfigurationError("VERTEX_LOCATION must be global.")
        self._base = (
            f"https://aiplatform.googleapis.com/v1/projects/{project}"
            "/locations/global/publishers/google/models/"
        )
        self._credentials: Credentials | None = None

    def _authorization(self, url: str, deadline: float) -> str:
        # Discover ADC only on inference, never during config checks or draft readback.
        with requests.Session() as session:
            session.trust_env = False
            request = Request(session=session)

            def bounded_request(*args, **kwargs):
                timeout = kwargs.get("timeout") or 10
                kwargs["timeout"] = min(timeout, _remaining(deadline))
                kwargs["allow_redirects"] = False
                return request(*args, **kwargs)

            try:
                if self._credentials is None:
                    self._credentials, _ = google.auth.default(
                        scopes=["https://www.googleapis.com/auth/cloud-platform"],
                        request=bounded_request,
                    )
                headers: dict[str, str] = {}
                self._credentials.before_request(bounded_request, "POST", url, headers)
                # The path selects the resource project. Don't forward ADC's local quota project.
                return headers["authorization"]
            except (GoogleAuthError, OSError, ValueError, KeyError):
                # ADC exceptions may include credential paths, project IDs or raw HTTP bodies.
                _remaining(deadline)
                raise ProviderRequestError("Vertex AI authentication failed.") from None

    def stream(self, model: str, body: dict, timeout: float) -> Generator[str, None, None]:
        deadline = monotonic() + timeout
        url = f"{self._base}{model}:streamGenerateContent?alt=sse"
        cancellation_point()
        authorization = self._authorization(url, deadline)
        # A stop requested during credential discovery must prevent inference.
        cancellation_point()
        headers = {"Authorization": authorization, "Accept": "text/event-stream"}
        yield from post_lines(url, body, _remaining(deadline), headers=headers, sse=True)

    def post(self, model: str, body: dict, timeout: float) -> httpx.Response:
        deadline = monotonic() + timeout
        url = f"{self._base}{model}:generateContent"
        authorization = self._authorization(url, deadline)
        # One direct POST. The high-level client logs the full project URL at INFO.
        with httpx.HTTPTransport(trust_env=False, retries=0) as transport:
            request = httpx.Request(
                "POST", url, headers={"Authorization": authorization}, json=body,
                extensions={"timeout": httpx.Timeout(_remaining(deadline)).as_dict()},
            )
            response = transport.handle_request(request)
            try:
                response.read()
                return response
            finally:
                response.close()
