from io import BytesIO
from uuid import uuid4

import pytest
from pypdf import PdfReader
from test_long_screenplay_read import long_snapshot
from test_projects import project_client  # noqa: F401
from test_screenplay_selection import select
from test_screenplays import edit

from app.api.routes import projects


def seed(client, data):
    projects.get_project_store().create(data)
    path = f"/api/projects/{data['id']}"
    return path, client.get(path).json()


def update(project):
    body = edit(project)
    body["scene_outline"] = {
        key: project["scene_outline"][key] for key in ("id", "version", "scenes")
    }
    return body


def test_last_scene_edit_restore_and_export(project_client):  # noqa: F811
    client, provider = project_client
    url, original = seed(client, long_snapshot(101, 12))
    body = update(original)
    body.update(save_mode="autosave", edit_session_id=str(uuid4()), save_id=str(uuid4()))
    body["screenplay"]["scenes"][-1]["blocks"][-1]["text"] = "Cửa đã mở."
    response = client.put(url, json=body)
    assert response.status_code == 200
    saved = response.json()
    assert client.put(url, json=body).json() == saved
    assert client.put(url, json=update(original)).status_code == 409
    assert client.get(url).json() == saved
    assert saved["screenplay_versions"] == original["screenplay_versions"]
    assert saved["screenplay"]["scenes"][:-1] == original["screenplay"]["scenes"][:-1]
    current = saved
    for version in ("current", original["import_version_id"]):
        selected = select(client, current, version)[0]
        assert selected.status_code == 200
        current = selected.json()
        selection = current["screenplay_handoff"]["id"]
        pdf = client.get(f"{url}/screenplay-selections/{selection}/pdf")
        assert pdf.status_code == 200
        text = "".join(page.extract_text() for page in PdfReader(BytesIO(pdf.content)).pages)
        assert "INT. ROOM 100" in text
        assert ("Cửa đã mở." in text) == (version == "current")
    restored = client.post(
        f"{url}/screenplay-versions/{version}/restore", json={"revision": current["revision"]}
    ).json()
    assert restored["screenplay"]["scenes"] == original["screenplay"]["scenes"]
    assert restored["screenplay_versions"][-1]["screenplay"] == saved["screenplay"]
    assert not provider.requests


def test_outline_and_large_scene_edit(project_client):  # noqa: F811
    client, _ = project_client
    url, original = seed(client, long_snapshot(3, 201))
    body = update(original)
    body["scene_outline"]["scenes"][-1]["action"] = "Ra sân."
    body["screenplay"]["scenes"][1]["blocks"][-1]["text"] = "Xin chào."
    saved = client.put(url, json=body)
    assert saved.status_code == 200
    data = client.get(url).json()
    assert data["scene_outline"]["scenes"][-1]["action"] == "Ra sân."
    assert data["screenplay"]["scenes"][1]["blocks"][-1]["text"] == "Xin chào."
    assert not data["screenplay_source_is_current"]


@pytest.mark.parametrize("target", ["scene_outline", "screenplay"])
def test_cannot_expand_v1_from_client(project_client, target):  # noqa: F811
    client, _ = project_client
    seed_data = long_snapshot(1, 1)
    for outline in [
        seed_data["scene_outline"],
        seed_data["screenplay"]["source_outline"],
        seed_data["screenplay_versions"][0]["screenplay"]["source_outline"],
    ]:
        del outline["source"]["import_schema_version"]
    url, old = seed(client, seed_data)
    body = update(old)
    if target == "scene_outline":
        body[target]["scenes"] = long_snapshot(61, 1)[target]["scenes"]
    else:
        body[target]["scenes"][0]["blocks"] = long_snapshot(1, 201)[target]["scenes"][0]["blocks"]
    assert client.put(url, json=body).status_code == 422
    assert client.get(url).json() == old


@pytest.mark.parametrize(
    "endpoint",
    ["screenplay-reviews", "screenplay-proposals", "scene-suggestions", "scene-sketches"],
)
def test_feature_ai_is_blocked_before_proposal(project_client, endpoint):  # noqa: F811
    client, provider = project_client
    url, old = seed(client, long_snapshot(61, 1))
    body = {"revision": old["revision"], "request_id": str(uuid4())}
    if endpoint == "scene-sketches":
        body["scene_id"] = old["scene_outline"]["scenes"][0]["id"]
    elif endpoint == "scene-suggestions":
        body["mode"] = "append"
    else:
        body["target_scene_id"] = old["screenplay"]["scenes"][-1]["id"]
    result = client.post(f"{url}/{endpoint}", json=body)
    assert result.status_code == 422
    assert result.json()["code"] == "feature_ai_unavailable"
    assert client.get(url).json() == old
    assert not provider.requests


def test_long_autosave_growth(project_client, tmp_path):  # noqa: F811
    client, provider = project_client
    url, project = seed(client, long_snapshot(101, 12))
    session = str(uuid4())
    db = tmp_path / "projects.sqlite3"
    before = db.stat().st_size
    for i in range(20):
        body = update(project)
        body.update(save_mode="autosave", edit_session_id=session, save_id=str(uuid4()))
        body["screenplay"]["scenes"][-1]["blocks"][-1]["text"] = f"Lần sửa {i}"
        result = client.put(url, json=body)
        assert result.status_code == 200
        project = result.json()
        assert len(project["screenplay_versions"]) == 1
    saved = client.get(url).json()
    assert saved["screenplay"]["scenes"][-1]["blocks"][-1]["text"] == "Lần sửa 19"
    assert saved["screenplay_versions"][0]["id"] == saved["import_version_id"]
    assert not provider.requests
    print("Synthetic 20 autosaves (bytes)", before, db.stat().st_size, len(result.content))


def test_legacy_edit_cannot_supply_a_feature_marker(project_client):  # noqa: F811
    client, _ = project_client
    url, project = seed(client, long_snapshot())
    body = update(project)
    body["scene_outline"]["source"] = project["scene_outline"]["source"]
    assert client.put(url, json=body).status_code == 422
    assert client.get(url).json() == project
