import json
from uuid import uuid4

import pytest

from test_projects import payload, project_client
from test_scene_outline import scene, update
from test_scene_suggestions import setup, suggest
from test_scene_staging import staging, generate

VI = "Người cha nhìn con gái rồi lặng lẽ đặt bức thư của mình lên bàn trong bếp."
EN = "The father watches his daughter as she gently puts the letter on the table."


@pytest.mark.parametrize(("target", "wrong"), [("en", VI), ("vi", EN)])
@pytest.mark.parametrize("stream", [False, True])
def test_wrong_outline_does_not_become_a_ready_choice(setup, target, wrong, stream, monkeypatch):
    client, provider, project = setup
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    url = "/api/projects/" + project["id"]
    project = client.put(url, json={**payload(project), "response_language": target}).json()
    original = provider.request_structured

    def opposite(request):
        result = original(request)
        if target == "en":
            for row in result.output.scenes:
                row.action = EN
                row.purpose = row.transition = ""
        result.output.scenes[1].action = wrong
        return result

    monkeypatch.setattr(provider, "request_structured", opposite)
    body = dict(mode="list", revision=project["revision"], request_id=str(uuid4()))
    endpoint = url + "/scene-suggestions" + ("/stream" if stream else "")
    response = client.post(endpoint, json=body)
    if stream:
        error = json.loads(response.text.splitlines()[-1])
        assert error["type"] == "error"
    else:
        assert response.status_code == 502
        error = response.json()
    assert error["code"] == "generated_language_mismatch"
    assert error["params"] == {"stage": "scene_generation", "target": target, "field": "action", "scene": 2}
    assert wrong not in str(error)
    after = client.get(url).json()
    assert after["scene_outline"] == project["scene_outline"]
    assert after["scene_proposals"][-1]["status"] == "failed"
    assert not after["applicable_scene_proposal_ids"]
    assert len(provider.requests) == 1


def test_staging_checks_suggestion_but_does_not_translate_evidence(staging, monkeypatch):
    client, provider, p = staging
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    provider.bad = lambda ideas, _: ideas[0].update(suggestion=EN)
    response, _ = generate(client, p)
    assert response.status_code == 502
    assert response.json()["code"] == "generated_language_mismatch"
    after = client.get("/api/projects/" + p["id"]).json()
    assert after["scene_outline"] == p["scene_outline"]
    assert after["staging_proposals"][-1]["status"] == "failed"


@pytest.mark.parametrize("mode", ["develop", "append"])
@pytest.mark.parametrize("wrong", ["title", "action", "location", "time", "transition", "goal", "purpose", ""])
def test_only_new_fields_of_the_single_scene_are_checked(setup, monkeypatch, mode, wrong):
    client, provider, p = setup
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    url = "/api/projects/" + p["id"]
    existing = [{**scene(), "action": VI, "viewer_intent": VI, "keep_or_avoid": VI} for _ in range(2)]
    p = client.put(url, json={**update(p, existing), "response_language": "en"}).json()
    original = provider.request_structured
    provider.count = 1

    def reply(request):
        result = original(request)
        row, = result.output.scenes
        row.title, row.action, row.purpose, row.transition = "The letter", EN, "", ""
        if wrong:
            setattr(row, wrong, VI)
        return result

    monkeypatch.setattr(provider, "request_structured", reply)
    response, _ = suggest(client, p, mode, existing[-1]["id"])
    assert len(provider.requests) == 1
    sent = provider.requests[0]
    assert json.loads(sent.input_text)["response_language"] == "English"
    assert VI in sent.input_text
    if wrong:
        assert response.status_code == 502
        assert response.json()["params"]["field"] == wrong
        assert response.json()["params"]["scene"] == (2 if mode == "develop" else 3)
    else:
        assert response.status_code == 200, response.text
        proposal = response.json()["scene_proposals"][-1]
        assert proposal["status"] == "ready" and proposal["target_language"] == "en"
        new, = proposal["scenes"]
        if mode == "develop":
            assert new["viewer_intent"] == new["keep_or_avoid"] == VI
            assert new["id"] == existing[-1]["id"]
        assert sent.instructions.startswith("Target response language: English")
    assert client.get(url).json()["scene_outline"] == p["scene_outline"]


