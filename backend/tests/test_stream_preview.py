import asyncio
import json
from threading import Event

import pytest
from test_projects import project_client  # noqa: F401
from test_screenplay_revisions import setup_blocks
from test_screenplay_writing import writing  # noqa: F401
from test_stream_protocol import frames, inputs

from app.api.routes import screenplays
from app.application.ai_provider import ContentDelta

FLAGS = ("FIRSTFRAME_SCREENPLAY_PREVIEW", "FIRSTFRAME_STREAM_BLOCKS", "FIRSTFRAME_STRUCTURED_STREAM")


@pytest.fixture(autouse=True)
def enable(monkeypatch):
    for flag in FLAGS:
        monkeypatch.setenv(flag, "true")


def install(provider, pause=lambda: None, *, corrupt=False):
    def chunks(request):
        result = provider.request_structured(request)
        head, separator, tail = result.output.model_dump_json().partition("},{")
        if separator:
            yield ContentDelta(head + "}")
            pause()
            yield ContentDelta(",{" + tail)
        else:
            yield ContentDelta(head)
        if corrupt:
            yield ContentDelta("!")
        return result

    provider.supports_stream = lambda request: True
    provider.stream_structured = chunks


@pytest.mark.parametrize("case", ["ok", "cancel", "language", "corrupt", "save", "owner", "edit", "disconnect", "slow"])
def test_block_before_result(request, monkeypatch, case):
    client, provider, p, _ = request.getfixturevalue("writing")
    url, body, query = inputs(p)
    store = screenplays.projects.get_project_store()
    rid = body["request_id"]
    first, saving, commit, saved = Event(), Event(), Event(), Event()
    save = screenplays.save_item

    def gate(*args):
        if args[-1] == "completed":
            saving.set()
            assert commit.wait(15)
            if case == "save":
                raise OSError("private")
        result = save(*args)
        if args[-1] == "completed":
            saved.set()
        return result

    def pending():
        current = client.get(f"/api/projects/{p['id']}").json()
        item, = current["screenplay_proposals"]
        assert item["id"] == rid and item["status"] == "pending" and item.get("scene") is None
        assert not current["applicable_screenplay_proposal_ids"]
        for key in ("screenplay", "screenplay_versions", "versions"):
            assert current[key] == p[key]

    monkeypatch.setattr(screenplays, "save_item", gate)
    if case == "language":
        provider.output.scene.blocks[-1].text = "这是另一种语言。"
    if case == "slow":
        provider.output.scene.blocks *= 50
    install(provider, lambda: first.wait(15), corrupt=case == "corrupt")
    seen = []

    async def run():
        drop, arrived = asyncio.Event(), asyncio.Event()
        scope = {"type": "http", "method": "POST", "path": url, "client": ("testclient", 80),
                 "headers": [(b"content-type", b"application/json")], "query_string": (query + "&preview=true").encode()}

        async def receive():
            if not scope.get("read"):
                scope["read"] = True
                return {"type": "http.request", "body": json.dumps(body).encode()}
            await drop.wait()
            return {"type": "http.disconnect"}

        async def send(message):
            if message.get("body"):
                seen.append(json.loads(message["body"]))
                if seen[-1]["type"] == "block_completed":
                    arrived.set()
                    if case == "slow":
                        assert await asyncio.to_thread(saved.wait, 10)

        task = asyncio.create_task(client.app(scope, receive, send))
        try:
            await asyncio.wait_for(arrived.wait(), 4)
            assert not task.done()
            assert "preview" in seen[0]["capabilities"]
            block = next(e for e in seen if e["type"] == "block_completed")
            assert block["index"] == 0 and block["block"] == provider.output.scene.blocks[0].model_dump()
            assert all(block[key] == seen[0][key] for key in ("scene_id", "source_revision", "scope"))
            assert not {"project", "raw_output", "expected"} & block.keys()
            pending()
            if case == "cancel":
                store.stream_operations(p["id"], owner_uid=None).request_cancel(rid)
            elif case == "owner":
                store.assign_legacy_owner(p["id"], "different")
            elif case == "edit":
                store.update(p["id"], lambda raw: raw["screenplay"]["scenes"][0].update(heading="Mới"))
            elif case == "disconnect":
                drop.set()
                await asyncio.sleep(0)
            first.set()
            if case in {"ok", "save"}:
                assert await asyncio.to_thread(saving.wait, 5)
                pending()
        finally:
            first.set()
            commit.set()
            await asyncio.wait_for(task, 10)

    asyncio.run(run())
    assert len(provider.requests) == 1
    if case == "disconnect":
        assert store.stream_operations(p["id"], owner_uid=None).get(rid).status == "completed"
        return
    kinds = [e["type"] for e in seen]
    assert [e["sequence"] for e in seen] == list(range(len(seen)))
    assert kinds.count("preview_invalidated") == int(case != "ok")
    terminal = {"cancel": "cancelled", "language": "error", "save": "error", "owner": "error"}
    assert kinds[-1] == terminal.get(case, "result")
    if case in ("slow", "edit", "owner"):
        assert kinds.count("block_completed") == 1
    if case in ("save", "language"):
        failed, = store.get(p["id"])["screenplay_proposals"]
        assert failed["status"] == "failed" and failed.get("scene") is None
    if case == "ok":
        assert kinds.count("block_completed") == 2
        assert seen[-1]["project"]["applicable_screenplay_proposal_ids"] == [rid]
        replay = frames(client.post(url, params=query + "&preview=true", json=body))
        assert "preview" not in replay[0]["capabilities"] and len(provider.requests) == 1


