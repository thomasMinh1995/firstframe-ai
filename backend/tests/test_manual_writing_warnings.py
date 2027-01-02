"""Manual screenplay starts use the saved outline. No generated plan or real provider."""
# ruff: noqa: F811  # project_client is a shared pytest fixture.
from uuid import uuid4

import pytest
from test_projects import payload, project_client  # noqa: F401
from test_scene_outline import update
from test_screenplays import block, edit

from app.api.routes import projects, screenplays
from app.application.outline_cuts import outline_cut_problem

SHORT = "Phim gồm đúng 2 cảnh. Lan mang ô về tiệm."
CUT = "Lan mang ô về tiệm. Cắt khi Lan khép ô."
ACTION = "Lan khép ô. Lan bước vào tiệm."


def ok(response):
    assert response.status_code == 200, response.text
    return response.json()


def outline(client, idea=SHORT, actions=(ACTION,)):
    p = client.post("/api/projects").json()
    url = f"/api/projects/{p['id']}"
    draft = {"title": "Chiếc ô", "logline": "", "sections": [
        {"title": "Beginning", "purpose": "", "content": ACTION},
        {"title": "Middle", "purpose": "", "content": ""},
        {"title": "Ending", "purpose": "", "content": ""},
    ]}
    p = ok(client.put(url, json={**payload(p), "idea": idea, "draft": draft}))
    assert p["analysis"] is None
    p = ok(client.post(url + "/scene-outline", json={"revision": p["revision"]}))
    scenes = [{"id": str(uuid4()), "title": "Tiệm xe", "action": text} for text in actions]
    return url, ok(client.put(url, json=update(p, scenes)))


def start(p):
    return {"revision": p["revision"], "request_id": str(uuid4())}


def warning(client, url, p, body):
    response = client.post(url + "/screenplay", json=body)
    assert response.status_code == 422, response.text
    assert response.json()["code"] == "manual_writing_warning", response.text
    assert ok(client.get(url)) == p
    return response.json()["params"]


@pytest.mark.parametrize("idea,codes", [
    (SHORT, ["scene_count_below_minimum"]),
    (CUT, ["cut_point"]),
    ("Phim gồm đúng 2 cảnh. " + CUT, ["scene_count_below_minimum", "cut_point"]),
])
def test_manual_confirmation_only_opens_saved_scenes(project_client, monkeypatch, idea, codes):
    client, provider = project_client
    url, p = outline(client, idea)
    body = start(p)
    params = warning(client, url, p, body)
    source = p["scene_outline"]
    assert params["confirmation"] == {
        "revision": p["revision"], "outline_id": source["id"],
        "outline_version": source["version"], "codes": codes,
    }
    assert params["scene_count"] == 1
    if "scene_count_below_minimum" in codes:
        assert params["minimum_scenes"] == 2
    body["confirmation"] = params["confirmation"]
    saved = ok(client.post(url + "/screenplay", json=body))
    script = saved["screenplay"]
    assert saved["manual_warning_screenplay_ids"] == [script["id"]]
    assert "manual_warning_screenplay_ids" not in projects.dataset_snapshot(projects.load_project(p["id"]))
    assert script["source_outline"] == source
    assert [s["source_scene_id"] for s in script["scenes"]] == [source["scenes"][0]["id"]]
    assert script["scenes"][0]["blocks"] == []
    assert ok(client.post(url + "/screenplay", json=body)) == saved

    # Both draft automation and Writer must still see the original restriction.
    frozen = projects.load_project(p["id"]).screenplay.source_outline
    assert outline_cut_problem(frozen.source.context, frozen.scenes)
    monkeypatch.setattr(screenplays, "get_screenplay_provider", lambda: pytest.fail("Writer started"))
    write = {**start(saved), "target_scene_id": script["scenes"][0]["id"]}
    result = client.post(url + "/screenplay-proposals", json=write)
    assert result.status_code == 422 and result.json()["code"] != "manual_writing_warning"
    assert ok(client.get(url)) == saved
    assert not provider.requests