@pytest.mark.parametrize("wrong", ["reason", "suggestion", "purpose", "question", ""])
def test_staging_english_keeps_the_exact_vietnamese_citation(staging, monkeypatch, wrong):
    client, provider, p = staging
    url = "/api/projects/" + p["id"]
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    p = client.put(url, json={**payload(p), "response_language": "en"}).json()
    if wrong == "question":
        provider.empty = True
    else:
        def translate(ideas, data):
            for idea in ideas:
                idea.update(reason=EN, purpose=EN, suggestion=EN)
            if wrong:
                ideas[1][wrong] = VI
        provider.bad = translate
    response, _ = generate(client, p)
    assert len(provider.requests) == 1
    if wrong:
        assert response.status_code == 502
        assert response.json()["params"]["field"] == wrong
        assert response.json()["params"]["scene"] == 1
    else:
        assert response.status_code == 200, response.text
        assert provider.requests[0].instructions.startswith("Target response language: English")
        proposal = response.json()["staging_proposals"][-1]
        assert proposal["staging_ideas"][0]["evidence"][0]["quote"] == p["scene_outline"]["scenes"][0]["action"]
    assert client.get(url).json()["scene_outline"] == p["scene_outline"]


@pytest.mark.parametrize("target,idea,action,verb,line", [
    ("en", "Lan đợi mẹ. Lan hỏi “Mẹ có ngồi ăn cơm với con không?”. Cắt ngay sau câu này.",
     "Lan waits by the table and turns to her mother.", "asks", "Mẹ có ngồi ăn cơm với con không?"),
    ("vi", 'Lan waits for her mother. Lan asks “Will you sit down with me?” Cut right after this line.',
     "Lan chờ bên bàn rồi quay sang nhìn mẹ.", "hỏi", "Will you sit down with me?"),
])
def test_the_reserved_line_keeps_its_words_but_the_cue_is_new(setup, monkeypatch, target, idea, action, verb, line):
    from app.api.routes import projects
    from app.application.ai_provider import StructuredResult

    client, provider, p = setup
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    store = projects.get_project_store()
    raw = store.get(p["id"])
    raw["scene_outline"]["source"]["context"].update(idea=idea, constraints=["Exactly one scene."])
    store.save(raw, raw["revision"])
    url = "/api/projects/" + p["id"]
    current = client.get(url).json()
    p = client.put(url, json={**payload(current), "response_language": target}).json()
    calls = []
    language = "English" if target == "en" else "Vietnamese"

    def answer(req):
        calls.append(req)
        if req.stage == "outline_cut_review":
            return StructuredResult(req.response_model(problem=""), "scenes")
        info = dict(title="Lan", characters="Lan, Mai", action=action)
        data = {"scenes": [info]}
        if "closing_speaker" in req.response_model.model_fields:
            data["closing_speaker"] = "Lan"
        return StructuredResult(req.response_model(**data), "scenes")

    monkeypatch.setattr(provider, "request_structured", answer)
    response, _ = suggest(client, p)
    assert response.status_code == 200, response.text
    proposal = response.json()["scene_proposals"][-1]
    assert proposal["scenes"][0]["action"] == f'{action} Lan {verb}: “{line}”.'
    assert [r.stage for r in calls] == ["scene_generation", "outline_cut_review"]
    for r in calls:
        assert json.loads(r.input_text)["response_language"] == language
        assert r.instructions.startswith("Target response language: " + language)
    assert proposal["source_outline"] == p["scene_outline"]


def test_wrong_language_on_a_focused_repair_stops_without_a_retry(monkeypatch):
    from types import SimpleNamespace
    from app.api.schemas.scenes import Scene
    from app.api.schemas.projects import AuthorContext
    from app.application.generated_language import GeneratedLanguageMismatch
    from app.application.scene_suggestions import repair_action_cuts

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    source = Scene(**scene("Before"))
    source.action = EN
    context = AuthorContext(idea=VI, constraints=[], clarifications=[], pending_questions=[])
    stop = "Hà đóng cửa"
    data = dict(response_language="English", author_cut_instructions={"1": [stop]}, author_request="One scene")
    calls = []

    def answer(req):
        calls.append(req)
        return SimpleNamespace(output=req.response_model(scenes=[{"title": "Departure", "action": VI}]))

    with pytest.raises(GeneratedLanguageMismatch):
        repair_action_cuts([source], {}, {"1": [stop]}, context, data, SimpleNamespace(request_structured=answer),
                           reserved_dialogue="")
    assert len(calls) == 1 and calls[0].instructions.startswith("Target response language: English")
    assert json.loads(calls[0].input_text)["closing_beat"] == stop
    assert source.action == EN


