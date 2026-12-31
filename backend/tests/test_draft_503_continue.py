from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

import pytest
from test_draft_runs import begin, drafting, project_client  # noqa: F401

from app.api.routes import draft_runs
from app.application.ai_provider import ProviderUnavailableError


@pytest.fixture
def paused(drafting, monkeypatch):  # noqa: F811
    client, providers, project, _, url, _ = begin(drafting)
    writer = providers[2]
    original = writer.request_structured
    calls = []
    due = datetime.now(UTC) + timedelta(seconds=65)

    def refuse(request):
        calls.append(request.input_text)
        if len(calls) == 2:
            error = ProviderUnavailableError("503")
            error.retry_not_before = due.isoformat()
            raise error
        return original(request)

    monkeypatch.setattr(writer, "request_structured", refuse)
    rev = client.get(url).json()["candidate_revision"]
    assert client.post(url + "/continue", json={"candidate_revision": rev}).is_success
    status = client.get(url).json()
    assert status["can_continue"] and status["completed_scenes"] == 1
    assert "auto_continue_at" not in status
    monkeypatch.setenv("FIRSTFRAME_DRAFT_AUTO_RETRY", "true")
    body = {"candidate_revision": status["candidate_revision"], "auto_503": True}
    return client, url, body, due, calls, project


def test_due_once(paused, monkeypatch):
    client, url, body, due, calls, _ = paused
    assert client.get(url).json()["auto_continue_at"] == due.isoformat()
    assert client.post(url + "/continue", json=body).status_code == 409
    monkeypatch.setattr(draft_runs.progress, "timestamp", due.isoformat)
    assert client.post(url + "/continue", json={**body, "answers": []}).status_code == 409
    assert len(calls) == 2
    assert client.post(url + "/continue", json=body).is_success
    assert client.post(url + "/continue", json=body).status_code == 409
    assert client.get(url).json()["status"] == "ready"
    assert len(calls) == 3 and calls[1] == calls[2]


@pytest.mark.parametrize("manual", [False, True])
def test_competing_tabs(paused, monkeypatch, manual):
    client, url, body, due, calls, _ = paused
    monkeypatch.setattr(draft_runs.progress, "timestamp", due.isoformat)
    launches = []
    monkeypatch.setattr(draft_runs.workflow, "launch", lambda *args: launches.append(1))
    other = {**body, "auto_503": not manual}
    with ThreadPoolExecutor(2) as pool:
        codes = pool.map(lambda b: client.post(url + "/continue", json=b).status_code, [body, other])
        assert sorted(codes) == [200, 409]
    assert launches == [1] and len(calls) == 2
    assert client.get(url).json()["candidate_revision"] == body["candidate_revision"] + 1


@pytest.mark.parametrize("case", ["off", "old", "another", "cancel", "wrong_step", "repair", "source", "unknown"])
def test_stale_or_unsafe(paused, monkeypatch, case):
    client, url, body, due, calls, project = paused
    monkeypatch.setattr(draft_runs.progress, "timestamp", due.isoformat)

    def alter(r):
        last = r["calls"][-1]
        if case == "off":
            monkeypatch.setenv("FIRSTFRAME_DRAFT_AUTO_RETRY", "false")
        elif case == "old":
            del last["retry_not_before"]
        elif case == "another":
            r["calls"].insert(0, {**last, "stage": "planning"})
        elif case == "cancel":
            r["cancel_requested"] = True
        elif case == "wrong_step":
            last["stage"] = "planning"
        elif case == "repair":
            last["repair_of"] = "prior"
        elif case == "source":
            r["source_revision"] += 1
        elif case == "unknown":
            del last["rejection"]

    draft_runs.store().change(project["id"], url.split("/")[-1], alter)
    if case != "source":
        assert "auto_continue_at" not in client.get(url).json()
    assert client.post(url + "/continue", json=body).status_code == 409
    assert len(calls) == 2


def test_owner_rechecked_inside_claim(paused):
    from app.application.project_store import ProjectNotFound

    _, url, _, _, calls, project = paused
    with pytest.raises(ProjectNotFound):
        draft_runs.store().change(project["id"], url.split("/")[-1], lambda _: pytest.fail("claimed"),
                                  review_source=True, expected_uid="other-user")
    assert len(calls) == 2


@pytest.mark.parametrize("second", ["503", "429", "timeout"])
def test_resume_does_not_chain_retries(paused, drafting, monkeypatch, second):  # noqa: F811
    from app.application.ai_provider import ProviderRateLimitError, ProviderTimeoutError

    client, url, body, due, calls, _ = paused
    monkeypatch.setattr(draft_runs.progress, "timestamp", due.isoformat)

    def fail_again(req):
        calls.append(req.input_text)
        if second == "429":
            raise ProviderRateLimitError("429")
        if second == "timeout":
            raise ProviderTimeoutError("timeout")
        error = ProviderUnavailableError("503")
        error.retry_not_before = due.isoformat()
        raise error

    monkeypatch.setattr(drafting[1][2], "request_structured", fail_again)
    assert client.post(url + "/continue", json=body).is_success
    run = client.get(url).json()
    assert "auto_continue_at" not in run and "auto_503_used" not in run
    assert run["completed_scenes"] == 1
    if second == "timeout":
        assert run["continue_block_reason"] == "unknown_result"
    body["candidate_revision"] = run["candidate_revision"]
    assert client.post(url + "/continue", json=body).status_code == 409
    assert len(calls) == 3 and calls[1] == calls[2]
