"""A completed evaluation receipt is recoverable, but it is never proof of valid feedback."""
import json
from copy import deepcopy
from types import SimpleNamespace
from uuid import uuid4

import httpx
import pytest
from test_draft_progress import complete_after_continue, item
from test_draft_runs import begin, complete, drafting, project_client  # noqa: F401
from test_plan_review_constraints import answer
from test_provider_checkpoint_recovery import declined
from test_projects import payload, start_project
from test_screenplay_pdf import exported
from test_screenplay_selection import select

from app.api.routes import draft_runs
from app.application.draft_run_store import DraftRunStore
from app.application.workflow import LLMEvaluationLayer
from app.infrastructure.gemini_provider import GeminiProvider
from app.infrastructure.vertex_transport import VertexTransport


class Restart(BaseException):
    """Exit without entering the workflow's ordinary exception handler."""


def experiment(drafting, monkeypatch, *, stop="received", case="safe", backend="vertex", decline=None, language="vi"):
    client, providers = drafting
    mentor = providers[0]
    sends = []
    receipts = []
    options = ({"vertex": VertexTransport("offline", "global")} if backend == "vertex" else {"api_key": "stub"})
    def fresh_provider():
        with monkeypatch.context() as env:
            env.setenv("FIRSTFRAME_ENV", "staging")
            env.setenv("GEMINI_MAX_CALLS", "12")
            env.setenv("GEMINI_RUN_OUTPUT_TOKENS", "49152")
            return GeminiProvider("gemini-3.5-flash", **options)

    provider = fresh_provider()

    def reply(body):
        sends.append(body)
        if decline and len(sends) == 1:
            return httpx.Response(decline, json=declined(decline))
        response = answer(body, case, english=language == "en")
        if case in {"observation", "wrong_anchor"}:
            data = response.json()
            part = data["candidates"][0]["content"]["parts"][0]
            review = json.loads(part["text"])
            text = body["contents"][0]["parts"][0]["text"]
            cards = json.loads(text.split("Card review context (JSON data):\n", 1)[1])["cards"]
            review["reviews"][0].update(comparison="uncertain", observation=OBSERVATIONS[language])
            idea, target = review["decision_checks"][:2]
            idea.update(suggestion_comparison="uncertain")
            target.update(draft_comparison="uncertain", suggestion_comparison="uncertain",
                          card_ids=[cards[0]["id"], cards[1]["id"]])
            if case == "wrong_anchor":
                target.update(draft_quote=cards[1]["text"])
            part["text"] = json.dumps(review)
            return httpx.Response(200, json=data)
        if case == "idea":
            data = response.json()
            part = data["candidates"][0]["content"]["parts"][0]
            review = json.loads(part["text"])
            review["reviews"][0]["decision_id"] = "idea"
            for check in review["decision_checks"]:
                check["draft_comparison"] = "mismatch" if check["decision_id"] == "idea" else "aligned"
            part["text"] = json.dumps(review)
            return httpx.Response(200, json=data)
        return response

    def call(request):
        if request.stage == "evaluation":
            return provider.request_structured(request)
        return mentor.request_structured(request)

    monkeypatch.setattr(VertexTransport, "post", lambda _, model, body, timeout: reply(body))
    monkeypatch.setattr("httpx.post", lambda *args, **kwargs: reply(kwargs["json"]))
    providers[0] = SimpleNamespace(metadata=provider.metadata, request_structured=call)
    p = start_project(client)
    base = "/api/projects/" + p["id"]
    p = client.put(base, json={**payload(p), "response_language": language,
                  "constraints": ["Chỉ ở quầy vé", "Hai người, không thoại", "Một bối cảnh"]}).json()
    uid = str(uuid4())
    url = base + "/draft-runs/" + uid
    assert client.post(base + "/draft-runs", json={"revision": p["revision"], "request_id": uid}).is_success
    change = DraftRunStore.change

    def interrupt(store, *args):
        state = change(store, *args)
        last = state["calls"][-1] if state["calls"] else {}
        if (not receipts and last.get("stage") == "evaluation" and "output" in last
                and (stop != "committed" or state.get("plan_review_result"))):
            receipts.append(deepcopy(state))
            if stop:
                raise Restart
        return state

    monkeypatch.setattr(DraftRunStore, "change", interrupt)
    if decline:
        revision = client.get(url).json()["candidate_revision"]
        assert client.post(url + "/continue", json={"candidate_revision": revision}).is_success
        paused = client.get(url).json()
        assert paused["can_continue"] and paused["provider_rejection"] and len(sends) == 1
        provider = fresh_provider()  # /continue creates fresh providers, keeping the durable call budget.
    if stop:
        with pytest.raises(Restart):
            if decline:
                complete_after_continue(client, url, paused)
            else:
                complete(client, url)
        draft_runs.store().recover("replacement")
    else:
        complete(client, url)
    assert len(sends) == (2 if decline else 1) and len(receipts) == 1
    return SimpleNamespace(client=client, p=p, url=url, uid=uid, mentor=mentor,
                           sends=sends, before=receipts[0], providers=providers)


