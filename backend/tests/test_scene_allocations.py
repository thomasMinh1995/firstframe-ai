"""Targets for the approved scenes, independent of how their titles are worded."""
import json

import pytest

from app.api.routes import screenplays
from app.application.workflow_tracing import draft_trace_id
from test_draft_runs import complete, drafting
from test_duration_handoff import automatic, timed
from test_langfuse_export import langfuse, staging
from test_projects import develop_project, project_client
from test_scene_outline import scene, update
from test_screenplay_writing import WritingProvider, generate
from test_screenplays import start
from test_workflow_trace import events, sink

SETUP = "Con đặt chén xuống."
CHANGE = "Cha thấy chén sứt. Cha đổi chén. Con lắc đầu rồi đặt hai chiếc cạnh nhau. Cha mỉm cười."


def saved(client, actions):
    url, p = timed(client, "301")
    p = develop_project(client, p)
    p = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    scenes = [{**scene(), "action": action} for action in actions]
    res = client.put(url, json=update(p, scenes))
    assert res.status_code == 200, res.text
    return url, res.json()


def budgets(p):
    outline = p["scene_outline"]
    return [outline["scene_budgets"][s["id"]] for s in outline["scenes"]]


@pytest.mark.parametrize("actions", [(SETUP, CHANGE), (CHANGE, SETUP)])
def test_time_follows_choice_after_reload_and_reorder(project_client, actions):
    client, _ = project_client
    url, p = saved(client, actions)
    shares = budgets(p)
    assert sum(shares) == 301 and shares[actions.index(CHANGE)] > shares[actions.index(SETUP)] + 1
    assert budgets(client.get(url).json()) == shares
    scenes = p["scene_outline"]["scenes"][::-1]
    scenes[0]["title"] = "Kết" * 40
    edited = client.put(url, json=update(p, scenes)).json()
    assert budgets(edited) == shares[::-1]


def test_edited_scene_recalculates_without_overwriting_neighbor(project_client):
    client, _ = project_client
    url, p = saved(client, [SETUP, SETUP])
    left, right = p["scene_outline"]["scenes"]
    p = client.put(url, json=update(p, [{**left, "action": CHANGE}, right])).json()
    assert p["scene_outline"]["scenes"][1] == right
    assert budgets(p)[0] > 151 and sum(budgets(p)) == 301


def test_manual_writer_receives_applied_budget(project_client, monkeypatch):
    client, _ = project_client
    url, p = saved(client, [SETUP, CHANGE])
    writer = WritingProvider()
    monkeypatch.setattr(screenplays, "get_screenplay_provider", lambda: writer)
    request = start(client, p)
    assert request.status_code == 200, request.text
    reply, _ = generate(client, request.json())
    assert reply.status_code == 200, reply.text
    assert json.loads(writer.requests[0].input_text)["target_scene_seconds"] == budgets(p)[0] < 150


@pytest.mark.parametrize("count", range(1, 7))
def test_auto_allocation_with_odd_target_matches_writer_and_trace(drafting, sink, monkeypatch, count):
    client, providers = drafting
    url, p = timed(client, "301")
    providers[1].count = count
    original = providers[1].request_structured

    def propose(request):
        result = original(request)
        for i, row in enumerate(result.output.scenes):
            row.action = CHANGE if i == count - 1 else SETUP
        return result

    monkeypatch.setattr(providers[1], "request_structured", propose)
    run = automatic(client, url, p)
    _, c = complete(client, run)
    expected = budgets(c["project"])
    assert len(expected) == count and sum(expected) == 301 and min(expected) > 0
    assert count == 1 or expected[-1] > expected[0]
    assert [json.loads(x.input_text)["target_scene_seconds"] for x in providers[2].requests] == expected
    response = client.post(run + "/adopt", json={"revision": p["revision"], "candidate_revision": c["revision"]})
    assert response.status_code == 200 and budgets(response.json()) == expected
    rows = list(events(sink, draft_trace_id(p["id"], run.rsplit("/", 1)[1])))
    assert [r["metadata"]["target_scene_seconds"] for r in rows if r["name"] == "writer"] == expected
    assert next(r for r in rows if r["name"] == "outline_raw")["metadata"]["status"] == "completed"


@pytest.mark.parametrize("first,expected", [(29, [29, 272]), (302, None)])
def test_explicit_scene_length_and_conflict(project_client, first, expected):
    from test_projects import payload

    client, _ = project_client
    url, p = timed(client, "301")
    constraints = [*p["constraints"], f"Cảnh một dài {first} giây. Cảnh hai hai người cùng quyết định."]
    p = client.put(url, json={**payload(p), "constraints": constraints}).json()
    p = develop_project(client, p)
    p = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    result = client.put(url, json=update(p, [scene(), scene()]))
    if expected:
        assert result.status_code == 200 and budgets(result.json()) == expected
    else:
        assert result.status_code == 422 and not client.get(url).json()["scene_outline"]["scenes"]


@pytest.mark.parametrize("lock,seconds", [("Cảnh một dài 29 giây.", 29),
                                          ("Ở cảnh một dài 1 phút 30 giây.", 90),
                                          ("Cảnh một dừng khi con đặt chén.", None)])
def test_partial_story_and_locked_duration(project_client, lock, seconds):
    from test_projects import payload

    client, _ = project_client
    url, p = timed(client, "301")
    constraints = [*p["constraints"], "Đúng hai cảnh.", lock, "Cảnh hai dừng khi cha mỉm cười."]
    p = client.put(url, json={**payload(p), "constraints": constraints}).json()
    p = develop_project(client, p)
    p = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    left = {**scene(), "action": SETUP}
    partial = client.put(url, json=update(p, [left]))
    assert partial.status_code == 200 and not partial.json()["scene_outline"].get("scene_budgets")
    assert start(client, partial.json()).status_code == 422
    p = client.put(url, json=update(partial.json(), [left, {**scene(), "action": CHANGE}])).json()
    if seconds:
        assert budgets(p) == [seconds, 301 - seconds]
    else:
        assert budgets(p)[1] > budgets(p)[0]
