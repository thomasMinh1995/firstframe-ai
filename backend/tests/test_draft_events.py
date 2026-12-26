import asyncio
import json
import sys
from contextlib import asynccontextmanager
from threading import Event
from uuid import uuid4

import pytest
from test_authentication import signed_in  # noqa: F401
from test_draft_runs import begin, drafting  # noqa: F401
from test_pending_scene_decisions import DONE, decide, pending
from test_projects import project_client  # noqa: F401

from app.api.routes import draft_runs as api
from app.application import draft_workflow as flow
from app.application.draft_run_store import DraftRunStore

FLAG = "FIRSTFRAME_DRAFT_RUN_EVENTS"


@pytest.fixture(autouse=True)
def enabled(monkeypatch):
    monkeypatch.setenv(FLAG, "true")


@asynccontextmanager
async def listen(client, url, headers=(), pause=None, on_meta=None, heartbeat=None):
    messages, closed = asyncio.Queue(), asyncio.Event()
    scope = {"type": "http", "method": "GET", "path": url + "/events", "query_string": b"",
             "headers": list(headers), "client": ("testclient", 80)}

    async def receive():
        await closed.wait()
        return {"type": "http.disconnect"}

    async def send(message):
        messages.put_nowait(message)
        body = message.get("body", b"")
        if heartbeat and body == b"\n":
            heartbeat.set()
        if body.strip() and (pause or on_meta):
            kind = json.loads(body).get("type")
            if pause and kind == "draft_state":
                await pause.wait()
            if on_meta and kind == "meta":
                on_meta()

    async def read():
        while True:
            message = await asyncio.wait_for(messages.get(), 4)
            if not message.get("body"):
                return None
            if message["body"].strip():
                return json.loads(message["body"])

    task = asyncio.create_task(client.app(scope, receive, send))
    try:
        start = await asyncio.wait_for(messages.get(), 4)
        assert start["status"] == 200
        headers = dict(start["headers"])
        assert headers[b"content-type"].startswith(b"application/x-ndjson")
        assert headers[b"x-accel-buffering"] == b"no" and b"no-store" in headers[b"cache-control"]
        meta = await read()
        assert meta["sequence"] == 0 and meta["type"] == "meta" and meta["version"] == 2
        assert meta["project_id"] == url.split("/")[-3] and meta["request_id"] == url.split("/")[-1]
        assert meta["capabilities"] == ["draft_state"] and meta["operation"] == "draft-runs"
        yield read
    finally:
        closed.set()
        await asyncio.wait_for(task, 4)


@pytest.mark.parametrize("join", [2, 0])
def test_read_second_tab_while_first_scene_is_held(request, monkeypatch, join):
    client, providers, project, _, url, body = begin(request.getfixturevalue("drafting"))
    providers[1].count = 2
    first = client.get(url + "/candidate").json()
    launches = []
    monkeypatch.setattr(flow, "launch", lambda *args: launches.append(args))
    resume = client.post(url + "/continue", json={"candidate_revision": first["revision"],
                                                "answers": [""] * len(first["project"]["answers"])})
    assert resume.json()["status"] == "running"
    gates = [(Event(), Event()) for _ in range(3)]
    waiting = list(gates)
    change = DraftRunStore.change

    def hold(*args, **kwargs):
        saved = change(*args, **kwargs)
        p = saved["candidate"]
        if waiting and (p["draft"], p.get("screenplay"), saved["completed_scenes"])[3 - len(waiting)]:
            entered, release = waiting.pop(0)
            entered.set()
            assert release.wait(15)
        return saved

    monkeypatch.setattr(DraftRunStore, "change", hold)

    async def exercise():
        worker = asyncio.create_task(asyncio.to_thread(flow.execute, *launches[0]))
        try:
            for _, release in gates[:join]:
                release.set()
            assert await asyncio.to_thread(gates[join][0].wait, 5)
            async with listen(client, url) as read:
                seq = 0
                for i, (entered, release) in enumerate(gates[join:], start=join):
                    assert await asyncio.to_thread(entered.wait, 5)
                    current = client.get(url).json()
                    while True:
                        item = await read()
                        seq += 1
                        assert item["sequence"] == seq and item["run_id"] == item["request_id"] == body["request_id"]
                        if item["candidate_revision"] == current["candidate_revision"]:
                            break
                    candidate = client.get(url + "/candidate").json()
                    assert item["type"] == "draft_state" and item["status"] == "running"
                    assert candidate["revision"] == item["candidate_revision"]
                    p = candidate["project"]
                    assert (p["draft"], p["scene_outline"], p["screenplay"] and p["screenplay"]["scenes"][0]["blocks"])[i]
                    if i == 2:
                        async with listen(client, url) as second:
                            assert await second() == {**item, "sequence": 1}
                    release.set()
                while (last := await read())["status"] == "running":
                    pass
                assert last["status"] == "ready" and await read() is None
        finally:
            for _, release in gates:
                release.set()
            await asyncio.wait_for(worker, 8)

    asyncio.run(exercise())
    assert client.get("/api/projects/" + project["id"]).json()["screenplay"] is None
    assert len(providers[2].requests) == 2 and len(launches) == 1


