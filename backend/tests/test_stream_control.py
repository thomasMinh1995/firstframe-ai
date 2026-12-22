import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException
from starlette.datastructures import QueryParams
from test_authentication import bearer, signed_in  # noqa: F401
from test_projects import project_client  # noqa: F401
from test_screenplay_writing import writing  # noqa: F401
from test_stream_protocol import frames, inputs

from app.api.assistant_stream import assistant_stream
from app.api.routes import projects
from app.api.schemas.screenplays import SceneWritingRequest
from app.application.project_store import ProjectConflict


@pytest.fixture
def control(request, monkeypatch):
    client = request.getfixturevalue("signed_in")
    client.headers.update(bearer("alice"))
    p = client.post("/api/projects").json()
    ops = projects.get_project_store().stream_operations(p["id"], owner_uid="alice")
    rid = str(uuid4())
    url = f"/api/projects/{p['id']}/operations/{rid}"
    params = {"kind": "screenplay-reviews", "revision": p["revision"], "target": {}, "inputs": {"text": "PRIVATE"}}
    monkeypatch.setattr(client.app.state.ai_request_quota, "retry_after", lambda *_: pytest.fail("charged AI quota"))
    return client, p, ops, rid, url, params


def test_status_is_public_metadata_only_and_unsupported_worker_stays_running(control):
    client, p, ops, rid, url, params = control
    worker = ops.claim(rid, **params).worker
    ops.progress(rid, worker, 3)
    response = client.get(url)
    assert response.status_code == 200 and response.headers["cache-control"] == "no-store"
    assert response.json() == {
        "project_id": p["id"], "request_id": rid, "operation": params["kind"], "source_revision": p["revision"],
        "status": "running", "progress": 3, "result_id": None, "capabilities": [],
    }
    refused = client.post(url + "/cancel?supports_cancel=true", json={"worker": worker})
    assert refused.status_code == 409 and refused.json()["code"] == "stream_cancel_unsupported"
    assert ops.get(rid).status == "running"
    ops.finish(rid, worker, "completed", result_id="saved")
    late = client.post(url + "/cancel")
    assert late.json() == client.get(url).json() and late.json()["result_id"] == "saved"
    assert late.json()["status"] == "completed" and late.headers["cache-control"] == "no-store"


@pytest.mark.parametrize("method,suffix", [("GET", ""), ("POST", "/cancel")])
def test_unknown_cross_project_and_wrong_owner_do_not_disclose_or_change(control, method, suffix):
    client, p, ops, rid, url, params = control
    op = ops.claim(rid, **params, supports_cancel=True)
    other = client.post("/api/projects").json()["id"]
    for token, path, status in [("bob", url, 404), ("admin", url, 404), ("expired", url, 401),
                                ("alice", url.replace(p["id"], other), 404),
                                ("alice", url.replace(rid, str(uuid4())), 404)]:
        response = client.request(method, path + suffix, headers=bearer(token))
        assert response.status_code == status
        assert all(value not in response.text for value in (rid, op.worker, params["kind"], "PRIVATE"))
    assert ops.get(rid).status == "running"


def test_cancel_and_commit_share_one_winner(control):
    client, p, ops, rid, url, params = control
    worker = ops.claim(rid, **params, supports_cancel=True).worker
    gate = Barrier(2)

    def save():
        gate.wait(5)
        try:
            ops.finish(rid, worker, "completed", result_id="one", change=lambda doc: doc.update(title="Committed"))
        except ProjectConflict:
            return False
        return True

    with ThreadPoolExecutor(1) as pool:
        future = pool.submit(save)
        gate.wait(5)
        status = client.post(url + "/cancel").json()["status"]
        won = future.result(5)
    assert status == ("completed" if won else "cancel_requested")
    if not won:
        ops.finish(rid, worker, "cancelled")
    final = client.get(url).json()
    assert final["status"] == ("completed" if won else "cancelled")
    assert client.post(url + "/cancel").json() == final
    assert (projects.get_project_store().get(p["id"])["title"] == "Committed") is won


