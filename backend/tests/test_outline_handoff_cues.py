"""Validate both sides of the cut before preserving a scene during a retry."""
import json
import unicodedata
from uuid import uuid4

import pytest

from app.api.routes import projects
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import outline_cut_problem
from app.application.screenplay_composition import SceneSourceConflict
from app.application.short_film_beats import _split_closing
from test_outline_cut_handoff import brief, project_client  # noqa: F401
from test_staging_scene_evidence import scene, source


CAST = ["Bà Lan", "Hà"]
LINE = "Mai con đi à?"
MOM = "Bà Lan"
ROLE = ["Bà Lan là mẹ của Hà.", f'Câu cuối do mẹ hỏi “{LINE}”. Cắt ngay sau câu này.']
START = "Bà Lan bước đến gần và ngồi xuống cạnh Hà."
STOP = "Hà buông tay khỏi chén."
LINK = "Bà Lan bước tới quan sát Hà bên chén cơm."
QUOTED = f'Bà Lan hỏi Hà: “{LINE}”.'


def completed(project_client, monkeypatch, action):
    client, _ = project_client
    url, plan = brief(client)
    outline = client.post(url + "/scene-outline", json={"revision": plan["revision"]}).json()

    class Provider:
        metadata = ProviderMetadata("fake", "scene", {})

        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "fixture")
            return StructuredResult(request.response_model(closing_speaker=MOM, scenes=[
                dict(title="Bếp", characters="Hà", action=STOP),
                dict(title="Bên nhau", characters="Bà Lan, Hà", action=action),
            ]), "fixture")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    result = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list"})
    if result.status_code == 422:
        assert "câu" in result.json()["detail"]
        return None
    assert result.status_code == 200
    return result.json()["scene_proposals"][-1]["scenes"][-1]["action"]


def test_the_locked_speaker_cannot_address_themselves_or_invent_another_listener():
    with pytest.raises(SceneSourceConflict):
        _split_closing(f'{START} Bà Lan hỏi mẹ: “{LINE}”.', LINE, CAST, ROLE)


@pytest.mark.parametrize("tag", [
    "Bà Lan hỏi Hà", "Bà Lan nhìn Hà rồi hỏi con", "Bà Lan khẽ cất lời hỏi Hà",
    "Bà Lan cất tiếng hỏi con gái",
])
def test_complete_known_recipient_once(tag, project_client, monkeypatch):
    final = completed(project_client, monkeypatch, f"{START} {tag}.")
    assert final == f'{START} {tag}: “{LINE}”.'
    beats, line = _split_closing(final, LINE, CAST, ROLE)
    assert beats == [START] + (["Bà Lan nhìn Hà."] if "nhìn" in tag else [])
    assert (line.speaker, line.text) == (MOM, LINE)


@pytest.mark.parametrize("bad", [
    "Hà hỏi Bà Lan", "Bà Lan hỏi Bà Lan",
    "Bà Lan hỏi người lạ", "Bà Lan chưa hỏi Hà", "Bà Lan nhìn Hà rồi Hà hỏi con",
])
def test_do_not_append_the_question_to_an_unbound_speaker_or_addressee(bad, project_client, monkeypatch):
    assert completed(project_client, monkeypatch, START + " " + bad) is None
    with pytest.raises(SceneSourceConflict):
        _split_closing(f'{START} {bad}: “{LINE}”.', LINE, CAST, ROLE)


@pytest.mark.parametrize("prior", ["Bà Lan hỏi Hà.", "Bà Lan hỏi.", "Bà Lan cất lời hỏi con."])
def test_existing_doubled_tag_cannot_be_preserved_or_written(prior):
    action = f"{START} {prior} {QUOTED}"
    with pytest.raises(SceneSourceConflict, match="lặp"):
        _split_closing(action, LINE, CAST, ROLE)
    ctx = source(*ROLE)
    problem = outline_cut_problem(ctx, [scene(action, "Bà Lan, Hà")])
    assert problem and "lặp" in problem


@pytest.mark.parametrize("prior", [
    "Bà Lan hỏi chuyện Hà.", "Bà Lan hỏi Hà đặt chén ở đâu.", "Bà Lan mỉm cười.",
])
def test_keep_a_distinct_exchange_before_the_last_question(prior, project_client, monkeypatch):
    final = completed(project_client, monkeypatch, f"{START} {prior}")
    assert final.endswith(f'{prior} Bà Lan hỏi: “{LINE}”.')
    assert _split_closing(final, LINE, CAST, ROLE)[0] == [START, prior]


