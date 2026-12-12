"""Restore a synthetic selection and checkpoint without writing to the live store."""

import sqlite3
from contextlib import closing
from uuid import uuid4

from fastapi.testclient import TestClient
from test_authentication import bearer
from test_authentication import signed_in as signed_in  # noqa: PLC0414
from test_projects import payload
from test_screenplay_selection import select
from test_screenplays import block, edit, prepare, start

from app.api.routes import projects
from app.application.draft_run_store import DraftRunStore
from app.application.project_store import ProjectStore
from app.main import create_app


def test_staging_recovery_keeps_ownership_selection_and_checkpoint(
    signed_in, tmp_path, monkeypatch
):
    source = projects.get_project_store().path
    assert source.parent == tmp_path
    signed_in.headers.update(bearer("alice"))
    project = start(signed_in, prepare(signed_in)).json()
    url = "/api/projects/" + project["id"]
    data = edit(project)
    for scene in data["screenplay"]["scenes"]:
        scene["blocks"] = [block(text="Con đặt hộp cơm xuống.")]

    project = signed_in.put(url, json=data).json()
    saved = select(signed_in, project)[0].json()
    pdf = f"{url}/screenplay-selections/{saved['screenplay_handoff']['id']}/pdf"
    content = signed_in.get(pdf).content
    assert content.startswith(b"%PDF")

    run = str(uuid4())
    store = DraftRunStore(source)
    store.create_run(project["id"], run, saved["revision"], {}, "previous-process")
    store.change(
        project["id"],
        run,
        lambda r: r.update(
            candidate=projects.get_project_store().get(project["id"]), candidate_revision=1
        ),
    )
    checkpoint = store.get_run(project["id"], run)["candidate"]
    restored = tmp_path / "restore" / source.name
    restored.parent.mkdir(mode=0o700)
    with (
        closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as live,
        closing(sqlite3.connect(restored)) as copy,
    ):
        live.backup(copy)
        assert copy.execute("PRAGMA integrity_check").fetchall() == [("ok",)]

    monkeypatch.setattr(projects, "get_project_store", lambda: ProjectStore(restored))
    with TestClient(create_app()) as client:
        change = {**payload(saved), "title": "Kiểm tra khôi phục"}
        assert client.get(url, headers=bearer("bob")).status_code == 404
        assert client.put(url, headers=bearer("bob"), json=change).status_code == 404
        assert client.get(pdf, headers=bearer("bob")).status_code == 404
        assert client.get(f"{url}/draft-runs/{run}", headers=bearer("bob")).status_code == 404
        assert client.get(url, headers=bearer("alice")).json() == saved
        assert client.get(pdf, headers=bearer("alice")).content == content
        recovered = DraftRunStore(restored).get_run(project["id"], run)
        assert recovered["status"] == "interrupted" and recovered["candidate"] == checkpoint
        assert client.put(url, headers=bearer("alice"), json=change).status_code == 200
    assert ProjectStore(source).get(project["id"])["revision"] == saved["revision"]
    assert store.get_run(project["id"], run)["status"] == "running"
