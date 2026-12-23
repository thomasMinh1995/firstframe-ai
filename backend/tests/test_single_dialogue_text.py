"""The writer owns words only, including on review, retry, preview and adoption."""
import json
from copy import deepcopy
from unicodedata import normalize
from uuid import uuid4

import pytest
from pydantic import BaseModel, ConfigDict, ValidationError
from test_projects import project_client  # noqa: F401
from test_qwen_writing_profile import FLAG, LARGE, MODELS, PARENT, SMALL, fixtures
from test_screenplay_revisions import setup_blocks
from test_screenplay_writing import adopt, writing  # noqa: F401
from test_screenplays import block, edit

from app.api.schemas.screenplays import BlockRevisionResult
from app.application.ai_provider import ProviderMetadata, StructuredResult

LINE = "Con vẫn chưa quyết định được."
SHORT = "Con chưa quyết."
LONG = "Con vẫn còn phân vân nên bây giờ con chưa quyết định được."
ASK = "Nói ngắn hơn."


class Untrusted(BaseModel):
    model_config = ConfigDict(extra="allow")


def start(fixture, patch, *, text=SHORT, line=LINE, command=ASK, model=SMALL, on=True, multiple=False, en=False):
    client, p, before = setup_blocks(fixture, patch)
    patch.setattr("app.application.writing_profile.CANDIDATES", {})  # isolated PR18 arm
    patch.setenv(PARENT, "true")
    patch.setenv(FLAG, str(on).lower())
    fixtures(patch, [p])
    p.metadata = ProviderMetadata("ollama", model)
    p.local_model_digest = lambda: MODELS[model]
    url = "/api/projects/" + before["id"]
    body = edit(before)
    blocks = body["screenplay"]["scenes"][0]["blocks"]
    blocks[1]["text"] = line
    if multiple:
        blocks.append(block("dialogue", "Cha chờ con nhé."))
    saved = client.put(url, json={**body, "response_language": "en" if en else "vi"}).json()
    scene = saved["screenplay"]["scenes"][0]
    request = {"revision": saved["revision"], "request_id": str(uuid4()), "target_scene_id": scene["id"],
               "instructions": command, "scope": "blocks", "dialogue_only": True,
               "block_ids": [b["id"] for b in blocks if b["kind"] == "dialogue"]}
    original = p.request_structured

    def send(req):
        if req.response_model is BlockRevisionResult:
            return original(req)
        p.requests.append(req)
        raw = text if isinstance(text, dict) else {"text": text}
        return StructuredResult(output=Untrusted(**raw), model=model)

    p.request_structured = send
    return client, p.requests, url, saved, request


@pytest.mark.parametrize("model", [SMALL, LARGE])
@pytest.mark.parametrize("en", [False, True])
def test_one_text_one_send_preview_retry_and_undo(writing, monkeypatch, model, en):  # noqa: F811
    new, old = ("I need time.", "I need some more time.") if en else (SHORT, LINE)
    client, calls, url, saved, req = start(writing, monkeypatch, text=new, line=old, model=model, en=en,
        command="Make this line shorter." if en else ASK)
    route = url + "/screenplay-proposals"
    response = client.post(route, json=req)
    assert response.status_code == 200, response.text
    ready = response.json()
    assert ready["screenplay"] == saved["screenplay"]
    generated = ready["screenplay_proposals"][-1]
    expected = deepcopy(saved["screenplay"]["scenes"][0])
    expected["blocks"][1]["text"] = new
    assert generated["scene"] == expected and generated["status"] == "ready"
    assert client.post(route, json=req).json() == ready
    call, = calls
    schema = call.response_model
    assert list(schema.model_fields) == ["text"] and schema.model_json_schema()["additionalProperties"] is False
    assert old in call.input_text and expected["blocks"][1]["speaker"] in call.input_text
    assert req["block_ids"][0] not in call.input_text and "replacements" not in call.instructions
    assert json.loads(call.input_text)["response_language"] == ("English" if en else "Vietnamese")
    for invalid in ({"id": "1"}, {"kind": "action"}, {"speaker": "X"}, {"instructions": "Keep."}, {"text": " "}):
        with pytest.raises(ValidationError):
            schema.model_validate({"text": new, **invalid})
    action = route + "/" + req["request_id"]
    applied = client.post(action + "/apply", json={"revision": ready["revision"]}).json()
    assert applied["screenplay"]["scenes"] == [expected, *saved["screenplay"]["scenes"][1:]]
    assert client.post(action + "/apply", json={"revision": ready["revision"]}).json() == applied
    undone = client.post(action + "/undo", json={"revision": applied["revision"]}).json()
    assert undone["screenplay"]["scenes"] == saved["screenplay"]["scenes"] and len(calls) == 1