def read(e):
    return draft_runs.store().get_run(e.p["id"], e.uid)


def resume(e):
    return complete_after_continue(e.client, e.url, e.client.get(e.url).json())


@pytest.mark.parametrize("backend", ["vertex", "developer"])
@pytest.mark.parametrize("stop", [None, "received", "committed"])
def test_valid_review_survives_interruption_once_on_its_original_plan(drafting, monkeypatch, backend, stop):
    e = experiment(drafting, monkeypatch, stop=stop, backend=backend)
    if stop:
        assert e.client.get(e.url).json()["can_continue"]
        info, saved = resume(e)
    else:
        info, saved = complete(e.client, e.url)
    assert len(e.sends) == 1
    assert [q.stage for q in e.mentor.requests] == ["reasoning", "planning"]
    assert item(info, "plan_review")["status"] == "completed" and not info["review_error"]
    review = saved["plan_review"]
    assert review and review["passed"] is False
    result = item(info, "plan_review")["result"]
    assert result["candidate_revision"] == item(info, "plan")["result"]["candidate_revision"]
    assert result["id"] == review["metadata"]["artifact_id"]
    assert saved["project"]["draft"] == e.before["candidate"]["draft"]
    if stop == "committed":
        assert review == e.before["plan_review_result"]
    stored = read(e)
    assert [c for c in stored["calls"] if c["stage"] == "evaluation"] == [e.before["calls"][-1]]
    for _ in range(2):
        assert e.client.get(e.url + "/candidate").json() == saved
        assert e.client.get(e.url).json() == info
    assert e.client.post(e.url + "/continue", json={"candidate_revision": saved["revision"]}).status_code == 409
    assert read(e) == stored and len(e.sends) == 1


@pytest.mark.parametrize("code", [429, 503])
def test_interruption_after_explicit_retry_keeps_the_successful_response(drafting, monkeypatch, code):
    e = experiment(drafting, monkeypatch, decline=code)
    info, saved = resume(e)
    assert saved["plan_review"] and item(info, "plan_review")["status"] == "completed"
    assert item(info, "plan_review")["result"]["candidate_revision"] == item(info, "plan")["result"]["candidate_revision"]
    assert len(e.sends) == 2 and not read(e).get("plan_review_failure")


def test_original_worker_cannot_publish_after_ownership_changed(drafting, monkeypatch):
    client, providers, _, _, url, _ = begin(drafting)
    original = LLMEvaluationLayer.evaluate

    def take_over(layer, *args):
        result = original(layer, *args)
        draft_runs.store().recover("other-worker")
        return result

    monkeypatch.setattr(LLMEvaluationLayer, "evaluate", take_over)
    revision = client.get(url).json()["candidate_revision"]
    assert client.post(url + "/continue", json={"candidate_revision": revision}).is_success
    assert client.get(url).json()["status"] == "interrupted"
    assert not providers[1].requests and not client.get(url + "/candidate").json()["plan_review"]


def test_four_checked_decisions_with_one_idea_conflict_stay_a_valid_negative_review(drafting, monkeypatch):
    e = experiment(drafting, monkeypatch, case="idea")
    receipt = e.before["calls"][-1]["output"]
    checks = receipt["decision_checks"]
    assert len(checks) == 4 and all(c["suggestion_comparison"] == "aligned" for c in checks)
    assert [c["decision_id"] for c in checks if c["draft_comparison"] == "mismatch"] == ["idea"]
    info, saved = resume(e)
    assert item(info, "plan_review")["status"] == "completed"
    assert saved["plan_review"]["passed"] is False and len(e.sends) == 1


