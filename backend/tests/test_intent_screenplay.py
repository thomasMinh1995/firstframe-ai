"""Inspect the actual Ollama request while keeping HTTP and every answer synthetic."""
import json
from copy import deepcopy
from uuid import uuid4

import httpx
import pytest
from test_draft_runs import drafting  # noqa: F401
from test_intent_checkpoint import BAD, BLOCK, OPEN, WARN, prepare
from test_multiscene_writing import proposal
from test_projects import project_client  # noqa: F401
from test_qwen_writing_profile import FLAG, LARGE, PARENT, fixtures
from test_scene_development import Writer, basket
from test_screenplay_composition import CompositionProvider
from test_screenplay_writing import adopt, generate, writing  # noqa: F401
from test_speech_scope import block, render, scenario

from app.api.routes import draft_runs, projects
from app.api.schemas.screenplays import SceneWritingResult
from app.application.ai_provider import MalformedProviderResponseError, StructuredResult
from app.application.screenplay_context import ScreenplayContextTooLarge
from app.application.screenplay_writing import write_scene
from app.application.writing_profile import DIGESTS
from app.infrastructure.ollama_provider import OllamaProvider, OllamaProviderConfig
from scripts.check_writing_language import unlocked_dialogue


def brief(rule, lang="en", index=0, cast="Lin, Ari"):
    actions = (["Lin opens the box.", "Ari sits by the door."] if lang == "en"
               else ["Lin mở hộp.", "Ari ngồi cạnh cửa."])
    return proposal({"title": "Box", "idea": "Lin and Ari.", "language": lang, "origin": "author_input",
        "constraints": [rule], "scenes": [{"title": "Home", "characters": cast, "action": a}
                                          for a in actions]}, index)


def enable(monkeypatch, *providers):
    monkeypatch.setenv(PARENT, "true")
    monkeypatch.setenv(FLAG, "true")
    fixtures(monkeypatch, providers)


def wire(monkeypatch, turns, translations=()):
    enable(monkeypatch)
    provider = OllamaProvider(OllamaProviderConfig(LARGE))
    monkeypatch.setattr(provider, "local_model_digest", lambda: DIGESTS[LARGE])
    sent = []

    def post(url, **options):
        data = options["json"]
        assert url.endswith("/api/chat") and data["model"] == LARGE
        source = json.loads(data["messages"][1]["content"])
        assert data["format"]["title"] == "QwenSceneComposition" and "fixed_action_beats" in source
        assert json.dumps(data["format"], ensure_ascii=False) in data["messages"][0]["content"]
        fields = data["format"]["properties"]
        sent.append((fields["dialogue"], source))
        payload = {"heading": fields["heading"]["const"], "translations": translations, "dialogue": turns}
        return httpx.Response(200, request=httpx.Request("POST", url),
            json={"done": True, "message": {"content": json.dumps(payload)}})

    monkeypatch.setattr(httpx, "post", post)
    return provider, sent


@pytest.mark.parametrize("rule,minimum", [
    ("Scene 1: Include dialogue.", 1), ("Cảnh 1: Cần có lời thoại.", 1),
    ("Dialogue is optional.", 0), ("Không bắt buộc có lời thoại.", 0),
    ("Scene 2: No dialogue.", 0), ("", 0), ("Include dialogue.", 0), ("Scene 1: No dialogue. Scene 2: Include dialogue.", 1),
    ("Scene 1: They wait, include dialogue.", 1), ("Cảnh 1: Nếu cần, thêm thoại.", 0),
])
@pytest.mark.parametrize("lang,cast", [("vi", "Lin, Ari"), ("en", "Lin, Ari"), ("vi", "Lin và Ari"), ("en", "Lin and Ari")])
def test_7b_does_not_forbid_speech_in_every_scene(monkeypatch, rule, minimum, lang, cast):
    text = "Please stay a moment." if lang == "en" else "Chờ một chút nhé."
    turns = [{"after_action": 1, "speaker": "Ari", "text": text}]
    p = brief(rule, lang, cast=cast)
    if "Scene 2: Include" in rule:
        provider, first = wire(monkeypatch, [])
        p.source_screenplay.scenes[0] = write_scene(p, provider).scene
        assert len(first) == 1 and first[0][0]["maxItems"] == 0
        p.target_scene_id = p.source_screenplay.scenes[1].id
    provider, sent = wire(monkeypatch, turns)
    p.source_outline.source.context.constraints = ["Scene 1: No dialogue."]  # A newer outline is not this script’s source.
    before = p.model_dump()
    result = write_scene(p, provider)
    (schema, data), = sent
    assert schema["maxItems"] >= 1 and schema.get("minItems", 0) == minimum
    assert "author_scene_requirements" in data and (not minimum or rule.split(": ")[-1] in str(data["author_scene_requirements"]))
    assert [(b.kind, b.speaker, b.text) for b in result.scene.blocks][-1] == ("dialogue", "Ari", text)
    assert unlocked_dialogue(result.scene.model_dump(), "Lin and Ari. " + rule)["text"] == text
    assert result.parameters["composition"] and p.model_dump() == before


