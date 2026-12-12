"""Restore a synthetic selection and checkpoint without writing to the live store."""

import sqlite3
from contextlib import closing
from uuid import uuid4

import pytest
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


def test_ordinary_accounts_can_check_a_manual_selection_with_ai_disabled(
    signed_in, tmp_path, monkeypatch
):
    from test_scene_outline import scene, update

    monkeypatch.setenv("AI_PROVIDER", "disabled")
    monkeypatch.setenv("FIRSTFRAME_ENV", "staging")
    monkeypatch.setenv("FIRSTFRAME_RELEASE", "a" * 40)
    assert projects.get_project_store().path.parent == tmp_path
    signed_in.headers.update(bearer("alice"))
    created = signed_in.post("/api/projects").json()
    url = "/api/projects/" + created["id"]
    brief = {
        "title": "QA-345",
        "idea": "Mẹ đưa hộp cơm cho con gái đã lớn. Con cất hộp cơm vào túi.",
        "constraints": [],
        "answers": [],
        "save_mode": "checkpoint",
        "draft": {
            "title": "Hộp cơm",
            "logline": "Mẹ đưa hộp cơm.",
            "sections": [{"title": "Trước cửa", "purpose": "Đón nhận", "content": "Con nhận hộp."}],
        },
    }
    p = signed_in.put(url, json={**brief, "revision": created["revision"]}).json()
    brief["draft"]["logline"] = brief["idea"]
    p = signed_in.put(url, json={**brief, "revision": p["revision"]}).json()
    assert p["versions"][-1]["draft"]["logline"] == "Mẹ đưa hộp cơm."
    p = signed_in.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    row = {**scene("Trước cửa"), "action": brief["idea"]}
    p = signed_in.put(url, json=update(p, [row])).json()
    script = start(signed_in, p).json()
    body = edit(script)
    only = body["screenplay"]["scenes"][0]
    only["heading"] = "NỘI. NHÀ – SÁNG"
    only["blocks"] = [block(text=brief["idea"])]
    saved = signed_in.put(url, json=body).json()
    assert saved["screenplay_versions"][-1]["screenplay"] == script["screenplay"]
    chosen = select(signed_in, saved)[0].json()
    pdf = f"{url}/screenplay-selections/{chosen['screenplay_handoff']['id']}/pdf"
    data = signed_in.get(pdf).content
    assert data.startswith(b"%PDF")

    signed_in.headers.update(bearer("bob"))
    assert not signed_in.get("/api/projects").json()
    assert signed_in.get(url).status_code == 404
    change = {**brief, "revision": chosen["revision"]}
    assert signed_in.put(url, json=change).status_code == 404
    assert signed_in.get(pdf).status_code == 404

    signed_in.headers.update(bearer("alice"))
    assert signed_in.get(url).json() == chosen
    assert signed_in.get(pdf).content == data

    # Confirm tests can be replayed from a consistent backup with AI off.
    from scripts.staging_recovery import rehearse

    result = rehearse(projects.get_project_store().path, "QA-345", chosen["revision"])
    assert result == {
        "integrity": "ok",
        "backup_sha_matches": True,
        "source_matches": True,
        "revision": chosen["revision"],
        "plan_checkpoints": len(chosen["versions"]),
        "screenplay_checkpoints": len(chosen["screenplay_versions"]),
        "selections": 1,
    }
    assert signed_in.get(url).json() == chosen


def test_rehearsal_refuses_missing_databases_or_unverified_checkpoints(signed_in, tmp_path):
    from scripts.staging_recovery import rehearse

    source = projects.get_project_store().path
    assert source.parent == tmp_path
    with pytest.raises(FileNotFoundError):
        rehearse(source, "QA-345", 1)
    assert not source.exists()
    signed_in.headers.update(bearer("alice"))
    sample = signed_in.post("/api/projects").json()
    url = "/api/projects/" + sample["id"]
    saved = signed_in.put(url, json={**payload(sample), "title": "QA-345"}).json()
    for title, rev in (("private", 0), ("QA-345", 200), ("QA-345", saved["revision"])):
        with pytest.raises(ValueError):
            rehearse(source, title, rev)
    assert signed_in.get(url).json() == saved
