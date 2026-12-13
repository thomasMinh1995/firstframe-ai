"""Keep outline notes out of the script and bind a closing line to its visible speaker."""
import json
from uuid import uuid4

import pytest

from app.api.routes import projects as routes
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import has_cut_direction
from app.application.scene_suggestions import _complete_cue
from app.application.screenplay_composition import SceneSourceConflict, sentences
from app.application.short_film_beats import _split_closing
from test_outline_cut_handoff import brief
from test_projects import project_client  # noqa: F401
from test_scene_dialogue_timing import deliver, scene
from test_scene_outline import scene as outline_row, update

QUOTE = "Mai con đi à?"
SPEAKER = "Bà Lan"
FIRST = "Hà đặt chén xuống. Hà buông tay khỏi chén."
BEFORE = "Bà Lan ngồi bên cạnh Hà."
LEAK = "Cảnh hai là mẹ ngồi cạnh con rồi hỏi."


@pytest.mark.parametrize("note", [
    LEAK, "Cảnh một dừng khi Hà rời tay.", "Cảnh 2, mẹ hỏi.", "Cảnh 02: bà nhìn con.",
    "Ở cảnh hai, mẹ hỏi con.", "Trong cảnh thứ hai mẹ hỏi.", "Sang cảnh 2 mẹ hỏi.",
    "CẢNH BA LÀ CẢ HAI CÙNG ĐỌC.", "Cảnh cuối kết thúc khi mẹ hỏi con.",
    "Cảnh 2 chỉ có Hà.", "Cảnh thứ 2 là lúc mẹ trở về.", "Cảnh hai cho thấy mẹ im lặng.",
    "Cảnh cuối chỉ tập trung vào tay.", "Cảnh 2 cần có lời đáp.",
    "Hà nhìn mẹ; cảnh hai là bà hỏi.", "Hà nhìn mẹ. Cảnh ba là con đáp.",
    "Hà nhìn mẹ.\nCảnh 2 – Bà Lan mỉm cười.", "Cảnh 3 bắt đầu khi mẹ bước tới.",
])
def test_direction_is_not_a_performed_beat(note):
    assert has_cut_direction(sentences(note))


@pytest.mark.parametrize("action", [
    "Bà Lan nhìn cảnh hai con mèo ngủ.", "Cảnh sát đứng chờ bên đường.",
    "Bà Lan nhìn ra khung cảnh buổi tối.", "Bà Lan vẽ cảnh một con thuyền.",
    "Hà nhìn ra cửa rồi dừng tay.", "Hà tựa lưng vào khung cửa.",
    "Mẹ cầm cuốn sách có tựa Cảnh hai.", "Bà Lan cắt tờ giấy làm hai.",
    "Bà Lan cầm tấm biển ghi Cảnh 2: Gặp lại.", "Hà bấm dừng thu.",
    "Hà lấy giấy lót cảnh trí.", "Cảnh một mình đứng đợi.",
])
def test_keep_action_and_prop_mentions(action):
    assert not has_cut_direction(sentences(action))


@pytest.mark.parametrize("verb,quote", [("hỏi", QUOTE), ("nói", "Mẹ vẫn ở đây.")])
@pytest.mark.parametrize("lead", ["cất lời", "cất tiếng"])
@pytest.mark.parametrize("gesture,join", [
    ("", ""), ("nhìn Hà", " và "), ("nhìn Hà", ", rồi "),
    ("quay sang Hà", ", "), ("ngước nhìn con", " rồi "),
])
def test_valid_cue_keeps_gesture_and_one_locked_line(verb, quote, lead, gesture, join):
    clause = "Bà Lan " + gesture + join + lead + " " + verb
    tail = BEFORE + " " + clause
    completed = _complete_cue(tail, SPEAKER, quote)
    assert completed == tail + f': “{quote}”.'
    actions, line = _split_closing(completed, quote, [SPEAKER, "Hà"])
    assert actions == [BEFORE] + (["Bà Lan " + gesture + "."] if gesture else [])
    assert line.speaker == SPEAKER and line.text == quote