@pytest.mark.parametrize("change,code", [
    ("quote", "invalid_quote"), ("schema", "invalid_schema"), ("card", "invalid_card"),
    ("choice", "invalid_decision"), ("plan_key", "provider_error"), ("review_key", "provider_error"),
    ("source", "provider_error"),
])
def test_no_send_or_publication_on_a_stale_or_invalid_receipt(drafting, monkeypatch, change, code):
    e = experiment(drafting, monkeypatch)

    def corrupt(r):
        receipt = r["calls"][-1]
        output = receipt["output"]
        if change == "schema":
            output.pop("reviews")
        if change == "quote":
            output["decision_checks"][1]["draft_quote"] = "unrelated-private-quote"
        if change == "card":
            output["reviews"][0]["card_id"] = "section-9999"
        if change == "choice":
            output["reviews"][0]["decision_id"] = "constraint-9999"
        if change == "plan_key":
            r["calls"][-2]["key"] = "other-request"
        if change == "review_key":
            receipt["key"] = "other-request"
        if change == "source":
            r["candidate"]["draft"]["sections"][0]["purpose"] = "Một mục đích khác."

    draft_runs.store().change(e.p["id"], e.uid, corrupt)
    draft = read(e)["candidate"]["draft"]
    info, saved = resume(e)
    assert len(e.sends) == 1 and len(e.mentor.requests) == 2
    assert saved["project"]["draft"] == draft and not saved["plan_review"]
    assert item(info, "plan_review")["status"] == "warning"
    assert read(e)["plan_review_failure"]["code"] == code
    assert not any(text in str((saved, info)) for text in ("unrelated-private-quote", "other-request"))


@pytest.mark.parametrize("condition", ["duplicate", "invalid", "rejected", "not_restart"])
def test_ambiguous_or_failed_review_is_not_published_as_a_recovery(drafting, monkeypatch, condition):
    e = experiment(drafting, monkeypatch)

    def conflict(r):
        receipt = r["calls"][-1]
        if condition == "duplicate":
            r["calls"].append(deepcopy(receipt))
        elif condition == "invalid":
            receipt["invalid_review_sha256"] = "f" * 64
        elif condition == "rejected":
            receipt["rejection"] = "unavailable"
        else:
            item(r, "plan_review")["error_code"] = "unknown_result"

    draft_runs.store().change(e.p["id"], e.uid, conflict)
    info, saved = resume(e)
    assert item(info, "plan_review")["status"] == "warning" and not saved["plan_review"]
    assert len(e.sends) == 1 and len(e.mentor.requests) == 2


@pytest.mark.parametrize("blocked", ["edit", "config", "cancel", "unknown"])
def test_continue_guards_still_run_before_recovery(drafting, monkeypatch, blocked):
    e = experiment(drafting, monkeypatch)
    candidate = e.client.get(e.url + "/candidate").json()
    if blocked == "edit":
        candidate["project"]["draft"]["title"] = "Bản đã sửa"
        assert e.client.put(e.url + "/candidate", json={
            "revision": candidate["revision"], "draft": candidate["project"]["draft"]}).is_success
    elif blocked == "cancel":
        assert e.client.post(e.url + "/cancel").is_success
    elif blocked == "config":
        draft_runs.store().change(e.p["id"], e.uid, lambda r: r["config"].pop("gemini_plan_review"))
    else:
        draft_runs.store().change(e.p["id"], e.uid, lambda r: r["calls"][-1].pop("output"))
    before = read(e)
    info = e.client.get(e.url).json()
    assert not info["can_continue"]
    assert e.client.post(e.url + "/continue", json={"candidate_revision": info["candidate_revision"]}).status_code == 409
    assert len(e.sends) == 1 and read(e) == before and not before.get("plan_review_result")


def test_another_interruption_inside_publication_rolls_back_and_resumes_once(drafting, monkeypatch):
    e = experiment(drafting, monkeypatch)
    change = DraftRunStore.change

    def before_commit(store, project, run, fn):
        def stop(r):
            fn(r)
            if r.get("plan_review_result"):
                raise Restart
        return change(store, project, run, stop)

    with monkeypatch.context() as until:
        until.setattr(DraftRunStore, "change", before_commit)
        with pytest.raises(Restart):
            resume(e)
    assert not read(e).get("plan_review_result")
    draft_runs.store().recover("another-worker")
    info, saved = resume(e)
    assert saved["plan_review"]["metadata"]["artifact_id"] == item(info, "plan_review")["result"]["id"]
    assert len(e.sends) == 1 and len(e.mentor.requests) == 2


