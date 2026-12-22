"""Stop on the actual NDJSON routes against a temporary project store."""
import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from uuid import uuid4

import pytest
from fastapi import Request
from test_plan_recovery import ready
from test_projects import payload, project_client  # noqa: F401

from app.api.routes import projects
from app.api.schemas.projects import RevisionRequest
from app.application.ai_provider import ProviderTimeoutError


def stream(p, kind="plan", extra=""):
    root = "/api/projects/" + p["id"]
    rid = str(uuid4())
    return (root, root + "/operations/" + rid, f"{root}/{kind}/stream?stream_version=2&request_id={rid}" + extra,
            {"revision": p["revision"]})


def events(response, op, outcome):
    assert response.status_code == 200, response.text
    rows = [json.loads(line) for line in response.text.splitlines() if line.strip()]
    assert rows[0]["type"] == "meta" and "cancel" in rows[0]["capabilities"]
    assert all(r["request_id"] == op.split("/")[-1] and r["sequence"] == i for i, r in enumerate(rows))
    assert [r["type"] for r in rows if r["type"] in {"error", "result", "cancelled"}] == [outcome]
    assert rows[-1]["type"] == outcome
    return rows


@pytest.mark.parametrize("existing,proposal,edit", [(False, False, False), (False, True, True), (True, False, True)])
def test_stop_critic_keeps_durable_proposal_and_edit(request, monkeypatch, existing, proposal, edit):
    client, provider = request.getfixturevalue("project_client")
    p = ready(client, existing)
    root, op, url, body = stream(p, extra=f"&checkpoints=true&proposal_only={proposal}")
    entered, release = Event(), Event()
    original = provider.request_structured

    def hold(request):
        if request.stage == "evaluation":
            entered.set()
            assert release.wait(10)
        return original(request)

    monkeypatch.setattr(provider, "request_structured", hold)
    with ThreadPoolExecutor(1) as pool:
        pending = pool.submit(client.post, url, json=body)
        try:
            assert entered.wait(6)
            snapshot = client.get(root).json()
            generation = snapshot["plan_generations"][-1]
            assert generation["critic_status"] == "pending"
            assert client.get(op).json().get("result_id") == generation["id"]
            assert snapshot["draft"] == p["draft"] and generation["applied_revision"] is None
            for _ in range(2):
                assert client.post(op + "/cancel").json()["status"] == "cancel_requested"
            if edit:
                assert client.put(root, json={**payload(snapshot), "title": "Tab 2"}).status_code == 200
            assert client.post(url, json=body).status_code == 409
        finally:
            release.set()
        rows = events(pending.result(6), op, "cancelled")
    assert [r["project"] for r in rows if r["type"] == "checkpoint"] == [snapshot]
    assert "checkpoint" in rows[0]["capabilities"]
    final = client.get(root).json()
    assert final["plan_generations"][-1] == {**generation, "critic_status": "failed"}
    assert final["title"] == ("Tab 2" if edit else p["title"])
    for field in ["draft", "feedback", "answers", "versions"]:
        assert final[field] == p[field]
    state = client.get(op).json()
    assert state["result_id"] == generation["id"] and state["status"] == "cancelled"
    assert client.post(op + "/cancel").json() == state


@pytest.mark.parametrize("kind", ["analyze", "clarify", "plan", "review"])
def test_stop_in_first_call_never_writes(request, monkeypatch, kind):
    client, provider = request.getfixturevalue("project_client")
    p = ready(client, True)
    root, op, url, body = stream(p, kind)
    original, seen = provider.request_structured, []

    def stop(request):
        seen.append(client.post(op + "/cancel").status_code)
        return original(request)

    monkeypatch.setattr(provider, "request_structured", stop)
    rows = events(client.post(url, json=body), op, "cancelled")
    assert seen == [200] and rows[0]["operation"] == kind and rows[0]["source_revision"] == p["revision"]
    assert client.get(root).json() == p
    assert client.post(url, json=body).status_code == 409 and seen == [200]


@pytest.mark.parametrize("kind", ["analyze", "clarify", "plan", "review"])
def test_save_wins_once(request, kind):
    client, provider = request.getfixturevalue("project_client")
    p = ready(client, kind == "review")
    before = len(provider.requests)
    root, op, url, body = stream(p, kind)
    rows = events(client.post(url, json=body), op, "result")
    saved = client.get(root).json()
    assert rows[-1]["project"] == saved
    state = client.post(op + "/cancel").json()
    assert state["status"] == "completed" and state["result_id"]
    if kind == "plan":
        assert saved["draft"] == saved["plan_generations"][-1]["draft"]
        assert state["result_id"] == saved["plan_generations"][-1]["id"]
    assert client.post(url, json=body).status_code == 409
    assert len(provider.requests) == before + (2 if kind == "plan" else 1)


