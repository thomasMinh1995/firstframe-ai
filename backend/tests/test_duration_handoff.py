from io import BytesIO
from uuid import uuid4

import pytest
from pypdf import PdfReader
from test_draft_runs import complete, drafting  # noqa: F401
from test_langfuse_export import langfuse, staging  # noqa: F401
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_scene_outline import scene, update
from test_screenplay_selection import select
from test_screenplays import start
from test_workflow_trace import events, sink  # noqa: F401

from app.application.workflow_tracing import TRACE_ID_HEADER


def timed(client, target="150"):
    p = start_project(client)
    url = "/api/projects/" + p["id"]
    body = {**payload(p), "constraints": [f"Thời lượng mục tiêu: {target} giây."]}
    return url, client.put(url, json=body).json()


def automatic(client, url, p):
    uid = str(uuid4())
    r = client.post(url + "/draft-runs", json={"revision": p["revision"], "request_id": uid})
    assert r.status_code == 200, r.text
    return url + "/draft-runs/" + uid


def test_resume_requires_same_duration(drafting):
    client, providers = drafting
    url, p = timed(client)
    run = automatic(client, url, p)
    c = client.get(run + "/candidate").json()
    edited = {**payload(p), "constraints": ["Target duration: 180 seconds."]}
    assert client.put(url, json=edited).status_code == 200
    answer = {"candidate_revision": c["revision"], "answers": [""] * len(c["project"]["answers"])}
    assert client.post(run + "/continue", json=answer).status_code == 409
    assert not providers[2].requests and client.get(run + "/candidate").json() == c


def test_auto_duration_across_resume_selection_and_frozen_pdf(sink, drafting):
    client, _ = drafting
    url, p = timed(client, "149-153")
    run = automatic(client, url, p)
    _, c = complete(client, run)
    chosen = client.post(run + "/adopt", json={"revision": p["revision"], "candidate_revision": c["revision"]})
    selected = select(client, chosen.json())[0].json()
    pdf_url = url + "/screenplay-selections/" + selected["screenplay_handoff"]["id"] + "/pdf"
    pdf = client.get(pdf_url)
    assert "2:29–2:33" in PdfReader(BytesIO(pdf.content)).pages[0].extract_text()
    assert client.put(url, json={**payload(selected), "constraints": []}).status_code == 200
    assert client.get(pdf_url).content == pdf.content
    rows = list(events(sink, pdf.headers[TRACE_ID_HEADER]))
    for stage in ("brief", "resume", "plan_applied", "outline_applied", "selection", "pdf"):
        targets = [r["metadata"].get("target_film_seconds") for r in rows if r["name"] == stage]
        assert targets and set(targets) == {151}, (stage, targets)
    scenes = [r["metadata"]["target_scene_seconds"] for r in rows if r["name"] == "writer"]
    assert len(scenes) == 2 and sum(scenes) == 151


@pytest.mark.parametrize("new_constraints", [[], ["Target duration: 180 seconds."]])
def test_change_duration_preserves_plan_history_and_blocks_old_outline(sink, project_client, new_constraints):
    client, _ = project_client
    url, p = timed(client)
    planned = develop_project(client, p)
    outline = client.post(url + "/scene-outline", json={"revision": planned["revision"]}).json()
    saved = client.put(url, json=update(outline, [scene("Một bữa cơm")])).json()
    data = {**payload(saved), "constraints": new_constraints}
    changed = client.put(url, json=data).json()
    assert start(client, changed).status_code == 409
    assert any(v["draft"] == planned["draft"] and v["constraints"] == p["constraints"] for v in changed["versions"])
    rows = list(events(sink, saved["scene_outline"]["source"]["workflow_trace_id"]))
    assert any(row["name"] == "outline_applied" and row["metadata"]["target_film_seconds"] == 150 for row in rows)


def test_resume_rejects_retargeting_and_keeps_previous_selection(drafting):
    client, _ = drafting
    url, p = timed(client)
    body = {"revision": p["revision"], "request_id": str(uuid4()),
            "revision_instructions": "Thời lượng mục tiêu: 301 giây."}
    assert client.post(url + "/draft-runs", json=body).status_code == 422
    assert client.get(url).json()["revision"] == p["revision"]


def test_duration_trace_rejects_non_numeric_metadata(sink):
    from app.application.trace_policy import export_fields
    bad = {"target_scene_seconds": "secret", "scene_number": True, "target_film_seconds": 421,
           "target_min_seconds": -2, "target_max_seconds": 2.5}
    assert not export_fields({"name": "writer", "metadata": bad}).get("metadata")


def test_old_selection_requires_explicit_version(project_client):
    client, _ = project_client
    url, p = timed(client)
    plan = develop_project(client, p)
    changed = client.put(url, json={**payload(plan), "constraints": ["Target duration: 301 seconds."]}).json()
    assert changed["draft"] is None
    old = next(v for v in changed["versions"] if v["draft"] == plan["draft"])
    source = {"revision": changed["revision"]}
    assert client.post(url + "/scene-outline", json=source).status_code == 422
    selected = client.post(url + "/scene-outline", json={**source, "source_version_id": old["id"]})
    assert selected.json()["scene_outline"]["source"]["context"]["constraints"] == p["constraints"]


def test_replan_requires_confirmation_and_archives_outline_and_script(project_client):
    client, _ = project_client
    url, p = timed(client)
    plan = develop_project(client, p)
    outline = client.post(url + "/scene-outline", json={"revision": plan["revision"]}).json()
    saved = client.put(url, json=update(outline, [scene("Cơm tối")])).json()
    old = start(client, saved).json()
    changed = client.put(url, json={**payload(old), "constraints": ["Target duration: 180 seconds."]}).json()
    current = develop_project(client, changed)
    source = {"revision": current["revision"]}
    assert client.post(url + "/scene-outline", json=source).status_code == 409
    new = client.post(url + "/scene-outline", json={**source, "replace_outline_id": old["scene_outline"]["id"]})
    assert new.status_code == 200
    assert new.json()["scene_versions"][-1]["outline"] == old["scene_outline"]
    assert new.json()["screenplay_versions"][-1]["screenplay"] == old["screenplay"]
    assert new.json()["scene_outline"]["source"]["context"]["constraints"] == changed["constraints"]
    assert not new.json()["scene_outline"]["scenes"] and new.json()["screenplay"] is None