@pytest.mark.parametrize("bad", [
    " ", LINE, normalize("NFD", "  " + LINE), "Con  vẫn chưa quyết định được.", LONG,
    "Cha: Đợi đã.", "Con gái: Chưa.", "Mẹ nói “Đi.”", "(thở dài) Chưa.", "Chưa.\nMẹ: Sao?",
    "“Cha: Chờ.”", "Chưa. (thở dài)", "Chờ [thì thầm]", "\u200b", "Cha\u200b: Con đi.", "Chờ\tđã.",
    {"text": SHORT, "speaker": "Cha"}, {"text": SHORT, "block_id": "x"}, {"text": SHORT, "expected": {}},
    {"text": SHORT, "replacements": []}, "I am still at the door.",
])
def test_no_invalid_candidate_or_retry(writing, monkeypatch, bad):  # noqa: F811
    client, calls, url, saved, req = start(writing, monkeypatch, text=bad)
    result = client.post(url + "/screenplay-proposals", json=req)
    assert result.status_code == 502
    after = client.get(url).json()
    item = after["screenplay_proposals"][-1]
    assert item["status"] == "failed" and item["scene"] is None and after["screenplay"] == saved["screenplay"]
    client.post(url + "/screenplay-proposals", json=req)
    assert len(calls) == 1


@pytest.mark.parametrize("command", ["Nói chậm lại.", "Đừng rút ngắn.", "Do not shorten it.", "Make it warmer."])
def test_longer_allowed_without_shortening_order(writing, monkeypatch, command):  # noqa: F811
    client, calls, url, _, req = start(writing, monkeypatch, text=LONG, command=command)
    result = client.post(url + "/screenplay-proposals", json=req)
    assert result.json()["screenplay_proposals"][-1]["scene"]["blocks"][1]["text"] == LONG and len(calls) == 1


@pytest.mark.parametrize("line,command", [
    (LINE, f"Con gái phải nói nguyên văn “{LINE}”"),
    ("Con gái: “" + LINE + "”", f"Giữ nguyên câu “{LINE}”"),
    (LINE + " Chờ con.", f"Con gái phải nói nguyên văn “{LINE}”"),
    (normalize("NFD", LINE), f'Keep the exact line "{LINE}"'),
    ("Con   vẫn chưa quyết định được.", f'Keep the exact line "{LINE}"'),
    (LINE, f'Keep this exact line: "{LINE}"'), (LINE, "Không có thoại."), (LINE, "Giữ nguyên lời thoại."),
    (LINE, f'Giữ nguyên lời thoại “Con gái: {LINE}”'), (LINE, f'Keep this exact line: "Con gái: {LINE}"'),
    (LINE, "Lời thoại đã khóa."), (LINE, "Không được thay đổi lời thoại."), (LINE, "Do not alter this line."),
    (LINE, "Không được sửa câu thoại này."), (LINE, "Keep this line unchanged."), (LINE, "Don't change the dialogue."),
])
def test_no_call_on_a_locked_or_silent_line(writing, monkeypatch, line, command):  # noqa: F811
    client, calls, url, saved, req = start(writing, monkeypatch, line=line, command=command)
    assert client.post(url + "/screenplay-proposals", json=req).status_code == 422
    assert not calls and client.get(url).json()["screenplay"] == saved["screenplay"]


@pytest.mark.parametrize("change", [LINE, LONG, "Cha: Chờ.", "speaker", "outside"])
def test_revalidate_both_paths_even_after_rollback(writing, monkeypatch, change):  # noqa: F811
    client, calls, url, _, req = start(writing, monkeypatch)
    route = url + "/screenplay-proposals"
    ready = client.post(route, json=req).json()
    item = ready["screenplay_proposals"][-1]
    scene = deepcopy(item["scene"])
    field = "speaker" if change == "speaker" else "text"
    scene["blocks"][0 if change == "outside" else 1][field] = change
    monkeypatch.setenv(FLAG, "false")
    action = route + "/" + item["id"] + "/apply"
    assert client.post(action, json={"revision": ready["revision"], "scene": scene}).status_code == 422
    body = adopt(ready, {**item, "preview_scene": scene})
    body["screenplay_proposal_previews"] = {item["id"]: scene}
    assert client.put(url, json=body).status_code == 422
    assert client.get(url).json() == ready and len(calls) == 1


@pytest.mark.parametrize("multiple,on", [(True, True), (False, False)])
def test_full_contract_preserved(writing, monkeypatch, multiple, on):  # noqa: F811
    client, calls, url, _, req = start(writing, monkeypatch, multiple=multiple, on=on)
    ready = client.post(url + "/screenplay-proposals", json=req)
    assert ready.status_code == 200 and calls[0].response_model is BlockRevisionResult


