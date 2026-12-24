"""An author can check pending actions locally. Receiving a draft is a separate choice."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

import pytest
from pypdf import PdfReader
from test_authentication import bearer, signed_in  # noqa: F401
from test_draft_runs import drafting  # noqa: F401
from test_draft_writer_repair import BAD, DONE, SALE, VALID, api, exported, resume, select, setup_run, snapshot
from test_pending_scene_draft import WEAK, ids, review_run
from test_projects import payload, project_client  # noqa: F401

FLAG = "FIRSTFRAME_PENDING_SCENES"
SUFFIX = "/pending-scene"


def pending(drafting, monkeypatch, **kwargs):
    monkeypatch.delenv(FLAG, raising=False)  # Coordinated rollout for clients that opt in.
    client, path, calls = setup_run(drafting, monkeypatch, review_scenes=True, **kwargs)
    if client.get(path).json()["status"] == "needs_input":
        assert resume(client, path).is_success
    assert client.get(path).json()["continue_block_reason"] == "pending_scene"
    return client, path, calls


def decide(client, path, revision, action, **extra):
    return client.post(path + SUFFIX, json=dict(action=action, candidate_revision=revision, **extra))


def test_held_text_requires_its_own_authenticated_read(drafting, monkeypatch):
    client, path, calls = review_run(drafting, monkeypatch)
    assert resume(client, path).is_success
    page = client.get(path + SUFFIX)
    assert page.is_success and page.json()["actions"] == BAD
    assert len(calls) == 2


@pytest.mark.parametrize("capable,enabled", [(False, True), (True, False), (True, True)])
def test_no_extra_call_for_capable_clients_only(drafting, monkeypatch, capable, enabled):
    monkeypatch.setenv(FLAG, str(enabled).lower())
    client, path, calls = setup_run(drafting, monkeypatch, **({"review_scenes": True} if capable else {}))
    assert resume(client, path).is_success
    assert len(calls) == (2 if enabled and capable else 3)
    assert client.get(path + SUFFIX).status_code == (200 if enabled and capable else 404)


def test_two_tabs_cannot_overwrite_each_other_or_publish_an_unchecked_copy(drafting, monkeypatch):
    client, path, calls = pending(drafting, monkeypatch)
    data = client.get(path + SUFFIX).json()
    rev = data["candidate_revision"]
    assert data["actions"] == BAD and data["reason"] == "indirect_light"
    assert data["number"] == 2 and "bấm" in data["requirement"]
    assert data["action_numbers"] == [1, 2, 3, 4] and data["block"] == 4
    assert not set(data).intersection({"scene", "transitions", "calls", "owner", "config", "review_uid"})
    assert decide(client, path, rev, "use").status_code == 409
    assert client.put(path + "/candidate", json={"revision": rev}).status_code == 409
    assert len(calls) == 2
    for actions, verdict in ((BAD, "UNCERTAIN"), ([*DONE[:2], "Linh bấm hai vé.", DONE[-1]], "FAIL")):
        first = decide(client, path, rev, "check", actions=actions)
        assert first.is_success
        assert decide(client, path, rev, "check", actions=actions).json() == first.json()
        assert decide(client, path, rev, "discard").status_code == 409
        rev += 1
        assert client.get(path + SUFFIX).json()["verdict"] == verdict
        assert decide(client, path, rev, "use").status_code == 409
        assert not snapshot(client, path)[1]
    def change(actions):
        return decide(client, path, rev, "check", actions=actions)
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(change, [DONE, [*DONE[:-1], "Ba ngồi cạnh con khi màn ảnh sáng lên."]]))
    assert sorted(r.status_code for r in results) == [200, 409]
    assert client.get(path + SUFFIX).json()["verdict"] == "PASS"
    assert not snapshot(client, path)[1] and len(calls) == 2
    assert not drafting[1][3].requests


@pytest.mark.parametrize("outline", [True, False])
def test_only_checked_text_enters_candidate_then_selected_pdf(drafting, monkeypatch, outline):
    client, path, calls = pending(drafting, monkeypatch, second=WEAK if outline else VALID, initial=DONE if outline else BAD)
    url = path.split("/draft-runs/")[0]
    before = client.get(url).json()
    current = client.get(path + SUFFIX).json()
    assert current["step"] == ("outline" if outline else "write")
    rev = current["candidate_revision"]
    fixed = [VALID + " Màn ảnh sáng lên."] if outline else DONE
    assert decide(client, path, rev, "check", actions=fixed).is_success
    held = client.get(path + SUFFIX).json()
    assert held["verdict"] == "PASS" and held["actions"] == fixed
    assert held["candidate_revision"] == rev + 1
    assert client.post(path + "/adopt", json={"candidate_revision": rev + 1,
                       "revision": before["revision"]}).status_code == 409
    assert select(client, before)[0].status_code == 404
    assert exported(client, before, ids(path)[1]).status_code == 404
    api.store().recover("new-worker")
    assert client.get(path + SUFFIX).json() == held
    assert resume(client, path).status_code == 409
    with ThreadPoolExecutor(2) as pool:
        a, b = pool.map(lambda _: decide(client, path, rev + 1, "use"), range(2))
    assert a.is_success and a.json() == b.json()
    result = a.json()
    assert result["status"] == "partial" and result["can_continue"] and result["candidate_revision"] == rev + 2
    assert client.get(path + SUFFIX).status_code == 404
    assert decide(client, path, rev + 1, "discard").status_code == 409
    assert not drafting[1][3].requests and len(calls) == (0 if outline else 2)
    assert client.get(url).json() == before
    target = client.get(path + "/candidate").json()["project"]
    if outline:
        assert not target["screenplay"] and target["scene_outline"]["scenes"][1]["action"] == fixed[0]
        outline_id = target["scene_outline"]["scenes"][1]["id"]
        assert target["scene_outline"]["provenance"][f"m2:{outline_id}:action"]["origin"] == "author_input"
        assert result["completed_scenes"] == 0
    else:
        assert snapshot(client, path)[1] == DONE and result["completed_scenes"] == 2
        script = target["screenplay"]
        blocks = script["scenes"][1]["blocks"]
        assert [script["provenance"][f"block:{b['id']}:text"]["origin"] for b in blocks] == [
            "ai_proposal", "ai_proposal", "ai_proposal", "author_input"]
    if outline:
        # Author-owned actions are now locked. This fixture handles the composition contract.
        from test_bilingual_matrix import record
        record(drafting[1][2], [], "vi")
    assert resume(client, path).is_success
    ready, lines = snapshot(client, path)
    assert ready["status"] == "ready"
    assert " ".join(lines) == " ".join(fixed)
    assert len(calls) == 2 and len(drafting[1][1].requests) == 1
    assert client.get(url).json() == before
    saved = client.post(path + "/adopt", json={"candidate_revision": ready["candidate_revision"],
                        "revision": before["revision"]}).json()
    assert saved["screenplay_handoff"] is None
    selected = select(client, saved)[0].json()
    doc = PdfReader(BytesIO(exported(client, selected).content))
    text = " ".join(" ".join(p.extract_text() for p in doc.pages).split())
    assert SALE in text and all(line in text for line in lines) and BAD[-1] not in text and WEAK not in text


@pytest.mark.parametrize("action", ["discard", "cancel"])
def test_discard_or_cancel_drops_only_pending_text_and_cannot_replay(drafting, monkeypatch, action):
    client, path, calls = pending(drafting, monkeypatch)
    before = client.get(path + "/candidate").json()
    rev = before["revision"]
    if action == "discard":
        result = decide(client, path, rev, "discard")
        assert result.json()["continue_block_reason"] == "pending_discarded"
        assert decide(client, path, rev, "discard").json() == result.json()
    else:
        assert client.post(path + "/cancel").json()["status"] == "cancelled"
    assert client.get(path + SUFFIX).status_code == 404
    assert before["project"] == client.get(path + "/candidate").json()["project"]
    assert not snapshot(client, path)[1]
    assert decide(client, path, rev, "check", actions=DONE).status_code == 409
    assert resume(client, path).status_code == 409 and len(calls) == 2


def test_invalid_edits_never_replace_the_saved_actions(drafting, monkeypatch):
    client, path, calls = pending(drafting, monkeypatch)
    page = client.get(path + SUFFIX).json()
    rev = page["candidate_revision"]
    for extra in ({}, {"actions": BAD, "verdict": "PASS"}, {"actions": ["Changed IDs"]},
                  {"actions": [*BAD[:-1], " "]}, {"actions": [*BAD[:-1], "新增"]}):
        assert decide(client, path, rev, "check", **extra).status_code == 422
    assert decide(client, path, rev, "use", actions=DONE).status_code == 422
    assert client.get(path + SUFFIX).json() == page
    assert len(calls) == 2


def test_disabled_feature_keeps_saved_review_readable(drafting, monkeypatch):
    client, path, calls = pending(drafting, monkeypatch)
    rev = client.get(path).json()["candidate_revision"]
    assert decide(client, path, rev, "check", actions=DONE).is_success
    monkeypatch.setenv(FLAG, "false")
    data = client.get(path + SUFFIX).json()
    assert not data["enabled"] and data["actions"] == DONE
    assert decide(client, path, rev + 1, "check", actions=DONE).status_code == 409
    assert decide(client, path, rev + 1, "use").status_code == 409
    assert resume(client, path).status_code == 409
    assert len(calls) == 2


@pytest.mark.parametrize("applied", [False, True])
def test_even_a_source_revision_only_change_fences_confirmation_and_resume(drafting, monkeypatch, applied):
    client, path, calls = pending(drafting, monkeypatch)
    url = path.split("/draft-runs/")[0]
    rev = client.get(path).json()["candidate_revision"]
    assert decide(client, path, rev, "check", actions=DONE).is_success
    if applied:
        assert decide(client, path, rev + 1, "use").is_success
    before = client.get(path + "/candidate").json()
    old = client.get(url).json()
    saved = client.put(url, json={**payload(old), "title": "Bản khác của tác giả"}).json()
    assert saved["revision"] > old["revision"]
    if not applied:
        assert client.get(path + SUFFIX).json()["stale"]
    assert decide(client, path, rev + 1, "use").status_code == 409
    assert decide(client, path, rev + 1, "check", actions=DONE).status_code == 409
    assert client.post(path + "/adopt", json={"revision": saved["revision"],
                       "candidate_revision": before["revision"]}).status_code == 409
    assert resume(client, path).status_code == 409
    assert len(calls) == 2 and client.get(url).json() == saved
    assert client.get(path + "/candidate").json() == before


def test_auth_and_quota_are_independent_from_local_checks(drafting, signed_in, monkeypatch):
    signed_in.headers.update(bearer("alice"))
    client, path, calls = pending((signed_in, drafting[1]), monkeypatch)
    data = client.get(path + SUFFIX).json()
    rev = data["candidate_revision"]
    assert api.store().get_run(*ids(path))["review_uid"] == "alice"
    for token in ("bob", "admin"):
        client.headers.update(bearer(token))
        assert client.get(path + SUFFIX).status_code == 404
        assert decide(client, path, rev, "check", actions=DONE).status_code == 404
        assert decide(client, path, rev, "discard").status_code == 404
    client.headers.pop("authorization")
    assert client.get(path + SUFFIX).status_code == 401
    client.headers.update(bearer("alice"))
    monkeypatch.setattr(client.app.state.ai_request_quota, "retry_after", lambda uid: 60)
    assert decide(client, path, rev, "check", actions=DONE).is_success
    assert decide(client, path, rev + 1, "use").is_success
    assert resume(client, path).status_code == 429 and len(calls) == 2


def test_an_old_selection_stays_readable_through_review_and_adoption(drafting, monkeypatch):
    from test_screenplays import block, edit
    from test_writer_action_sequence import cinema

    client = drafting[0]
    url, p = cinema(client)
    body = edit(p)
    for scene in body["screenplay"]["scenes"]:
        scene["blocks"] = [block(text="Đây là bản viết tay trước đó.")]
    written = client.put(url, json=body).json()
    selected = select(client, written)[0].json()
    previous = exported(client, selected).content
    monkeypatch.setattr("test_draft_writer_repair.cinema_brief", lambda _: (url, selected))
    _, path, calls = pending(drafting, monkeypatch)
    assert client.get(url).json() == selected and exported(client, selected).content == previous
    rev = client.get(path).json()["candidate_revision"]
    assert decide(client, path, rev, "check", actions=DONE).is_success
    assert decide(client, path, rev + 1, "use").is_success
    assert client.get(url).json() == selected
    adopted = client.post(path + "/adopt", json={"revision": selected["revision"],
                          "candidate_revision": rev + 2}).json()
    assert any(v["screenplay"] == selected["screenplay"] for v in adopted["screenplay_versions"])
    assert exported(client, selected).content == previous and len(calls) == 2


def test_recheck_at_use_cannot_trust_an_old_verdict(drafting, monkeypatch):
    client, path, calls = pending(drafting, monkeypatch)
    rev = client.get(path).json()["candidate_revision"]
    assert decide(client, path, rev, "check", actions=DONE).is_success
    # A saved PASS can outlive a change to the validator.
    from app.application import pending_scene
    original = pending_scene.checked_copy
    monkeypatch.setattr(pending_scene, "checked_copy", lambda run, actions: original(run, BAD))
    assert decide(client, path, rev + 1, "use").status_code == 409
    assert not snapshot(client, path)[1] and client.get(path + SUFFIX).json()["actions"] == DONE
    assert len(calls) == 2


def test_switching_owners_during_review_fails_closed(drafting, monkeypatch):
    from app.application.project_store import ProjectNotFound
    client, path, calls = pending(drafting, monkeypatch)
    rev = client.get(path).json()["candidate_revision"]
    project, run = ids(path)
    store = api.store()
    store.assign_legacy_owner(project, "different-user")
    with pytest.raises(ProjectNotFound):
        store.pending_snapshot(project, run, "different-user")
    assert client.get(path + SUFFIX).status_code == 404
    assert decide(client, path, rev, "check", actions=DONE).status_code == 404
    assert len(calls) == 2
