import json
import re
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from test_generate_workflow import FakeProvider
from test_projects import payload
from test_scene_outline import update
from test_scene_sketches import FakeImageProvider, generate
from test_screenplay_selection import select
from test_screenplays import block, edit, prepare, start

from app.api.routes import projects, scene_sketches
from app.api.schemas.projects import ProjectResponse
from app.application import workflow
from app.application.ai_provider import ProviderTimeoutError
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


def test_signed_in_ai_requests_share_a_per_user_quota(signed_in, monkeypatch):
    monkeypatch.setenv("AI_REQUESTS_PER_MINUTE", "2")
    provider = FakeProvider()
    monkeypatch.setattr(workflow, "create_provider", lambda: provider)
    client = TestClient(create_app())
    alice, bob = bearer("alice"), bearer("bob")
    idea = {"idea": "A writer waits by the window."}
    project = client.post("/api/projects", headers=alice).json()
    url = f"/api/projects/{project['id']}"
    saved = client.put(url, headers=alice, json={**payload(project), **idea})
    assert saved.status_code == 200, saved.text

    assert client.post("/api/generate", headers=alice, json=idea).status_code == 200
    stream = client.post(
        f"{url}/analyze/stream", headers=alice, json={"revision": saved.json()["revision"]},
    )
    assert stream.status_code == 200
    finished = json.loads(stream.text.splitlines()[-1])
    assert finished["type"] == "result", finished
    calls = len(provider.requests)

    allowed_origin = {"Origin": "http://localhost:3000"}
    blocked = client.post("/api/generate", headers={**alice, **allowed_origin}, json=idea)
    assert blocked.status_code == 429
    assert 1 <= int(blocked.headers["Retry-After"]) <= 60
    assert "Retry-After" in blocked.headers["Access-Control-Expose-Headers"]
    assert len(provider.requests) == calls
    assert client.get(url, headers=alice).status_code == 200
    assert client.put(url, headers=alice, json=payload(finished["project"])).status_code == 200
    assert client.post("/api/generate", headers=bob, json=idea).status_code == 200


@pytest.mark.parametrize("streamed", [False, True], ids=["sync", "stream"])
def test_plan_proposal_respects_quota_without_adopting(signed_in, monkeypatch, streamed):
    monkeypatch.setenv("AI_REQUESTS_PER_MINUTE", "2")
    client = TestClient(create_app())
    alice = bearer("alice")
    project = client.post("/api/projects", headers=alice).json()
    url = f"/api/projects/{project['id']}"
    saved = client.put(url, headers=alice, json={
        **payload(project), "idea": "A writer waits by the window.", "response_language": "en",
    })
    assert saved.status_code == 200, saved.text
    analyzed = client.post(f"{url}/analyze", headers=alice, json={"revision": saved.json()["revision"]})
    assert analyzed.status_code == 200, analyzed.text

    path = f"{url}/plan" + ("/stream" if streamed else "")
    params = {"proposal_only": "true"}
    response = client.post(path, headers=alice, params=params, json={"revision": analyzed.json()["revision"]})
    assert response.status_code == 200, response.text
    if streamed:
        finished = json.loads(response.text.splitlines()[-1])
        assert finished["type"] == "result", finished
        proposal = finished["project"]
    else:
        proposal = response.json()
    assert proposal["draft"] is None
    assert len(proposal["plan_generations"]) == 1
    assert proposal["plan_generations"][0]["applied_revision"] is None

    blocked = client.post(path, headers=alice, params=params, json={"revision": proposal["revision"]})
    assert blocked.status_code == 429
    assert 1 <= int(blocked.headers["Retry-After"]) <= 60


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
        response = client.get(path + suffix, headers={"Origin": "http://localhost:3000"})
        assert response.status_code == 200 and response.headers["content-type"] == content_type
        if content_type == "application/pdf":
            assert "Content-Disposition" in response.headers["Access-Control-Expose-Headers"]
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


@pytest.fixture
def screenplay_sketch_request(signed_in, monkeypatch):
    client = signed_in
    client.headers.update(bearer("alice"))
    outline = prepare(client)
    url = f"/api/projects/{outline['id']}"
    scenes = outline["scene_outline"]["scenes"]
    scenes[0].update(action="An bóc thư.", location="Ga cũ", staging_choices={"blocking": "Xé phong bì."})
    outlined = client.put(url, json=update(outline, scenes))
    assert outlined.status_code == 200, outlined.text
    started = start(client, outlined.json())
    assert started.status_code == 200, started.text
    body = edit(started.json())
    first, second = body["screenplay"]["scenes"]
    first.update(heading="NỘI. CĂN NHÀ — CHIỀU", blocks=[block(text="An để thư nguyên niêm phong.")])
    second["blocks"] = [block(text="Bình bước vào ngõ.")]
    saved = client.put(url, json=body)
    assert saved.status_code == 200, saved.text
    provider = FakeImageProvider()
    monkeypatch.setattr(scene_sketches, "get_image_provider", lambda: provider)
    request = {"revision": saved.json()["revision"], "request_id": str(uuid4()), "scene_id": first["id"],
               "instructions": "Cận cảnh bàn tay."}
    return client, url, saved.json(), request, provider


