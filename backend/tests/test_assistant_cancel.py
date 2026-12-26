import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from test_gemini_scene_review import Reader
from test_lf01_story_plan_tracing import Span
from test_projects import project_client  # noqa: F401
from test_screenplay_review import reviewing  # noqa: F401
from test_screenplay_writing import writing  # noqa: F401
from test_screenplays import block, edit
from test_stream_protocol import frames, inputs

from app.api.routes import projects, screenplay_reviews
from app.application import workflow_tracing
from app.application.dataset import get_dataset_store
from app.application.project_store import ProjectStore
from app.application.stream_operations import StreamOperations

WRITE, REVIEW = "screenplay-proposals", "screenplay-reviews"


def paths(p, kind=WRITE):
    url, body, query = inputs(p, kind)
    root = f"/api/projects/{p['id']}"
    return root, root + "/operations/" + body["request_id"], url, body, query


def check_stopped(client, endpoint, response, p, kind):
    events = frames(response)
    assert events[0]["capabilities"] == ["cancel"]
    assert [e["type"] for e in events[1:] if e["type"] != "progress"] == ["cancelled"]
    assert not any(e.get("status") == "failed" for e in events)
    assert [e["sequence"] for e in events] == list(range(len(events)))
    assert all(e["request_id"] == events[0]["request_id"] for e in events)
    status = client.get(endpoint).json()
    assert status["status"] == "cancelled" and status["result_id"] is None
    saved = client.get(f"/api/projects/{p['id']}").json()
    item, = saved[kind.replace("-", "_")]
    assert item["id"] == status["request_id"] and item["status"] == "discarded"
    assert not item.get("scene") and not item.get("notes") and not item.get("error")
    assert saved["screenplay"] == p["screenplay"]
    return saved


@pytest.mark.parametrize("fixture,kind", [("writing", WRITE), ("reviewing", REVIEW)])
@pytest.mark.parametrize("point", ["before_call", "before_commit", "after_commit"])
def test_cancel_at_save_boundaries_and_start_next(request, monkeypatch, fixture, kind, point):
    client, provider, p, _ = request.getfixturevalue(fixture)
    root, endpoint, url, body, query = paths(p, kind)
    original = StreamOperations.save_assistant
    seen = []

    def save(self, rid, worker, change, status):
        if rid == body["request_id"] and status == "completed" and point == "before_commit":
            seen.append(client.post(endpoint + "/cancel").json())
        result = original(self, rid, worker, change, status)
        stop = (status is None and point == "before_call") or (status == "completed" and point == "after_commit")
        if rid == body["request_id"] and stop:
            seen.append(client.post(endpoint + "/cancel").json())
        return result

    monkeypatch.setattr(StreamOperations, "save_assistant", save)
    response = client.post(url, params=query, json=body)
    assert len(seen) == 1
    assert frames(response)[0]["capabilities"] == ["cancel"]
    if point == "after_commit":
        assert seen[0]["status"] == "completed"
        final = frames(response)[-1]
        assert final["type"] == "result" and final["project"] == client.get(root).json()
        assert len(provider.requests) == 1
        return
    assert seen[0]["status"] == "cancel_requested"
    saved = check_stopped(client, endpoint, response, p, kind)
    assert len(provider.requests) == (0 if point == "before_call" else 1)
    assert client.post(url, params=query, json=body).status_code == 409
    url, body, query = inputs(saved, kind)
    assert frames(client.post(url, params=query, json=body))[-1]["type"] == "result"
    assert len(provider.requests) == (1 if point == "before_call" else 2)


