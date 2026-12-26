import asyncio
import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from test_authentication import bearer, signed_in  # noqa: F401
from test_projects import project_client  # noqa: F401
from test_screenplay_writing import writing  # noqa: F401
from test_stream_control import control  # noqa: F401
from test_stream_protocol import frames, inputs

from app.api.assistant_stream import AssistantCall
from app.api.routes import projects, screenplays, stream_control
from app.api.schemas.screenplays import SceneWritingRequest
from app.application.project_store import ProjectConflict
from app.main import create_app


def test_restart_after_save_without_terminal(request, monkeypatch):
    client, provider, p, _ = request.getfixturevalue("writing")
    url, body, query = inputs(p)
    rid = body["request_id"]
    path = f"/api/projects/{p['id']}/operations/{rid}"
    assert client.get(path + "?snapshot=true").status_code == 404
    assert client.post(url, params=query, json=body).status_code == 200  # ignore response
    db = projects.get_project_store()
    saved = db.get(p["id"])["revision"]
    db.update(p["id"], lambda raw: raw.update(title="Other tab"))
    again = TestClient(create_app())
    state = again.get(path + "?snapshot=true").json()
    assert state["saved_revision"] == saved
    assert state["project_revision"] == saved + 1
    assert state["result_id"] == rid and state["reason"] == "completed"
    assert state["scene_id"] == body["target_scene_id"] and state["scope"] == "scene"
    assert state["script_id"] == p["screenplay"]["id"]
    assert again.get(path + "/events").status_code == 404
    monkeypatch.setenv("FIRSTFRAME_STREAM_RECOVERY", "true")
    meta, last = frames(again.get(path + "/events"))
    assert meta["scene_id"] == state["scene_id"] and meta["sequence"] == 0
    assert last == dict(state, type="operation_state", sequence=1)
    assert len(provider.requests) == 1
    assert db.get(p["id"])["revision"] == saved + 1


def test_expired_worker_cannot_clobber_checkpoint(request, monkeypatch):
    client, p, ops, rid, url, params = request.getfixturevalue("control")
    monkeypatch.setattr("app.application.stream_operations.now", lambda: 100)
    worker = ops.claim(rid, **{**params, "kind": "plan"}).worker
    p["plan_generations"] = [{"id": "g", "source_revision": p["revision"], "critic_status": "pending"}]
    saved = ops.save_story(rid, worker, p, checkpoint=True)
    assert client.get(url + "?snapshot=true").json()["saved_revision"] == saved["revision"]
    monkeypatch.setattr("app.application.stream_operations.now", lambda: 800)
    state = client.get(url + "?snapshot=true").json()
    assert (state["status"], state["reason"], state["result_id"]) == ("interrupted", "lease_expired", "g")
    assert ops.store.get(p["id"]) == saved
    with pytest.raises(ProjectConflict):
        ops.save_story(rid, worker, saved, checkpoint=False)
    assert client.get(url).json()["status"] == "interrupted"
    assert ops.store.get(p["id"])["plan_generations"][0]["critic_status"] == "failed"


def test_cancel_and_permissions(request, monkeypatch):
    client, _p, ops, rid, url, params = request.getfixturevalue("control")
    worker = ops.claim(rid, **params, supports_cancel=True).worker
    client.post(url + "/cancel")
    assert client.get(url + "?snapshot=true").json()["status"] == "cancel_requested"
    ops.finish(rid, worker, "cancelled")
    monkeypatch.setenv("FIRSTFRAME_STREAM_RECOVERY", "true")
    for suffix in ("?snapshot=true", "/events"):
        for user, code in (("bob", 404), ("expired", 401)):
            assert client.get(url + suffix, headers=bearer(user)).status_code == code
    response = client.get(url + "/events")
    assert "PRIVATE" not in response.text and worker not in response.text
    assert frames(response)[-1]["reason"] == "cancelled"


def test_change_between_headers_and_subscription(request, monkeypatch):
    _, p, ops, rid, _, params = request.getfixturevalue("control")
    worker = ops.claim(rid, **params).worker
    monkeypatch.setenv("FIRSTFRAME_STREAM_RECOVERY", "true")
    http = SimpleNamespace(state=SimpleNamespace(owner_uid="alice"), headers={"authorization": "Bearer alice"})

    async def collect():
        response = await stream_control.operation_events(p["id"], rid, http)
        ops.finish(rid, worker, "failed")
        return [json.loads(line) async for line in response.body_iterator]

    events = asyncio.run(asyncio.wait_for(collect(), 3))
    assert [e["type"] for e in events] == ["meta", "operation_state"]
    assert events[-1]["reason"] == "failed"


