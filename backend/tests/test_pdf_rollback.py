"""Local reversible acceptance check with a new SQLite store per test."""
from io import BytesIO
from uuid import uuid4

from pypdf import PdfReader
from test_long_screenplay_edit import update
from test_pdf_api import PDF, client  # noqa: F401
from test_pdf_validation import film
from test_screenplay_import_api import FLAG, URL
from test_screenplay_selection import select

from app.api.routes import projects
from app.application.import_store import ImportStore
from app.application.project_store import ProjectStore


def test_disable_edit_export_restore(client, monkeypatch, tmp_path):  # noqa: F811
    data = film(115, 24, "Cửa mở. Ánh sáng tràn vào.")
    data["page_ends"] = [25 * i for i in range(1, 116)]
    response = client.post(URL, json=data)
    assert response.status_code == 201
    old = response.json()
    path = "/api/projects/" + old["id"]
    version = old["import_version_id"]
    for flag in (PDF, FLAG):
        monkeypatch.setenv(flag, "false")
        assert client.post(URL, json=data).status_code == 404
        assert client.get(URL + "/" + data["request_id"]).json() == {"project_id": old["id"]}
        assert client.get(path).json() == old
    source = client.get(path + "/import-source").json()
    assert source["raw_text"] == data["raw_text"]
    assert source["page_ends"] == data["page_ends"]
    body = update(old)
    body.update(save_mode="autosave", edit_session_id=str(uuid4()), save_id=str(uuid4()))
    body["screenplay"]["scenes"][-1]["blocks"][-1]["text"] = "Đóng cửa."
    saved = client.put(path, json=body)
    assert saved.status_code == 200
    current = client.get(path).json()
    assert current == saved.json()
    for key in ("current", version):
        selected = select(client, current, key)[0]
        assert selected.status_code == 200
        current = selected.json()
        selection = current["screenplay_handoff"]["id"]
        pdf = client.get(f"{path}/screenplay-selections/{selection}/pdf")
        assert pdf.status_code == 200
        last = PdfReader(BytesIO(pdf.content)).pages[-1].extract_text()
        assert ("Đóng cửa." in last) == (key == "current")
    store = projects.get_project_store()
    recovery = ProjectStore(tmp_path / "restored.sqlite3")
    assert recovery.path != store.path
    with store._connect() as original, recovery._connect() as restored:
        original.backup(restored)
        assert restored.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    recovered = ImportStore(recovery)
    assert recovered.lookup(data["request_id"], None) == old["id"]
    assert recovered.source(old["id"], None) == source
    assert recovery.get(old["id"])["screenplay"] == current["screenplay"]