@pytest.mark.parametrize("failure", [False, True])
def test_two_tabs_stop_during_sync_call_with_one_trace_and_preserved_edit(request, monkeypatch, failure):
    client, provider, p, _ = request.getfixturevalue("writing")
    second = TestClient(client.app)
    root, endpoint, url, body, query = paths(p)
    sink = Span()
    monkeypatch.setattr(workflow_tracing, "workflow_client", lambda: sink)
    monkeypatch.setattr(workflow_tracing, "workflow_enabled", lambda: True)
    action = workflow_tracing.action
    monkeypatch.setattr("app.api.routes.screenplays.action", lambda name, trace, **kw: action(name, "a"*32, **kw))
    entered, release = Event(), Event()
    provider.hook = lambda: (entered.set(), release.wait(10))
    send = provider.request_structured
    provider.request_structured = lambda req: replace(send(req), usage_details={"input": 10, "output": 5})
    if failure:
        provider.error = RuntimeError("PRIVATE")
    with ThreadPoolExecutor(1) as pool:
        job = pool.submit(client.post, url, params=query, json=body)
        try:
            assert entered.wait(5)
            assert second.post(endpoint + "/cancel").json()["status"] == "cancel_requested"
            assert client.post(endpoint + "/cancel").json()["status"] == "cancel_requested"
            projects.get_project_store().update(p["id"], lambda raw: raw.update(title="Newer edit"))
            assert second.get(root).json()["screenplay_proposals"][0]["status"] == "pending"
            assert not job.done()
        finally:
            release.set()
        response = job.result(5)
    assert "PRIVATE" not in response.text and len(provider.requests) == 1
    assert check_stopped(second, endpoint, response, p, WRITE)["title"] == "Newer edit"
    record, = [r for r in get_dataset_store().records() if r["operation"] == "screenplay_writing"]
    assert record["status"] == "cancelled" and len(record["steps"]) == 1
    trace, = sink.children
    assert trace.ended and trace.data["metadata"]["status"] == "cancelled"
    generations = [s for s in trace.children if s.data.get("as_type") == "generation"]
    assert len(generations) == 1 and generations[0].ended
    if not failure:
        assert generations[0].data["usage_details"] == {"input": 10, "output": 5}


def test_stop_between_review_groups(request, monkeypatch):
    client, _, project, _ = request.getfixturevalue("reviewing")
    data = edit(project)
    data["screenplay"]["scenes"][0]["blocks"] = [block(text=f"Ngà đếm tờ {i}.") for i in range(23)]
    p = client.put(f"/api/projects/{project['id']}", json=data).json()
    _, endpoint, url, body, query = paths(p, REVIEW)
    reader = Reader()
    monkeypatch.setattr(screenplay_reviews, "get_review_provider", lambda: reader)
    progress = StreamOperations.progress

    def after_first(self, rid, worker, completed):
        result = progress(self, rid, worker, completed)
        if completed == 20:
            client.post(endpoint + "/cancel")
        return result

    monkeypatch.setattr(StreamOperations, "progress", after_first)
    response = client.post(url, params=query, json=body)
    assert len(reader.requests) == 1 and client.get(endpoint).json()["progress"] == 20
    check_stopped(client, endpoint, response, p, REVIEW)


@pytest.mark.parametrize("close_raises", [False, True])
def test_close_supported_stream_once_and_wait_for_cleanup(request, monkeypatch, close_raises, caplog):
    client, provider, p, _ = request.getfixturevalue("reviewing")
    _, endpoint, url, body, query = paths(p, REVIEW)
    entered, closed, release = Event(), Event(), Event()
    calls = []

    def close():
        calls.append("close")
        closed.set()
        if close_raises:
            raise OSError("PRIVATE")

    monkeypatch.setattr(provider, "close_stream", close, raising=False)
    provider.hook = lambda: (entered.set(), closed.wait(6), release.wait(6))
    with ThreadPoolExecutor(1) as pool:
        task = pool.submit(client.post, url, params=query, json=body)
        try:
            assert entered.wait(5)
            client.post(endpoint + "/cancel")
            client.post(endpoint + "/cancel")
            assert closed.wait(2)
            assert client.get(endpoint).json()["status"] == "cancel_requested"
        finally:
            closed.set()
            release.set()
        check_stopped(client, endpoint, task.result(5), p, REVIEW)
    assert calls == ["close"] and "PRIVATE" not in caplog.text


def test_manual_discard_is_not_a_stop(request):
    client, provider, p, _ = request.getfixturevalue("writing")
    root, endpoint, url, body, query = paths(p)

    def discard():
        pending = client.get(root).json()
        result = client.post(root + "/screenplay-proposals/" + body["request_id"] + "/discard",
                             json={"revision": pending["revision"]})
        assert result.status_code == 200

    provider.hook = discard
    final = frames(client.post(url, params=query, json=body))[-1]
    assert final["type"] == "result" and final["project"]["screenplay_proposals"][0]["status"] == "discarded"
    assert client.get(endpoint).json()["status"] == "completed"