def test_stale_confirmation_cannot_be_replayed_with_new_revision(project_client):
    client, _ = project_client
    url, p = outline(client)
    body = start(p)
    confirmation = warning(client, url, p, body)["confirmation"]
    for change in ({"revision": 0}, {"outline_id": str(uuid4())}, {"outline_version": 99},
                   {"codes": ["cut_point"]}):
        result = client.post(url + "/screenplay", json={**body, "confirmation": {**confirmation, **change}})
        assert result.status_code == 409
    for change in ({"codes": ["ignore_all"]}, {"codes": []}, {"force": True}, {"outline_version": True}):
        result = client.post(url + "/screenplay", json={**body, "confirmation": {**confirmation, **change}})
        assert result.status_code == 422
    bumped = ok(client.put(url, json={**payload(p), "title": "Tên khác"}))
    assert bumped["scene_outline"] == p["scene_outline"]
    assert client.post(url + "/screenplay", json={**start(bumped), "confirmation": confirmation}).status_code == 409
    rows = bumped["scene_outline"]["scenes"]
    rows[0]["title"] = "Tiệm xe mới"
    edited = ok(client.put(url, json=update(bumped, rows)))
    fresh = start(edited)
    stale = {**confirmation, "revision": edited["revision"]}
    assert client.post(url + "/screenplay", json={**fresh, "confirmation": stale}).status_code == 409
    assert ok(client.get(url)) == edited
    latest = warning(client, url, edited, fresh)["confirmation"]
    assert ok(client.post(url + "/screenplay", json={**fresh, "confirmation": latest}))["screenplay"]


@pytest.mark.parametrize("field,value", [
    ("title", " "), ("action", ""), ("title", "Cảnh\ufffd"), ("action", "Lan\u200b ngồi."),
])
def test_missing_scene_warning_never_masks_invalid_later_scene(project_client, field, value):
    client, _ = project_client
    url, p = outline(client, "Phim gồm đúng 3 cảnh.", (ACTION, "Lan quay lại."))
    confirmation = warning(client, url, p, start(p))["confirmation"]
    rows = p["scene_outline"]["scenes"]
    rows[1][field] = value
    changed = ok(client.put(url, json=update(p, rows)))
    forged = {**confirmation, "revision": changed["revision"], "outline_version": changed["scene_outline"]["version"]}
    for fields in ({}, {"confirmation": forged}):
        result = client.post(url + "/screenplay", json={**start(changed), **fields})
        assert result.status_code == 422 and result.json()["code"] == "invalid_request"
        assert "params" not in result.json()
    assert ok(client.get(url)) == changed


def test_cut_overrun_does_not_hide_damage_in_the_next_scene(project_client):
    client, _ = project_client
    url, p = outline(client, "Cảnh một dừng khi Hà buông tay khỏi chén.",
                     ("Hà buông tay khỏi chén. Hà bước đi.", "Bà ngồi xuống."))
    params = warning(client, url, p, start(p))
    assert params["confirmation"]["codes"] == ["cut_point"]
    rows = p["scene_outline"]["scenes"]
    rows[1]["action"] += "\ufffd"
    bad = ok(client.put(url, json=update(p, rows)))
    result = client.post(url + "/screenplay", json=start(bad))
    assert result.status_code == 422 and "Cảnh 2" in result.json()["detail"]
    assert "params" not in result.json()


@pytest.mark.parametrize("idea,actions", [
    ("Phim gồm đúng 1 cảnh.", (ACTION, "Lan ngồi.")),
    ("Phim gồm đúng 2 cảnh. Cảnh 2 dài 20 giây.", (ACTION,)),
    ("Phim gồm đúng 2 cảnh. Cảnh một chỉ có Mai.", (ACTION,)),
])
def test_hard_limits_and_other_rules_still_block(project_client, idea, actions):
    client, _ = project_client
    url, p = outline(client, idea, actions)
    result = client.post(url + "/screenplay", json=start(p))
    assert result.status_code == 422 and result.json()["code"] == "invalid_request", result.text
    assert ok(client.get(url)) == p