@pytest.mark.parametrize("status", ["needs_input", "ready", "failed", "partial", "cancelled", "interrupted"])
def test_terminal_is_minimal_and_read_only(request, monkeypatch, status):
    client, providers, p, _, url, body = begin(request.getfixturevalue("drafting"))
    store, rid = api.store(), body["request_id"]
    before = store.change(p["id"], rid, lambda r: r.update(status=status, error="PRIVATE"))
    counts = [len(provider.requests) for provider in providers]
    monkeypatch.setattr(api, "providers", lambda: pytest.fail("GET should not set up AI"))
    monkeypatch.setattr(api, "check_ai_usage", lambda *_: pytest.fail("GET should not count as AI"))
    response = client.get(url + "/events")
    assert response.status_code == 200
    meta, event = [json.loads(line) for line in response.iter_lines() if line]
    assert set(meta) == {"type", "sequence", "request_id", "project_id", "source_revision",
                         "version", "operation", "capabilities"}
    assert event == {"type": "draft_state", "sequence": 1, "request_id": rid, "run_id": rid, "status": status,
                     "progress_revision": before["progress_revision"], "candidate_revision": before["candidate_revision"]}
    assert store.get_run(p["id"], rid) == before and counts == [len(x.requests) for x in providers]


def test_pending_scene_retry_does_not_republish_or_disclose_text(request, monkeypatch):
    client, url, calls = pending(request.getfixturevalue("drafting"), monkeypatch)
    before = client.get(url).json()
    notifications = []
    monkeypatch.setattr(api.draft_events, "committed", notifications.append)
    for _ in range(2):
        assert decide(client, url, before["candidate_revision"], "check", actions=DONE).is_success
    assert len(notifications) == 1 and len(calls) == 2
    meta, event = [json.loads(line) for line in client.get(url + "/events").iter_lines()]
    assert meta["request_id"] == before["id"]
    assert event == {"type": "draft_state", "status": "partial", "sequence": 1,
                     "run_id": before["id"], "request_id": before["id"],
                     "progress_revision": before["progress_revision"] + 1,
                     "candidate_revision": before["candidate_revision"] + 1}


def test_disabled_and_missing(request, monkeypatch):
    client, _, _, base, url, _ = begin(request.getfixturevalue("drafting"))
    assert client.get(f"{base}/{uuid4()}/events").status_code == 404
    monkeypatch.delenv(FLAG)
    assert client.get(url + "/events").status_code == 404
    assert client.get(url).json()["status"] == "needs_input"
    assert client.get(url + "/candidate").status_code == 200


@pytest.fixture
def running(request, monkeypatch):
    fixture = request.getfixturevalue("drafting")
    monkeypatch.setattr(flow, "launch", lambda *_: None)
    client, _, p, _, url, body = begin(fixture)
    return client, url, (p["id"], body["request_id"])


def increment(run):
    run["candidate_revision"] += 1


def test_one_refresh_for_both_tabs_only_after_commit(running, monkeypatch):
    client, url, ids = running
    db = api.store()
    events = api.draft_events
    monkeypatch.setattr(events, "RECHECK", 30)
    notifications, snapshots = [], []
    committed = events.committed

    def notify(key):
        notifications.append(db.get_run(*ids)["candidate_revision"])
        committed(key)

    monkeypatch.setattr(events, "committed", notify)
    original = DraftRunStore.event_state

    def count(*args):
        state = original(*args)
        snapshots.append(state)
        return state

    monkeypatch.setattr(DraftRunStore, "event_state", count)

    async def exercise():
        async with listen(client, url) as a, listen(client, url) as b:
            first = await a()
            assert first == await b()
            snapshots.clear()

            def rollback(run):
                increment(run)
                raise RuntimeError

            with pytest.raises(RuntimeError):
                db.change(*ids, rollback)
            db.change(*ids, lambda r: r.update(sending=True))
            await asyncio.to_thread(db.change, *ids, increment)
            assert notifications == [1]
            left, right = await asyncio.gather(a(), b())
            assert left == right == {**first, "sequence": 2, "candidate_revision": 1}
            assert [s[-1] for s in snapshots] == [1]

    asyncio.run(exercise())
    assert not events._feeds and db.get_run(*ids)["status"] == "running"


