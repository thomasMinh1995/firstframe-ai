"""M09/M10: only extend the exact saved screenplay and outline."""
from io import BytesIO
from uuid import uuid4

import pytest
from pypdf import PdfReader
from test_authentication import bearer, screenplay_sketch_request, signed_in, sketch_events  # noqa: F401
from test_duration_handoff import timed
from test_scene_suggestions import SceneProvider, suggest
from test_projects import project_client, payload, develop_project  # noqa: F401
from test_scene_outline import scene, update
from test_screenplay_selection import select
from test_screenplays import start, edit, block, prepare

from app.api.routes import projects


def append_request(p):
    script, outline = p["screenplay"], p["scene_outline"]
    return dict(mode="append", request_id=str(uuid4()), revision=p["revision"],
                screenplay_id=script["id"], screenplay_version=script["version"],
                outline_id=outline["id"], outline_version=outline["version"])


def extend(client, p, *extra):
    scenes = p["scene_outline"]["scenes"] + list(extra)
    response = client.put("/api/projects/" + p["id"], json=update(p, scenes))
    assert response.status_code == 200, response.text
    return response.json()


def manual_outline(client, idea):
    p = client.post("/api/projects").json()
    url = "/api/projects/" + p["id"]
    draft = {"title": "Thư nhà", "logline": "", "sections": [
        {"title": "Beginning", "purpose": "", "content": "Cha đặt thư."}]}
    p = client.put(url, json={**payload(p), "idea": idea, "draft": draft}).json()
    p = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    return url, p


def test_preserve_dialogue_and_both_pdf_sources(project_client):
    client, provider = project_client
    url, p = manual_outline(client, "Cha đợi con.")
    p = start(client, extend(client, p, scene("Bếp"))).json()
    body = edit(p)
    body["screenplay"]["scenes"][0].update(heading="Bếp sau mưa", blocks=[
        block(), block("dialogue", "  Con vẫn ở đây.\n  ")])
    p = client.put(url, json=body).json()
    p = select(client, p)[0].json()
    a = p["screenplay_handoff"]
    pdf = url + "/screenplay-selections/" + a["id"] + "/pdf"
    first = client.get(pdf).content
    p = extend(client, p, scene("Bếp"))
    assert not p["screenplay_source_is_current"]
    old, target = p["screenplay"], p["scene_outline"]
    req = append_request(p)
    result = client.post(url + "/screenplay", json=req)
    assert result.status_code == 200, result.text
    saved = result.json()
    script = saved["screenplay"]
    assert saved["revision"] == p["revision"] + 1
    assert saved["screenplay_versions"][:-1] == p["screenplay_versions"]
    assert saved["screenplay_versions"][-1]["screenplay"] == old
    assert (script["id"], script["version"], script["source_revision"]) == (req["request_id"], 1, p["revision"])
    assert script["source_outline"] == target and saved["screenplay_source_is_current"]
    assert script["scenes"][:1] == old["scenes"]
    new = script["scenes"][1]
    assert new["id"] != old["scenes"][0]["id"]
    assert new["source_scene_id"] == target["scenes"][1]["id"]
    assert new["heading"] == "Bếp" and not new["blocks"]
    heading_source = target["provenance"][f"m2:{new['source_scene_id']}:title"]
    assert script["provenance"] == {**old["provenance"], f"script:{new['id']}:heading": heading_source}
    assert saved["screenplay_handoff"] == a and select(client, saved)[0].status_code == 422
    assert client.get(url).json() == saved == client.post(url + "/screenplay", json=req).json()
    body = edit(saved)
    body["screenplay"]["scenes"][1]["blocks"] = [block(text="Lan mở cửa.")]
    written = client.put(url, json=body).json()
    assert client.post(url + "/screenplay", json=req).json() == written
    b = select(client, written)[0].json()["screenplay_handoff"]
    assert b["screenplay"] == written["screenplay"]
    assert client.get(pdf).content == first
    second = client.get(url + "/screenplay-selections/" + b["id"] + "/pdf").content
    text = " ".join(page.extract_text() for page in PdfReader(BytesIO(second)).pages)
    assert "Con vẫn ở đây." in text and "Lan mở cửa." in text
    assert not provider.requests