def test_changed_duration_and_imported_sources_cannot_use_manual_exception(project_client):
    client, _ = project_client
    url, p = outline(client)
    confirm = warning(client, url, p, start(p))["confirmation"]
    changed = ok(client.put(url, json={**payload(p), "constraints": ["Target duration: 180 seconds."]}))
    result = client.post(url + "/screenplay", json={
        **start(changed), "confirmation": {**confirm, "revision": changed["revision"]},
    })
    assert result.status_code == 409 and ok(client.get(url)) == changed

    url, p = outline(client)
    store = projects.get_project_store()
    data = store.get(p["id"])
    data["scene_outline"]["source"]["import_version_id"] = data["import_version_id"] = str(uuid4())
    store.save(data, p["revision"])
    imported = ok(client.get(url))
    blocked = client.post(url + "/screenplay", json=start(imported))
    assert blocked.status_code == 422 and "params" not in blocked.json()


def test_confirmation_is_not_an_ai_or_pdf_option(project_client):
    client, _ = project_client
    url, p = outline(client)
    body = start(p)
    body["confirmation"] = warning(client, url, p, body)["confirmation"]
    for endpoint, fields in [
        ("screenplay-proposals", {"target_scene_id": str(uuid4())}),
        ("screenplay-proposals/stream", {"target_scene_id": str(uuid4())}),
        ("screenplay-selections", {"source_version_id": "current"}),
        ("draft-runs", {}),
    ]:
        result = client.post(f"{url}/{endpoint}", json={**body, **fields})
        assert result.status_code == 422, result.text
        assert any(e["loc"][-1] == "confirmation" for e in result.json()["detail"])
    assert ok(client.get(url)) == p


def test_writer_checks_frozen_outline_and_replay_preserves_the_archive(project_client, monkeypatch):
    client, _ = project_client
    url, p = outline(client)
    first = start(p)
    first["confirmation"] = warning(client, url, p, first)["confirmation"]
    opened = ok(client.post(url + "/screenplay", json=first))
    data = edit(opened)
    data["screenplay"]["scenes"][0]["blocks"] = [block(text="Lan nhìn ra ngõ.")]
    written = ok(client.put(url, json=data))

    replacement = start(written)
    replacement["confirmation"] = warning(client, url, written, replacement)["confirmation"]
    replaced = ok(client.post(url + "/screenplay", json=replacement))
    assert replaced["screenplay_versions"][-1]["screenplay"] == written["screenplay"]
    assert ok(client.post(url + "/screenplay", json=first)) == replaced

    rows = replaced["scene_outline"]["scenes"]
    rows.append({"id": str(uuid4()), "title": "Ngõ", "action": "Lan về nhà."})
    complete = ok(client.put(url, json=update(replaced, rows)))
    monkeypatch.setattr(screenplays, "get_screenplay_provider", lambda: pytest.fail("Writer started"))
    result = client.post(url + "/screenplay-proposals", json={
        **start(complete), "target_scene_id": complete["screenplay"]["scenes"][0]["id"],
    })
    assert result.status_code == 422 and "1 cảnh" in result.json()["detail"]
    assert ok(client.get(url)) == complete
    clean = ok(client.post(url + "/screenplay", json=start(complete)))
    assert len(clean["screenplay"]["scenes"]) == 2
    assert clean["screenplay"]["id"] not in clean["manual_warning_screenplay_ids"]
    archived = next(v for v in clean["screenplay_versions"] if v["screenplay"] == written["screenplay"])
    restored = ok(client.post(f"{url}/screenplay-versions/{archived['id']}/restore",
                              json={"revision": clean["revision"]}))
    assert restored["screenplay"]["scenes"] == written["screenplay"]["scenes"]
    assert client.put(url, json={**payload(restored), "manual_warning_screenplay_ids": []}).status_code == 422
    result = client.post(url + "/screenplay-proposals", json={
        **start(restored), "target_scene_id": restored["screenplay"]["scenes"][0]["id"],
    })
    assert result.status_code == 422 and ok(client.get(url)) == restored
