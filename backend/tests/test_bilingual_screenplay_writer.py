"""Writer checks only newly generated blocks, never the original text or its translation."""
import json
from uuid import uuid4

import pytest
from test_projects import payload, project_client
from test_screenplays import edit
from test_screenplay_revisions import setup_blocks
from test_screenplay_writing import generate, writing

VI = "Người cha đặt lá thư trên bàn rồi chờ con gái về nhà."
EN = "The father puts the letter on the table and waits for his daughter."


def switch(client, p, target):
    return client.put("/api/projects/" + p["id"], json={**payload(p), "response_language": target}).json()


@pytest.mark.parametrize("target,wrong,right", [("vi", EN, VI), ("en", VI, EN)])
@pytest.mark.parametrize("field", ["action", "dialogue"])
def test_wrong_action_or_dialogue_rejects_the_preview_without_retry(writing, monkeypatch, target, wrong, right, field):
    client, provider, p, _ = writing
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    p = switch(client, p, target)
    for block in provider.output.scene.blocks:
        block.text = wrong if block.kind == field else right
    result, body = generate(client, p)
    assert result.status_code == 502
    assert result.json()["code"] == "generated_language_mismatch"
    assert result.json()["params"]["field"] == field
    assert wrong not in result.text
    url = "/api/projects/" + p["id"]
    saved = client.get(url).json()
    assert saved["screenplay"] == p["screenplay"]
    assert saved["screenplay_proposals"][-1]["status"] == "failed"
    assert body["request_id"] not in saved["applicable_screenplay_proposal_ids"]
    client.post(url + "/screenplay-proposals", json=body)
    assert len(provider.requests) == 1


@pytest.mark.parametrize("wrong", [True, False])
@pytest.mark.parametrize("dialogue", [True, False])
def test_scoped_revision_preserves_opposite_language_around_the_selection(writing, monkeypatch, wrong, dialogue):
    client, provider, p = setup_blocks(writing, monkeypatch)
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    url = "/api/projects/" + p["id"]
    body = edit(p)
    for block in body["screenplay"]["scenes"][0]["blocks"]:
        block["text"] = VI
    p = client.put(url, json={**body, "response_language": "en"}).json()
    target = p["screenplay"]["scenes"][0]
    index = 1 if dialogue else 0
    selected = target["blocks"][index]
    original = provider.request_structured

    def replace(req):
        result = original(req)
        assert json.loads(req.input_text)["response_language"] == "English"
        result.output.replacements[0].replacement.text = VI + " Cô đợi." if wrong else EN
        return result

    monkeypatch.setattr(provider, "request_structured", replace)
    rid = str(uuid4())
    result = client.post(url + "/screenplay-proposals/stream", json={"revision": p["revision"], "request_id": rid,
        "target_scene_id": target["id"], "scope": "blocks", "block_ids": [selected["id"]], "dialogue_only": dialogue})
    final = json.loads(result.text.splitlines()[-1])
    assert client.get(url).json()["screenplay"] == p["screenplay"]
    if wrong:
        assert final["type"] == "error" and final["code"] == "generated_language_mismatch"
    else:
        assert final["type"] == "result"
        ready = final["project"]
        preview = ready["screenplay_proposals"][-1]["scene"]["blocks"]
        assert preview == [{**b, "text": EN} if b == selected else b for b in target["blocks"]]
        applied = client.post(url + f"/screenplay-proposals/{rid}/apply", json={"revision": ready["revision"]}).json()
        assert applied["screenplay"]["scenes"][0]["blocks"] == preview
        assert applied["screenplay"]["scenes"][1] == p["screenplay"]["scenes"][1]
    assert len(provider.requests) == 1


@pytest.mark.parametrize("source,target,expected", [
    (VI, "en", EN), (EN, "vi", VI), (EN, "en", EN), (VI, "vi", VI),
])
def test_composition_keeps_or_translates_one_beat_in_the_same_request(monkeypatch, source, target, expected):
    from test_screenplay_composition import saved, CompositionProvider
    from app.application.ai_provider import StructuredResult
    from app.application.screenplay_writing import write_scene

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    p = saved()
    p.target_language = target
    scene = next(s for s in p.source_screenplay.scenes if s.id == p.target_scene_id)
    scene.blocks = []
    next(s for s in p.source_screenplay.source_outline.scenes if s.id == scene.source_scene_id).action = source
    before = p.model_dump()
    provider = CompositionProvider()
    language = "English" if target == "en" else "Vietnamese"

    def respond(req):
        provider.requests.append(req)
        data = json.loads(req.input_text)
        assert data["fixed_action_beats"] == [source]
        assert data["translate_actions"] is (expected != source)
        assert data["response_language"] == language
        heading = req.response_model.model_json_schema()["properties"]["heading"]["const"]
        output = req.response_model(heading=heading, dialogue=[], translations=[expected] if expected != source else [])
        return StructuredResult(output, "writer")

    provider.request_structured = respond
    ready = write_scene(p, provider)
    assert [b.text for b in ready.scene.blocks] == [expected]
    assert p.model_dump() == before
    request, = provider.requests
    assert request.instructions.startswith("Target response language: " + language)
    if language == "Vietnamese":
        assert "translate each beat to English" not in request.instructions
    assert ready.parameters["request_bytes"] <= ready.parameters["request_budget_bytes"]