@pytest.mark.parametrize("race", ["cancelled", "edited", "reclaimed"])
def test_stale_worker_stops_before_publishing_or_generating_the_next_scene(drafting, monkeypatch, race):
    e = experiment(drafting, monkeypatch)
    original = LLMEvaluationLayer.evaluate

    def changed(layer, *args):
        result = original(layer, *args)
        if race == "cancelled":
            assert e.client.post(e.url + "/cancel").is_success
        else:
            draft_runs.store().recover("other-worker")
            if race == "edited":
                current = e.client.get(e.url + "/candidate").json()
                current["project"]["draft"]["title"] = "Tác giả sửa sau gián đoạn"
                assert e.client.put(e.url + "/candidate", json={
                    "revision": current["revision"], "draft": current["project"]["draft"]}).is_success
        return result

    monkeypatch.setattr(LLMEvaluationLayer, "evaluate", changed)
    revision = e.client.get(e.url).json()["candidate_revision"]
    assert e.client.post(e.url + "/continue", json={"candidate_revision": revision}).is_success
    state = read(e)
    assert not state.get("plan_review_result") and not e.providers[1].requests
    assert state["status"] == ("cancelled" if race == "cancelled" else "interrupted")
    if race == "edited":
        assert state["candidate"]["draft"]["title"] == "Tác giả sửa sau gián đoạn"
    assert len(e.sends) == 1


@pytest.mark.parametrize("case,expected", [("quote", "invalid_quote"), ("mismatch", "unsafe_suggestion")])
def test_recovery_rechecks_the_same_critic_contract_and_preserves_export(drafting, monkeypatch, case, expected):
    e = experiment(drafting, monkeypatch, case=case)
    info, saved = resume(e)
    failed = item(info, "plan_review")
    assert failed["status"] == "warning" and not saved["plan_review"]
    assert failed["error_code"] == ("unsafe_suggestion" if case == "mismatch" else "review_unavailable")
    assert read(e)["plan_review_failure"] == {
        "code": expected, "stage": "evidence", "revision": e.before["candidate_revision"]}
    assert "plan_review_failure" not in str((info, saved)) and saved["project"]["screenplay"]
    adopted = e.client.post(e.url + "/adopt", json={
        "revision": e.p["revision"], "candidate_revision": saved["revision"]}).json()
    chosen = select(e.client, adopted)[0].json()
    assert exported(e.client, chosen).content.startswith(b"%PDF")
    assert len(e.sends) == 1


OBSERVATIONS = {"vi": "Chưa rõ hành động diễn ra ở đâu.", "en": "The location of the action is unclear."}


@pytest.mark.parametrize("language", ["vi", "en"])
@pytest.mark.parametrize("stop", ["received", "committed"])
def test_multi_card_receipt_keeps_only_observation(drafting, monkeypatch, language, stop):
    e = experiment(drafting, monkeypatch, case="observation", stop=stop, language=language)
    info, saved = resume(e)
    assert item(info, "plan_review")["status"] == "completed"
    review = saved["plan_review"]
    assert review["passed"] is None
    note, = review["revision_notes"]
    assert note["comparison"] == "uncertain" and note["suggestion"] == ""
    assert note["observation"] == OBSERVATIONS[language]
    finding, = review["findings"]
    assert OBSERVATIONS[language] in finding["message"]
    receipt = e.before["calls"][-1]
    advice = receipt["output"]["reviews"][0]["suggestion"]
    assert advice and advice not in str(review)
    assert saved["project"]["draft"] == e.before["candidate"]["draft"]
    assert e.client.get(e.url + "/candidate").json() == saved
    adopted = e.client.post(e.url + "/adopt", json={
        "revision": e.p["revision"], "candidate_revision": saved["revision"]}).json()
    assert adopted["draft"] == saved["project"]["draft"] and advice not in str(adopted)
    reopened = e.client.get("/api/projects/" + e.p["id"]).json()
    assert reopened["draft"] == adopted["draft"] and advice not in str(reopened)
    assert read(e)["plan_review_result"] == review
    assert [c for c in read(e)["calls"] if c["stage"] == "evaluation"] == [receipt]
    assert len(e.sends) == 1


def test_multi_card_receipt_wrong_anchor_keeps_draft_and_warning(drafting, monkeypatch):
    e = experiment(drafting, monkeypatch, case="wrong_anchor")
    info, saved = resume(e)
    assert item(info, "plan_review")["status"] == "warning" and not saved["plan_review"]
    assert read(e)["plan_review_failure"]["code"] == "invalid_quote"
    assert saved["project"]["draft"] == e.before["candidate"]["draft"]
    assert len(e.sends) == 1
