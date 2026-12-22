"""The selected screenplay retains the author's events in action blocks, across edits and PDF."""
import json
from copy import deepcopy
from io import BytesIO
from unicodedata import normalize
from uuid import uuid4

import pytest
from pypdf import PdfReader
from test_author_action_sequence import COUNTER, HALL, LIMIT, YARD
from test_draft_runs import drafting  # noqa: F401
from test_outline_action_sequence import SALE, VALID, saved_outline
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_scene_outline import scene, update
from test_screenplay_pdf import exported
from test_screenplay_selection import select
from test_screenplay_writing import WritingProvider
from test_screenplays import block, edit, start

from app.api.routes import screenplays as routes
from app.api.schemas.screenplays import BlockRevisionResult, SceneWritingResult
from app.application.ai_provider import ProviderMetadata, StructuredResult

OPEN = ["An bước vào sân.", "An mở hộp.", "An ngồi xuống bên Lan."]
DONE = ["Linh ngồi đợi. Chiếc ghế bên cạnh vẫn gập.", "Ba bước vào phòng.",
        "Ba bấm cả hai tấm vé.", "Ba ngồi cạnh con khi màn ảnh bừng sáng."]


def output(lines, heading="Sân", dialogue=None):
    items = [dict(kind="action", text=t, speaker="") for t in lines]
    if dialogue:
        items.insert(1, dict(kind="dialogue", text=dialogue, speaker="Lan"))
    return SceneWritingResult(scene=dict(heading=heading, blocks=items))


def offer(client, p, number=2, **kwargs):
    target = p["screenplay"]["scenes"][number - 1]
    return client.post(f"/api/projects/{p['id']}/screenplay-proposals", json={
        "revision": p["revision"], "request_id": str(uuid4()), "target_scene_id": target["id"],
        "instructions": "Giữ đúng thứ tự.", **kwargs,
    })


@pytest.fixture
def writer(project_client, monkeypatch):
    client, _ = project_client
    url, saved = saved_outline(client, early=False)
    p = start(client, saved).json()
    engine = WritingProvider()
    engine.output = output(OPEN)
    monkeypatch.setattr(routes, "get_screenplay_provider", lambda: engine)
    return client, engine, url, p


@pytest.mark.parametrize("flag", ["true", "false"])
@pytest.mark.parametrize("n,lines,dialogue", [
    (1, ["Lan đợi ở quầy.", "An mở hộp."], None),
    (2, [OPEN[0], OPEN[2]], None),
    (2, [OPEN[0], OPEN[2]], "An mở hộp."),
    (2, [OPEN[0], "Lan mở hộp.", OPEN[2]], None),
    (2, [OPEN[0], OPEN[2], OPEN[1]], None),
    (2, [*OPEN, "An mở hộp lần nữa."], None),
])
def test_writer_refuses_to_move_erase_duplicate_or_say_the_action(writer, monkeypatch, n, lines, dialogue, flag):
    client, engine, url, p = writer
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", flag)
    engine.output = output(lines, "Quầy" if n == 1 else "Sân", dialogue)
    assert offer(client, p, n).status_code == 502
    saved = client.get(url).json()
    assert saved["screenplay"] == p["screenplay"] and len(engine.requests) == 1
    assert saved["screenplay_proposals"][-1]["status"] == "failed"


@pytest.mark.parametrize("n", [1, 2])
def test_request_keeps_only_the_target_passage_and_uses_the_existing_budget(writer, n):
    client, engine, _, p = writer
    if n == 1:
        engine.output = output(["Lan đợi ở quầy."], "Quầy")
    result = offer(client, p, n)
    assert result.status_code == 200, result.text
    request, = engine.requests
    data = json.loads(request.input_text)
    assert data["author_scene_requirements"] == (["Lan đợi ở quầy."] if n == 1 else [YARD])
    assert "An mở hộp" not in request.instructions
    stats = result.json()["screenplay_proposals"][-1]["parameters"]
    assert stats["request_bytes"] <= stats["request_budget_bytes"]


