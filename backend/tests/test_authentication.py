import re
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from test_generate_workflow import FakeProvider
from test_scene_sketches import FakeImageProvider, generate
from test_screenplay_selection import select
from test_screenplays import block, edit, prepare, start

from app.api.routes import projects, scene_sketches
from app.api.schemas.projects import ProjectResponse
from app.application import workflow
from app.main import create_app


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def test_default_mode_requires_authentication_and_missing_config_fails_closed(monkeypatch):
    monkeypatch.delenv("AUTH_MODE", raising=False)
    monkeypatch.delenv("FIREBASE_PROJECT_ID", raising=False)
    client = TestClient(create_app())
    response = client.get("/api/projects")
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert client.get("/api/auth/me", headers=bearer("alice")).status_code == 503
    assert client.get("/health").status_code == 200


@pytest.fixture
def signed_in(monkeypatch):
    from app.api import auth

    monkeypatch.setenv("AUTH_MODE", "google")
    monkeypatch.setenv("FIREBASE_PROJECT_ID", "test-project")
    monkeypatch.setenv("ADMIN_UIDS", "admin")
    monkeypatch.delenv("FIREBASE_AUTH_EMULATOR_HOST", raising=False)
    app = object()
    monkeypatch.setattr(auth, "firebase_app", lambda _project_id: app)

    def verify(token, *, app, check_revoked):
        assert app is not None and check_revoked
        if token == "expired":
            raise auth.firebase_auth.ExpiredIdTokenError("expired", None)
        if token == "revoked":
            raise auth.firebase_auth.RevokedIdTokenError("revoked")
        if token == "disabled":
            raise auth.firebase_auth.UserDisabledError("disabled")
        if token not in {"alice", "bob", "admin", "unverified", "password"}:
            raise auth.firebase_auth.InvalidIdTokenError("invalid")
        return {"uid": token, "email": f"{token}@example.test", "name": token,
                "email_verified": token != "unverified", "admin": True,
                "firebase": {"sign_in_provider": "password" if token == "password" else "google.com"}}

    monkeypatch.setattr(auth.firebase_auth, "verify_id_token", verify)
    monkeypatch.setattr(workflow, "create_provider", FakeProvider)
    return TestClient(create_app())


@pytest.mark.parametrize("token", ["fake", "expired", "revoked", "disabled", "unverified", "password"])
def test_google_rejects_invalid_or_ineligible_tokens(signed_in, token):
    response = signed_in.get("/api/auth/me", headers=bearer(token))
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_emulator_cannot_authenticate_a_google_session(signed_in, monkeypatch):
    monkeypatch.setenv("FIREBASE_AUTH_EMULATOR_HOST", "127.0.0.1:9099")
    assert signed_in.get("/api/auth/me", headers=bearer("alice")).status_code == 503


def test_create_list_and_admin_boundaries_use_verified_uid(signed_in):
    client = signed_in
    assert client.get("/api/auth/me", headers=bearer("alice")).json() == {
        "uid": "alice", "email": "alice@example.test", "name": "alice", "is_admin": False,
    }
    alice = client.post("/api/projects", headers=bearer("alice"), json={"owner_uid": "bob"}).json()
    bob = client.post("/api/projects", headers=bearer("bob")).json()
    store = projects.get_project_store()
    assert store.is_owned_by(alice["id"], "alice") and store.is_owned_by(bob["id"], "bob")
    assert "owner_uid" not in alice
    for name, project in (("alice", alice), ("bob", bob)):
        assert [item["id"] for item in client.get("/api/projects", headers=bearer(name)).json()] == [project["id"]]
        assert client.get(f"/api/projects/{project['id']}", headers=bearer(name)).status_code == 200
    assert client.get(f"/api/projects/{alice['id']}", headers=bearer("admin")).status_code == 404
    for path in ("/api/demo/scenarios", "/api/datasets/samples"):
        assert client.get(path, headers=bearer("alice")).status_code == 403
        assert client.get(path, headers=bearer("admin")).status_code == 200


def test_ownership_checked_before_every_project_handler_including_streams(signed_in):
    client = signed_in
    project = client.post("/api/projects", headers=bearer("alice")).json()
    routes = {path: methods for path, methods in client.app.openapi()["paths"].items()
              if path.startswith("/api/projects/{project_id}")}
    assert len(routes) >= 30
    for route, methods in routes.items():
        path = re.sub(r"\{[^}]+\}", str(uuid4()), route.replace("{project_id}", project["id"]))
        for method in methods:
            response = client.request(method, path, headers=bearer("bob"), json={})
            assert response.status_code == 404, (method, path, response.text)