def test_disconnect_during_stop_finishes_only_its_pending_slot(request):
    from starlette.requests import Request

    from app.api.routes.screenplays import stream_scene_writing
    from app.api.schemas.screenplays import SceneWritingRequest

    client, provider, p, _ = request.getfixturevalue("writing")
    root, endpoint, url, body, query = paths(p)
    entered, release = Event(), Event()
    provider.hook = lambda: (entered.set(), release.wait(8))

    async def run():
        http = Request({"type": "http", "path": url, "query_string": query.encode(), "state": {"owner_uid": None}})
        response = await stream_scene_writing(p["id"], SceneWritingRequest(**body), http)
        stream = response.body_iterator
        assert json.loads(await anext(stream))["type"] == "meta"
        try:
            assert await asyncio.to_thread(entered.wait, 4)
            client.post(endpoint + "/cancel")
            close = asyncio.create_task(stream.aclose())
            await asyncio.sleep(0)
        finally:
            release.set()
        await asyncio.wait_for(close, 5)

    asyncio.run(run())
    assert client.get(endpoint).json()["status"] == "cancelled"
    assert client.get(root).json()["screenplay_proposals"][0]["status"] == "discarded"


def test_stop_does_not_acknowledge_a_rolled_back_discard(request, monkeypatch):
    client, provider, p, _ = request.getfixturevalue("writing")
    root, endpoint, url, body, query = paths(p)
    update = ProjectStore._update_locked

    def broken_write(self, db, project_id, change):
        result = update(self, db, project_id, change)
        if result["screenplay_proposals"][0]["status"] == "discarded":
            raise OSError("PRIVATE")
        return result

    provider.hook = lambda: client.post(endpoint + "/cancel")
    monkeypatch.setattr(ProjectStore, "_update_locked", broken_write)
    response = client.post(url, params=query, json=body)
    assert frames(response)[-1]["type"] == "error" and "PRIVATE" not in response.text
    assert client.get(endpoint).json()["status"] == "cancel_requested"
    assert client.get(root).json()["screenplay_proposals"][0]["status"] == "pending"


@pytest.mark.parametrize("fixture,kind", [("writing", WRITE), ("reviewing", REVIEW)])
def test_cancel_before_metadata_never_builds_provider(request, fixture, kind, monkeypatch):
    client, provider, p, _ = request.getfixturevalue(fixture)
    _, endpoint, url, body, query = paths(p, kind)
    # Both routes have committed their checkpoint, but neither worker has started yet.
    original = projects.project_stream

    def stop_during_setup(*args, **kwargs):
        assert client.post(endpoint + "/cancel").json()["status"] == "cancel_requested"
        return original(*args, **kwargs)

    monkeypatch.setattr(projects, "project_stream", stop_during_setup)
    factory = "screenplays.get_screenplay_provider" if kind == WRITE else "screenplay_reviews.get_review_provider"
    # A pytest failure raised in the worker bypasses its Exception handler and strands the reader.
    build = Mock(return_value=provider)
    monkeypatch.setattr("app.api.routes." + factory, build)
    check_stopped(client, endpoint, client.post(url, params=query, json=body), p, kind)
    build.assert_not_called()
    assert not provider.requests


def test_cancelling_an_already_discarded_worker_leaves_newer_request_alone(request):
    client, provider, p, _ = request.getfixturevalue("writing")
    root, endpoint, url, body, query = paths(p)
    first, second, release, finish = Event(), Event(), Event(), Event()
    provider.hook = lambda: (first.set(), release.wait(12))
    with ThreadPoolExecutor(2) as pool:
        old = pool.submit(client.post, url, params=query, json=body)
        try:
            assert first.wait(5)
            discarded = client.post(root + "/screenplay-proposals/" + body["request_id"] + "/discard",
                                    json={"revision": client.get(root).json()["revision"]}).json()
            _, current, url, body, query = paths(discarded)
            provider.hook = lambda: (second.set(), finish.wait(12))
            new = pool.submit(client.post, url, params=query, json=body)
            assert second.wait(5)
            pending = client.get(root).json()
            assert client.post(endpoint + "/cancel").json()["status"] == "cancel_requested"
            release.set()
            assert frames(old.result(5))[-1]["type"] == "cancelled"
            assert client.get(root).json() == pending and client.get(current).json()["status"] == "running"
        finally:
            release.set()
            finish.set()
        assert frames(new.result(5))[-1]["type"] == "result"
    assert [i["status"] for i in client.get(root).json()["screenplay_proposals"]] == ["discarded", "ready"]