@pytest.mark.parametrize("n,lines,other", [
    (1, ["Lan đợi ở quầy."], "NGOẠI. SÂN - CHIỀU"),
    (2, OPEN, "NỘI. QUẦY - SÁNG"),
])
def test_heading_cannot_move_correct_actions_to_the_other_location(writer, n, lines, other):
    client, engine, url, p = writer
    engine.output = output(lines, other)
    assert offer(client, p, n).status_code == 502
    assert len(engine.requests) == 1 and client.get(url).json()["screenplay"] == p["screenplay"]


def test_an_impossible_context_fails_before_sending_instead_of_removing_the_author_source(writer):
    client, engine, url, p = writer
    engine.metadata = ProviderMetadata("fake", "local", {"num_ctx": 4609})
    result = offer(client, p)
    assert result.status_code == 422 and not engine.requests
    assert client.get(url).json()["screenplay"] == p["screenplay"]


@pytest.mark.parametrize("flag", ["true", "false"])
@pytest.mark.parametrize("replacement,ok", [("An khui chiếc hộp.", True), ("An đặt hộp xuống.", False)])
def test_only_the_merged_scene_must_contain_the_order(writer, monkeypatch, flag, replacement, ok):
    client, engine, url, p = writer
    data = edit(p)
    items = [block(text=line) for line in OPEN]
    data["screenplay"]["scenes"][1]["blocks"] = items
    p = client.put(url, json=data).json()
    selected = items[1]
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", flag)
    engine.output = BlockRevisionResult(replacements=[{
        "block_id": selected["id"], "expected": {k: selected[k] for k in ("kind", "text", "speaker")},
        "replacement": {"kind": "action", "text": replacement, "speaker": ""},
    }])
    response = offer(client, p, scope="blocks", block_ids=[selected["id"]])
    assert response.status_code == (200 if ok else 502), response.text[:160]
    if ok:
        proposed = response.json()["screenplay_proposals"][-1]["scene"]["blocks"]
        assert [b["text"] for b in proposed] == [OPEN[0], replacement, OPEN[2]]
    assert client.get(url).json()["screenplay"] == p["screenplay"] and len(engine.requests) == 1


def test_invalid_preview_or_apply_cannot_bypass_the_gate_and_manual_text_remains_editable(writer):
    client, engine, url, p = writer
    ready = offer(client, p).json()
    proposal = ready["screenplay_proposals"][-1]
    changed = deepcopy(proposal["scene"])
    changed["blocks"].pop(1)
    body = {**payload(ready), "screenplay_proposal_previews": {proposal["id"]: changed}}
    assert client.put(url, json=body).status_code == 422
    apply = url + "/screenplay-proposals/" + proposal["id"] + "/apply"
    assert client.post(apply, json={"revision": ready["revision"], "scene": changed}).status_code == 422
    assert client.get(url).json() == ready
    manual = edit(ready)
    manual["screenplay"]["scenes"][1] = changed
    assert client.put(url, json=manual).is_success
    assert client.get(url).json()["screenplay"]["scenes"][1] == changed
    assert len(engine.requests) == 1


def cinema_brief(client):
    p = start_project(client)
    url = f"/api/projects/{p['id']}"
    idea = COUNTER + " " + HALL[:-1] + " khi màn ảnh sáng lên."
    p = client.put(url, json={**payload(p), "idea": idea, "constraints": [LIMIT, "Phim ngắn 90 giây."]}).json()
    return url, p


def cinema(client):
    url, p = cinema_brief(client)
    p = develop_project(client, p)
    shell = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    items = [{**scene(location), "location": location, "characters": "Linh, Ba", "action": action}
             for location, action in [("Quầy vé", SALE), ("Khán phòng", VALID + " Màn ảnh bừng sáng.")]]
    p = client.put(url, json=update(shell, items)).json()
    return url, start(client, p).json()


