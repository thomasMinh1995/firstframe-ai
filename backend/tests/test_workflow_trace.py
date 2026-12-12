import json
import re
from hashlib import sha256
from uuid import uuid4

import pytest
from test_authentication import screenplay_sketch_request, signed_in  # noqa: F401
from test_draft_runs import begin, complete, drafting  # noqa: F401
from test_gemini_provider import configured  # noqa: F401
from test_langfuse_export import MARKERS, langfuse, staging  # noqa: F401
from test_lf01_story_plan_tracing import project_client  # noqa: F401
from test_scene_outline import update
from test_scene_suggestions import setup, suggest  # noqa: F401
from test_screenplay_selection import select
from test_screenplays import start

from app.application.workflow_tracing import TRACE_ID_HEADER


@pytest.fixture
def sink(staging, monkeypatch):  # noqa: F811
    monkeypatch.setenv("FIRSTFRAME_WORKFLOW_TRACING", "true")
    monkeypatch.setenv("DATASET_RECORDING", "off")
    return staging[0]


def events(sink, trace_id):
    def walk(span):
        assert span.ended
        yield span.data
        for child in span.children:
            yield from walk(child)

    for root in sink.children:
        if root.data["trace_context"]["trace_id"] == trace_id:
            yield from walk(root)


def test_continue_adopt_pdf_link_back_to_exact_run(sink, drafting):  # noqa: F811
    client, _, p, base, url, body = begin(drafting)
    _, c = complete(client, url)
    choice = client.post(url+"/adopt", json={"revision": p["revision"], "candidate_revision": c["revision"]})
    selected = select(client, choice.json())[0].json()
    selection = selected["screenplay_handoff"]["id"]
    download = f"/api/projects/{p['id']}/screenplay-selections/{selection}/pdf"
    pdf = client.get(download)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")
    trace_id = pdf.headers.get(TRACE_ID_HEADER, "")
    assert re.fullmatch("[a-f0-9]{32}", trace_id)
    recorded = list(events(sink, trace_id))
    names = [e["name"] for e in recorded]
    for stage in ("draft_run", "reasoning", "planning", "scene_generation", "cut_check",
                  "screenplay_generation", "screenplay_review", "adopt", "selection", "pdf"):
        assert stage in names
    assert names.index("cut_check") < names.index("screenplay_generation")
    assert [r["metadata"]["status"] for r in recorded if r["name"] == "draft_run"] == ["needs_input", "ready"]
    assert names.count("screenplay_generation") == len(selected["screenplay"]["scenes"])
    assert recorded[-1]["metadata"]["pdf_sha256"] == sha256(pdf.content).hexdigest()
    serialized = json.dumps(recorded, ensure_ascii=False)
    assert all(x not in serialized for x in (*MARKERS, p["idea"], p["id"], body["request_id"]))
    next_id = str(uuid4())
    second = client.post(base, json={"request_id": next_id, "revision": selected["revision"]})
    assert second.status_code == 200 and sink.children[-1].data["trace_context"]["trace_id"] != trace_id
    assert client.get(download).headers[TRACE_ID_HEADER] == trace_id
    assert "step" not in names
    assert len({r["metadata"]["scene_sha256"] for r in recorded if r["name"] == "screenplay_generation"}) == 2


def test_manual_outline_applied_before_writer(sink, setup):  # noqa: F811
    client, provider, project = setup
    response, _ = suggest(client, project)
    p = response.json()
    proposal = p["scene_proposals"][-1]
    data = update(p, proposal["scenes"])
    data["scene_proposal_id"] = proposal["id"]
    saved = client.put(f"/api/projects/{p['id']}", json=data)
    assert saved.status_code == 200, saved.text
    assert start(client, saved.json()).status_code == 200
    trace_id = sink.children[-1].data["trace_context"]["trace_id"]
    rows = list(events(sink, trace_id))
    names = [r["name"] for r in rows]
    for action in ("brief", "reasoning", "planning", "scene_generation", "outline_applied", "cut_check"):
        assert action in names
    assert names.index("scene_generation") < names.index("outline_applied") < names.index("cut_check")
    assert len(provider.requests) == 1


