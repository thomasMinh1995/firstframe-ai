import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from threading import Barrier

import pytest

from app.application.project_store import ProjectConflict, ProjectStore


def project(project_id: str) -> dict:
    return {"id": project_id, "revision": 7, "updated_at": "2026-11-29T00:00:00Z", "title": "Bản nháp"}


@pytest.fixture
def legacy_store(tmp_path):
    store = ProjectStore(tmp_path / "projects.sqlite3")
    original = project("legacy")
    payload = json.dumps(original, ensure_ascii=False)
    with closing(sqlite3.connect(store.path)) as connection, connection:
        connection.execute("CREATE TABLE projects (id TEXT PRIMARY KEY, revision INTEGER NOT NULL, data TEXT NOT NULL)")
        connection.execute("INSERT INTO projects VALUES (?, ?, ?)", ("legacy", original["revision"], payload))
    return store, original, payload


def test_legacy_database_opens_without_rewriting_or_claiming_data(legacy_store):
    store, original, payload = legacy_store
    assert store.get("legacy") == original
    with closing(sqlite3.connect(store.path)) as connection:
        assert connection.execute("SELECT owner_uid, revision, data FROM projects").fetchone() == (
            None, original["revision"], payload,
        )
    assert store.list() == [original]
    assert store.list(owner_uid="alice") == []
    assert not store.is_owned_by("legacy", "alice")


def test_list_and_owner_checks_use_stored_owner_without_leaking_it(tmp_path):
    store = ProjectStore(tmp_path / "projects.sqlite3")
    alice, bob, legacy = (project(key) for key in ("a", "b", "legacy"))
    assert store.create(alice, owner_uid="alice") == alice
    store.create(bob, owner_uid="bob")
    store.create(legacy)
    assert store.get("a") == alice
    assert store.list(owner_uid="alice") == [alice]
    assert store.list(owner_uid="bob") == [bob]
    assert {item["id"] for item in store.list()} == {"a", "b", "legacy"}
    assert store.is_owned_by("a", "alice")
    assert not store.is_owned_by("a", "bob")
    assert not store.is_owned_by("missing", "alice")
    assert not store.is_owned_by("legacy", "alice")


def test_assignment_is_explicit_and_only_happens_once(legacy_store):
    store, original, payload = legacy_store
    with pytest.raises(ValueError):
        store.assign_legacy_owner("legacy", "  ")
    store.assign_legacy_owner("legacy", "alice")
    with pytest.raises(ProjectConflict):
        store.assign_legacy_owner("legacy", "bob")
    with pytest.raises(ProjectConflict):
        store.assign_legacy_owner("missing", "bob")
    reopened = ProjectStore(store.path)
    assert reopened.list(owner_uid="alice") == [original]
    assert reopened.list(owner_uid="bob") == []
    with closing(sqlite3.connect(store.path)) as connection:
        assert connection.execute("SELECT owner_uid, revision, data FROM projects").fetchone() == (
            "alice", original["revision"], payload,
        )


def test_save_and_late_update_preserve_owner_and_revision_guard(tmp_path):
    store = ProjectStore(tmp_path / "projects.sqlite3")
    original = store.create(project("a"), owner_uid="alice")
    saved = store.save({**original, "title": "Bản đã sửa"}, original["revision"])
    with pytest.raises(ProjectConflict):
        store.save(original, original["revision"])
    updated = store.update("a", lambda item: item.update(review="Đã lưu góp ý"))
    assert updated["revision"] == saved["revision"] + 1
    assert updated["title"] == "Bản đã sửa"
    assert updated["review"] == "Đã lưu góp ý"
    assert store.list(owner_uid="alice") == [updated]
    assert store.list(owner_uid="bob") == []


def test_two_connections_can_open_the_same_legacy_store(legacy_store):
    store, original, _ = legacy_store
    ready = Barrier(2)

    def read():
        ready.wait(timeout=5)
        return ProjectStore(store.path).get("legacy")

    with ThreadPoolExecutor(max_workers=2) as workers:
        reads = [workers.submit(read), workers.submit(read)]
        assert [result.result(timeout=15) for result in reads] == [original, original]


@pytest.mark.parametrize("legacy", [True, False])
def test_owner_lookup_uses_index_after_migration(tmp_path, legacy_store, legacy):
    store = legacy_store[0] if legacy else ProjectStore(tmp_path / "fresh.sqlite3")
    row = store.create(project("one"), owner_uid="alice")
    assert store.list(owner_uid="alice") == [row]
    assert store.list(owner_uid="bob") == []
    with closing(sqlite3.connect(store.path)) as db:
        query = db.execute("EXPLAIN QUERY PLAN SELECT data FROM projects WHERE owner_uid = ?", ("alice",))
        assert "projects_owner_uid" in query.fetchone()[-1]