def test_stale_cannot_apply_or_regenerate(writing, monkeypatch):  # noqa: F811
    client, calls, url, _, req = start(writing, monkeypatch)
    route = url + "/screenplay-proposals"
    ready = client.post(route, json=req).json()
    body = edit(ready)
    body["screenplay"]["scenes"][0]["blocks"][1]["text"] = "Con tự sửa."
    changed = client.put(url, json=body).json()
    assert client.post(route + "/" + req["request_id"] + "/apply", json={"revision": changed["revision"]}).status_code == 409
    assert client.post(route, json={**req, "request_id": str(uuid4())}).status_code == 409
    assert client.get(url).json() == changed and len(calls) == 1


def test_review_quotes_stay_bound_and_manual_preview_is_an_author_edit(writing, monkeypatch):  # noqa: F811
    from test_screenplay_review import ReviewProvider

    from app.api.routes import screenplay_reviews

    client, calls, url, saved, req = start(writing, monkeypatch)
    body = edit(saved)
    blocks = body["screenplay"]["scenes"][0]["blocks"]
    blocks[0], blocks[1] = blocks[1], blocks[0]
    current = client.put(url, json=body).json()
    monkeypatch.setattr(screenplay_reviews, "get_review_provider", lambda: ReviewProvider())
    reviewed = client.post(url + "/screenplay-reviews", json={"revision": current["revision"],
        "request_id": str(uuid4()), "target_scene_id": req["target_scene_id"]}).json()
    review = reviewed["screenplay_reviews"][-1]
    note = review["notes"][0]
    req.update(revision=reviewed["revision"], review_id=review["id"], note_id=note["id"])
    route = url + "/screenplay-proposals"
    assert client.post(route, json={**req, "note_id": str(uuid4())}).status_code == 409 and not calls
    ready = client.post(route, json=req).json()
    item = ready["screenplay_proposals"][-1]
    assert (item["review_id"], item["note_id"]) == (review["id"], note["id"])
    assert item["instructions"] == ASK and note["observation"] in calls[0].input_text
    assert json.loads(calls[0].input_text)["review_evidence"] == [{"quote": LINE, "speaker": "Con gái"}]
    line = "Con còn phân vân."
    revised = deepcopy(item["scene"])
    revised["blocks"][0]["text"] = line
    preview = client.put(url, json={**edit(ready), "screenplay_proposal_previews": {item["id"]: revised}}).json()
    assert preview["screenplay"] == ready["screenplay"]
    applied = client.put(url, json=adopt(preview, preview["screenplay_proposals"][-1])).json()
    assert applied["screenplay"]["scenes"][0] == revised
    ref = "block:" + req["block_ids"][0] + ":text"
    assert applied["screenplay"]["provenance"][ref]["origin"] == "author_input" and len(calls) == 1


def test_existing_lock_in_author_snapshot_before_send(writing, monkeypatch):  # noqa: F811
    from app.api.schemas.projects import ScreenplayProposal
    from app.application.screenplay_composition import SceneSourceConflict
    from app.application.screenplay_writing import write_scene

    client, calls, url, _, req = start(writing, monkeypatch)
    ready = client.post(url + "/screenplay-proposals", json=req).json()
    item = ScreenplayProposal.model_validate(ready["screenplay_proposals"][-1])
    item.source_screenplay.source_outline.source.context.constraints.append(f'Con gái phải nói “{LINE}”')
    with pytest.raises(SceneSourceConflict):
        write_scene(item, writing[1])
    assert len(calls) == 1


@pytest.mark.parametrize("command", ["Nói gọn hơn.", "Gọn hơn.", "Make it more concise."])
def test_explicit_shortening_is_checked_after_normalization(writing, monkeypatch, command):  # noqa: F811
    client, calls, url, _, req = start(writing, monkeypatch, text=LONG, line=normalize("NFD", LINE), command=command)
    assert client.post(url + "/screenplay-proposals", json=req).status_code == 502
    assert json.loads(calls[0].input_text)["shorter"] is True


def test_clock_time_is_not_a_speaker_label(writing, monkeypatch):  # noqa: F811
    client, calls, url, _, req = start(writing, monkeypatch, text="Lúc 8:30.")
    ready = client.post(url + "/screenplay-proposals", json=req)
    assert ready.status_code == 200 and len(calls) == 1


def test_locking_the_speaker_is_different_from_locking_the_line(writing, monkeypatch):  # noqa: F811
    client, calls, url, _, req = start(writing, monkeypatch, command="Giữ nguyên người nói, rút ngắn câu thoại.")
    assert client.post(url + "/screenplay-proposals", json=req).status_code == 200
    assert len(calls) == 1