@pytest.mark.parametrize("tail", [
    "Hà cất lời hỏi.", "Bà Lan nhìn Hà rồi Hà cất tiếng hỏi.",
    "Bà Lan nhìn Hà và cô cất lời hỏi.", "Bà Lan hỏi rồi cất lời hỏi.",
    "Bà Lan cất lời nói.", "Bà Lan nhìn Hà nhưng Hà cất lời hỏi.",
    "Bà Lan nhìn Hà rồi dừng lại và cất tiếng hỏi.", "Bà Lan định cất tiếng hỏi.",
    "Bà Lan không cất lời hỏi.", "Bà Lan nhìn Hà để cất lời hỏi.",
])
def test_never_complete_an_ambiguous_or_conflicting_cue(tail):
    assert _complete_cue(BEFORE + " " + tail, SPEAKER, QUOTE) is None


@pytest.mark.parametrize("prefix", [
    "Bà Lan nhìn Hà và Hà", "Bà Lan nhìn Hà rồi con", "Bà Lan nhìn Hà rồi cô",
    "Bà Lan chưa", "Bà Lan không", "Bà Lan định",
])
def test_already_quoted_ambiguous_cue_cannot_transfer_the_speakers_words(prefix):
    with pytest.raises(SceneSourceConflict):
        _split_closing(f'{BEFORE} {prefix} cất lời hỏi: “{QUOTE}”.', QUOTE, [SPEAKER, "Hà"])


@pytest.mark.parametrize("extra", ["rồi nhấc chén", "và Hà đứng lên", "rồi Hà hỏi", "trước khi đưa chén"])
def test_do_not_hide_intervening_actions_inside_the_cue(extra):
    with pytest.raises(SceneSourceConflict):
        _split_closing(f'{BEFORE} Bà Lan cất lời hỏi {extra}: “{QUOTE}”.', QUOTE, [SPEAKER, "Hà"])


def test_writer_omits_the_speech_tag_but_keeps_the_last_look_once():
    p = scene()
    o = p.source_screenplay.source_outline
    o.source.context.constraints.append('Câu cuối do mẹ hỏi “Con còn ở đây chứ?”. Cắt ngay sau câu này.')
    o.scenes[-1].action += ' Bà Tâm nhìn Lan và cất lời hỏi: “Con còn ở đây chứ?”.'
    blocks, _, _ = deliver(p, [], [])
    assert blocks[-2].text.endswith("Bà Tâm nhìn Lan.")
    assert blocks[-1].speaker == "Bà Tâm" and blocks[-1].text == "Con còn ở đây chứ?"
    assert sum(1 for b in blocks if b.text == blocks[-1].text) == 1
    assert all("cất lời" not in b.text for b in blocks)


@pytest.mark.parametrize("note", [LEAK, "Cảnh cuối, mẹ mới hỏi con.", "Cảnh hai: mẹ ở lại."])
def test_cannot_create_writer_from_a_saved_outline_with_a_copied_direction(project_client, note):  # noqa: F811
    client, _ = project_client
    url, p = brief(client)
    o = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    rows = [
        {**outline_row("Cạnh bếp"), "characters": "Hà", "action": FIRST},
        {**outline_row("Đối diện"), "characters": "Hà, Bà Lan",
         "action": f'{BEFORE} {note} Bà Lan hỏi: “{QUOTE}”.'},
    ]
    saved = client.put(url, json=update(o, rows)).json()
    response = client.post(url + "/screenplay", json={"revision": saved["revision"], "request_id": str(uuid4())})
    assert response.status_code == 422 and "Cảnh 2" in response.json()["detail"]
    assert "chỉ dẫn" in response.json()["detail"]
    kept = client.get(url).json()
    assert kept["scene_outline"] == saved["scene_outline"]
    assert not kept.get("screenplay")