@pytest.mark.parametrize("mode", [*FLAGS, "v1", "provider", "legacy", "off", "duplicate"])
def test_one_call_without_preview(request, monkeypatch, mode):
    client, provider, p, _ = request.getfixturevalue("writing")
    url, body, query = inputs(p)
    if mode in FLAGS:
        monkeypatch.delenv(mode)
    params = {"legacy": "", "off": "&preview=false", "duplicate": "&preview=true&preview=true"}
    query = "preview=true" if mode == "v1" else query + params.get(mode, "&preview=true")
    provider.supports_stream = lambda request: mode != "provider"
    provider.stream_structured = lambda request: pytest.fail("unexpected stream")
    events = frames(client.post(url, params=query, json=body))
    assert "preview" not in events[0].get("capabilities", [])
    assert {e["type"] for e in events} <= {"progress", "meta", "result"}
    assert events[-1]["project"]["screenplay_proposals"][-1]["status"] == "ready"
    assert len(provider.requests) == 1


def test_only_selected_block(request, monkeypatch):
    client, provider, p = setup_blocks(request.getfixturevalue("writing"), monkeypatch)
    url, body, query = inputs(p)
    selected = p["screenplay"]["scenes"][0]["blocks"][1]["id"]
    body.update(scope="blocks", block_ids=[selected], dialogue_only=True, instructions="Giảm thoại cảnh 1")
    install(provider)
    events = frames(client.post(url, params=query + "&preview=true", json=body))
    block, = [e for e in events if e["type"] == "block_completed"]
    assert block["block_id"] == selected and block["scope"] == "blocks"
    assert block["block"]["text"] == "  Con im lặng.  " and "expected" not in block
    assert events[-1]["project"]["applicable_screenplay_proposal_ids"] == [body["request_id"]]


def test_composed_scene_declines_preview():
    from test_screenplay_composition import CompositionProvider, saved

    provider, offers = CompositionProvider(), []
    install(provider)
    result = screenplays.write_scene(saved(), provider, offer_preview=offers.append)
    assert result.status == "ready" and offers == [False] and len(provider.requests) == 1


def test_dropped_block_after_queue_drains_does_not_wake_reader():
    from types import SimpleNamespace

    from app.api.stream_preview import WriterPreview

    async def run():
        full, resume, dropped, stop = Event(), Event(), Event(), Event()
        call = SimpleNamespace(request=SimpleNamespace(request_id="r"), meta={
            "type": "meta", "scope": "scene", "scene_id": "s", "source_revision": 1, "capabilities": []})

        def burst():
            emit = call.offer_preview(True)
            for i in range(80):
                emit({"index": i})
            full.set()
            assert resume.wait(5)
            emit({"index": 80})
            dropped.set()
            assert stop.wait(5)
            raise RuntimeError

        preview = WriterPreview(call.meta, lambda: (3, True))
        it = screenplays.projects.project_stream(burst, protocol=call, preview=preview).body_iterator
        assert await asyncio.to_thread(full.wait, 3)
        assert [json.loads(await anext(it))["type"] for _ in range(2)] == ["meta", "preview_invalidated"]
        pending = asyncio.create_task(anext(it))
        try:
            resume.set()
            assert await asyncio.to_thread(dropped.wait, 3)
            assert not (await asyncio.wait([pending], timeout=0.05))[0]
        finally:
            stop.set()
        assert json.loads(await pending)["type"] == "error"
        await it.aclose()

    asyncio.run(run())
