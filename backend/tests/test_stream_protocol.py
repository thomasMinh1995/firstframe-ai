import asyncio
import json
from threading import Event
from types import SimpleNamespace
from uuid import uuid4

import pytest
from test_authentication import bearer, signed_in  # noqa: F401
from test_projects import project_client  # noqa: F401
from test_screenplay_review import reviewing  # noqa: F401
from test_screenplay_writing import writing  # noqa: F401

from app.api.routes import projects
from app.application.intent_validation import CONFLICT, IntentConflict
from app.application.progress import report_progress


def inputs(p, kind="screenplay-proposals"):
    rid = str(uuid4())
    body = {"revision": p["revision"], "target_scene_id": p["screenplay"]["scenes"][0]["id"],
            "request_id": rid, "instructions": "Giữ kết mở."}
    return f"/api/projects/{p['id']}/{kind}/stream", body, f"stream_version=2&request_id={rid}"


def frames(response):
    assert response.status_code == 200
    return [json.loads(line) for line in response.iter_lines() if line]


@pytest.mark.parametrize("fixture,kind", [("writing", "screenplay-proposals"), ("reviewing", "screenplay-reviews")])
def test_bound_v2_and_replay(request, fixture, kind, monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_STREAM_CANCEL", "false")
    client, provider, p, _ = request.getfixturevalue(fixture)
    url, body, query = inputs(p, kind)
    response = client.post(url, params=query, json=body)
    events = frames(response)
    meta = events[0]
    assert meta["type"] == "meta" and meta["version"] == 2 and meta["capabilities"] == []
    assert meta["operation"] == kind and meta["project_id"] == p["id"]
    assert meta["source_revision"] == p["revision"] and meta["script_id"] == p["screenplay"]["id"]
    assert meta["scene_id"] == body["target_scene_id"]
    assert [event["sequence"] for event in events] == list(range(len(events)))
    assert all(event["request_id"] == body["request_id"] for event in events)
    assert len(events) > 2 and all(e["type"] == "progress" for e in events[1:-1])
    assert events[-1]["type"] == "result" and events[-1]["project"]["screenplay"] == p["screenplay"]
    assert response.headers["x-accel-buffering"] == "no" and "no-store" in response.headers["cache-control"]
    replay = frames(client.post(url, params=query, json=body))
    assert replay[0]["capabilities"] == []
    assert replay[-1]["project"] == events[-1]["project"]
    assert client.post(url, params=query, json={**body, "instructions": "Khác"}).status_code == 409
    assert len(provider.requests) == 1


def test_meta_before_provider_finishes_and_duplicate_never_starts(request):
    client, provider, p, _ = request.getfixturevalue("writing")
    url, body, query = inputs(p)
    entered, release = Event(), Event()

    def hold():
        entered.set()
        assert release.wait(8)

    provider.hook = hold

    async def exercise():
        sent = asyncio.Queue()
        disconnect = asyncio.Event()
        disconnected = asyncio.Event()
        scope = {"type": "http", "method": "POST", "path": url, "query_string": query.encode(),
                 "headers": [(b"content-type", b"application/json")], "client": ("testclient", 80)}

        async def receive():
            if not scope.get("read"):
                scope["read"] = True
                return {"type": "http.request", "body": json.dumps(body).encode()}
            await disconnect.wait()
            disconnected.set()
            return {"type": "http.disconnect"}

        task = asyncio.create_task(client.app(scope, receive, sent.put))
        try:
            assert (await asyncio.wait_for(sent.get(), 3))["status"] == 200
            first = json.loads((await asyncio.wait_for(sent.get(), 3))["body"])
            assert first["type"] == "meta"
            assert await asyncio.to_thread(entered.wait, 3)
            assert client.post(url, params=query, json=body).status_code == 409
            disconnect.set()
            await asyncio.wait_for(disconnected.wait(), 2)
        finally:
            release.set()
            await asyncio.wait_for(task, 5)

    asyncio.run(exercise())
    saved = client.get(f"/api/projects/{p['id']}").json()
    item, = saved["screenplay_proposals"]
    assert item["status"] == "ready" and item["id"] == body["request_id"]
    ops = projects.get_project_store().stream_operations(p["id"], owner_uid=None)
    assert ops.get(item["id"]).status == "completed" and len(provider.requests) == 1


@pytest.mark.parametrize("intent", [False, True])
def test_before_headers_and_private_error_after_headers(request, intent):
    client, provider, p, _ = request.getfixturevalue("writing")
    url, body, query = inputs(p)
    assert client.post(url, params=query, json={**body, "request_id": str(uuid4())}).status_code == 422
    assert client.post(url, params=query, json={**body, "revision": 0}).status_code == 409
    assert not provider.requests
    provider.error = (IntentConflict("screenplay_generation", "action", 1, reason="PRIVATE-INPUT")
                      if intent else RuntimeError("PRIVATE-INPUT"))
    response = client.post(url, params=query, json=body)
    events = frames(response)
    assert events[0]["type"] == "meta" and events[-1]["type"] == "error"
    assert events[-1]["code"] == (CONFLICT if intent else "request_failed") and "PRIVATE-INPUT" not in response.text
    if intent:
        saved, = client.get(f"/api/projects/{p['id']}").json()["screenplay_proposals"]
        assert saved["error_params"] == events[-1]["params"] == provider.error.params
    ops = projects.get_project_store().stream_operations(p["id"], owner_uid=None)
    assert ops.get(body["request_id"]).status == "failed"
    assert client.post(url, params=query, json=body).status_code == 409
    assert len(provider.requests) == 1


@pytest.mark.parametrize("disabled", [False, True])
def test_v1_and_rollback(request, monkeypatch, disabled):
    client, provider, p, _ = request.getfixturevalue("writing")
    url, body, query = inputs(p)
    if disabled:
        monkeypatch.setenv("FIRSTFRAME_ASSISTANT_STREAM_V2", "false")
    events = frames(client.post(url, params=query if disabled else "", json=body))
    assert events[-1]["type"] == "result" and len(provider.requests) == 1
    assert all(e["type"] != "meta" and "sequence" not in e for e in events)


def test_slow_reader_keeps_latest_progress_and_exactly_one_terminal():
    done = Event()

    def burst():
        for count in range(2000):
            report_progress(str(count), "completed")
        done.set()
        return SimpleNamespace(model_dump=lambda **kw: {})

    async def slow_reader():
        call = SimpleNamespace(meta={"type": "meta", "sequence": 0},
                               request=SimpleNamespace(request_id="r"), progress=lambda event: None)
        response = projects.project_stream(burst, protocol=call)
        assert await asyncio.to_thread(done.wait, 3)
        return [json.loads(line) async for line in response.body_iterator]

    events = asyncio.run(slow_reader())
    assert len(events) <= 34
    assert [event["sequence"] for event in events] == list(range(len(events)))
    assert events[-2]["stage"] == "1999" and events[-1]["type"] == "result"


def test_late_review_keeps_author_edit_and_updates_only_its_snapshot(request):
    client, provider, p, _ = request.getfixturevalue("reviewing")
    url, body, query = inputs(p, "screenplay-reviews")
    store = projects.get_project_store()
    provider.hook = lambda: store.update(p["id"], lambda doc: doc.update(title="Bản mới"))
    final = frames(client.post(url, params=query, json=body))[-1]["project"]
    assert final == client.get(f"/api/projects/{p['id']}").json()
    assert final["title"] == "Bản mới"
    item, = final["screenplay_reviews"]
    assert item["source_revision"] == p["revision"] and item["status"] == "ready"
    op = store.stream_operations(p["id"], owner_uid=None).get(body["request_id"])
    assert op.status == "completed" and op.result_id == item["id"]


def test_authentication_precedes_registration(request):
    _, provider, p, _ = request.getfixturevalue("writing")
    projects.get_project_store().assign_legacy_owner(p["id"], "alice")
    client = request.getfixturevalue("signed_in")
    url, body, query = inputs(p)
    for token, expected in [("expired", 401), ("bob", 404)]:
        response = client.post(url, params=query, json=body, headers=bearer(token))
        assert response.status_code == expected and body["request_id"] not in response.text
    assert not provider.requests
    events = frames(client.post(url, params=query, json=body, headers=bearer("alice")))
    assert events[-1]["type"] == "result" and len(provider.requests) == 1


def test_writer_claim_rolls_back_with_checkpoint(request, monkeypatch):
    from app.application.project_store import ProjectConflict, ProjectNotFound
    from app.application.stream_operations import StreamOperations

    client, provider, p, _ = request.getfixturevalue("writing")
    url, body, query = inputs(p)
    ops = projects.get_project_store().stream_operations(p["id"], owner_uid=None)
    save = StreamOperations._save
    attempted = []

    def conflict(self, db, request_id, change):
        saved = save(self, db, request_id, change)
        attempted.append(saved["screenplay_proposals"][-1]["id"])
        raise ProjectConflict

    with monkeypatch.context() as patch:
        patch.setattr(StreamOperations, "_save", conflict)
        assert client.post(url, params=query, json=body).status_code == 409
    assert attempted == [body["request_id"]] and not provider.requests
    assert client.get(f"/api/projects/{p['id']}").json() == p
    with pytest.raises(ProjectNotFound):
        ops.get(body["request_id"])


def test_writer_reports_committed_checkpoint_once(request):
    client, provider, p, _ = request.getfixturevalue("writing")
    url, body, query = inputs(p)
    events = frames(client.post(url, params=query, json=body))
    assert events[1] == {"type": "progress", "stage": "screenplay_checkpoint", "status": "completed",
                         "request_id": body["request_id"], "sequence": 1}
    assert events[-1]["type"] == "result"
    replay = frames(client.post(url, params=query, json=body))
    assert [event["type"] for event in replay] == ["meta", "result"]
    assert len(provider.requests) == 1