def test_frozen_selection_keeps_the_exact_action_order_under_the_right_pdf_headings(project_client, monkeypatch):
    client, _ = project_client
    url, p = cinema(client)
    engine = WritingProvider()
    monkeypatch.setattr(routes, "get_screenplay_provider", lambda: engine)
    for n, (heading, lines) in enumerate([("Quầy vé", [SALE]), ("Khán phòng", DONE)], 1):
        engine.output = output(lines, heading)
        reply = offer(client, p, n)
        assert reply.is_success, reply.text[:200]
        ready = reply.json()
        proposal = ready["screenplay_proposals"][-1]
        apply = url + "/screenplay-proposals/" + proposal["id"] + "/apply"
        p = client.post(apply, json={"revision": ready["revision"]}).json()
    assert len(engine.requests) == 2
    reopened = client.get(url).json()
    assert reopened["screenplay"] == p["screenplay"]
    selected = select(client, reopened)[0].json()
    frozen = selected["screenplay_handoff"]
    assert frozen["screenplay"] == reopened["screenplay"]
    pdf = exported(client, selected)
    assert pdf.status_code == 200
    raw = " ".join(page.extract_text() for page in PdfReader(BytesIO(pdf.content)).pages)
    text = " ".join(normalize("NFC", raw).casefold().split())
    first = text.index("quầy vé")
    last = text.index("khán phòng", first)
    assert first < text.index(SALE.casefold()) < last and "bấm" not in text[first:last]
    positions = [text.index(line.casefold(), last) for line in DONE]
    assert positions == sorted(positions) and text.count("bấm cả hai tấm vé") == 1
    change = edit(selected)
    change["screenplay"]["scenes"][1]["blocks"][2]["text"] = "Tác giả đang cân nhắc."
    changed = client.put(url, json=change).json()
    assert exported(client, changed, frozen["id"]).content == pdf.content
    assert client.get(url).json() == changed and len(engine.requests) == 2


@pytest.mark.parametrize("bad", [0, 1, 2])
def test_automatic_writer_preserves_completed_scenes_and_exports_only_the_selected_result(drafting, monkeypatch, bad):
    client, providers = drafting
    url, p = cinema_brief(client)
    if bad:
        # Preserve this no-spare-call case. A funded correction is covered in test_draft_writer_repair.
        providers[2].metadata = ProviderMetadata("gemini", "fixture", {"max_calls": 4 + bad})

    def scenes(request):
        providers[1].requests.append(request)
        return StructuredResult(request.response_model(scenes=[
            dict(title="Quầy vé", location="Quầy vé", action=SALE, characters="Linh, Ba"),
            dict(title="Khán phòng", location="Khán phòng", action=VALID + " Màn ảnh bừng sáng.",
                 characters="Linh, Ba"),
        ]), "scenes")

    def write(request):
        providers[2].requests.append(request)
        n = len(providers[2].requests)
        data = json.loads(request.input_text)
        assert data["author_scene_requirements"][0].startswith("Linh" if n == 1 else "Trong")
        lines = [SALE] if n == 1 else DONE
        if bad == n:
            lines = [SALE, DONE[2]] if n == 1 else [DONE[0], DONE[1], DONE[3]]
        return StructuredResult(output(lines, ("Quầy vé", "Khán phòng")[n - 1]), "writer")

    monkeypatch.setattr(providers[1], "request_structured", scenes)
    monkeypatch.setattr(providers[2], "request_structured", write)
    key = str(uuid4())
    run = url + "/draft-runs/" + key
    assert client.post(url + "/draft-runs", json={"revision": p["revision"], "request_id": key}).is_success
    assert client.post(run + "/continue", json={"candidate_revision": client.get(run).json()["candidate_revision"]}).is_success
    info = client.get(run).json()
    proposal = client.get(run + "/candidate").json()
    script = proposal["project"]["screenplay"]
    assert len(providers[1].requests) == 1 and len(providers[2].requests) == (bad or 2)
    assert info["completed_scenes"] == (bad - 1 if bad else 2)
    assert not client.get(url).json()["screenplay"]
    if bad:
        assert info["status"] == "partial" and not script["scenes"][bad - 1]["blocks"]
        assert not providers[3].requests and client.get(run + "/candidate").json() == proposal
        return
    assert info["status"] == "ready"
    assert [b["text"] for b in script["scenes"][1]["blocks"]] == DONE
    saved = client.post(run + "/adopt", json={"revision": p["revision"],
                        "candidate_revision": proposal["revision"]}).json()
    counts = [len(provider.requests) for provider in providers]
    chosen = select(client, saved)[0].json()
    assert chosen["screenplay_handoff"]["screenplay"]["scenes"] == script["scenes"]
    pdf = exported(client, chosen)
    assert pdf.status_code == 200 and PdfReader(BytesIO(pdf.content)).pages
    assert counts == [len(provider.requests) for provider in providers]
