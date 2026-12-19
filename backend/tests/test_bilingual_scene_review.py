"""The saved review keeps the requested prose and word-for-word screenplay evidence."""
import json
from uuid import uuid4

import pytest

from app.api.routes import screenplays
from app.application.screenplay_review import PRESENTATION, review_scene
from test_gemini_scene_review import Reader, sample
from test_projects import project_client, payload
from test_screenplay_review import reviewing, review
from test_screenplay_writing import WritingProvider, writing


def test_review_with_a_wrong_presentation_never_becomes_current(reviewing, monkeypatch):
    client, provider, p, _ = reviewing
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    url = "/api/projects/" + p["id"]
    p = client.put(url, json={**payload(p), "response_language": "en"}).json()
    monkeypatch.setitem(PRESENTATION["English"], "reference", PRESENTATION["Vietnamese"]["reference"])
    response, command = review(client, p)
    assert response.status_code == 502
    assert response.json()["code"] == "generated_language_mismatch"
    saved = client.get(url).json()
    assert not saved["current_screenplay_review_ids"]
    assert saved["screenplay_reviews"][-1]["status"] == "failed"
    assert saved["screenplay"] == p["screenplay"]
    client.post(url + "/screenplay-reviews", json=command)
    assert len(provider.requests) == 1


def test_batch_observation_uses_target_while_evidence_and_non_findings_stay_exact(monkeypatch):
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    source = sample()
    source.target_language = "en"
    source_copy = source.model_dump()

    def signal(checks, rows, n):
        checks[0].update(craft_issue="reference", quote=rows[0]["text"])

    provider = Reader(signal)
    actual = review_scene(source, provider)
    note, = actual.notes
    assert (note.observation, note.impact) == PRESENTATION["English"]["reference"]
    assert note.evidence[0].quote == source.source_screenplay.scenes[0].blocks[0].text
    assert source.model_dump() == source_copy
    request, = provider.requests
    assert request.instructions.startswith("Target response language: English")
    assert json.loads(request.input_text)["response_language"] == "English"
    assert review_scene(source, Reader()).notes == []


def test_revision_transmits_the_review_target_and_exact_excerpt(reviewing, monkeypatch):
    client, provider, p, _ = reviewing
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    url = "/api/projects/" + p["id"]
    p = client.put(url, json={**payload(p), "response_language": "en"}).json()
    note_project = review(client, p)[0].json()
    finding = note_project["screenplay_reviews"][-1]
    note, = finding["notes"]
    assert provider.requests[0].instructions.startswith("Target response language: English")
    writer = WritingProvider()
    writer.output.scene.heading = "INT. ROOM"
    writer.output.scene.blocks[0].text = "Her father steps into the room and looks at the letter."
    writer.output.scene.blocks[1].text = "I am here."
    monkeypatch.setattr(screenplays, "get_screenplay_provider", lambda: writer)
    command = dict(revision=note_project["revision"], request_id=str(uuid4()), review_id=finding["id"],
                   note_id=note["id"], target_scene_id=finding["target_scene_id"])
    preview = client.post(url + "/screenplay-proposals", json=command)
    assert preview.status_code == 200, preview.text
    sent = json.loads(writer.requests[0].input_text)
    assert sent["response_language"] == "English"
    assert note["observation"] in sent["author_request"]
    assert "Gợi ý để tác giả" not in sent["author_request"]
    assert note["evidence"][0]["quote"] in writer.requests[0].input_text
    assert preview.json()["screenplay"] == p["screenplay"]
    changed = client.put(url, json={**payload(preview.json()), "response_language": "vi"}).json()
    assert changed["screenplay_reviews"][-1] == finding
    stale = {**command, "revision": changed["revision"], "request_id": str(uuid4())}
    assert client.post(url + "/screenplay-proposals", json=stale).status_code == 409
    assert len(writer.requests) == len(provider.requests) == 1