def test_between_headers_and_registration_and_idle(running, monkeypatch):
    client, url, ids = running
    monkeypatch.setattr(api, "HEARTBEAT", 0.05)
    monkeypatch.setattr(api.draft_events, "RECHECK", 30)

    async def exercise():
        ping = asyncio.Event()
        async with listen(client, url, on_meta=lambda: api.store().change(*ids, increment), heartbeat=ping) as read:
            first = await read()
            assert first["candidate_revision"] == 1
            await asyncio.wait_for(ping.wait(), 2)
            api.store().change(*ids, increment)
            assert await read() == {**first, "sequence": 2, "candidate_revision": 2}

    asyncio.run(exercise())
    assert not api.draft_events._feeds


def test_other_process_without_signal(running):
    client, url, ids = running

    async def exercise():
        async with listen(client, url) as read:
            first = await read()
            # A worker with a different process-local registry cannot wake this loop.
            code = """import sqlite3, sys
with sqlite3.connect(sys.argv[1]) as db:
    db.execute("UPDATE draft_runs SET data=json_set(data,'$.candidate_revision',7) WHERE id=?", (sys.argv[2],))
"""
            process = await asyncio.create_subprocess_exec(sys.executable, "-c", code, str(api.store().path), ids[1])
            assert await process.wait() == 0
            assert await read() == {**first, "sequence": 2, "candidate_revision": 7}

    asyncio.run(exercise())
    assert not api.draft_events._feeds


@pytest.mark.parametrize("disconnect", [False, True])
def test_blocked_send_coalesces_or_detaches(running, disconnect):
    client, url, ids = running
    db = api.store()

    async def exercise():
        pause = asyncio.Event()
        async with listen(client, url, pause=pause) as read:
            first = await read()
            for _ in range(25):
                db.change(*ids, increment)
            if not disconnect:
                db.change(*ids, lambda r: r.update(status="cancelled"))
                pause.set()
                assert await read() == {**first, "sequence": 2, "candidate_revision": 25,
                                        "progress_revision": first["progress_revision"] + 1, "status": "cancelled"}
                assert await read() is None

    asyncio.run(exercise())
    assert not api.draft_events._feeds
    assert db.get_run(*ids)["status"] == ("running" if disconnect else "cancelled")


@pytest.mark.parametrize("revoke", ["owner", "token"])
def test_access_loss_ends_stream(running, request, monkeypatch, revoke):
    _, url, ids = running
    db = api.store()
    db.assign_legacy_owner(ids[0], "alice")
    client = request.getfixturevalue("signed_in")
    for token, code in [("expired", 401), ("bob", 404)]:
        assert client.get(url + "/events", headers={"Authorization": f"Bearer {token}"}).status_code == code
    monkeypatch.setattr(api, "HEARTBEAT", 0.1)

    async def exercise():
        async with listen(client, url, [(b"authorization", b"Bearer alice")]) as read:
            assert (await read())["status"] == "running"
            if revoke == "owner":
                with db.connect() as c:
                    c.execute("UPDATE projects SET owner_uid='bob' WHERE id=?", (ids[0],))
                db.change(*ids, increment)
            else:
                def expired(token):
                    raise api.HTTPException(401)
                monkeypatch.setattr(api.auth, "verify_google_token", expired)
            assert await read() is None

    asyncio.run(exercise())
    assert not api.draft_events._feeds


def test_resume_publishes_one_consistent_snapshot_before_worker(request, monkeypatch):
    client, _, _, _, url, _ = begin(request.getfixturevalue("drafting"))
    first = client.get(url + "/candidate").json()
    launches = []
    monkeypatch.setattr(flow, "launch", lambda *args: launches.append(args))
    run = client.post(url + "/continue", json={"candidate_revision": first["revision"],
                      "answers": [""] * len(first["project"]["answers"])}).json()
    assert run["status"] == "running" and run["step"] == "plan"
    steps = {item["kind"]: item["status"] for item in run["workflow_items"]}
    assert steps["plan"] == "running" and steps["intent"] == "completed"
    assert client.get(url).json() == run and len(launches) == 1

    async def reconnect():
        async with listen(client, url) as read:
            state = await read()
            assert state["progress_revision"] == run["progress_revision"]
            assert state["candidate_revision"] == first["revision"] + 1

    asyncio.run(reconnect())
    assert len(launches) == 1
