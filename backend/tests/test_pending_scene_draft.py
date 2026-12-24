"""A valid but unproven scene is private, durable, and costs no correction."""
import json

import pytest
from test_draft_runs import drafting  # noqa: F401
from test_draft_writer_repair import BAD, api, resume, setup_run, snapshot
from test_outline_action_sequence import VALID, WAIT
from test_projects import payload, project_client  # noqa: F401

from app.application import draft_progress
from app.application.draft_run_store import DraftRunStore


def ids(path):
    return path.split("/")[3], path.split("/")[-1]


def review_run(drafting, monkeypatch, **kw):
    client, path, calls = setup_run(drafting, monkeypatch, **kw)
    # Simulate a capable caller without enabling this in a real start request.
    api.store().change(*ids(path), lambda r: r.update(review_scenes=True, review_uid=None))
    return client, path, calls


def test_private_scene_is_not_an_accepted_candidate_or_a_repair(drafting, monkeypatch):
    client, path, calls = review_run(drafting, monkeypatch)
    project = path.split("/draft-runs/")[0]
    previous = client.get(project).json()
    assert resume(client, path).is_success
    status, lines = snapshot(client, path)
    assert len(calls) == 2 and not lines
    assert status["status"] == "partial" and status["completed_scenes"] == 1
    assert not status["sending"] and not status["can_continue"]
    assert not drafting[1][3].requests and client.get(project).json() == previous
    data = api.store().get_run(*ids(path))
    pending = data["pending_scene"]
    assert (pending["step"], pending["number"], pending["reason"]) == ("write", 2, "indirect_light")
    assert pending["scene"]["blocks"][-1]["text"] == BAD[-1]
    assert not any(k in json.dumps(pending) for k in ("raw_output", "input_text", "provider", "calls"))
    assert any(i["status"] == "needs_input" and i["kind"] == "write" for i in draft_progress.all_items(data))
    for url in (path, path + "/candidate", project + "/draft-runs", project):
        assert BAD[-1] not in json.dumps(client.get(url).json(), ensure_ascii=False)
    assert resume(client, path).status_code == 409
    assert client.post(path + "/adopt", json={"revision": previous["revision"],
                       "candidate_revision": status["candidate_revision"]}).status_code == 409
    assert len(calls) == 2 and client.get(project).json() == previous


WEAK = WAIT + "Ba bước vào. Ba lấy kìm để bấm hai vé. Ba ngồi cạnh Linh."


def test_outline_stops_before_automatic_retry_or_writer(drafting, monkeypatch):
    client, path, calls = review_run(drafting, monkeypatch, second=WEAK)
    assert resume(client, path).is_success
    assert len(drafting[1][1].requests) == 1 and not calls
    data = api.store().get_run(*ids(path))
    assert data["pending_scene"]["reason"] == "intention"
    assert data["pending_scene"]["scenes"][1]["action"] == WEAK + " Màn ảnh sáng lên."
    assert not data["candidate"]["scene_outline"]["scenes"]
    assert not data["candidate"]["screenplay"] and data["completed_scenes"] == 0
    assert data["step"] == "outline" and data["status"] == "partial"


@pytest.mark.parametrize("outline", [False, True])
@pytest.mark.parametrize("after_commit", [False, True])
def test_restart_before_or_after_pending_commit_reuses_the_receipt(drafting, monkeypatch, outline, after_commit):
    class Crash(BaseException):
        pass

    client, path, calls = review_run(drafting, monkeypatch, second=WEAK if outline else VALID)
    original = DraftRunStore.change

    def change(self, project, run, fn, **kwargs):
        current = original(self, project, run, fn, **kwargs)
        stage = "scene_generation" if outline else "screenplay_generation"
        receipts = [c for c in current["calls"] if c["stage"] == stage and "output" in c]
        if len(receipts) == (1 if outline else 2) and bool(current.get("pending_scene")) == after_commit:
            raise Crash
        return current

    monkeypatch.setattr(DraftRunStore, "change", change)
    with pytest.raises(Crash):
        resume(client, path)
    monkeypatch.setattr(DraftRunStore, "change", original)
    restarted = api.store()
    restarted.recover("new-worker")
    assert resume(client, path).status_code == (409 if after_commit else 200)
    saved = restarted.get_run(*ids(path))
    assert saved["pending_scene"]["step"] == ("outline" if outline else "write")
    assert saved["status"] == "partial" and not saved["sending"]
    assert len(drafting[1][1].requests) == 1 and len(calls) == (0 if outline else 2)
    assert not drafting[1][3].requests
    revision = saved["candidate_revision"]
    restarted.recover("another-worker")
    assert restarted.get_run(*ids(path))["candidate_revision"] == revision