def test_cut_retry_repair_and_block_before_writer(sink, project_client, monkeypatch):  # noqa: F811
    from test_outline_cut_handoff import brief

    from app.application.ai_provider import ProviderMetadata, StructuredResult

    client, _ = project_client
    url, project = brief(client)
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()
    calls = []

    class Provider:
        metadata = ProviderMetadata("gemini", "gemini-test")

        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "gemini-test")
            calls.append(request.stage)
            ending = "Bà Lan hỏi: “Mai con đi à?”. Hà quay đi." if len(calls) == 1 else "Bà Lan ngồi xuống."
            output = request.response_model(closing_speaker="Bà Lan", scenes=[
                {"title": "Bếp", "characters": "Hà", "action": "Hà buông tay khỏi chén."},
                {"title": "Câu hỏi", "characters": "Hà, Bà Lan", "action": ending},
            ])
            return StructuredResult(output, "gemini-test", raw_output=MARKERS[2], usage_details={"total": 97})

    monkeypatch.setenv("GEMINI_MODEL", "gemini-test")
    monkeypatch.setattr("app.api.routes.projects.get_scene_provider", Provider)
    response, _ = suggest(client, outline)
    assert response.status_code == 200, response.text
    project = response.json()
    scenes = project["scene_proposals"][-1]["scenes"]
    scenes[1]["action"] += " Hà đi ra."
    saved = client.put(url, json=update(project, scenes))
    assert start(client, saved.json()).status_code == 422
    records = list(events(sink, project["workflow_trace_id"]))
    names = [row["name"] for row in records]
    assert "screenplay_generation" not in names and records[-1]["metadata"]["status"] == "blocked"
    assert names[-2] == "outline_applied"
    assert records[-2]["metadata"]["value_sha256"] == records[-1]["metadata"]["value_sha256"]
    assert names.index("outline_retry") < names.index("outline_repaired") < names.index("outline_cut_review", names.index("outline_retry")) < names.index("outline_ready")
    assert [row["metadata"]["attempt"] for row in records if row["name"] == "outline_raw"] == [1, 2]
    gen = next(row for row in records if row["name"] == "scene_generation")
    assert gen["model"] == "gemini-test" and gen["usage_details"]["total"] == 97
    assert gen["metadata"]["raw_sha256"] == sha256(MARKERS[2].encode()).hexdigest()
    assert {"input_sha256", "schema_sha256", "prompt_sha256", "parsed_sha256"} <= gen["metadata"].keys()
    assert MARKERS[2] not in str(records)


def test_image_and_pdf_only_emit_hashes(sink, screenplay_sketch_request, monkeypatch):  # noqa: F811
    from test_screenplay_pdf import keep_pdf_sketch

    client, url, project, _, provider = screenplay_sketch_request
    scene = project["screenplay"]["scenes"][0]
    project, image = keep_pdf_sketch(client, url, project, provider, scene, "red")
    choice = select(client, project)[0].json()["screenplay_handoff"]
    path = f"{url}/screenplay-selections/{choice['id']}/pdf?include_images=true"
    pdf = client.get(path)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")
    rows = list(events(sink, pdf.headers[TRACE_ID_HEADER]))
    generated = next(r for r in rows if r["name"] == "image")
    assert generated["metadata"]["scene_sha256"] == sha256(scene["id"].encode()).hexdigest()
    assert generated["metadata"]["prompt_sha256"] == sha256(image["prompt"].encode()).hexdigest()
    for field in ("images_sha256", "selection_sha256"):
        assert rows[-2]["metadata"][field] == rows[-1]["metadata"][field]
    assert all(x not in str(rows) for x in (image["prompt"], image["id"], "alice@example.test", "Bearer alice"))
    monkeypatch.delenv("LANGFUSE_SECRET_KEY")
    offline = client.get(path)
    assert TRACE_ID_HEADER not in offline.headers and offline.content == pdf.content


def test_replayed_result_has_no_second_usage(sink, configured):  # noqa: F811
    from types import SimpleNamespace

    from test_gemini_provider import REVIEW

    from app.application.draft_workflow import RecordedProvider
    from app.application.workflow_tracing import TracedStoryProvider, action
    from app.infrastructure.provider_factory import create_provider

    run = {"calls": [], "cancel_requested": False}
    store = SimpleNamespace(get_run=lambda *_: run, change=lambda _p, _r, apply: apply(run))
    provider = TracedStoryProvider(RecordedProvider(create_provider(), store, "p", "r"))
    trace_id = uuid4().hex
    with action("draft_run", trace_id):
        assert provider.request_structured(REVIEW).output == provider.request_structured(REVIEW).output
    rows = [r for r in events(sink, trace_id) if r["name"] == REVIEW.stage]
    assert [r["metadata"]["status"] for r in rows] == ["completed", "replay"]
    assert len(configured) == 1 and "usage_details" in rows[0] and "usage_details" not in rows[1]