@pytest.mark.parametrize("v2,rule,limit", [(True, "Scene 1: They wait, no dialogue.", 0), (True, "Cảnh 1: Lin đứng, cấm thoại.", 0),
                                           (False, "Include dialogue.", 0), (True, "Dialogue is optional.", 100)])
def test_7b_allows_empty_when_permitted(monkeypatch, v2, rule, limit):
    provider, sent = wire(monkeypatch, [])
    monkeypatch.setenv(FLAG, str(v2).lower())
    result = write_scene(brief(rule), provider)
    assert len(sent) == 1 and sent[0][0]["maxItems"] == limit
    assert all(b.kind == "action" for b in result.scene.blocks)


@pytest.mark.parametrize("rule,turns", [
    ("Include dialogue.", []), ("Include dialogue.", [{"speaker": "Unknown", "after_action": 1, "text": "Wait."}]),
    ("Include dialogue.", [{"speaker": "Lin", "after_action": 1, "text": "Lin opens the box."}]),
    ("No dialogue.", [{"speaker": "Lin", "after_action": 0, "text": "Hello."}]), ("No dialogue. Include dialogue.", []),
])
def test_7b_rejects_invalid_or_conflicting_requests_without_retry(monkeypatch, rule, turns):
    provider, sent = wire(monkeypatch, turns)
    with pytest.raises(MalformedProviderResponseError):
        write_scene(brief("Scene 1: " + rule), provider)
    assert len(sent) == (0 if rule == "No dialogue. Include dialogue." else 1)


@pytest.mark.parametrize("cast", ["Lin, Ari", "Lin và Ari", "Lin and Ari"])
def test_7b_ordered_pair_is_still_bound(monkeypatch, cast):
    enable(monkeypatch)
    provider = CompositionProvider()
    provider.local_ollama, provider.local_model_digest = True, lambda: DIGESTS[LARGE]
    p = brief("Each scene has two short dialogue lines. Lin first and Ari second.", cast=cast)
    result = write_scene(p, provider)
    assert len(provider.requests) == 1 and result.parameters["dialogue_mode"] == "bounded-reactions-v1"
    assert [b.speaker for b in result.scene.blocks if b.kind == "dialogue"] == ["Lin", "Ari"]


@pytest.mark.parametrize("cast", ["Lin và Ari", "Lin and Ari"])
@pytest.mark.parametrize("line", [block(), block("Ari"), block("Lin", "Changed."), block("", "They wait.")])
def test_joined_names_do_not_relax_the_locked_speaker(monkeypatch, cast, line):
    p, provider = scenario(monkeypatch, 'Scene 1: Lin says exactly “Wait here.”')
    for scene in p.source_screenplay.source_outline.scenes:
        scene.characters = cast
    render(p, provider, [line], ok=line == block())


@pytest.mark.parametrize("large", [False, True])
def test_ordinary_and_compact_writer_keep_author_rules_and_do_not_bind_ai_notes(monkeypatch, large):
    p, provider = scenario(monkeypatch, "Scene 1: Lin must not jump.")
    p.instructions = "AI feedback. No dialogue."
    if large:
        p.source_screenplay.source_outline.source.draft.sections[0].content = "Background. " * 760
    provider.output = SceneWritingResult(scene={"heading": "House", "blocks": [block()]})
    result = write_scene(p, provider, author_instructions="Keep the light.")
    request, = provider.requests
    required = str(json.loads(request.input_text)["author_scene_requirements"])
    assert "Lin must not jump." in required and "Keep the light." in required
    assert "AI feedback" not in required
    assert result.parameters["context_compacted"] == large and result.evidence_warning == WARN


def test_oversized_author_source_never_sends_and_duration_keeps_silence(monkeypatch):
    p, provider = basket(index=0), Writer([""] * 3)
    enable(monkeypatch, provider)
    result = write_scene(p, provider)
    request, = provider.calls
    data = json.loads(request.input_text)
    assert result.parameters["approved_action_count"] == 3 and data["approved_beats"]
    assert "Không có lời thoại." in str(data["author_scene_requirements"])
    p.source_screenplay.source_outline.source.context.idea = "Lan nhìn bóng nước trong lòng chiếc rổ. " * 220
    with pytest.raises(ScreenplayContextTooLarge):
        write_scene(p, provider)
    assert len(provider.calls) == 1


