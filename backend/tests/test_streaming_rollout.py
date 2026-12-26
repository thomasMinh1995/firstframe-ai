"""In-flight rollback on a disposable store. Never retry an unknown POST."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from threading import Event

from test_draft_events import listen
from test_draft_runs import begin, drafting  # noqa: F401
from test_projects import project_client  # noqa: F401
from test_screenplay_writing import writing  # noqa: F401
from test_stream_preview import FLAGS, install
from test_stream_protocol import frames, inputs

from app.application import draft_workflow as flow


def test_disable_in_order_with_two_workers(request, monkeypatch):
    for key in (*FLAGS, "FIRSTFRAME_ASSISTANT_STREAM_V2", "FIRSTFRAME_DRAFT_RUN_EVENTS",
                "FIRSTFRAME_STREAM_RECOVERY"):
        monkeypatch.setenv(key, "true")
    client, writer, source, _ = request.getfixturevalue("writing")
    url, body, query = inputs(source)
    root = f"/api/projects/{source['id']}"
    op = root + "/operations/" + body["request_id"]
    held, release = Event(), Event()

    def pause():
        held.set()
        assert release.wait(15)

    install(writer, pause)
    draft = request.getfixturevalue("drafting")
    baseline = [len(p.requests) for p in draft[1]]
    _, providers, original, _, run, _ = begin(draft)
    first = client.get(run + "/candidate").json()
    launches = []
    monkeypatch.setattr(flow, "launch", lambda *args: launches.append(args))
    res = client.post(run + "/continue", json={"candidate_revision": first["revision"],
                      "answers": [""] * len(first["project"]["answers"])})
    assert res.json()["status"] == "running" and len(launches) == 1
    checkpoint = client.get(run + "/candidate").json()

    async def read_progress():
        async with listen(client, run) as read:
            state = await read()
            assert state["candidate_revision"] == checkpoint["revision"]

    with ThreadPoolExecutor(max_workers=1) as pool:
        pending = pool.submit(client.post, url, params=query + "&preview=true", json=body)
        try:
            assert held.wait(5)
            assert client.get(op + "?snapshot=true").json()["status"] == "running"
            monkeypatch.setenv("FIRSTFRAME_SCREENPLAY_PREVIEW", "false")
            asyncio.run(read_progress())
            monkeypatch.setenv("FIRSTFRAME_DRAFT_RUN_EVENTS", "false")
            assert client.get(run + "/events").status_code == 404
            assert client.get(run + "/candidate").json() == checkpoint
            monkeypatch.setenv("FIRSTFRAME_STREAM_RECOVERY", "false")
            assert client.get(op + "/events").status_code == 404
            assert client.get(op).json()["status"] == "running"
            monkeypatch.setenv("FIRSTFRAME_ASSISTANT_STREAM_V2", "false")
        finally:
            release.set()
        events = frames(pending.result(timeout=10))

    assert events[0]["version"] == 2 and events[-1]["type"] == "result"
    assert any(e["type"] == "block_completed" for e in events)
    saved = client.get(root).json()
    assert events[-1]["project"] == saved and saved["screenplay"] == source["screenplay"]
    assert client.get(op).json()["result_id"] == body["request_id"]
    assert client.get(op + "?snapshot=true").json()["saved_revision"] == saved["revision"]
    assert len(writer.requests) == 1

    flow.execute(*launches[0])
    final = client.get(run).json()
    assert final["status"] == "ready"
    counts = [len(provider.requests) for provider in providers]
    assert [n - m for n, m in zip(counts, baseline)] == [3, 1, 2, 4]
    result = client.get(run + "/candidate").json()
    assert result["revision"] == final["candidate_revision"] > checkpoint["revision"]
    assert result["project"]["screenplay"]["scenes"]
    assert client.get(f"/api/projects/{original['id']}").json()["screenplay"] is None
    assert counts == [len(provider.requests) for provider in providers]

    # New requests with or without v2 negotiation must use the legacy wire format.
    for negotiate in (True, False):
        url, new, params = inputs(saved)
        events = frames(client.post(url, json=new, params=params if negotiate else ""))
        assert all("sequence" not in e and e["type"] != "meta" for e in events)
        assert events[-1]["type"] == "result"
        saved = client.get(root).json()
        assert events[-1]["project"] == saved
        assert saved["screenplay_proposals"][0]["id"] == body["request_id"]
        assert saved["screenplay"] == source["screenplay"]
    assert len(writer.requests) == 3
