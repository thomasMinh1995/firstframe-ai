"""Owner-scoped sketch and outline control on the real streaming routes."""
import asyncio
import json
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi import Request
from test_authentication import bearer, screenplay_sketch_request, signed_in  # noqa: F401
from test_projects import project_client  # noqa: F401
from test_scene_sketches import sketches  # noqa: F401
from test_scene_staging import staging  # noqa: F401
from test_scene_suggestions import setup  # noqa: F401

from app.api.routes import scene_sketches as routes
from app.application import progress
from app.application.project_store import ProjectStore


def endpoints(project, kind, body):
    root = "/api/projects/" + project["id"]
    rid = body["request_id"]
    return root, root + "/operations/" + rid, root + f"/{kind}/stream?stream_version=2&request_id={rid}"


def frames(response, body, terminal):
    assert response.status_code == 200, response.text
    rows = [json.loads(line) for line in response.text.splitlines() if line.strip()]
    assert rows[0]["type"] == "meta" and "cancel" in rows[0]["capabilities"]
    assert rows[0].get("scene_id") == body.get("scene_id", body.get("target_scene_id"))
    assert all(row["sequence"] == i and row["request_id"] == body["request_id"] for i, row in enumerate(rows))
    assert [row["type"] for row in rows if row["type"] in ("result", "error", "cancelled")] == [terminal]
    return rows


@pytest.fixture(params=["scene-sketches", "screenplay-sketches"])
def image_case(request):
    if request.param == "scene-sketches":
        client, provider, project, _ = request.getfixturevalue("sketches")
        body = {"request_id": str(uuid4()), "revision": project["revision"],
                "scene_id": project["scene_outline"]["scenes"][0]["id"]}
    else:
        client, _, project, body, provider = request.getfixturevalue("screenplay_sketch_request")
    return client, request.param, project, body, provider


@pytest.mark.parametrize("when", ["sketch_generation", "sketch_save"])
def test_cancel_before_generate_or_publish(image_case, monkeypatch, when):
    client, kind, project, body, provider = image_case
    root, op, url = endpoints(project, kind, body)
    original, observed = progress.report_progress, []
    folder = routes.get_image_store().root / project["id"]

    unlink, cleanup = Path.unlink, []

    def transient(path, *args, **kwargs):
        if path.suffix == ".part":
            cleanup.append((path.name, client.get(op).json()["status"]))
            if len(cleanup) == 1:
                raise OSError("busy")
        return unlink(path, *args, **kwargs)

    monkeypatch.setattr(Path, "unlink", transient)

    def hold(stage, state, *args):
        if stage == when and state == "active":
            observed.append((list(folder.glob("*.png")), client.post(op + "/cancel").status_code))
        original(stage, state, *args)

    monkeypatch.setattr(progress, "report_progress", hold)
    response = client.post(url, json=body)
    assert observed == [([], 200)]
    assert len(provider.requests) == int(when == "sketch_save")
    if when == "sketch_save":
        assert cleanup == [(cleanup[0][0], "cancel_requested")] * 2
        assert cleanup[0][0].endswith(body["request_id"] + ".part")
    rows = frames(response, body, "cancelled")
    if kind == "screenplay-sketches":
        assert rows[0]["script_id"] == project["screenplay"]["id"]
    assert client.get(op).json()["status"] == "cancelled" and not list(folder.glob("*"))
    item = client.get(root).json()[kind.replace("-", "_")][-1]
    assert item["status"] == "discarded" and not item.get("asset_id")
    assert client.post(url, json=body).status_code == 409


def test_late_cancel_protects_selected_image_and_other_project(image_case):
    client, kind, p, body, provider = image_case
    root, op, url = endpoints(p, kind, body)
    pool = kind.replace("-", "_")
    assert client.post(url, json={**body, "request_id": str(uuid4())}).status_code == 422
    rows = frames(client.post(url, json=body), body, "result")
    first = rows[-1]["project"]
    state = client.post(op + "/cancel").json()
    assert state["status"] == "completed" and state["result_id"] == body["request_id"]
    assert client.post(url, json=body).status_code == 200 and len(provider.requests) == 1
    path = root + "/" + kind + "/" + body["request_id"]
    kept = client.post(path + "/keep", json={"revision": first["revision"]}).json()
    png = client.get(path + "/image").content
    assert png.startswith(b"\x89PNG")
    other = client.post("/api/projects").json()["id"]
    body = {**body, "request_id": str(uuid4()), "revision": kept["revision"]}
    _, op, url = endpoints(kept, kind, body)
    replies = []

    def stop():
        replies.append(client.post(op.replace(p["id"], other) + "/cancel").status_code)
        if kind == "screenplay-sketches":
            for actor in ["bob", "expired"]:
                replies.append(client.post(op + "/cancel", headers=bearer(actor)).status_code)
        for _ in range(2):
            replies.append(client.post(op + "/cancel").json()["status"])

    provider.hook = stop
    frames(client.post(url, json=body), body, "cancelled")
    assert replies == ([404, 404, 401] if kind == "screenplay-sketches" else [404]) + ["cancel_requested"] * 2
    saved = client.get(root).json()
    for key in ("scene_outline", "screenplay", "selected_" + pool):
        assert saved[key] == kept[key]
    assert saved[pool][0] == kept[pool][0] and client.get(path + "/image").content == png
    assert len(provider.requests) == 2 and saved[pool][-1]["status"] == "discarded"