@pytest.mark.parametrize("mode", ["first_clean", "repair", "repeated", "wrong_speaker"])
def test_scene_list_retries_only_a_bad_direction_and_keeps_the_good_scene(project_client, monkeypatch, mode):  # noqa: F811
    client, _ = project_client
    url, p = brief(client)
    o = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    requests, reviews = [], []
    last = "Bà Lan nhìn Hà và cất lời hỏi"

    class Provider:
        metadata = ProviderMetadata("fake", "scene", {})

        def request_structured(self, request):
            data = json.loads(request.input_text)
            if request.stage == "outline_cut_review":
                reviews.append(data)
                return StructuredResult(request.response_model(problem=""), "review")
            assert request.stage == "scene_generation"
            requests.append(data)
            redo = "handoff_feedback" in data
            first = "Hà bỏ đi." if redo else FIRST
            closing = BEFORE
            if mode == "repeated" or (mode == "repair" and not redo):
                closing += " " + LEAK
            closing += " " + ("Hà cất lời hỏi" if mode == "wrong_speaker" else last)
            return StructuredResult(request.response_model(closing_speaker=SPEAKER, scenes=[
                dict(title="Bếp", characters="Hà", action=first, transition="" if redo else "Cùng góc bếp."),
                dict(title="Ở lại", characters="Hà, Bà Lan", action=closing),
            ]), "scene")

    monkeypatch.setattr(routes, "get_scene_provider", Provider)
    r = client.post(url + "/scene-suggestions", json={
        "revision": o["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert len(requests) == (1 if mode == "first_clean" else 2)
    if mode in {"repair", "repeated"}:
        assert "chỉ dẫn" in requests[-1]["handoff_feedback"]
        assert requests[-1]["preserve_scenes"] == [1]
    if mode in {"repeated", "wrong_speaker"}:
        assert r.status_code == 422
        assert not reviews
        return
    assert r.status_code == 200, r.text
    assert len(reviews) == 1 and LEAK not in str(reviews)
    proposal = r.json()["scene_proposals"][-1]
    first, other = proposal["scenes"]
    assert proposal["transitions"][first["id"]] == "Cùng góc bếp."
    assert first["action"] == FIRST
    assert other["action"] == f'{BEFORE} {last}: “{QUOTE}”.'


@pytest.mark.parametrize("cue", [
    "Bà Lan khẽ cất tiếng hỏi", "Bà Lan nhẹ nhàng cất lời hỏi", "Bà Lan cất tiếng hỏi Hà",
    "Bà Lan cất lời hỏi con", "Bà Lan cất tiếng hỏi con gái",
])
def test_an_author_can_address_the_listener_or_soften_their_voice(cue):
    beats, line = _split_closing(f'{BEFORE} {cue}: “{QUOTE}”.', QUOTE, [SPEAKER, "Hà"])
    assert beats == [BEFORE]
    assert line.speaker == SPEAKER and line.text == QUOTE


@pytest.mark.parametrize("cue", ["Bà Lan nhìn Hà rồi khẽ cất lời hỏi", "Bà Lan ngước lên, cất tiếng hỏi Hà"])
def test_only_the_visible_action_of_the_speaker_precedes_a_soft_line(cue):
    beats, line = _split_closing(f'{BEFORE} {cue}: “{QUOTE}”.', QUOTE, [SPEAKER, "Hà"])
    assert beats == [BEFORE, "Bà Lan nhìn Hà." if "nhìn" in cue else "Bà Lan ngước lên."]
    assert line.speaker == SPEAKER and line.text == QUOTE


@pytest.mark.parametrize("cue", ["Bà Lan cất lời hỏi người lạ", "Bà Lan cất tiếng hỏi Hà và đứng lên"])
def test_an_unbound_listener_or_tail_must_not_be_silently_removed(cue):
    with pytest.raises(SceneSourceConflict):
        _split_closing(f'{BEFORE} {cue}: “{QUOTE}”.', QUOTE, [SPEAKER, "Hà"])


@pytest.mark.parametrize("text", ["Cảnh 2 mình sẽ quay gần.", "Cảnh thứ hai mình thấy con.", "Cảnh đầu là bà ngồi."])
def test_scene_label_does_not_become_a_person_with_a_first_person_subject(text):
    assert has_cut_direction([text])


@pytest.mark.parametrize("address", ["ba", "mẹ", "cha", "bố", "bà Lan"])
def test_a_known_parent_cannot_address_the_only_listener_as_another_parent(address):
    context = ["Bà Lan là mẹ của Hà.", "Hà gọi bà Lan là mẹ. Bà Lan gọi Hà là con."]
    text = f'{BEFORE} Bà Lan cất lời hỏi {address}: “{QUOTE}”.'
    with pytest.raises(SceneSourceConflict):
        _split_closing(text, QUOTE, [SPEAKER, "Hà"], context)