def test_replay_after_another_start_does_not_restore_or_duplicate(project_client):
    client, _ = project_client
    p = extend(client, start(client, prepare(client)).json(), scene("C"), scene("D"))
    url = "/api/projects/" + p["id"]
    req = append_request(p)
    saved = client.post(url + "/screenplay", json=req).json()
    assert saved["screenplay"]["scenes"][:2] == p["screenplay"]["scenes"]
    assert [s["heading"] for s in saved["screenplay"]["scenes"][2:]] == ["C", "D"]
    assert client.post(url + "/screenplay", json=append_request(p)).status_code == 409
    blank = start(client, saved).json()
    assert blank["screenplay_versions"][-1]["screenplay"] == saved["screenplay"]
    assert blank["screenplay"]["id"] != req["request_id"]
    assert client.post(url + "/screenplay", json=req).json() == blank
    for key in ("outline_version", "screenplay_version", "revision"):
        assert client.post(url + "/screenplay", json={**req, key: req[key] + 1}).status_code == 409
    assert client.get(url).json() == blank


def test_strict_contract_only_on_start(project_client):
    client, _ = project_client
    p = extend(client, start(client, prepare(client)).json(), scene())
    url = "/api/projects/" + p["id"]
    req = append_request(p)
    for key in ("screenplay_id", "outline_id", "screenplay_version", "outline_version", "revision", "request_id"):
        value = str(uuid4()) if key.endswith("_id") else req[key] + 1
        if key == "request_id":
            value = p["screenplay"]["id"]
        assert client.post(url + "/screenplay", json={**req, key: value}).status_code == 409
    for extra in ({"mode": "replace"}, {"scenes": []}, {"screenplay": p["screenplay"]},
                  {"outline_version": True}, {"revision": str(p["revision"])}, {"confirmation": {}}):
        assert client.post(url + "/screenplay", json={**req, **extra}).status_code == 422
    for key in req:
        partial = {k: v for k, v in req.items() if k != key}
        assert client.post(url + "/screenplay", json=partial).status_code == 422
    selection = {**req, "source_version_id": "current"}
    assert client.post(url + "/screenplay-selections", json=selection).status_code == 422
    assert client.get(url).json() == p


def test_only_exact_prefix_allowed(project_client):
    client, _ = project_client
    p = start(client, prepare(client)).json()
    url = "/api/projects/" + p["id"]
    a, b = p["scene_outline"]["scenes"]
    for scenes in ([a, b], [b, a, scene()], [a, scene(), b], [b, scene(), scene()],
                   [a, {**b, "location": "Sân"}, scene()], [a, {**b, "id": str(uuid4())}, scene()]):
        p = client.put(url, json=update(p, scenes)).json()
        assert client.post(url + "/screenplay", json=append_request(p)).status_code == 409
        assert client.get(url).json() == p
    p = client.put(url, json=update(p, [a, b, scene(" ")])).json()
    assert client.post(url + "/screenplay", json=append_request(p)).status_code == 422
    assert client.get(url).json() == p


@pytest.mark.parametrize("case", ["source", "outline", "mapping", "import", "missing", "attribution"])
def test_incompatible_snapshots_do_not_overwrite(project_client, case):
    client, _ = project_client
    p = extend(client, start(client, prepare(client)).json(), scene())
    url = "/api/projects/" + p["id"]
    store = projects.get_project_store()
    raw = store.get(p["id"])
    outline = raw["scene_outline"]
    if case == "source":
        outline["source"]["draft"]["title"] += "!"
    elif case == "outline":
        outline["id"] = str(uuid4())
    elif case == "mapping":
        raw["screenplay"]["scenes"][0]["source_scene_id"] = str(uuid4())
    elif case == "import":
        outline["source"]["import_version_id"] = str(uuid4())
        raw["screenplay"]["source_outline"]["source"] = outline["source"]
    elif case == "missing":
        raw["screenplay"] = None
    else:
        outline["provenance"][f"m2:{outline['scenes'][0]['id']}:title"]["origin"] = "ai_proposal"
    store.save(raw, raw["revision"])
    before = client.get(url).json()
    req = {**append_request(p), "revision": before["revision"], "outline_id": before["scene_outline"]["id"]}
    assert client.post(url + "/screenplay", json=req).status_code == 409
    assert client.get(url).json() == before


