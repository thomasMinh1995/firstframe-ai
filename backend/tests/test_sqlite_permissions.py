import os
import sqlite3
from contextlib import closing
from stat import S_IMODE

import pytest

from app.application.dataset import DatasetStore
from app.application.project_store import ProjectStore

pytestmark = pytest.mark.skipif(os.name != "posix", reason="POSIX file permissions")


def test_new_project_and_recording_databases_are_private(tmp_path):
    project = ProjectStore(tmp_path / "projects" / "projects.sqlite3")
    records = DatasetStore(tmp_path / "recordings")
    assert project.list() == []
    assert records.records() == []
    for path in (project.path, records.database):
        assert S_IMODE(path.stat().st_mode) == 0o600
        assert S_IMODE(path.parent.stat().st_mode) == 0o700


def test_existing_database_and_wal_files_are_private_on_read(tmp_path):
    path = tmp_path / "projects.sqlite3"
    store = ProjectStore(path)
    project = {
        "id": "645b91d5-8245-45aa-8482-2d8c607e460a",
        "revision": 0,
        "title": "SQLite fixture",
        "updated_at": "2026-12-07T00:00:00+00:00",
    }
    store.create(project)
    with closing(sqlite3.connect(path)) as live, live:
        assert live.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",)
        live.execute("UPDATE projects SET owner_uid = ? WHERE id = ?", ("author", project["id"]))
        live.commit()
        files = (path, path.with_suffix(".sqlite3-wal"), path.with_suffix(".sqlite3-shm"))
        for file in files:
            file.chmod(0o644)

        assert store.get(project["id"]) == project
        assert [S_IMODE(file.stat().st_mode) for file in files] == [0o600] * 3