def test_real_critic_error_and_rejected_ids(request, monkeypatch):
    client, provider = request.getfixturevalue("project_client")
    p = ready(client)
    root, op, url, body = stream(p, extra="&proposal_only=true")
    original = provider.request_structured

    def fail(request):
        if request.stage == "evaluation":
            raise ProviderTimeoutError("private")
        return original(request)

    monkeypatch.setattr(provider, "request_structured", fail)
    for query in ["stream_version=2", "stream_version=3", url.split("?")[1] + "&request_id=extra"]:
        assert client.post(root + "/plan/stream?" + query, json=body).status_code == 422
    rows = events(client.post(url, json=body), op, "result")
    result = rows[-1]["project"]
    assert result["draft"] is None and result["plan_generations"][-1]["critic_error_code"]
    assert client.get(op).json()["status"] == "completed"


def test_disconnect_after_meta_is_not_a_stop(request):
    client, _ = request.getfixturevalue("project_client")
    p = ready(client)
    root, op, url, body = stream(p, extra="&proposal_only=true")

    async def disconnect():
        http = Request({"type": "http", "query_string": url.split("?")[1].encode(), "state": {"owner_uid": None}})
        response = await projects.stream_project_operation(p["id"], "plan", RevisionRequest(**body),
                                                           proposal_only=True, http=http)
        iterator = response.body_iterator
        assert json.loads(await anext(iterator))["type"] == "meta"
        await asyncio.wait_for(iterator.aclose(), 5)

    asyncio.run(disconnect())
    assert client.get(op).json()["status"] == "completed"
    assert client.get(root).json()["plan_generations"][-1]["critic_status"] == "reviewed"


@pytest.mark.parametrize("lost_worker", [False, True])
def test_stop_between_planner_and_critic_or_lost_worker(request, monkeypatch, lost_worker):
    client, provider = request.getfixturevalue("project_client")
    p = ready(client)
    root, op, url, body = stream(p)
    count = len(provider.requests)

    def at_checkpoint(_generation, **kwargs):
        if kwargs.get("checkpoint"):
            client.post(op + "/cancel").raise_for_status()
            if lost_worker:
                from app.application import stream_operations
                future = stream_operations.now() + 700
                monkeypatch.setattr(stream_operations, "now", lambda: future)

    monkeypatch.setattr(projects, "trace_saved_plan", at_checkpoint)
    events(client.post(url, json=body), op, "error" if lost_worker else "cancelled")
    assert [r.stage for r in provider.requests[count:]] == ["planning"]
    assert client.get(op).json()["status"] == ("interrupted" if lost_worker else "cancelled")
    saved = client.get(root).json()
    assert saved["plan_generations"][-1]["critic_status"] == "failed" and saved["draft"] is None


@pytest.mark.parametrize("flag", ["FIRSTFRAME_STREAM_CANCEL", "FIRSTFRAME_STORY_STREAM_V2"])
def test_disabled_capability_or_v1(request, monkeypatch, flag):
    client, _ = request.getfixturevalue("project_client")
    p = ready(client)
    root, op, url, body = stream(p)
    monkeypatch.setenv(flag, "false")
    rows = [json.loads(line) for line in client.post(url, json=body).text.splitlines() if line.strip()]
    assert rows[-1]["type"] == "result" and rows[-1]["project"] == client.get(root).json()
    if flag == "FIRSTFRAME_STREAM_CANCEL":
        assert rows[0]["capabilities"] == [] and client.get(op).json()["status"] == "completed"
    else:
        assert rows[0]["type"] == "progress" and client.get(op).status_code == 404


def test_slow_reader_keeps_the_checkpoint():
    from types import SimpleNamespace

    done = Event()

    def burst():
        projects.checkpoint_listener.get()({"type": "checkpoint"})
        for _ in range(100):
            projects.report_progress("evaluation", "active")
        done.set()
        return SimpleNamespace(model_dump=lambda **kwargs: {})

    async def drain():
        protocol = SimpleNamespace(meta={"type": "meta"}, request=SimpleNamespace(request_id="x"), progress=lambda _: None)
        stream = projects.project_stream(burst, checkpoints=True, protocol=protocol)
        assert await asyncio.to_thread(done.wait, 5)
        return [json.loads(line)["type"] async for line in stream.body_iterator]

    kinds = asyncio.run(drain())
    assert kinds.count("checkpoint") == 1 and kinds[-1] == "result" and len(kinds) <= 33
