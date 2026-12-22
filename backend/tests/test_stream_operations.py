import json
import multiprocessing
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from threading import Barrier

import pytest

from app.application.project_store import ProjectConflict, ProjectNotFound, ProjectStore

PROJECT = {"id": "p", "revision": 7, "title": "Bản nháp", "updated_at": "before"}
REQUEST = {"kind": "screenplay-reviews", "revision": 7, "target": {"script": "a", "scene": "s"},
           "inputs": {"text": "Bản viết không được sao chép", "ids": ["1", "2"]}}


@pytest.fixture
def db(tmp_path):
    store = ProjectStore(tmp_path / "projects.sqlite3")
    store.create(PROJECT, owner_uid="a")
    return store.path


def operations(path, project="p", owner="a"):
    return ProjectStore(path).stream_operations(project, owner_uid=owner)


def compete(path, gate, results):
    gate.wait(timeout=20)
    results.put(operations(path).claim("r", **REQUEST).worker)


def test_one_worker_across_processes(db):
    ctx = multiprocessing.get_context("spawn")
    gate, results = ctx.Barrier(2), ctx.Queue()
    children = [ctx.Process(target=compete, args=(db, gate, results)) for _ in range(2)]
    for child in children:
        child.start()
    for child in children:
        child.join(30)
        assert child.exitcode == 0
    assert sum(bool(results.get(timeout=3)) for _ in children) == 1
    assert operations(db).get("r").status == "running"


def test_reopen_and_match_exact_request_without_copying_content(db):
    ops = operations(db)
    worker = ops.claim("r", **REQUEST).worker
    assert ops.progress("r", worker, 2).progress == 2
    with pytest.raises(ProjectConflict):
        ops.progress("r", worker, 1)
    same = operations(db).claim("r", **{**REQUEST, "inputs": dict(reversed(REQUEST["inputs"].items()))})
    assert same.worker is None and same.progress == 2
    for change in [{"kind": "plan"}, {"revision": 8}, {"target": {"scene": "z"}}, {"inputs": {}}]:
        with pytest.raises(ProjectConflict):
            ops.claim("r", **{**REQUEST, **change})
    with pytest.raises(ProjectConflict):
        ops.claim("new", **{**REQUEST, "revision": 8})
    with closing(sqlite3.connect(db)) as c:
        row = c.execute("SELECT * FROM stream_operations").fetchone()
        assert REQUEST["inputs"]["text"] not in str(row)
    assert ProjectStore(db).get("p") == PROJECT


def test_permissions_and_same_id_in_other_project(db):
    ops = operations(db)
    worker = ops.claim("r", **REQUEST).worker
    ProjectStore(db).create({**PROJECT, "id": "q"}, owner_uid="a")
    for other in [operations(db, owner="b"), operations(db, owner=None), operations(db, "missing")]:
        with pytest.raises(ProjectNotFound):
            other.claim("r", **REQUEST)
        with pytest.raises(ProjectNotFound):
            other.get("r")
        with pytest.raises(ProjectNotFound):
            other.request_cancel("r")
        with pytest.raises(ProjectNotFound):
            other.finish("r", worker, "completed")
    second = operations(db, "q")
    with pytest.raises(ProjectNotFound):
        second.request_cancel("r")
    assert second.claim("r", **REQUEST).worker != worker
    with pytest.raises(ProjectConflict):
        second.finish("r", worker, "completed")
    assert ops.get("r").status == second.get("r").status == "running"


def test_cancel_and_finish_on_independent_connections(db):
    ops = operations(db)
    worker = ops.claim("r", **REQUEST, supports_cancel=True).worker
    gate = Barrier(2)

    def race(cancel):
        other = operations(db)
        gate.wait(timeout=10)
        if cancel:
            return other.request_cancel("r").status
        try:
            return other.finish("r", worker, "completed").status
        except ProjectConflict:
            return "fenced"

    with ThreadPoolExecutor(2) as pool:
        outcome = list(pool.map(race, [True, False]))
    assert outcome in (["completed", "completed"], ["cancel_requested", "fenced"])
    if outcome[1] == "fenced":
        ops.finish("r", worker, "cancelled")
    assert ops.request_cancel("r").status in ("completed", "cancelled")
    with pytest.raises(ProjectConflict):
        ops.finish("r", worker, "failed")


def test_cancel_is_idempotent_and_fences_late_save(db):
    ops = operations(db)
    worker = ops.claim("r", **REQUEST, supports_cancel=True).worker
    for _ in range(2):
        assert ops.request_cancel("r").status == "cancel_requested"
    with pytest.raises(ProjectConflict):
        ops.finish("r", worker, "completed", change=lambda p: p.update(title="late"))
    assert ops.finish("r", worker, "cancelled").status == "cancelled"
    assert ops.request_cancel("r").status == "cancelled"
    assert ProjectStore(db).get("p") == PROJECT