@pytest.mark.parametrize("reason", ["cancel", "revision", "owner", "worker"])
def test_cancellation_and_lost_ownership_cannot_commit_a_late_review(drafting, monkeypatch, reason):
    def change(client, url, path, repair):
        store = api.store()
        if reason == "cancel":
            assert client.post(path + "/cancel").is_success
        elif reason == "revision":
            p = client.get(url).json()
            assert client.put(url, json={**payload(p), "idea": "Ý tưởng mới của tác giả."}).is_success
        elif reason == "owner":
            store.assign_legacy_owner(ids(path)[0], "new-account")
        else:
            store.recover("another-process")

    client, path, calls = review_run(drafting, monkeypatch, hook=change)
    assert resume(client, path).is_success
    saved = api.store().get_run(*ids(path))
    assert not saved.get("pending_scene") and len(calls) == 2
    # Without a durable receipt the outcome is unknown. Never retry it.
    assert saved["status"] == ("cancelled" if reason == "cancel" else "interrupted")
    assert saved["completed_scenes"] == 1 and "output" not in saved["calls"][-1]
    assert resume(client, path).status_code == 409 and len(calls) == 2


def test_hard_failure_still_gets_only_the_existing_single_repair(drafting, monkeypatch):
    client, path, calls = review_run(drafting, monkeypatch, initial=[*BAD[:2], "Linh bấm hai vé.", BAD[-1]],
                                     repeat=True)
    assert resume(client, path).is_success
    assert len(calls) == 3 and "scene_repair" in json.loads(calls[-1].input_text)
    assert not api.store().get_run(*ids(path)).get("pending_scene")
    assert resume(client, path).status_code == 409 and len(calls) == 3


def test_never_surface_an_unvalidated_scene(drafting, monkeypatch):
    client, path, calls = review_run(drafting, monkeypatch, hook=None)
    from app.application import screenplay_writing as writing
    from app.application.ai_provider import MalformedProviderResponseError

    def reject(command, target, source, scene, *args, **kwargs):
        if scene.heading == "Khán phòng":
            raise MalformedProviderResponseError("internal validation details")

    monkeypatch.setattr(writing, "bilingual_ai_enabled", lambda: True)
    monkeypatch.setattr(writing, "_check_written", reject)
    assert resume(client, path).is_success
    status, lines = snapshot(client, path)
    assert len(calls) == 2 and not lines and not api.store().get_run(*ids(path)).get("pending_scene")
    assert "internal validation details" not in str(status)


@pytest.mark.parametrize("outline", [True, False])
def test_local_normalization_cannot_mutate_the_saved_work_or_make_requests(drafting, monkeypatch, outline):
    from app.application.pending_scene import action_texts, checked_copy
    from test_writer_action_sequence import DONE

    client, path, calls = review_run(drafting, monkeypatch, second=WEAK if outline else VALID)
    assert resume(client, path).is_success
    data = api.store().get_run(*ids(path))
    texts = action_texts(data["pending_scene"])
    assert checked_copy(data, texts)["verdict"] == "UNCERTAIN"
    fixed = [VALID + " Màn ảnh sáng lên."] if outline else DONE
    result = checked_copy(data, fixed)
    assert result["verdict"] == "PASS" and action_texts(result) == fixed
    assert checked_copy(data, [s.replace("Ba bấm", "Linh bấm") for s in fixed])["verdict"] == "FAIL"
    for invalid in ([], [*fixed, "Thêm khối"], [" "] * len(texts), ["x" * 10001] * len(texts),
                    [*fixed[:-1], fixed[-1] + " 漢"]):
        with pytest.raises(ValueError):
            checked_copy(data, invalid)
    assert api.store().get_run(*ids(path)) == data
    assert len(calls) == (0 if outline else 2) and len(drafting[1][1].requests) == 1


def test_snapshot_is_bound_to_the_original_owner_run_and_source(drafting, monkeypatch):
    from app.application.project_store import ProjectNotFound
    client, path, calls = review_run(drafting, monkeypatch)
    assert resume(client, path).is_success
    store = api.store()
    project, run = ids(path)
    record, revision, stale = store.pending_snapshot(project, run, None)
    assert not stale and revision == client.get(path).json()["candidate_revision"]
    for args in (("other-project", run, None), (project, "other-run", None), (project, run, "other-owner")):
        with pytest.raises(ProjectNotFound):
            store.pending_snapshot(*args)
    url = path.split("/draft-runs/")[0]
    p = client.get(url).json()
    assert client.put(url, json={**payload(p), "idea": "Tác giả đổi ý tưởng."}).is_success
    assert store.pending_snapshot(project, run, None) == (record, revision, True)
    store.assign_legacy_owner(project, "new-owner")
    for owner in (None, "new-owner"):
        with pytest.raises(ProjectNotFound):
            store.pending_snapshot(project, run, owner)
    assert len(calls) == 2