def test_text_budget_checked_before_archiving(project_client):
    client, _ = project_client
    p = start(client, prepare(client)).json()
    url = "/api/projects/" + p["id"]
    body = edit(p)
    a, b = body["screenplay"]["scenes"]
    a["heading"] = b["heading"] = "A"
    a["blocks"] = [block(text="x" * 10000) for _ in range(19)]
    b["blocks"] = [block(text="y" * 9998)]
    p = extend(client, client.put(url, json=body).json(), scene())
    assert client.post(url + "/screenplay", json=append_request(p)).status_code == 422
    assert client.get(url).json() == p


def test_reallocated_seconds_and_duration_conflict(project_client):
    client, _ = project_client
    url, p = timed(client)
    p = develop_project(client, p)
    p = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    p = start(client, extend(client, p, scene())).json()
    p = extend(client, p, scene())
    target = p["scene_outline"]["scene_budgets"]
    assert target != p["screenplay"]["source_outline"]["scene_budgets"]
    next_project = client.post(url + "/screenplay", json=append_request(p)).json()
    assert next_project["screenplay"]["source_outline"]["scene_budgets"] == target
    p = extend(client, next_project, scene())
    changed = client.put(url, json={**payload(p), "constraints": []}).json()
    assert client.post(url + "/screenplay", json=append_request(changed)).status_code == 409
    assert client.get(url).json() == changed


def test_author_accepts_suggested_scene_then_continues(project_client, monkeypatch):
    client, _ = project_client
    p = start(client, prepare(client)).json()
    url = "/api/projects/" + p["id"]
    scenes = p["scene_outline"]["scenes"]
    provider = SceneProvider()
    provider.count = 1
    monkeypatch.setattr(projects, "get_scene_provider", lambda: provider)
    ready = suggest(client, p, "append", scenes[-1]["id"])[0].json()
    proposal = ready["scene_proposals"][-1]
    data = update(ready, scenes + proposal["scenes"])
    p = client.put(url, json={**data, "scene_proposal_id": proposal["id"]}).json()
    saved = client.post(url + "/screenplay", json=append_request(p)).json()
    script = saved["screenplay"]
    assert script["scenes"][:2] == p["screenplay"]["scenes"]
    new = script["scenes"][-1]
    assert new["source_scene_id"] == proposal["scenes"][0]["id"] and new["blocks"] == []
    assert script["provenance"][f"script:{new['id']}:heading"]["origin"] == "ai_proposal"
    assert len(provider.requests) == 1


def test_illustration_stays_with_old_source_and_only_owner_can_append(screenplay_sketch_request):
    client, url, _, body, _ = screenplay_sketch_request
    path = url + "/screenplay-sketches"
    result = sketch_events(client.post(path + "/stream", json=body))[-1]["project"]
    image = body["request_id"]
    kept = client.post(f"{path}/{image}/keep", json={"revision": result["revision"]}).json()
    selected = select(client, kept)[0].json()
    assert selected["screenplay_handoff"]["screenplay_sketch_ids"] == {body["scene_id"]: image}
    p = extend(client, selected, scene())
    req = append_request(p)
    assert client.post(url + "/screenplay", headers=bearer("bob"), json=req).status_code == 404
    saved = client.post(url + "/screenplay", json=req).json()
    assert saved["screenplay_handoff"] == selected["screenplay_handoff"]
    assert saved["applicable_screenplay_sketch_ids"] == []
    preview = client.get(url + "/screenplay-illustrations?source_version_id=current").json()
    assert preview["screenplay_sketch_ids"] == {}


def test_append_cannot_bypass_scene_count_limit(project_client):
    client, _ = project_client
    url, p = manual_outline(client, "Phim gồm đúng 1 cảnh. Cha đợi con.")
    p = start(client, extend(client, p, scene())).json()
    p = extend(client, p, scene())
    response = client.post(url + "/screenplay", json=append_request(p))
    assert response.status_code == 422
    assert client.get(url).json() == p