@pytest.mark.parametrize("form", ["NFC", "NFD"])
@pytest.mark.parametrize("link, repeated", [
    (LINK, True), ("Bà Lan bước lại gần.", True), ("Bà Lan bước đến gần và ngồi xuống cạnh Hà.", True),
    ("Hà bước tới.", False), ("Bà Lan chưa bước tới.", False), ("Bà Lan định bước đến.", False),
    ("Bà Lan bước tới cửa sổ.", False), ("Bà Lan đứng ở cửa.", False), ("Hà gọi bà Lan bước tới.", False),
])
def test_repeated_entrance_is_a_problem_only_on_the_outgoing_transition(link, repeated, form):
    rows = [scene(STOP, "Hà"), scene(START, "Hà, Bà Lan")]
    rows[1].id = "two"
    links = {"one": unicodedata.normalize(form, link)}
    ctx = source("Cảnh một dừng khi Hà buông tay khỏi chén.")
    for n in (None, 1, 2):
        problem = outline_cut_problem(ctx, rows, target=n, transitions=links)
        assert bool(problem) == (repeated and n != 2)
        if problem:
            assert "Cảnh 1" in problem and "nhịp nối" in problem.lower()


@pytest.mark.parametrize("still_bad", [False, True])
def test_pre_cut_check_preserves_the_corrected_cue_but_never_a_duplicate_transition(
        project_client, monkeypatch, still_bad):
    client, _ = project_client
    url, plan = brief(client)
    outline = client.post(url + "/scene-outline", json={"revision": plan["revision"]}).json()
    calls = []

    class Provider:
        metadata = ProviderMetadata("fake", "scene", {})

        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "fixture")
            calls.append(json.loads(request.input_text))
            retry = len(calls) > 1
            return StructuredResult(request.response_model(closing_speaker=MOM, scenes=[
                dict(title="Bếp", characters="Hà", action=STOP, transition=LINK if still_bad or not retry else ""),
                dict(title="Gặp nhau", characters="Hà, Bà Lan",
                     action="Hà đi xa." if retry else f"{START} Bà Lan hỏi Hà"),
            ]), "fixture")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    result = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list"})
    assert len(calls) == 2
    assert calls[1]["preserve_scenes"] == [2]
    assert "Cảnh 1" in calls[1]["handoff_feedback"]
    assert calls[1]["previous_candidate"][1]["action"] == START + " " + QUOTED
    if still_bad:
        assert result.status_code == 422
    else:
        assert result.status_code == 200
        rows = result.json()["scene_proposals"][-1]["scenes"]
        assert rows[1]["action"] == START + " " + QUOTED

@pytest.mark.parametrize("action,dupe", [
    ("Bà Lan đặt chén xuống bàn.", True), ("Bà Lan kéo ghế ra.", True),
    ("Bà Lan định kéo ghế ra.", False), ("Bà Lan đứng yên bên bàn.", False),
])
def test_distinguish_a_replayed_move_from_a_continuing_state(action, dupe):
    a, b = scene(STOP, "Hà"), scene(action + " Bà Lan nhìn Hà.", "Bà Lan, Hà")
    b.id = "two"
    reason = outline_cut_problem(source("Cảnh một dừng khi Hà buông tay khỏi chén."),
                                 [a, b], transitions={a.id: action})
    assert bool(reason) == dupe

@pytest.mark.parametrize("second,dupe", [
    (STOP, True), ("Hà buông tay khỏi chén rồi bước đi.", True),
    ("Hà đã buông tay khỏi chén.", False), ("Bà Lan buông tay khỏi chén.", False),
    ("Hà buông tay khỏi quai túi.", False), ("Hà đứng yên, chén ở trên bàn.", False),
])
def test_the_following_scene_does_not_perform_the_locked_stop_again(second, dupe):
    ctx = source("Cảnh một dừng khi Hà buông tay khỏi chén.")
    rows = [scene(STOP, "Hà"), scene(second + " " + START, "Hà, Bà Lan")]
    rows[1].id = "two"
    for target in (None, 1, 2):
        reason = outline_cut_problem(ctx, rows, target=target)
        assert bool(reason) == (dupe and target != 1)
        if reason:
            assert "Cảnh 2" in reason and "lặp" in reason.lower()
