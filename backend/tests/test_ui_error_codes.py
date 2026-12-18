"""HTTP and NDJSON expose stable UI keys alongside existing error detail."""
import json

from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.main import create_app
from test_projects import payload, project_client


def test_language_selection_matches_stream_and_does_not_call_ai(project_client):
    client, provider = project_client
    original = client.post("/api/projects").json()
    url = f"/api/projects/{original['id']}"
    saved = client.put(url, json={**payload(original), "idea": "AI"}).json()
    revision = {"revision": saved["revision"]}
    response = client.post(url + "/analyze", json=revision)
    assert response.status_code == 422
    assert response.json()["code"] == "response_language_required"
    streamed = client.post(url + "/analyze/stream", json=revision)
    event = json.loads(streamed.text.splitlines()[-1])
    assert event["type"] == "error"
    assert event["code"] == response.json()["code"]
    assert event["detail"] == response.json()["detail"]
    assert client.get(url).json() == saved
    assert not provider.requests


def test_conflict_and_quota_keep_detail_but_only_expose_safe_parameters():
    app = create_app()

    @app.get("/conflict")
    def conflict():
        raise HTTPException(409, {"code": "active_draft_run", "run": {"id": "old"}})

    @app.get("/quota")
    def quota():
        raise HTTPException(429, "Private text", headers={"Retry-After": "30"})

    client = TestClient(app)
    response = client.get("/conflict")
    assert response.status_code == 409
    assert response.json()["code"] == "active_draft_run"
    assert response.json()["detail"]["run"] == {"id": "old"}
    response = client.get("/quota")
    assert response.headers["retry-after"] == "30"
    assert response.json() == {"detail": "Private text", "code": "rate_limited",
                               "params": {"retry_after": 30}}


def test_untrusted_fields_do_not_become_labels_or_params():
    client = TestClient(create_app())
    bad = client.post("/api/projects/abc/analyze", json={"revision": "secret"})
    assert bad.status_code == 422
    assert bad.json()["code"] == "invalid_request"
    assert "params" not in bad.json()
    assert isinstance(bad.json()["detail"], list)