@pytest.mark.parametrize("target", ["vi", "en"])
@pytest.mark.parametrize("backend", ["ollama", "gemini"])
def test_compaction_counts_the_instruction_and_keeps_the_target(writing, monkeypatch, target, backend):
    from test_writer_scene_budget import test_long_previous_scenes_keep_context_for_target_cut as check_budget
    client, provider, project, text = writing
    project = switch(client, project, target)
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    if target == "en":
        provider.output.scene.heading = "INT. HOUSE — DAY"
        provider.output.scene.blocks[0].text = EN
        provider.output.scene.blocks[1].text = "What are you waiting for?"
    check_budget((client, provider, project, text), False, backend)
    request, = provider.requests
    language = "English" if target == "en" else "Vietnamese"
    assert request.instructions.startswith("Target response language: " + language)
    assert json.loads(request.input_text)["response_language"] == language


@pytest.mark.parametrize("index", [0, 1])
def test_the_paced_writer_keeps_its_silent_cut_and_final_quote(writing, monkeypatch, index):
    from test_short_film_ending import test_writer_expands_saved_beats_and_preserves_the_cut as anchored

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    anchored(writing, monkeypatch, index, "")
    request, = writing[1].requests
    assert request.instructions.startswith("Target response language: Vietnamese")
    assert json.loads(request.input_text)["response_language"] == "Vietnamese"


@pytest.mark.parametrize("target,number", [("vi", 2), ("en", 1)])
def test_mixed_composition_only_asks_for_the_other_language(monkeypatch, target, number):
    from test_screenplay_composition import saved, composition_request, render_composition
    from pydantic import ValidationError

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    p = saved()
    p.target_language = target
    scene = next(s for s in p.source_screenplay.scenes if s.id == p.target_scene_id)
    scene.blocks = []
    original = [VI, "The father opens the door and turns to his daughter."]
    replacement = EN if target == "en" else "Người cha mở cửa rồi quay sang con gái."
    next(s for s in p.source_screenplay.source_outline.scenes if s.id == scene.source_scene_id).action = " ".join(original)
    language = "English" if target == "en" else "Vietnamese"
    req, beats = composition_request(p, language)
    data = json.loads(req.input_text)
    assert beats == original and data["translate_beat_numbers"] == [number]
    heading = req.response_model.model_json_schema()["properties"]["heading"]["const"]
    with pytest.raises(ValidationError):
        req.response_model(heading=heading, dialogue=[], translations=[VI, EN])
    output = req.response_model(heading=heading, dialogue=[], translations=[replacement])
    ready = render_composition(output, beats, language, data)
    assert [block.text for block in ready.blocks] == [
        replacement if i == number else t for i, t in enumerate(original, 1)]
    assert beats == original


@pytest.mark.parametrize("mode", ["keep", "translate", "speaker", "after", "duplicate"])
def test_an_english_last_line_stays_verbatim_in_a_vietnamese_scene(writing, monkeypatch, mode):
    from app.api.routes import projects

    client, provider, p, _ = writing
    p = switch(client, p, "vi")
    url = "/api/projects/" + p["id"]
    line = "Will you wait here with me?"

    def lock(raw):
        outline = raw["screenplay"]["source_outline"]
        outline["source"]["context"]["constraints"] = [f'Final line “{line}”. Cut immediately after this line.']
        outline["scenes"][-1].update(characters="Nga, Minh", action=f'{VI} Nga asks: “{line}”.')

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    projects.get_project_store().update(p["id"], lock)
    p = client.get(url).json()
    blocks = provider.output.scene.blocks
    blocks[0].text = VI
    blocks[1].text = line if mode != "translate" else "Anh ở lại đây với em được không?"
    blocks[1].speaker = "Minh" if mode == "speaker" else "Nga"
    if mode in {"after", "duplicate"}:
        blocks.append(blocks[int(mode == "duplicate")].model_copy())
    result = client.post(url + "/screenplay-proposals", json={"revision": p["revision"], "request_id": str(uuid4()),
        "target_scene_id": p["screenplay"]["scenes"][-1]["id"]})
    assert result.status_code == (200 if mode == "keep" else 502)
    assert len(provider.requests) == 1
    assert client.get(url).json()["screenplay"] == p["screenplay"]
    if mode == "keep":
        assert result.json()["screenplay_proposals"][-1]["scene"]["blocks"][-1]["text"] == line


