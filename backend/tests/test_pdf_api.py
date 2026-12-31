import pytest
from fastapi.testclient import TestClient
from test_authentication import bearer, signed_in  # noqa: F401
from test_pdf_contract import sample
from test_pdf_validation import film
from test_screenplay_import_api import FLAG, URL

from app.api.routes import projects
from app.main import create_app

PDF = "FIRSTFRAME_SCREENPLAY_PDF_IMPORT"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv(FLAG, "true")
    monkeypatch.setenv(PDF, "true")
    return TestClient(create_app())


def test_pdf_flags(client, monkeypatch):
    for name in (FLAG, PDF):
        monkeypatch.delenv(name)
        assert client.post(URL, json=sample()).status_code == 404
        monkeypatch.setenv(name, "true")
    assert client.get("/api/projects").json() == []


def test_retry_and_source_after_rollback(client, monkeypatch):
    data = sample()
    created = client.post(URL, json=data)
    assert created.status_code == 201
    project = created.json()
    assert "raw_text" not in project
    assert project["scene_outline"]["source"]["import_schema_version"] == 2
    assert project["screenplay_versions"][0]["screenplay"] == project["screenplay"]
    replay = client.post(URL, json=data)
    assert replay.status_code == 200 and replay.json() == project
    assert client.post(URL, json=data | {"page_ends": [3]}).status_code == 409
    monkeypatch.setenv(PDF, "false")
    assert client.get(URL + "/" + data["request_id"]).json() == {"project_id": project["id"]}
    result = client.get("/api/projects/" + project["id"] + "/import-source")
    assert result.headers["cache-control"] == "no-store"
    source = result.json()
    for key in ("raw_text", "page_ends", "edits", "decoder_version", "schema_version", "format"):
        assert source[key] == data[key]
    block = source["screenplay"]["scenes"][0]["blocks"][0]
    assert block["text"] == "Lên rồi!"
    assert source["mapping"][-1]["block_id"] == block["id"]


@pytest.mark.parametrize("count,blocks", [(101, 12), (1, 500)])
def test_long_readback(client, count, blocks):
    result = client.post(URL, json=film(count, blocks))
    assert result.status_code == 201
    project = result.json()
    saved = client.get("/api/projects/" + project["id"]).json()
    assert saved == project
    assert len(saved["screenplay"]["scenes"]) == count
    assert len(saved["screenplay"]["scenes"][-1]["blocks"]) == blocks


def test_storage_failure(client):
    data = sample()
    assert client.get(URL + "/" + data["request_id"]).status_code == 404
    with projects.get_project_store()._connect() as db:
        db.execute("""CREATE TRIGGER fail_pdf BEFORE INSERT ON screenplay_imports
                      BEGIN SELECT RAISE(ABORT, 'injected failure'); END""")
    assert client.post(URL, json=data).status_code == 503
    assert client.get("/api/projects").json() == []
    assert client.get(URL + "/" + data["request_id"]).status_code == 404


def test_owner(signed_in, monkeypatch):  # noqa: F811
    monkeypatch.setenv(FLAG, "true")
    monkeypatch.setenv(PDF, "true")
    data = sample()
    result = signed_in.post(URL, json=data, headers=bearer("alice"))
    assert result.status_code == 201
    for path in (URL + "/" + data["request_id"], "/api/projects/" + result.json()["id"] + "/import-source"):
        assert signed_in.get(path, headers=bearer("bob")).status_code == 404
        assert signed_in.get(path, headers=bearer("alice")).status_code == 200
    assert not signed_in.app.state.ai_request_quota._counts


def test_no_private_errors(client, caplog):
    data = sample()
    for change in ({"title": "secret"}, {"raw_text": "secret"}, {"pdf": "secret"}):
        response = client.post(URL, json=data | change)
        assert response.status_code in (409, 422)
        assert "secret" not in response.text and "secret" not in caplog.text
    assert client.get("/api/projects").json() == []


def opening():
    data = sample()
    scene = data["reviewed"]["scenes"][0]
    scene["action"] = "FADE IN"
    scene["blocks"].insert(0, {"kind": "action", "text": "FADE IN", "speaker": ""})
    data.update(raw_text="FADE IN\n1\nNỘI. NHÀ\n1\nMẸ\nLên rồi!", page_ends=[6], edits=[],
                segments=[{"from": 1, "to": 1, "scene": 0, "block": 0, "role": "action"},
                          *[{"from": n, "to": n, "role": "source"} for n in (2, 3, 4)],
                          {"from": 5, "to": 5, "scene": 0, "block": 1, "role": "speaker"},
                          {"from": 6, "to": 6, "scene": 0, "block": 1, "role": "dialogue"}],
                decisions=[{"scene": 0, "heading": scene["heading"]},
                           *[{"from": n, "keep_source_only": True} for n in (2, 3, 4)]])
    return data


@pytest.mark.parametrize("kind", ["copied", "new", "edited", "before_action"])
def test_opening_heading_origin(client, kind):
    data = opening()
    if kind == "new":
        data["decisions"][0]["heading"] = "INT. TRAIN"
        data["reviewed"]["scenes"][0].update(heading="INT. TRAIN", outline_title="INT. TRAIN")
    elif kind == "edited":
        data["edits"] = [{"line": 3, "text": "INT. TRAIN"}]
    elif kind == "before_action":
        data["raw_text"] = "NỘI. NHÀ\n1\nFADE IN\n1\nMẸ\nLên rồi!"
        data["segments"][0] = {"from": 1, "to": 1, "role": "source"}
        data["segments"][2] = {"from": 3, "to": 3, "scene": 0, "block": 0, "role": "action"}
        data["decisions"][2]["from"] = 1
    response = client.post(URL, json=data)
    assert response.status_code == 201
    project = response.json()
    script = project["screenplay"]
    expected = "legacy_unknown" if kind == "copied" else "author_input"
    for part, field in [(script, "heading"), (project["scene_outline"], "title"),
                        (script["source_outline"], "title")]:
        origins = [v["origin"] for k, v in part["provenance"].items() if k.endswith(":" + field)]
        assert origins == [expected]
    assert client.post(URL, json=data).json()["id"] == project["id"]
