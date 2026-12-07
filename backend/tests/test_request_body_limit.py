import json

import anyio
import pytest
from fastapi.testclient import TestClient
from test_generate_workflow import FakeProvider

from app.application import workflow
from app.main import create_app


@pytest.fixture
def limited_api(monkeypatch):
    monkeypatch.setenv("API_MAX_REQUEST_BYTES", "512")
    provider = FakeProvider()
    monkeypatch.setattr(workflow, "create_provider", lambda: provider)
    return create_app(), provider


def test_generation_accepts_a_body_within_the_limit(limited_api):
    app, provider = limited_api
    response = TestClient(app).post("/api/generate", json={"idea": "A writer waits by the window."})

    assert response.status_code == 200, response.text
    assert len(provider.requests) == 3


@pytest.mark.parametrize("announced", [True, False])
def test_oversized_generation_stops_before_provider_or_full_body(limited_api, announced):
    app, provider = limited_api
    body = json.dumps({"idea": "A writer waits by the window. " * 35}).encode()
    pieces = [body[:256], body[256:600], body[600:]]
    headers = [(b"content-type", b"application/json")]
    if announced:
        headers.append((b"content-length", str(len(body)).encode()))
    reads = 0
    sent = []

    async def receive():
        nonlocal reads
        chunk = pieces[reads]
        reads += 1
        return {"type": "http.request", "body": chunk, "more_body": reads < len(pieces)}

    async def send(event):
        sent.append(event)

    scope = {
        "type": "http",
        "path": "/tool/api/generate",
        "root_path": "/tool",
        "method": "POST",
        "scheme": "http",
        "client": ("127.0.0.1", 8080),
        "query_string": b"",
        "headers": headers,
    }
    anyio.run(app, scope, receive, send)

    assert sent[0]["status"] == 413
    assert reads == (0 if announced else 2)
    assert provider.requests == []