@pytest.mark.parametrize("selected", [[1], [0, 1], [1, 2], [0]])
def test_revision_is_bound_to_the_actual_quoted_block(writing, monkeypatch, selected):
    from app.api.routes import screenplay_reviews
    from test_screenplay_review import ReviewProvider
    from test_screenplay_revisions import setup_blocks

    client, provider, p = setup_blocks(writing, monkeypatch)
    url = "/api/projects/" + p["id"]
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    reviewer = ReviewProvider()
    monkeypatch.setattr(screenplay_reviews, "get_review_provider", lambda: reviewer)
    ready = review(client, p)[0].json()
    finding = ready["screenplay_reviews"][-1]
    note = finding["notes"][1]
    scene = ready["screenplay"]["scenes"][0]
    blocks = scene["blocks"]
    evidence, = note["evidence"]
    assert evidence["quote"] == blocks[1]["text"]
    data = dict(revision=ready["revision"], request_id=str(uuid4()), review_id=finding["id"], note_id=note["id"],
                target_scene_id=scene["id"], scope="blocks", block_ids=[blocks[i]["id"] for i in selected])
    response = client.post(url + "/screenplay-proposals", json=data)
    if selected != [1]:
        assert response.status_code == 409 and not provider.requests
        assert client.get(url).json() == ready
        return
    assert response.status_code == 200, response.text
    proposal = response.json()["screenplay_proposals"][-1]
    assert proposal["instructions"] == ""
    assert proposal["scene"]["blocks"][1]["speaker"] == blocks[1]["speaker"]
    request, = provider.requests
    sent = json.loads(request.input_text)
    assert sent["review_evidence"] == [{**evidence, "block_id": blocks[1]["id"], "speaker": blocks[1]["speaker"]}]
    assert sent["response_language"] == "Vietnamese"
    assert [b["id"] for b in sent["selected_blocks"]] == [blocks[1]["id"]]
    assert note["observation"] in sent["author_request"]
    assert client.post(url + "/screenplay-proposals", json=data).json() == response.json()
    assert len(provider.requests) == 1


@pytest.mark.parametrize("target", ["vi", "en"])
def test_a_late_batch_may_not_attach_an_earlier_passages_quote(monkeypatch, target):
    from app.application.ai_provider import MalformedProviderResponseError

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    source = sample(25)
    source.target_language = target

    def stale(checks, rows, n):
        if n == 2:
            checks[0].update(craft_issue="reference", quote=source.source_screenplay.scenes[0].blocks[0].text)

    reader = Reader(stale)
    with pytest.raises(MalformedProviderResponseError):
        review_scene(source, reader)
    assert len(reader.requests) == 2
    assert not source.notes
    name = "Vietnamese" if target == "vi" else "English"
    assert all(req.instructions.startswith("Target response language: " + name) for req in reader.requests)


def test_review_stream_returns_the_original_language_after_a_late_change(reviewing, monkeypatch):
    client, provider, p, _ = reviewing
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    base = "/api/projects/" + p["id"]
    p = client.put(base, json={**payload(p), "response_language": "en"}).json()
    target = p["screenplay"]["scenes"][0]["id"]

    def change():
        current = client.get(base).json()
        saved = client.put(base, json={**payload(current), "response_language": "vi"})
        assert saved.status_code == 200

    provider.hook = change
    cmd = dict(revision=p["revision"], request_id=str(uuid4()), target_scene_id=target)
    result = client.post(base + "/screenplay-reviews/stream", json=cmd)
    final = json.loads(result.text.splitlines()[-1])
    assert final["type"] == "result"
    project = final["project"]
    finding = project["screenplay_reviews"][-1]
    assert finding["target_language"] == "en" and project["response_language"] == "vi"
    assert finding["id"] not in project["current_screenplay_review_ids"]
    note, = finding["notes"]
    assert note["observation"] == PRESENTATION["English"]["reference"][0]
    assert project["screenplay"] == p["screenplay"]
    assert len(provider.requests) == 1
    assert provider.requests[0].instructions.startswith("Target response language: English")