@pytest.mark.parametrize("method", ["put", "apply", "stale", "outline", "new_id", "off"])
def test_recheck_the_frozen_source_at_adoption_and_allow_manual_text(writing, monkeypatch, method):  # noqa: F811
    client, provider, p, _ = writing
    enable(monkeypatch, provider)
    store = projects.get_project_store()
    url = "/api/projects/" + p["id"]
    raw = store.get(p["id"])
    raw["response_language"] = "en"
    raw["screenplay"]["source_outline"]["source"]["context"].update(idea=OPEN, constraints=[], clarifications=[])
    store.save(raw, raw["revision"])
    provider.output = SceneWritingResult(scene={"heading": "Door", "blocks": [block("", "Mira looks up."), block()]})
    assert generate(client, client.get(url).json())[0].is_success
    raw = store.get(p["id"])
    if method in ("stale", "outline"):
        raw["screenplay" if method == "stale" else "scene_outline"]["version"] += 1
    else:
        raw["screenplay_proposals"][-1]["scene"]["blocks"][0]["text"] = BAD
    store.save(raw, raw["revision"])
    live = client.get(url).json()
    saved = live["screenplay_proposals"][-1]
    endpoint = url + "/screenplay-proposals/" + saved["id"] + "/apply"
    choice = deepcopy(saved["scene"])
    choice["blocks"][1]["text"] = "My own line."
    if method == "new_id":
        choice["blocks"][0]["id"] = str(uuid4())
    if method == "off":
        monkeypatch.setenv(FLAG, "false")
        monkeypatch.setenv(PARENT, "false")
    body = {"revision": live["revision"], "scene": choice}
    if method in ("stale", "outline"):
        assert saved["id"] not in live["applicable_screenplay_proposal_ids"]
        assert client.post(endpoint, json=body).status_code == 409
        return
    refused = client.post(endpoint, json=body) if method != "put" else client.put(url, json=adopt(live, saved))
    assert refused.status_code == 502 and refused.json()["code"] == BLOCK
    assert refused.json()["params"] == {"stage": "screenplay_generation", "field": "action", "scene": 1}
    assert client.get(url).json() == live and BAD not in refused.text
    choice["blocks"][0]["text"] = "  Mira chooses to leave.  "
    changed = client.post(endpoint, json=body).json()
    assert changed["screenplay"]["scenes"][0] == choice and len(provider.requests) == 1


@pytest.mark.parametrize("adoption", [False, True])
def test_draft_checks_on_continue_and_adoption_without_retry(drafting, monkeypatch, adoption):  # noqa: F811
    client, providers = drafting
    url, p, _ = prepare(client, providers, monkeypatch, wrong=None)

    def reply(request):
        providers[1].requests.append(request)
        return StructuredResult(request.response_model(scenes=[{"title": "Home", "action": "Mira looks up."}]), "scenes")

    monkeypatch.setattr(providers[1], "request_structured", reply)
    providers[2].output = SceneWritingResult(scene={"heading": "House", "blocks": [block("", "Mira looks up." if adoption else BAD)]})
    rid = str(uuid4())
    run = f"{url}/draft-runs/{rid}"
    client.post(url + "/draft-runs", json={"revision": p["revision"], "request_id": rid})
    old = client.get(run).json()
    client.post(run + "/continue", json={"candidate_revision": old["candidate_revision"], "answers": ["", ""]})
    stopped = client.get(run).json()
    if adoption:
        draft_runs.store().change(p["id"], rid, lambda r: r["candidate"]["screenplay"]["scenes"][0]["blocks"][0].update(text=BAD))
        body = {"candidate_revision": stopped["candidate_revision"], "revision": p["revision"]}
        refused = client.post(run + "/adopt", json=body)
        assert refused.status_code == 502 and refused.json()["code"] == BLOCK
        assert client.get(url).json()["screenplay"] is None and len(providers[2].requests) == 1
        return
    assert stopped["error_code"] == BLOCK and stopped["error_params"]["scene"] == 1
    assert not stopped["can_continue"] and stopped["completed_scenes"] == 0
    assert next(i for i in stopped["workflow_items"] if i["kind"] == "write")["error_code"] == BLOCK
    assert BAD not in client.get(run + "/candidate").text
    assert client.post(run + "/continue", json={"candidate_revision": stopped["candidate_revision"]}).status_code == 409
    assert [len(p.requests) for p in providers[1:]] == [1, 1, 0]


@pytest.mark.parametrize("translation", ["Ari gives Lin the ticket.", "Lin gives Ari the ticket twice."])
def test_7b_rechecks_the_final_translated_action(monkeypatch, translation):
    p = brief("Lin gives Ari the ticket once.")
    p.source_screenplay.source_outline.scenes[0].action = "Lin đưa chiếc vé cho Ari một lần."
    provider, sent = wire(monkeypatch, [], [translation])
    with pytest.raises(MalformedProviderResponseError) as failure:
        write_scene(p, provider)
    assert len(sent) == 1 and sent[0][1]["translate_beat_numbers"] == [1]
    assert failure.value.params == {"stage": "screenplay_generation", "field": "action", "scene": 1}


@pytest.mark.parametrize("tail", ["", " Lin sits."])
def test_cut_holds_after_assembly(monkeypatch, tail):
    p, provider = scenario(monkeypatch, "Scene one ends when Lin opens the box.", action="Lin opens the box.")
    provider.output = SceneWritingResult(scene={"heading": "Box", "blocks": [block("", "Lin opens the box." + tail)]})
    if tail:
        with pytest.raises(MalformedProviderResponseError):
            write_scene(p, provider)
    else:
        assert write_scene(p, provider).status == "ready"
    assert len(provider.requests) == 1
