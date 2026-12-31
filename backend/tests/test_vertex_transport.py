"""Vertex and Developer share the Gemini contract but never credentials."""

import json
import logging
from dataclasses import asdict, replace
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import google.auth
import httpx
import pytest
import requests
from google.auth.compute_engine import Credentials as VMIdentity
from google.auth.exceptions import DefaultCredentialsError, RefreshError
from google.oauth2.credentials import Credentials
from test_gemini_provider import KEY, MODEL, REVIEW, answer, configured  # noqa: F401

from app.application.ai_provider import (
    MalformedProviderResponseError,
    MissingProviderConfigurationError,
    ProviderRateLimitError,
    ProviderRequestError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)
from app.infrastructure import gemini_provider as gemini

PROJECT = "fixture-vertex-601"
TOKEN = "fixture-oauth-token"


def vertex(project=PROJECT, location="global"):
    return gemini.GeminiProvider(MODEL, vertex=gemini.VertexTransport(project, location))


@pytest.fixture
def wire(monkeypatch, configured):  # noqa: F811
    state = SimpleNamespace(
        calls=[], developer=configured, refreshes=[], discovery=[], response=answer(), status=200
    )

    def refresh(request, scopes):
        state.refreshes.append(request)
        expiry = datetime.now(UTC).replace(tzinfo=None) + timedelta(hours=1)
        return TOKEN + str(len(state.refreshes)), expiry

    state.credentials = Credentials(None, refresh_handler=refresh)

    def default(**kwargs):
        state.discovery.append(kwargs)
        return state.credentials, "unrelated-project"

    def send(self, request):
        state.calls.append(request)
        if isinstance(state.response, Exception):
            raise state.response
        return httpx.Response(state.status, json=state.response)

    monkeypatch.setattr(google.auth, "default", default)
    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", send)
    return state


def test_same_payload_and_result_distinct_destinations(wire, caplog):
    caplog.set_level(logging.INFO)
    provider = vertex()
    assert not wire.discovery
    result = provider.request_structured(REVIEW)
    assert result == gemini.GeminiProvider(MODEL, KEY).request_structured(REVIEW)
    (request,) = wire.calls
    ((_, developer),) = wire.developer
    assert request.method == "POST"
    assert str(request.url) == (
        f"https://aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/global"
        f"/publishers/google/models/{MODEL}:generateContent"
    )
    assert request.headers["authorization"] == f"Bearer {TOKEN}1"
    assert "x-goog-api-key" not in request.headers
    assert "authorization" not in developer["headers"]
    assert json.loads(request.content) == developer["json"]
    assert wire.discovery[0]["scopes"] == ["https://www.googleapis.com/auth/cloud-platform"]
    for private in (KEY, TOKEN, PROJECT):
        assert private not in caplog.text + repr(provider) + repr(asdict(provider.metadata))


def test_vm_metadata_uses_bounded_requests_without_redirects(wire, monkeypatch):
    def metadata(session, method, url, **kwargs):
        assert not session.trust_env and not kwargs["allow_redirects"]
        assert 0 < kwargs["timeout"] <= 1.5
        data = {"email": "vm@example.invalid", "scopes": []}
        if "/token" in url:
            data = {"access_token": TOKEN, "expires_in": 3600}
        response = requests.Response()
        response.status_code = 200
        response.headers["content-type"] = "application/json"
        response._content = json.dumps(data).encode()
        return response

    wire.credentials = VMIdentity()
    monkeypatch.setattr(requests.Session, "request", metadata)
    vertex().request_structured(replace(REVIEW, timeout_seconds=1.5))
    assert wire.calls[0].headers["authorization"] == f"Bearer {TOKEN}"


def test_reuses_valid_credentials_and_refreshes_expired_token(wire, monkeypatch):
    monkeypatch.setenv("GEMINI_MAX_CALLS", "3")
    provider = vertex()
    provider.request_structured(REVIEW)
    provider.request_structured(REVIEW)
    wire.credentials.expiry = datetime(2000, 1, 1)
    provider.request_structured(REVIEW)
    assert len(wire.discovery) == 1
    assert [r.headers["authorization"] for r in wire.calls] == [
        f"Bearer {TOKEN}{i}" for i in (1, 1, 2)
    ]


@pytest.mark.parametrize("project,region", [
    ("", "global"), ("../foo", "global"), ("bad-id/", "global"),
    ("foo.bar", "global"), ("a" * 31, "global"), (PROJECT, "us-central1"), (PROJECT, ""),
])
def test_invalid_destination_never_attempts_auth(wire, project, region):
    with pytest.raises(MissingProviderConfigurationError):
        vertex(project, region)
    assert not wire.discovery


def test_cannot_supply_two_credentials(wire):
    with pytest.raises(MissingProviderConfigurationError):
        gemini.GeminiProvider(MODEL, KEY, vertex=gemini.VertexTransport(PROJECT, "global"))


@pytest.mark.parametrize("stage", ["discovery", "refresh"])
def test_auth_failure_is_sanitized_without_inference(wire, monkeypatch, stage, caplog):
    provider = vertex()

    def fail(*args, **kwargs):
        raise (DefaultCredentialsError if stage == "discovery" else RefreshError)(TOKEN)

    if stage == "discovery":
        monkeypatch.setattr(google.auth, "default", fail)
    else:
        monkeypatch.setattr(wire.credentials, "refresh", fail)
    with pytest.raises(ProviderRequestError) as exc:
        provider.request_structured(REVIEW)
    assert TOKEN not in str(exc.value) + caplog.text
    assert not wire.calls and not wire.developer


@pytest.mark.parametrize("elapsed", [0.5, 2.0])
def test_adc_consumes_step_budget(wire, monkeypatch, elapsed):
    provider = vertex()
    now = 1.0
    monkeypatch.setattr("app.infrastructure.vertex_transport.monotonic", lambda: now)
    refresh = wire.credentials.refresh

    def delayed(request):
        nonlocal now
        now += elapsed
        refresh(request)

    monkeypatch.setattr(wire.credentials, "refresh", delayed)
    short = replace(REVIEW, timeout_seconds=1.5)
    if elapsed > 1.5:
        with pytest.raises(ProviderTimeoutError):
            provider.request_structured(short)
        assert not wire.calls
    else:
        provider.request_structured(short)
        assert wire.calls[0].extensions["timeout"]["read"] == 1.0


@pytest.mark.parametrize("code,status,error", [
    (307, "", ProviderRequestError), (401, "", ProviderRequestError),
    (403, "", ProviderRequestError), (429, "RESOURCE_EXHAUSTED", ProviderRateLimitError),
    (503, "UNAVAILABLE", ProviderUnavailableError),
    (200, "timeout", ProviderTimeoutError), (200, "blocked", ProviderRequestError),
    (200, "invalid", MalformedProviderResponseError),
])
def test_failures_never_redirect_retry_or_fallback(wire, code, status, error, caplog):
    provider = vertex()
    wire.status = code
    wire.response = {"error": {"code": code, "status": status, "message": TOKEN}}
    if status == "timeout":
        wire.response = httpx.ReadTimeout(TOKEN)
    elif status == "blocked":
        wire.response = {"promptFeedback": {"blockReason": "SAFETY"}}
    elif status == "invalid":
        wire.response = answer("invalid")
    with pytest.raises(error) as exc:
        provider.request_structured(REVIEW)
    assert TOKEN not in str(exc.value) + caplog.text
    assert getattr(exc.value, "retry_not_before", None) is None
    with pytest.raises(ProviderRequestError, match="stopped"):
        provider.request_structured(REVIEW)
    assert len(wire.calls) == 1 and not wire.developer