def test_legacy_hidden_until_explicit_assignment_and_root_path_guard(signed_in):
    legacy = {"id": str(uuid4()), "revision": 1, "updated_at": "now", "title": "Để mở"}
    store = projects.get_project_store()
    store.create(legacy)
    assert signed_in.get("/api/projects", headers=bearer("alice")).json() == []
    path = f"/api/projects/{legacy['id']}"
    assert signed_in.get(path, headers=bearer("alice")).status_code == 404
    store.assign_legacy_owner(legacy["id"], "alice")
    prefixed = TestClient(signed_in.app, root_path="/prefix")
    assert prefixed.get("/prefix" + path, headers=bearer("alice")).status_code == 200
    assert prefixed.get("/prefix" + path, headers=bearer("bob")).status_code == 404
    assert prefixed.get("/prefix" + path).status_code == 401


def test_owner_can_read_image_and_pdf_while_other_user_cannot(signed_in, monkeypatch):
    client = signed_in
    client.headers.update(bearer("alice"))
    monkeypatch.setattr(scene_sketches, "get_image_provider", FakeImageProvider)
    response, _ = generate(client, prepare(client))
    assert response.status_code == 200, response.text
    project = response.json()
    image = project["scene_sketches"][-1]
    project = start(client, project).json()
    body = edit(project)
    for item in body["screenplay"]["scenes"]:
        item["blocks"] = [block()]
    path = f"/api/projects/{project['id']}"
    project = client.put(path, json=body).json()
    selected = select(client, project)[0].json()["screenplay_handoff"]
    for suffix, content_type in ((f"/scene-sketches/{image['id']}/image", "image/png"),
                                 (f"/screenplay-selections/{selected['id']}/pdf", "application/pdf")):
        response = client.get(path + suffix)
        assert response.status_code == 200 and response.headers["content-type"] == content_type
        assert client.get(path + suffix, headers=bearer("bob")).status_code == 404


def test_saved_screenplay_image_source_keeps_the_original_scene_after_api_edit(signed_in):
    client = signed_in
    client.headers.update(bearer("alice"))
    started = start(client, prepare(client))
    assert started.status_code == 200, started.text
    project = started.json()
    path = f"/api/projects/{project['id']}"
    body = edit(project)
    original_action = "An đặt bức thư lên bàn."
    body["screenplay"]["scenes"][0]["blocks"] = [block(text=original_action)]
    saved = client.put(path, json=body)
    assert saved.status_code == 200, saved.text
    reopened = client.get(path)
    assert reopened.status_code == 200, reopened.text
    assert reopened.json() == saved.json()

    from app.application.screenplay_image_source import (
        capture_screenplay_image_source,
        screenplay_image_source_matches,
    )

    stored = ProjectResponse.model_validate_json(reopened.content)
    scene_id = body["screenplay"]["scenes"][0]["id"]
    source = capture_screenplay_image_source(stored, stored.revision, scene_id)
    original_source = source.model_dump()
    assert source.source_screenplay == stored.screenplay
    assert source.source_screenplay.scenes[0].blocks[0].text == original_action
    assert source.source_revision == stored.revision and source.target_scene_id == scene_id
    assert screenplay_image_source_matches(source, stored.screenplay)

    updated_body = edit(reopened.json())
    updated_action = "An cất bức thư vào ngăn kéo."
    updated_body["screenplay"]["scenes"][0]["blocks"][0]["text"] = updated_action
    updated = client.put(path, json=updated_body)
    assert updated.status_code == 200, updated.text
    latest = client.get(path)
    assert latest.status_code == 200, latest.text
    assert latest.json() == updated.json()
    latest_screenplay = ProjectResponse.model_validate_json(latest.content).screenplay
    assert latest_screenplay is not None
    assert latest_screenplay.scenes[0].blocks[0].text == updated_action
    assert not screenplay_image_source_matches(source, latest_screenplay)
    assert source.model_dump() == original_source


def test_loopback_only_local_mode_and_cors_preflight(signed_in, monkeypatch):
    response = signed_in.options("/api/projects", headers={
        "Origin": "http://localhost:3000", "Access-Control-Request-Method": "GET",
        "Access-Control-Request-Headers": "authorization",
    })
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"
    monkeypatch.setenv("AUTH_MODE", "local")
    assert TestClient(create_app(), client=("192.0.2.5", 1234)).get("/api/projects").status_code == 403
    assert TestClient(create_app(), client=("127.0.0.1", 1234)).get("/api/projects").status_code == 200
    assert signed_in.get("/api/projects", headers={"X-Forwarded-For": "192.0.2.5"}).status_code == 403
    assert signed_in.post("/api/projects", headers={"Origin": "https://unknown.example"}).status_code == 403