@pytest.mark.parametrize("source", ["setup", "staging"])
def test_stop_suggestion_preserves_source_and_allows_fresh_turn(request, source):
    client, provider, p = request.getfixturevalue(source)
    target = p["scene_outline"]["scenes"][0]["id"] if source == "staging" else None
    body = {"request_id": str(uuid4()), "revision": p["revision"], "target_scene_id": target,
            "mode": "staging" if target else "list"}
    root, op, url = endpoints(p, "scene-suggestions", body)
    provider.hook = lambda: client.post(op + "/cancel").raise_for_status()
    frames(client.post(url, json=body), body, "cancelled")
    saved = client.get(root).json()
    pool = "staging_proposals" if target else "scene_proposals"
    assert saved[pool][-1]["status"] == "discarded" and saved["scene_outline"] == p["scene_outline"]
    assert len(provider.requests) == 1
    provider.hook = lambda: None
    body.update(request_id=str(uuid4()), revision=saved["revision"])
    _, op, url = endpoints(saved, "scene-suggestions", body)
    project = frames(client.post(url, json=body), body, "result")[-1]["project"]
    assert project[pool][-1]["status"] == "ready"
    assert project["scene_outline"] == p["scene_outline"] and client.get(op).json()["status"] == "completed"


def test_discard_does_not_signal_stop(image_case):
    client, kind, p, body, provider = image_case
    root, op, url = endpoints(p, kind, body)

    def discard():
        item = root + "/" + kind + "/" + body["request_id"]
        client.post(item + "/discard", json={"revision": client.get(root).json()["revision"]}).raise_for_status()

    provider.hook = discard
    frames(client.post(url, json=body), body, "result")
    assert client.get(op).json()["status"] == "completed"
    assert client.get(root).json()[kind.replace("-", "_")][-1]["status"] == "discarded"


def test_rollback_never_issues_cancel(image_case, monkeypatch):
    client, kind, p, body, provider = image_case
    _, op, url = endpoints(p, kind, body)
    monkeypatch.setenv("FIRSTFRAME_OUTLINE_STREAM_V2", "false")
    rows = [json.loads(line) for line in client.post(url, json=body).text.splitlines() if line.strip()]
    assert rows[-1]["type"] == "result" and not any(row["type"] == "meta" for row in rows)
    assert client.get(op).status_code == 404 and len(provider.requests) == 1


@pytest.mark.parametrize("cause", ["corrupt", "publish", "rollback"])
def test_failure_leaves_no_asset(image_case, cause, monkeypatch):
    client, kind, p, body, provider = image_case
    pool = kind.replace("-", "_")
    root, op, url = endpoints(p, kind, body)
    update = ProjectStore._update_locked

    def write(self, db, pid, change):
        result = update(self, db, pid, change)
        if result[pool][-1]["status"] == "ready":
            raise OSError("PRIVATE")
        return result

    def fail(*args):
        raise OSError("PRIVATE")

    if cause == "rollback":
        monkeypatch.setattr(ProjectStore, "_update_locked", write)
    elif cause == "publish":
        monkeypatch.setattr(Path, "hardlink_to", fail)
    else:
        provider.data = b"corrupt"
    response = client.post(url, json=body)
    frames(response, body, "error")
    assert "PRIVATE" not in response.text and client.get(op).json()["status"] == "failed"
    item = client.get(root).json()[pool][-1]
    assert item["status"] == "failed" and not item.get("asset_id")
    assert not list((routes.get_image_store().root / p["id"]).glob("*"))


def test_disconnect_with_cancel_disabled(image_case, monkeypatch):
    client, kind, p, body, provider = image_case
    root, op, url = endpoints(p, kind, body)
    monkeypatch.setenv("FIRSTFRAME_STREAM_CANCEL", "false")

    async def disconnect():
        script = kind == "screenplay-sketches"
        handler = routes.stream_screenplay_sketch if script else routes.stream_sketch
        http = Request({"type": "http", "query_string": url.split("?")[1].encode(),
                        "state": {"owner_uid": "alice" if script else None}})
        result = await handler(p["id"], routes.SketchRequest(**body), http)
        assert json.loads(await anext(result.body_iterator))["capabilities"] == []
        await asyncio.wait_for(result.body_iterator.aclose(), 5)

    asyncio.run(disconnect())
    assert client.get(op).json()["status"] == "completed" and len(provider.requests) == 1
    assert client.get(root).json()[kind.replace("-", "_")][-1]["status"] == "ready"