def test_disabled_assistant_does_not_advertise_or_accept_fake_cancel(request, monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_STREAM_CANCEL", "false")
    client, provider, project, _ = request.getfixturevalue("writing")
    stream, body, query = inputs(project)
    url = f"/api/projects/{project['id']}/operations/{body['request_id']}"
    observed = []

    def during_call():
        observed.append(client.get(url))
        observed.append(client.post(url + "/cancel"))

    provider.hook = during_call
    events = frames(client.post(stream, params=query + "&supports_cancel=true", json=body))
    assert events[0]["capabilities"] == [] and events[-1]["type"] == "result"
    assert [r.status_code for r in observed] == [200, 409] and len(provider.requests) == 1
    assert client.get(url).json()["status"] == "completed"


def test_rollback_applies_only_to_new_workers(control, monkeypatch):
    client, _, ops, rid, url, params = control
    first = ops.claim(rid, **params, supports_cancel=True)
    monkeypatch.setenv("FIRSTFRAME_STREAM_CANCEL", "false")
    assert ops.claim(rid, **params).supports_cancel
    assert client.post(url + "/cancel").json()["status"] == "cancel_requested"
    ops.finish(rid, first.worker, "cancelled")
    second = str(uuid4())
    assert not ops.claim(second, **params, supports_cancel=True).supports_cancel
    monkeypatch.setenv("FIRSTFRAME_STREAM_CANCEL", "true")
    assert not ops.claim(second, **params, supports_cancel=True).supports_cancel
    assert client.post(url.replace(rid, second) + "/cancel").status_code == 409


def test_legacy_table_does_not_gain_cancel_on_upgrade(control):
    client, p, ops, rid, url, params = control
    with ops.store._connect() as db:
        db.execute("""CREATE TABLE stream_operations (
            project_id TEXT, request_id TEXT, kind TEXT, source_revision INTEGER, fingerprint TEXT,
            status TEXT, worker TEXT, expires REAL, progress INTEGER DEFAULT 0, result_id TEXT, finished REAL,
            PRIMARY KEY (project_id,request_id))""")
        db.execute("INSERT INTO stream_operations VALUES (?,?,?,?,?,'running','hidden',NULL,4,NULL,NULL)",
                   (p["id"], rid, params["kind"], p["revision"], "old"))
    response = client.get(url)
    assert response.status_code == 200 and response.json()["capabilities"] == []
    assert response.json()["progress"] == 4 and "hidden" not in response.text
    assert client.post(url + "/cancel").status_code == 409
    assert ops.claim(str(uuid4()), **params, supports_cancel=True).supports_cancel


@pytest.mark.parametrize("disconnect", [False, True])
def test_v2_worker_acknowledges_only_after_cleanup(control, disconnect):
    client, p, ops, rid, url, params = control
    entered, proceed, cleaning, release = Event(), Event(), Event(), Event()
    request = SceneWritingRequest(revision=p["revision"], request_id=rid, target_scene_id=str(uuid4()))
    http = SimpleNamespace(state=SimpleNamespace(owner_uid="alice"),
                           query_params=QueryParams(stream_version="2", request_id=rid))
    workers = []

    def prepare(project_id, body, call):
        call.register(SimpleNamespace(id=rid, source_revision=body.revision, target_scene_id=body.target_scene_id,
                                      source_screenplay=SimpleNamespace(id=str(uuid4()))))
        workers.append(call.worker)

        def work():
            from app.application.stream_control import cancellation_point
            try:
                entered.set()
                assert proceed.wait(8)
                cancellation_point()
                raise AssertionError("missed cancellation")
            finally:
                cleaning.set()
                assert release.wait(8)
        return work

    async def exercise():
        response = await assistant_stream(http, p["id"], request, params["kind"], prepare, supports_cancel=True)
        stream = response.body_iterator
        meta = json.loads(await anext(stream))
        try:
            assert meta["capabilities"] == ["cancel"] and await asyncio.to_thread(entered.wait, 3)
            first = client.post(url + "/cancel").json()
            assert first["status"] == "cancel_requested" and client.post(url + "/cancel").json() == first
            if disconnect:
                close = asyncio.create_task(stream.aclose())
                await asyncio.sleep(0)
            proceed.set()
            assert await asyncio.to_thread(cleaning.wait, 3)
            assert client.get(url).json() == first
            with pytest.raises(ProjectConflict):
                ops.finish(rid, workers[0], "completed")
        finally:
            proceed.set()
            release.set()
        if disconnect:
            await asyncio.wait_for(close, 5)
        else:
            assert [json.loads(line) async for line in stream] == [
                {"type": "cancelled", "request_id": rid, "sequence": 1}]

    asyncio.run(exercise())
    final = client.get(url).json()
    assert final["status"] == "cancelled" and final["result_id"] is None
    assert final == client.post(url + "/cancel").json()
    with pytest.raises(ProjectConflict):
        ops.finish(rid, workers[0], "completed")


@pytest.mark.parametrize("cancel_first", [False, True])
def test_worker_obeys_commit_fence_even_after_last_stop_point(control, cancel_first):
    from app.application.stream_control import StreamCancelled, cancellation_point, run_cancellable

    client, _, ops, rid, url, params = control
    worker = ops.claim(rid, **params, supports_cancel=True).worker

    @projects.project_errors()
    def work():
        cancellation_point()
        if cancel_first:
            assert client.post(url + "/cancel").json()["status"] == "cancel_requested"
        ops.finish(rid, worker, "completed", result_id="saved")
        assert client.post(url + "/cancel").json()["status"] == "completed"
        return "result"

    if cancel_first:
        with pytest.raises(StreamCancelled):
            run_cancellable(ops, rid, worker, work)
    else:
        assert run_cancellable(ops, rid, worker, work) == "result"
    cancellation_point()  # The handler's context must be gone even on the exceptional path.
    outcome = client.get(url).json()
    assert outcome["status"] == ("cancelled" if cancel_first else "completed")
    assert outcome["result_id"] == (None if cancel_first else "saved")


@pytest.mark.parametrize("failure", [OSError, ProjectConflict])
def test_unconfirmed_cleanup_expires_without_false_ack(control, monkeypatch, failure):
    from app.application.stream_control import cancellation_point, run_cancellable

    client, _, ops, rid, url, params = control
    monkeypatch.setattr("app.application.stream_operations.now", lambda: 1000)
    worker = ops.claim(rid, **params, supports_cancel=True).worker

    def work():
        client.post(url + "/cancel")
        try:
            cancellation_point()
        finally:
            raise failure("cleanup failed")

    with pytest.raises(failure, match="cleanup failed"):
        run_cancellable(ops, rid, worker, work)
    assert client.get(url).json()["status"] == "cancel_requested"
    monkeypatch.setattr("app.application.stream_operations.now", lambda: 2000)
    assert client.post(url + "/cancel").json()["status"] == "interrupted"
    with pytest.raises(ProjectConflict):
        ops.finish(rid, worker, "cancelled")


@pytest.mark.parametrize("stop", [False, True])
def test_preparation_error_preserves_http_status_even_with_early_stop(control, stop):
    client, p, _, rid, url, params = control
    body = SceneWritingRequest(revision=p["revision"], request_id=rid, target_scene_id=str(uuid4()))
    http = SimpleNamespace(state=SimpleNamespace(owner_uid="alice"),
                           query_params=QueryParams(stream_version="2", request_id=rid))

    def prepare(project_id, request, call):
        call.register(SimpleNamespace(id=rid, source_revision=request.revision, target_scene_id=request.target_scene_id,
                                      source_screenplay=SimpleNamespace(id=str(uuid4()))))
        if stop:
            assert client.post(url + "/cancel").json()["status"] == "cancel_requested"
        raise HTTPException(409, "conflicting author change")

    with pytest.raises(HTTPException) as error:
        asyncio.run(assistant_stream(http, p["id"], body, params["kind"], prepare, supports_cancel=True))
    assert error.value.status_code == 409
    assert client.get(url).json()["status"] == ("cancelled" if stop else "failed")