@pytest.mark.parametrize("field", ["heading", "second_sentence", "quote"])
def test_rejects_a_wrong_heading_an_unlocked_quote_or_one_beat_inside_an_action(writing, monkeypatch, field):
    client, provider, p, _ = writing
    p = switch(client, p, "vi")
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    if field == "heading":
        provider.output.scene.heading = "The kitchen of the house at the end of the road"
    else:
        provider.output.scene.blocks[0].text = VI + " " + (EN if field == "second_sentence" else f'“{EN}”')
    result, _ = generate(client, p)
    assert result.status_code == 502
    assert result.json()["params"]["field"] == ("heading" if field == "heading" else "action")
    assert len(provider.requests) == 1


def test_compacted_performance_preserves_the_target_and_only_checks_new_details(monkeypatch):
    from app.application import screenplay_writing
    from test_scene_development import basket, Writer, OPEN

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    seen = []
    check = screenplay_writing.check_generated

    def observe(target, stage, fields, **kwargs):
        seen.append(fields)
        return check(target, stage, fields, **kwargs)

    monkeypatch.setattr(screenplay_writing, "check_generated", observe)
    p = basket(index=0)
    p.source_screenplay.source_outline.source.context.idea = "Lan hẹn về quê. " + "sáng " * 43 + "mai."
    p.instructions = "Giữ nguyên ý."
    before = screenplay_writing.write_scene(p, Writer([""] * 3))
    p.instructions += "a" * (12001 - before.parameters["request_bytes"])
    provider = Writer([""] * 3)
    after = screenplay_writing.write_scene(p, provider)
    request, = provider.calls
    assert after.parameters["context_compacted"]
    assert request.instructions.startswith("Target response language: Vietnamese")
    assert json.loads(request.input_text)["response_language"] == "Vietnamese"
    assert after.scene.blocks[-1].text == OPEN[-1]
    assert not any(t in str(seen) for t in OPEN)


@pytest.mark.parametrize("target,source", [("vi", EN), ("en", VI)])
def test_invalid_composition_is_checked_after_rendering(monkeypatch, target, source):
    from test_screenplay_composition import saved, CompositionProvider
    from app.application.ai_provider import StructuredResult
    from app.application.generated_language import GeneratedLanguageMismatch
    from app.application.screenplay_writing import write_scene

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    p = saved()
    p.target_language = target
    scene = next(s for s in p.source_screenplay.scenes if s.id == p.target_scene_id)
    scene.blocks = []
    next(s for s in p.source_screenplay.source_outline.scenes if s.id == scene.source_scene_id).action = source
    provider = CompositionProvider()

    def respond(req):
        provider.requests.append(req)
        heading = req.response_model.model_json_schema()["properties"]["heading"]["const"]
        return StructuredResult(req.response_model(heading=heading, dialogue=[], translations=[source]), "writer")

    provider.request_structured = respond
    with pytest.raises(GeneratedLanguageMismatch) as error:
        write_scene(p, provider)
    assert error.value.field == "action" and error.value.scene is not None
    assert len(provider.requests) == 1


@pytest.mark.parametrize("words,ok", [("Nothing moves in the room.", True), ("No", False)])
def test_a_short_closing_quote_is_not_a_word_prefix_in_an_earlier_scene(writing, monkeypatch, words, ok):
    from app.api.routes import projects

    client, provider, p, _ = writing
    p = switch(client, p, "en")

    def lock(raw):
        context = raw["screenplay"]["source_outline"]["source"]["context"]
        context["constraints"] = ['Final line “No”. Cut immediately after this line.']

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    projects.get_project_store().update(p["id"], lock)
    p = client.get("/api/projects/" + p["id"]).json()
    provider.output.scene.blocks[0].text = EN
    provider.output.scene.blocks[1].text = words
    result, _ = generate(client, p)
    assert result.status_code == (200 if ok else 502)
    assert len(provider.requests) == 1


def test_a_locked_english_action_is_not_grafted_onto_a_new_vietnamese_scene(monkeypatch):
    from app.application.screenplay_writing import write_scene
    from test_scene_development import basket
    from test_screenplay_writing import WritingProvider

    p = basket(0)
    p.target_language = "vi"
    source = p.source_screenplay.source_outline.scenes[0]
    source.action = "Lan puts the book on the table. Lan dừng tay."
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    provider = WritingProvider()
    provider.output.scene.blocks = [provider.output.scene.blocks[0]]
    provider.output.scene.blocks[0].text = "Lan đặt cuốn sách lên bàn. Lan dừng tay."
    ready = write_scene(p, provider)
    request, = provider.requests
    data = json.loads(request.input_text)
    assert data["source_scene"]["action"] == source.action
    assert data["response_language"] == "Vietnamese"
    assert ready.scene.blocks[0].text == provider.output.scene.blocks[0].text