@pytest.mark.parametrize("rule,action,conflict", [
    ("Mẹ không mở cửa.", "Mother opens the door.", True),
    ("Mẹ không mở cửa.", "Daughter opens the door.", False),
    ("Mẹ không mở cửa.", "Mother opens the window.", False),
    ("Mẹ không mở cửa.", "Mother does not open the door.", False),
    ("Cảnh hai: Mẹ không mở cửa.", "Mother opens the door.", False),
    ("Cảnh một: Mẹ không mở cửa.", "Mother opens the door.", True),
    ("Mother must not open the door.", "Mẹ mở cửa.", True),
    ("Mother must not open the door.", "Mẹ chỉ nhìn ra cửa.", False),
    ("If she hears a knock, Mother must not open the door.", "Mẹ mở cửa.", False),
    ("Mother must not open the door.", "Mẹ nói “Mẹ mở cửa.”", False),
    ("Mother must not open the door.", "Mẹ mở cửa?", False),
    ("Mother must not open the door.", "Mẹ không mở cửa.", False),
    ("Cảnh hai: Mẹ không mở cửa.", "Mẹ mở cửa.", False),
    ("Mẹ không mở cửa?", "Mẹ mở cửa.", False),
    ("Mẹ không mở cửa.", "Mẹ mở cửa?", False),
    ("Mẹ không mở cửa.", "Mẹ mở cửa.", True),
    ("Scene 2: Mother must not open the door.", "Mother opens the door.", False),
    ("Mother must not open the door.", "Mother opens the door.", True),
    ("Cảnh 2: Mẹ không mở cửa. Cảnh 1: Mẹ chờ bên cửa.", "Mẹ mở cửa.", False),
    ("Cảnh 2: Mẹ chờ bên cửa. Cảnh 1: Mẹ không mở cửa.", "Mẹ mở cửa.", True),
])
@pytest.mark.parametrize("target", ["vi", "en"])
def test_a_confirmed_prohibition_matches_the_actor_action_and_object(monkeypatch, rule, action, conflict, target):
    from app.application.screenplay_review import review_sources

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    review = sample(1)
    review.target_language = target
    block = review.source_screenplay.scenes[0].blocks[0]
    outline = review.source_screenplay.source_outline
    outline.scenes[0].characters = "Mẹ, Con gái"
    outline.source.context.constraints = [rule]
    block.text = action
    review.sources = review_sources(review)
    reader = Reader()
    ready = review_scene(review, reader)
    assert len(reader.requests) == 1 and ready.status == "ready"
    if not conflict:
        assert ready.notes == []
        return
    note, = ready.notes
    assert note.kind == "intent_mismatch"
    language = "English" if target == "en" else "Vietnamese"
    assert (note.observation, note.impact) == PRESENTATION[language]["conflict"]
    assert [(e.source_id, e.quote) for e in note.evidence] == [
        (f"block:{block.id}:text", action), ("intent:constraint:0", rule)]
    assert not note.suggestion


@pytest.mark.parametrize("target", ["vi", "en"])
@pytest.mark.parametrize("issue", ["reference", "dialogue", "continuity", "conflict", "action_clarity"])
def test_every_saved_review_label_uses_the_requested_language(target, issue):
    from app.application.generated_language import check_generated

    language = "English" if target == "en" else "Vietnamese"
    observation, impact = PRESENTATION[language][issue]
    signals = check_generated(target, "screenplay_review", {"observation": [observation], "impact": [impact]})
    assert set(signals.values()) <= {target, "unknown"}


@pytest.mark.parametrize("mode", ["speaker", "kind", "trim"])
def test_feedback_revision_cannot_change_the_quoted_speaker_or_evidence(writing, monkeypatch, mode):
    from app.api.routes import screenplay_reviews, projects
    from test_screenplay_review import ReviewProvider
    from test_screenplay_revisions import setup_blocks

    client, provider, p = setup_blocks(writing, monkeypatch)
    base = "/api/projects/" + p["id"]
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    monkeypatch.setattr(screenplay_reviews, "get_review_provider", lambda: ReviewProvider())
    ready = review(client, p)[0].json()
    finding = ready["screenplay_reviews"][-1]
    note = finding["notes"][1]
    scene = ready["screenplay"]["scenes"][0]
    source = scene["blocks"][1]
    original = provider.request_structured

    def alter(request):
        result = original(request)
        value = result.output.replacements[0].replacement
        if mode == "speaker":
            value.speaker = "Cha"
        else:
            value.kind, value.speaker = "action", ""
        return result

    if mode == "trim":
        def change(raw):
            raw["screenplay_reviews"][-1]["notes"][1]["evidence"][0]["quote"] += " "
        projects.get_project_store().update(p["id"], change)
        ready = client.get(base).json()
    monkeypatch.setattr(provider, "request_structured", alter)
    response = client.post(base + "/screenplay-proposals", json={
        "revision": ready["revision"], "request_id": str(uuid4()), "review_id": finding["id"],
        "note_id": note["id"], "target_scene_id": scene["id"], "scope": "blocks", "block_ids": [source["id"]]})
    assert response.status_code == (409 if mode == "trim" else 502)
    assert len(provider.requests) == (0 if mode == "trim" else 1)
    after = client.get(base).json()
    assert not after["applicable_screenplay_proposal_ids"]
    assert after["screenplay"] == ready["screenplay"]
