"""Compare the selected screenplay and extracted PDF after a real draft API resume."""
from io import BytesIO

import httpx
import pytest
from pypdf import PdfReader
from test_draft_runs import begin, drafting, project_client  # noqa: F401
from test_gemini_provider import KEY, MODEL
from test_provider_checkpoint_recovery import declined
from test_screenplay_selection import select
from test_workflow_trace import events, langfuse, sink, staging  # noqa: F401

from app.api.routes import draft_runs
from app.application import scene_suggestions
from app.application.ai_provider import StructuredResult
from app.application.workflow_tracing import TRACE_ID_HEADER
from app.infrastructure.gemini_provider import GeminiProvider


def export(client, project, url, run, trace_sink):
    response = client.post(url + "/adopt", json={
        "revision": project["revision"], "candidate_revision": run["candidate_revision"],
    })
    assert response.is_success
    selected = select(client, response.json())[0].json()
    selection = selected["screenplay_handoff"]["id"]
    pdf = client.get(f"/api/projects/{project['id']}/screenplay-selections/{selection}/pdf")
    assert pdf.is_success
    rows = list(events(trace_sink, pdf.headers[TRACE_ID_HEADER]))
    assert rows[-1]["name"] == "pdf"
    blocks = [[(b["kind"], b["text"], b.get("speaker")) for b in scene["blocks"]]
              for scene in selected["screenplay"]["scenes"]]
    text = [page.extract_text() for page in PdfReader(BytesIO(pdf.content)).pages]
    assert len(blocks) == 2 and all(blocks) and any(text)
    return (blocks, text), rows


def exercise(session, patch, trace_sink, stage=None, automatic=True):
    patch.setenv("FIRSTFRAME_DRAFT_AUTO_RETRY", "true" if automatic else "false")
    patch.setattr(httpx, "post", lambda *a, **kw: httpx.Response(503, json=declined(503)))
    patch.setattr(scene_suggestions, "cut_instructions", lambda _: {"1": ["Cắt ở cửa."]})
    sent = []

    def intercept(original):
        def generate(req):
            sent.append(req.stage)
            if req.stage == stage and sent.count(stage) == 1:
                return GeminiProvider(MODEL, KEY).request_structured(req)
            if req.stage == "outline_cut_review":
                return StructuredResult(req.response_model(problem=""), "test")
            return original(req)
        return generate

    for provider in session[1]:
        patch.setattr(provider, "request_structured", intercept(provider.request_structured))
    client, _, project, _, url, body = begin(session)
    resumed = False
    for _ in range(3):
        run = client.get(url).json()
        if run["status"] == "ready":
            break
        payload = {"candidate_revision": run["candidate_revision"]}
        if run["status"] != "needs_input":
            assert run["provider_rejection"] == "unavailable" and not resumed
            assert run["can_continue"] and ("auto_continue_at" in run) == automatic
            if automatic:
                patch.setattr(draft_runs.progress, "timestamp", lambda due=run["auto_continue_at"]: due)
                payload["auto_503"] = True
            resumed = True
        assert client.post(url + "/continue", json=payload).is_success
    assert run["status"] == "ready" and "auto_continue_at" not in run
    calls = draft_runs.store().get_run(project["id"], body["request_id"])["calls"]
    assert [c["stage"] for c in calls] == sent
    outcome, rows = export(client, project, url, run, trace_sink)
    refused = [c for c in calls if c.get("rejection")]
    # Trace policy preserves the failure status for fake providers, not Gemini-specific HTTP metadata.
    failures = [r for r in rows if r["name"] == stage and r["metadata"].get("status") == "failed"]
    assert len(refused) == len(failures) == int(bool(stage))
    if stage == "screenplay_review":
        assert not resumed and run["review_error"]
    elif stage:
        i = sent.index(stage)
        assert resumed and calls[i]["key"] == calls[i + 1]["key"]
    return outcome, [c["stage"] for c in calls if "output" in c]


@pytest.mark.parametrize("stage", [
    "reasoning", "planning", "evaluation", "scene_generation", "outline_cut_review", "screenplay_generation", "screenplay_review",
])
def test_recovery_preserves_selected_pdf(drafting, sink, monkeypatch, stage):  # noqa: F811
    with monkeypatch.context() as patch:
        baseline, clean = exercise(drafting, patch, sink)
    with monkeypatch.context() as patch:
        actual, completed = exercise(drafting, patch, sink, stage)
    assert actual == baseline
    if stage != "screenplay_review":
        assert completed == clean
    else:
        assert completed.count("screenplay_generation") == clean.count("screenplay_generation")


def test_flag_off_still_allows_manual_recovery(drafting, sink, monkeypatch):  # noqa: F811
    exercise(drafting, monkeypatch, sink, "screenplay_generation", automatic=False)