def test_revoke_during_follow_and_resume_after_cancel(request, monkeypatch):
    _, p, ops, rid, _, params = request.getfixturevalue("control")
    worker = ops.claim(rid, **params, supports_cancel=True).worker
    monkeypatch.setenv("FIRSTFRAME_STREAM_RECOVERY", "true")
    monkeypatch.setattr(stream_control, "POLL_SECONDS", 0)
    http = SimpleNamespace(state=SimpleNamespace(owner_uid="alice"), headers={"authorization": "Bearer alice"})

    async def follow():
        response = await stream_control.operation_events(p["id"], rid, http)
        lines = response.body_iterator
        assert json.loads(await anext(lines))["type"] == "meta"
        assert json.loads(await anext(lines))["status"] == "running"
        ops.progress(rid, worker, 5)
        assert json.loads(await anext(lines))["progress"] == 5
        http.headers["authorization"] = "Bearer revoked"
        ops.request_cancel(rid)
        with pytest.raises(StopAsyncIteration):
            await anext(lines)
        ops.finish(rid, worker, "cancelled")
        http.headers["authorization"] = "Bearer alice"
        again = await stream_control.operation_events(p["id"], rid, http)
        assert [json.loads(line)["sequence"] async for line in again.body_iterator] == [0, 1]

    asyncio.run(asyncio.wait_for(follow(), 3))


def test_retired_details_and_legacy_schema(request, monkeypatch):
    client, _, ops, rid, url, params = request.getfixturevalue("control")
    monkeypatch.setattr("app.application.stream_operations.now", lambda: 1)
    params["target"] = {"scene_id": "s", "script_id": "k", "instructions": "PRIVATE"}
    worker = ops.claim(rid, **params).worker
    ops.progress(rid, worker, 2)
    ops.finish(rid, worker, "completed", result_id=rid, change=lambda raw: raw.update(title="Saved"))
    monkeypatch.setattr("app.application.stream_operations.now", lambda: 9 * 86400)
    for clean in (False, True):
        if clean:
            ops.get(rid)
        state = client.get(url + "?snapshot=true").json()
        assert state["reason"] == "expired" and state["progress"] == 0
        assert state["result_id"] is state["scene_id"] is state["saved_revision"] is None
    with ops.store._connect() as db:
        for column in ("source_keys", "saved_revision"):
            db.execute("ALTER TABLE stream_operations DROP COLUMN " + column)
    assert ops.snapshot(rid)["reason"] == "expired"
    assert ops.claim(rid, **params).worker is None


def test_pending_is_fenced_and_discard_is_explicit(request, monkeypatch):
    client, provider, p, _ = request.getfixturevalue("writing")
    _, body, _ = inputs(p)
    root = f"/api/projects/{p['id']}"
    rid = body["request_id"]
    ops = projects.get_project_store().stream_operations(p["id"], owner_uid=None)
    call = AssistantCall(ops, "screenplay-proposals", SceneWritingRequest(**body))
    monkeypatch.setattr("app.application.stream_operations.now", lambda: 1)
    screenplays._prepare_writing(p["id"], call.request, call)  # process dies before returning meta
    saved = ops.store.get(p["id"])
    assert saved["screenplay_proposals"][0]["status"] == "pending"
    monkeypatch.setattr("app.application.stream_operations.now", lambda: 1000)
    with pytest.raises(ProjectConflict):
        ops.save_assistant(rid, call.worker, lambda raw: raw.update(title="Late"), "completed")
    state = client.get(root + f"/operations/{rid}?snapshot=true").json()
    assert state["saved_revision"] == saved["revision"] and state["status"] == "interrupted"
    assert ops.store.get(p["id"]) == saved
    discard = root + f"/screenplay-proposals/{rid}/discard"
    assert client.post(discard, json={"revision": p["revision"]}).status_code == 409
    result = client.post(discard, json={"revision": saved["revision"]}).json()
    assert result["screenplay_proposals"][0]["status"] == "discarded"
    assert result["screenplay"] == p["screenplay"] and not provider.requests


@pytest.mark.parametrize("after_meta", [False, True])
def test_access_change_while_sending_headers(request, monkeypatch, after_meta):
    _, p, ops, rid, _, params = request.getfixturevalue("control")
    ops.claim(rid, **params)
    monkeypatch.setenv("FIRSTFRAME_STREAM_RECOVERY", "true")
    http = SimpleNamespace(state=SimpleNamespace(owner_uid="alice"), headers={"authorization": "Bearer alice"})

    async def exercise():
        response = await stream_control.operation_events(p["id"], rid, http)
        lines = response.body_iterator
        if after_meta:
            assert json.loads(await anext(lines))["type"] == "meta"
        with ops.store._connect() as db:
            db.execute("UPDATE projects SET owner_uid='bob' WHERE id=?", (p["id"],))
        with pytest.raises(StopAsyncIteration):
            await anext(lines)

    asyncio.run(exercise())
