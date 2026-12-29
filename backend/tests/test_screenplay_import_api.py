import pytest
from fastapi.testclient import TestClient
from test_authentication import bearer, signed_in  # noqa: F401
from test_screenplay_import_contract import SAMPLES

from app.main import create_app

URL = "/api/screenplay-imports"
FLAG = "FIRSTFRAME_SCREENPLAY_IMPORT"


def test_gate_and_safe_replay(monkeypatch):
    client = TestClient(create_app())
    monkeypatch.delenv(FLAG, raising=False)
    sample = SAMPLES[0]
    assert client.post(URL, json=sample).status_code == 404
    assert not client.get("/api/projects").json()
    monkeypatch.setenv(FLAG, "true")
    response = client.post(URL, json=sample)
    assert response.status_code == 201
    project = response.json()
    assert "raw_text" not in response.text
    replay = client.post(URL, json=sample)
    assert replay.status_code == 200 and replay.json() == project
    other = {**SAMPLES[1], "request_id": sample["request_id"]}
    assert client.post(URL, json=other).status_code == 409
    monkeypatch.setenv(FLAG, "false")
    assert client.post(URL, json=sample).status_code == 404
    lookup = client.get(URL + "/" + sample["request_id"])
    assert lookup.json() == {"project_id": project["id"]}
    source = client.get("/api/projects/" + project["id"] + "/import-source")
    assert source.json()["raw_text"] == sample["raw_text"]
    for r in (response, replay, lookup, source):
        assert r.headers["cache-control"] == "no-store"


def test_import_ownership(signed_in, monkeypatch):  # noqa: F811
    monkeypatch.setenv(FLAG, "true")
    sample = SAMPLES[0]
    assert signed_in.post(URL, json=sample).status_code == 401
    project = signed_in.post(URL, json=sample, headers=bearer("alice")).json()
    for endpoint in (
        URL + "/" + sample["request_id"],
        "/api/projects/" + project["id"] + "/import-source",
    ):
        assert signed_in.get(endpoint, headers=bearer("alice")).status_code == 200
        for uid in ("bob", "admin"):
            assert signed_in.get(endpoint, headers=bearer(uid)).status_code == 404
    assert not signed_in.app.state.ai_request_quota._counts


@pytest.mark.parametrize(
    "overrides,status",
    [
        ({"confirmed": False}, 422),
        ({"owner_uid": "private"}, 422),
        ({"raw_text": "private"}, 422),
        ({"title": "private"}, 409),
        ({"schema_version": 2}, 422),
        ({"segments": []}, 422),
    ],
)
def test_errors_never_echo_source(monkeypatch, caplog, overrides, status):
    monkeypatch.setenv(FLAG, "true")
    client = TestClient(create_app())
    response = client.post(URL, json={**SAMPLES[0], **overrides})
    assert response.status_code == status
    for marker in ("private", "Ngồi xuống", "Vải đầu mùa"):
        assert marker not in response.text and marker not in caplog.text
    assert client.get("/api/projects").json() == []


def test_bad_json_and_body_limit(monkeypatch):
    monkeypatch.setenv(FLAG, "true")
    monkeypatch.setenv("API_MAX_REQUEST_BYTES", "100")
    client = TestClient(create_app())
    response = client.post(
        URL, content=b'{"private":', headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 422 and "private" not in response.text
    assert client.post(URL, json=SAMPLES[1]).status_code == 413
    assert client.post(URL, content=b"{}").status_code == 415