def sketch_events(response):
    assert response.status_code == 200, response.text
    assert response.headers["content-type"].startswith("application/x-ndjson")
    return [json.loads(line) for line in response.text.splitlines() if line.strip()]


def test_owner_streams_sketch_with_saved_screenplay_source(screenplay_sketch_request):
    client, url, saved, body, provider = screenplay_sketch_request
    path = url + "/screenplay-sketches"

    def check_checkpoint():
        entry, = client.get(url).json()["screenplay_sketches"]
        assert entry["status"] == "pending"
        assert entry["source"] == {"source_revision": saved["revision"], "target_scene_id": body["scene_id"],
                                   "source_screenplay": saved["screenplay"]}

    provider.hook = check_checkpoint
    events = sketch_events(client.post(path + "/stream", json=body))
    assert [event["stage"] for event in events[:-1] if event["status"] == "completed"] == [
        "sketch_checkpoint", "sketch_generation", "sketch_validation", "sketch_save",
    ]
    assert events[-1]["type"] == "result", events[-1]
    latest = events[-1]["project"]
    assert latest == client.get(url).json()
    entry, = latest["screenplay_sketches"]
    prompt, = provider.requests
    assert entry["prompt"] == prompt and entry["status"] == "ready"
    for text in ("NỘI. CĂN NHÀ — CHIỀU", "An để thư nguyên niêm phong.", "Only one apartment", body["instructions"]):
        assert text in prompt
    for text in ("An bóc thư.", "Ga cũ", "Xé phong bì.", "Bình bước vào ngõ."):
        assert text not in prompt
    assert latest["applicable_screenplay_sketch_ids"] == [entry["id"]]
    assert latest["selected_screenplay_sketches"] == {}
    png_path = f"{path}/{entry['id']}/image"
    image = client.get(png_path)
    assert image.status_code == 200 and image.headers["content-type"] == "image/png"
    assert image.headers["cache-control"] == "no-store"
    assert client.get(png_path, headers=bearer("bob")).status_code == 404
    assert client.post(path + "/stream", headers=bearer("bob"), json=body).status_code == 404
    assert len(provider.requests) == 1


def test_screenplay_sketch_conflict_timeout_and_replay(screenplay_sketch_request):
    client, url, saved, body, provider = screenplay_sketch_request
    path = url + "/screenplay-sketches/stream"
    assert client.post(path, json={**body, "source": saved["screenplay"]}).status_code == 422
    for invalid in ({"revision": body["revision"] - 1}, {"scene_id": saved["scene_outline"]["scenes"][0]["id"]}):
        assert sketch_events(client.post(path, json={**body, **invalid}))[-1]["type"] == "error"
    assert not provider.requests and not client.get(url).json()["screenplay_sketches"]

    provider.error = ProviderTimeoutError("Synthetic timeout")
    failure = sketch_events(client.post(path, json=body))[-1]
    assert failure["code"] == "sketch_timeout"
    assert "180" in failure["detail"]
    latest = client.get(url).json()
    entry, = latest["screenplay_sketches"]
    assert entry["status"] == "failed" and entry["asset_id"] is None
    assert latest["screenplay"] == saved["screenplay"]
    assert sketch_events(client.post(path, json=body))[-1]["project"] == latest
    for change in ({"instructions": "Khác"}, {"scene_id": str(uuid4())}, {"revision": latest["revision"]}):
        assert sketch_events(client.post(path, json={**body, **change}))[-1]["type"] == "error"
    assert len(provider.requests) == 1


