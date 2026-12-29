import sqlite3
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from test_screenplay_import_contract import SAMPLES

from app.api.schemas.screenplay_import import ScreenplayImport
from app.application.project_store import ProjectConflict, ProjectNotFound, ProjectStore


@pytest.fixture
def storage(tmp_path):
    from app.application.import_store import ImportStore

    store = ProjectStore(tmp_path / "projects.sqlite3")
    return store, ImportStore(store), ScreenplayImport.model_validate(SAMPLES[0])


@pytest.mark.parametrize("owner", [None, "writer"])
def test_concurrent_retry_and_isolation(storage, owner):
    store, imports, request = storage
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: imports.create(request, owner), range(4)))
    assert sum(created for _, created in results) == 1
    project = results[0][0]
    assert all(p.id == project.id for p, _ in results)
    assert len(store.list()) == 1
    assert imports.lookup(request.request_id, owner) == project.id
    other = "local"
    with pytest.raises(ProjectNotFound):
        imports.lookup(request.request_id, other)
    with pytest.raises(ProjectNotFound):
        imports.source(project.id, other)
    second, created = imports.create(request, other)
    assert created and second.id != project.id
    assert imports.lookup(request.request_id, other) == second.id
    if owner is not None:
        with pytest.raises(ProjectNotFound):
            imports.source(project.id, None)


def test_replay_returns_current_and_keeps_source(storage):
    store, imports, request = storage
    project, _ = imports.create(request, "u")
    store.update(project.id, lambda p: p.update(title="Edited"))
    replay, created = imports.create(request, "u")
    assert not created and replay.title == "Edited" and replay.revision == 1
    original = imports.source(project.id, "u")
    assert original["raw_text"] == request.raw_text
    assert original["screenplay"] == project.screenplay.model_dump()
    assert original["mapping"][0]["scene_id"] == project.screenplay.scenes[0].id
    assert original["mapping"][-1]["block_id"] == project.screenplay.scenes[0].blocks[0].id
    assert "raw_text" not in store.get(project.id)
    changed = ScreenplayImport.model_validate({**SAMPLES[1], "request_id": request.request_id})
    with pytest.raises(ProjectConflict):
        imports.create(changed, "u")


def test_atomic_failure_and_cleanup(storage):
    store, imports, request = storage
    project, _ = imports.create(request, None)
    with store._connect() as db:
        db.execute("DELETE FROM projects WHERE id=?", (project.id,))
        assert db.execute("SELECT COUNT(*) FROM screenplay_imports").fetchone()[0] == 0
        db.execute("""CREATE TRIGGER fail_import BEFORE INSERT ON screenplay_imports
                      BEGIN SELECT RAISE(ABORT, 'injected failure'); END""")
    with pytest.raises(sqlite3.IntegrityError):
        imports.create(request, None)
    assert not store.list()
    with pytest.raises(ProjectNotFound):
        imports.lookup(request.request_id, None)


def test_existing_db_stays_readable(storage):
    store, imports, request = storage
    legacy = {"id": str(uuid4()), "revision": 0, "updated_at": "old"}
    store.create(legacy)
    with pytest.raises(ProjectNotFound):
        imports.source(legacy["id"], None)
    with pytest.raises(ValueError):
        imports.create(request, " ")
    imports.create(request, None)
    assert store.get(legacy["id"]) == legacy
