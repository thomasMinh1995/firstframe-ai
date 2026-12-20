"""Only stable plan review causes should survive the following scene reviews."""
import pytest
from test_draft_runs import begin, complete, drafting, project_client  # noqa: F401

from app.api.routes import draft_runs
from app.application.ai_provider import InvalidCompletedReview, ProviderTimeoutError
from app.application.draft_run_store import DraftRunStore
from app.application.draft_workflow import _review_failure
from app.application.review_failure import ReviewEvidenceError

PRIVATE = "not-a-public-provider-detail"


@pytest.mark.parametrize("cause,stage,expected", [
    (ReviewEvidenceError("invalid_card", PRIVATE), "evidence", "invalid_card"),
    (ReviewEvidenceError("invalid_decision", PRIVATE), "evidence", "invalid_decision"),
    (ReviewEvidenceError("invalid_quote", PRIVATE), "evidence", "invalid_quote"),
    (ReviewEvidenceError("unsafe_suggestion", PRIVATE), "evidence", "unsafe_suggestion"),
    (InvalidCompletedReview(PRIVATE, raw_output=PRIVATE), "schema", "invalid_schema"),
    (ProviderTimeoutError(PRIVATE), "provider", "timeout"),
    (RuntimeError(PRIVATE), "evaluation", "unknown"),
    (ReviewEvidenceError(PRIVATE, PRIVATE), "evaluation", "unknown"),
])
def test_plan_cause_is_private_and_bound_to_the_reviewed_revision(cause, stage, expected):
    state = dict(candidate_revision=5, cancel_requested=False)
    public = "unsafe_suggestion" if expected == "unsafe_suggestion" else "review_unavailable"
    assert _review_failure(state, cause, plan=True) == ("warning", public)
    assert state["plan_review_failure"] == dict(revision=5, stage=stage, code=expected)
    assert PRIVATE not in str(state)
    assert _review_failure(dict(cancel_requested=True), cause, plan=True) == ("cancelled", "cancelled")


@pytest.mark.parametrize("where", ["evaluate", "save"])
def test_plan_cause_survives_reload_and_later_warning(drafting, monkeypatch, where):
    client, providers, project, _, url, _ = begin(drafting)
    original = providers[0].request_structured
    change = DraftRunStore.change
    seen = []

    def respond(request):
        if request.stage == "evaluation":
            seen.append(1)
            if where == "evaluate":
                raise ReviewEvidenceError("invalid_quote", PRIVATE)
        return original(request)

    def fail_write(store, project_id, run_id, fn):
        def apply(run):
            fn(run)
            if run.get("plan_review_result"):
                raise OSError(PRIVATE)
        return change(store, project_id, run_id, apply)

    monkeypatch.setattr(providers[0], "request_structured", respond)
    monkeypatch.setattr(DraftRunStore, "change", fail_write)
    providers[3].error = ProviderTimeoutError("scene only")
    public, saved = complete(client, url)
    state = draft_runs.store().get_run(project["id"], url.split("/")[-1])
    issue = state["plan_review_failure"]
    assert (issue["stage"], issue["code"]) == (
        ("save", "unknown") if where == "save" else ("evidence", "invalid_quote"))
    assert 0 < issue["revision"] < saved["revision"]
    assert seen == [1] and saved["plan_review"] is None and saved["project"]["screenplay"]
    assert public == client.get(url).json() and public["review_error_code"] == "incomplete"
    assert PRIVATE not in str((state, public, saved))
    assert "plan_review_failure" not in str((public, saved))
    assert {i["id"] for i in public["workflow_items"] if i["status"] == "warning"} == {"review", "plan_review"}
