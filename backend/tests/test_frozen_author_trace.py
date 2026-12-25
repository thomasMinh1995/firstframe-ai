"""Trace the exact brief revision into the selected PDF without exporting author data."""
import json

from test_draft_runs import begin, complete, drafting  # noqa: F401
from test_langfuse_export import langfuse, staging  # noqa: F401
from test_screenplay_selection import select
from test_workflow_trace import events, sink, project_client  # noqa: F401
from app.application.workflow_tracing import TRACE_ID_HEADER


def test_same_author_fingerprint_from_brief_to_print(sink, drafting):
    client, _, p, _, url, _ = begin(drafting)
    _, candidate = complete(client, url)
    adopted = client.post(url+"/adopt", json={
        "revision": p["revision"], "candidate_revision": candidate["revision"]})
    selected = select(client, adopted.json())[0].json()
    sid = selected["screenplay_handoff"]["id"]
    pdf = client.get(f"/api/projects/{p['id']}/screenplay-selections/{sid}/pdf")
    assert pdf.content.startswith(b"%PDF")
    rows = list(events(sink, pdf.headers[TRACE_ID_HEADER]))
    stages = {"brief", "plan_applied", "outline_raw", "outline_applied", "scene_applied", "pdf"}
    relevant = [row for row in rows if row["name"] in stages]
    assert {r["name"] for r in relevant} == stages
    signatures = {row["metadata"].get("author_source_v1_sha256") for row in relevant}
    assert len(signatures) == 1 and None not in signatures
    assert p["idea"] not in json.dumps(rows, ensure_ascii=False)