def test_atomic_result_and_rollback(db):
    ops = operations(db)
    worker = ops.claim("r", **REQUEST).worker

    def fail(project):
        project["title"] = "not saved"
        raise ValueError

    with pytest.raises(ValueError):
        ops.finish("r", worker, "completed", result_id="new", change=fail)
    assert ops.get("r").status == "running"
    assert ProjectStore(db).get("p") == PROJECT
    ops.finish("r", worker, "completed", result_id="new", change=lambda p: p.update(result="new"))
    assert ProjectStore(db).get("p")["revision"] == 8
    old = operations(db).claim("r", **REQUEST)
    assert old.status == "completed" and old.worker is None and old.result_id == "new"
    assert ops.request_cancel("r").status == "completed"


def test_concurrent_user_edit_fences_result(db):
    ops = operations(db)
    worker = ops.claim("r", **REQUEST).worker
    saved = ProjectStore(db).save({**PROJECT, "title": "New"}, 7)
    with pytest.raises(ProjectConflict):
        ops.finish("r", worker, "completed", change=lambda p: p.update(title="stale"))
    assert ProjectStore(db).get("p") == saved
    assert ops.finish("r", worker, "failed").status == "failed"


def test_expiry_reconciliation_and_retention(db, monkeypatch):
    ops = operations(db)
    now = 1000
    monkeypatch.setattr("app.application.stream_operations.now", lambda: now)
    worker = ops.claim("r", **REQUEST).worker
    ops.claim("long", **{**REQUEST, "kind": "screenplay-proposals"})
    now += 91
    assert operations(db).get("r").status == "interrupted"
    assert ops.get("long").status == "running"
    assert ops.claim("r", **REQUEST).worker is None
    assert ops.reconcile("r", lambda p: None).status == "interrupted"
    ProjectStore(db).update("p", lambda p: p.update(result="kept"))
    found = ops.reconcile("r", lambda p: ("completed", p["result"]))
    assert found.result_id == "kept"
    with pytest.raises(ProjectConflict):
        ops.finish("r", worker, "failed")
    now += 7*86400 + 1
    marker = operations(db).claim("r", **REQUEST)
    assert marker.worker is marker.result_id is None and marker.status == "completed"
    assert ops.get("long").status == "interrupted"


def test_upgrade_legacy_owner_and_project_deletion(tmp_path):
    path = tmp_path / "legacy.db"
    with closing(sqlite3.connect(path)) as c, c:
        c.execute("CREATE TABLE projects (id TEXT PRIMARY KEY, revision INTEGER, data TEXT)")
        c.execute("INSERT INTO projects VALUES ('p',7,?)", (json.dumps(PROJECT),))
    assert operations(path, owner=None).claim("r", **REQUEST).worker
    ProjectStore(path).assign_legacy_owner("p", "a")
    with pytest.raises(ProjectNotFound):
        operations(path, owner=None).get("r")
    assert operations(path).get("r").status == "running"
    with closing(sqlite3.connect(path)) as c, c:
        c.execute("DELETE FROM projects WHERE id='p'")
        assert not c.execute("SELECT * FROM stream_operations").fetchall()


def test_only_one_terminal_transaction_can_win(db):
    worker = operations(db).claim("r", **REQUEST).worker
    gate = Barrier(2)

    def complete(status):
        gate.wait(timeout=10)
        try:
            return operations(db).finish("r", worker, status).status
        except ProjectConflict:
            return None

    with ThreadPoolExecutor(2) as pool:
        outcomes = list(pool.map(complete, ["completed", "failed"]))
    assert outcomes.count(None) == 1
    assert operations(db).get("r").status in outcomes


def test_heartbeat_renews_only_a_live_worker(db, monkeypatch):
    ops = operations(db)
    now = 500
    monkeypatch.setattr("app.application.stream_operations.now", lambda: now)
    worker = ops.claim("r", **REQUEST, supports_cancel=True).worker
    now += 89
    ops.progress("r", worker, 1)
    now += 89
    assert ops.get("r").status == "running"
    ops.request_cancel("r")
    with pytest.raises(ProjectConflict):
        ops.progress("r", worker, 2)
    now += 1
    with pytest.raises(ProjectConflict):
        ops.finish("r", worker, "cancelled")
    assert ops.get("r").status == "interrupted"
    assert ops.reconcile("r", lambda p: ("cancelled", None)).status == "cancelled"
    assert ops.get("r").worker is None


def test_ticket_is_private_and_bound_to_one_request(db):
    ops = operations(db)
    winner = ops.claim("r", **REQUEST)
    assert winner.worker not in repr(winner)
    assert ops.get("r").worker is None
    worker = ops.claim("other", **REQUEST).worker
    with pytest.raises(ProjectConflict):
        ops.progress("r", worker, 0)
    with pytest.raises(ProjectConflict):
        ops.finish("r", worker, "completed")
    with pytest.raises(ProjectConflict):
        ops.finish("r", winner.worker, "cancelled")
    assert ops.get("r").status == "running"


def test_analyze_and_clarify_are_distinct_routes(db):
    ops = operations(db)
    assert ops.claim("r", **{**REQUEST, "kind": "clarify"}).worker
    with pytest.raises(ProjectConflict):
        ops.claim("r", **{**REQUEST, "kind": "analyze"})