@pytest.mark.parametrize("ending,ok", [
    ("Hà closes the door.", True), ("Hà opens the door.", False),
    ("Mai closes the door.", False), ("Hà closes the window.", False),
    ("Hà does not close the door.", False), ("Hà closes the door. Hà leaves.", False),
    ("Hà closes the door. Hà closes the door.", False),
])
def test_english_ending_still_has_one_exact_event(monkeypatch, ending, ok):
    from app.api.schemas.scenes import Scene
    from app.application.outline_cuts import action_cut_problems

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    left, right = Scene(**scene()), Scene(**scene())
    left.characters = right.characters = "Hà, Mai"
    left.action = "Mai watches. " + ending
    cuts = {"1": ["Hà đóng cửa"]}
    assert (not action_cut_problems([left, right], cuts, None)) == ok
    right.action = "Hà closes the door."
    assert action_cut_problems([left, right], cuts, None)


def test_focused_repair_does_not_attach_a_second_action_in_the_source_language(monkeypatch):
    from types import SimpleNamespace
    from app.api.schemas.projects import AuthorContext
    from app.api.schemas.scenes import Scene
    from app.application.outline_cuts import action_cut_problems
    from app.application.scene_suggestions import repair_action_cuts

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    source = Scene(**scene())
    source.action, source.characters = EN, "Hà"
    rows = [source]
    stop = "Hà mở quyển sách"
    cuts = {"1": [stop]}
    context = AuthorContext(idea=VI, constraints=[], clarifications=[], pending_questions=[])
    data = dict(response_language="English", author_cut_instructions=cuts, author_request="")
    desired = "Hà sits at the table. Hà opens the book."
    calls = []

    def repair(req):
        calls.append(req)
        return SimpleNamespace(output=req.response_model(scenes=[dict(title="Reading", characters="Hà", action=desired)]))

    repair_action_cuts(rows, {}, cuts, context, data, SimpleNamespace(request_structured=repair), reserved_dialogue="")
    assert len(calls) == 1 and "Stop just before" not in calls[0].instructions
    assert rows[0].action == desired and not action_cut_problems(rows, cuts, None)


def test_english_author_cut_is_still_an_obligation_in_a_vietnamese_outline(monkeypatch):
    from app.api.schemas.scenes import Scene
    from app.api.schemas.projects import AuthorContext
    from app.application.outline_cuts import outline_cut_problem

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    ctx = AuthorContext(idea="Scene one ends when Hà opens the window.", constraints=[],
                        clarifications=[], pending_questions=[])
    row = Scene(**scene())
    row.characters = "Hà"
    row.action = "Hà đóng cửa sổ."
    assert outline_cut_problem(ctx, [row])
    row.action = "Hà mở cửa sổ."
    assert not outline_cut_problem(ctx, [row])


@pytest.mark.parametrize("cue,line", [("Lan asks", "Are you ready?"), ("Lan hỏi", "Con sẵn sàng chưa?")])
def test_an_exact_line_does_not_authorize_a_different_speaker(monkeypatch, cue, line):
    from app.application.short_film_beats import _split_closing
    from app.application.screenplay_composition import SceneSourceConflict

    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    context = [f'{cue}: “{line}”']
    cast = ["Lan", "Mai"]
    with pytest.raises(SceneSourceConflict):
        _split_closing(f'Mai asks: “{line}”.', line, cast, context)
    with pytest.raises(SceneSourceConflict):
        _split_closing(f'Lan asks: “{line}”. Lan asks: “{line}”.', line, cast, context)
    assert _split_closing(f'Lan asks: “{line}”.', line, cast, context)[1].speaker == "Lan"


def test_a_multisentence_author_quote_is_one_span(setup, monkeypatch):
    client, provider, p = setup
    url = "/api/projects/" + p["id"]
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    p = client.put(url, json={**payload(p), "response_language": "en"}).json()
    words = VI + " Con gái vẫn đang ngồi bên mẹ trong bếp."
    original = provider.request_structured

    def exact(request):
        result = original(request)
        for row in result.output.scenes:
            row.action = f'Lan reads “{words}” aloud.'
            row.purpose = row.transition = ""
        return result

    monkeypatch.setattr(provider, "request_structured", exact)
    request = {"mode": "list", "revision": p["revision"], "instructions": f'Lan đọc “{words}”.'}
    response = client.post(url + "/scene-suggestions", json={**request, "request_id": str(uuid4())})
    assert response.status_code == 200, response.text
    assert words in response.json()["scene_proposals"][-1]["scenes"][0]["action"]