@pytest.mark.parametrize("discard", [False, True])
def test_late_screenplay_sketch_preserves_author_edits_and_selection(screenplay_sketch_request, discard):
    client, url, saved, body, provider = screenplay_sketch_request
    path = url + "/screenplay-sketches"
    first = sketch_events(client.post(path + "/stream", json=body))[-1]["project"]
    kept = client.post(f"{path}/{body['request_id']}/keep", json={"revision": first["revision"]})
    assert kept.status_code == 200, kept.text
    selected = {body["scene_id"]: body["request_id"]}
    assert kept.json()["selected_screenplay_sketches"] == selected
    second = {**body, "revision": kept.json()["revision"], "request_id": str(uuid4())}
    second_path = f"{path}/{second['request_id']}"

    def write_during_generation():
        pending = client.get(url).json()
        extra = {**second, "revision": pending["revision"], "request_id": str(uuid4())}
        assert sketch_events(client.post(path + "/stream", json=extra))[-1]["type"] == "error"
        changes = edit(pending)
        changes["screenplay"]["scenes"][0]["blocks"][0]["text"] = "An đặt phong bì xuống."
        updated = client.put(url, json=changes)
        assert updated.status_code == 200, updated.text
        if discard:
            dropped = client.post(f"{second_path}/discard", json={"revision": updated.json()["revision"]})
            assert dropped.status_code == 200, dropped.text

    provider.hook = write_during_generation
    latest = sketch_events(client.post(path + "/stream", json=second))[-1]["project"]
    entry = latest["screenplay_sketches"][-1]
    assert entry["source"]["source_screenplay"] == saved["screenplay"]
    assert latest["screenplay"]["scenes"][0]["blocks"][0]["text"] == "An đặt phong bì xuống."
    assert entry["status"] == ("discarded" if discard else "ready")
    assert latest["applicable_screenplay_sketch_ids"] == []
    assert client.get(f"{second_path}/image").status_code == (404 if discard else 200)
    assert client.post(f"{second_path}/keep", json={"revision": latest["revision"]}).status_code == 409
    assert client.get(url).json()["selected_screenplay_sketches"] == selected
    assert len(provider.requests) == 2


def test_illustrated_screenplay_selection_freezes_owned_snapshot(screenplay_sketch_request):
    client, url, project, body, _ = screenplay_sketch_request
    sketches = url + "/screenplay-sketches"
    previews = url + "/screenplay-illustrations?source_version_id="
    selections = url + "/screenplay-selections"
    scene, image_a = body["scene_id"], body["request_id"]

    def generate_sketch(project, image_id):
        event = sketch_events(client.post(sketches + "/stream", json={
            **body, "revision": project["revision"], "request_id": image_id,
        }))[-1]
        assert event["type"] == "result", event
        return event["project"]

    def decide(project, image_id, action="keep"):
        response = client.post(f"{sketches}/{image_id}/{action}", json={"revision": project["revision"]})
        assert response.status_code == 200, response.text
        return response.json()

    m2_response, _ = generate(client, project)
    m2 = m2_response.json()
    m2_id = m2["scene_sketches"][-1]["id"]
    project = client.post(f"{url}/scene-sketches/{m2_id}/keep", json={"revision": m2["revision"]}).json()
    project = generate_sketch(generate_sketch(project, image_a), str(uuid4()))
    project = decide(project, image_a)
    preview = client.get(previews + "current")
    assert preview.status_code == 200, preview.text
    assert preview.json() == {"revision": project["revision"], "source_version_id": "current",
                              "screenplay_sketch_ids": {scene: image_a}}
    assert client.get(previews + "current", headers=bearer("bob")).status_code == 404
    assert client.get(previews + str(uuid4())).status_code == 404
    png = f"{sketches}/{image_a}/image"
    assert client.get(png).headers["content-type"] == "image/png"
    assert client.get(png, headers=bearer("bob")).status_code == 404
    choice = {"revision": project["revision"], "request_id": str(uuid4()), "source_version_id": "current"}
    assert client.post(selections, json={**choice, "screenplay_sketch_ids": {scene: m2_id}}).status_code == 422
    chosen = client.post(selections, json=choice)
    assert chosen.status_code == 200, chosen.text
    frozen = chosen.json()["screenplay_handoff"]
    assert frozen["screenplay_sketch_ids"] == {scene: image_a}

    edited = edit(chosen.json())
    edited["screenplay"]["scenes"][1]["blocks"] = [dict(block("dialogue", "Mở thư đi."), speaker="BÌNH")]
    project = client.put(url, json=edited).json()
    history = project["screenplay_versions"][-1]["id"]
    assert client.get(previews + "current").json()["screenplay_sketch_ids"] == {}
    assert client.get(previews + history).json()["screenplay_sketch_ids"] == {scene: image_a}
    assert client.post(selections, json={**choice, "request_id": str(uuid4())}).status_code == 409

    def restore(project, version_id):
        response = client.post(f"{url}/screenplay-versions/{version_id}/restore", json={"revision": project["revision"]})
        assert response.status_code == 200, response.text
        return response.json()

    project = restore(project, history)
    assert project["screenplay"]["version"] > frozen["screenplay"]["version"]
    assert client.get(previews + "current").json()["screenplay_sketch_ids"] == {scene: image_a}
    project = restore(project, project["screenplay_versions"][-1]["id"])
    image_b = str(uuid4())
    project = decide(generate_sketch(project, image_b), image_b)
    assert client.get(previews + "current").json()["screenplay_sketch_ids"] == {scene: image_b}
    assert client.get(previews + history).json()["screenplay_sketch_ids"] == {}
    assert client.post(selections, json=choice).json()["screenplay_handoff"] == frozen
    assert decide(project, image_a, "discard")["screenplay_handoff"] == frozen
    assert client.get(png).status_code == 404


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
