"""Only reject a demonstrable contradiction in the selected scene or explicit brief."""
from uuid import uuid4

import pytest
from test_projects import project_client, payload
from test_scene_outline import begin, scene, update
from test_screenplays import start
from test_screenplay_writing import WritingProvider

from app.api.routes import screenplays
from app.api.schemas.screenplays import SceneWritingResult


def ask(project_client, monkeypatch, action, blocks, language="en", previous=None, cast=None, constraints=None):
    client, _ = project_client
    _, p = begin(client)
    url = "/api/projects/" + p["id"]
    rows = [{**scene(), "action": action, "characters": cast or ("Mẹ, Con gái" if language == "en" else "Mother, Daughter")}]
    if previous:
        rows.insert(0, {**scene(), "action": previous})
    p = client.put(url, json=update(p, rows)).json()
    p = start(client, p).json()
    if constraints:
        from app.api.routes import projects
        projects.get_project_store().update(p["id"], lambda raw:
            raw["screenplay"]["source_outline"]["source"]["context"].update(constraints=constraints))
        p = client.get(url).json()
    p = client.put(url, json={**payload(p), "response_language": language}).json()
    monkeypatch.setenv("FIRSTFRAME_BILINGUAL_AI", "true")
    provider = WritingProvider()
    provider.output = SceneWritingResult(scene={"heading": "Hall", "blocks": [
        {"kind": "dialogue" if speaker else "action", "speaker": speaker, "text": text}
        for speaker, text in blocks]})
    monkeypatch.setattr(screenplays, "get_screenplay_provider", lambda: provider)
    r = client.post(url + "/screenplay-proposals", json={"revision": p["revision"], "request_id": str(uuid4()),
                    "target_scene_id": p["screenplay"]["scenes"][-1]["id"]})
    after = client.get(url).json()
    assert after["screenplay"] == p["screenplay"] and len(provider.requests) == 1
    assert bool(after["applicable_screenplay_proposal_ids"]) == r.is_success
    return r.status_code


@pytest.mark.parametrize("speaker,line,ok", [
    ("Mother", "Mother, please sit down with me.", False),
    ("Mother", "Sit down with me, dear.", True),
    ("Mother", "My mother taught me to wait.", True),
    ("Daughter", "Mother, sit here with me.", True),
])
def test_vocative_requires_a_supported_role_and_distinct_listener(project_client, monkeypatch, speaker, line, ok):
    status = ask(project_client, monkeypatch, "Hai mẹ con nói chuyện ở hành lang.",
                 [("", "Mother waits in the hall with her daughter."), (speaker, line)])
    assert status == (200 if ok else 502)


@pytest.mark.parametrize("speaker,line,ok", [
    ("Mother", "Con vẫn chờ mẹ.", True),
    ("Mother", "Con vẫn chờ mẹ?", False),
    ("Daughter", "Con vẫn chờ mẹ.", False),
])
def test_a_specific_foreign_line_keeps_its_speaker_and_punctuation(project_client, monkeypatch, speaker, line, ok):
    action = "Mẹ đọc nguyên văn “Con vẫn chờ mẹ.”"
    assert ask(project_client, monkeypatch, action,
               [("", "Mother reads the letter aloud."), (speaker, line)]) == (200 if ok else 502)


@pytest.mark.parametrize("action,ok", [
    ("Mẹ đặt túi lên bàn một lần.", False), ("Mẹ đặt túi lên bàn hai lần.", True),
])
def test_repeat_may_be_intentional(project_client, monkeypatch, action, ok):
    blocks = [("", "Mother puts the bag on the table."), ("Daughter", "Is it for me?"),
              ("", "Mother puts the bag on the table.")]
    assert ask(project_client, monkeypatch, action, blocks) == (200 if ok else 502)


@pytest.mark.parametrize("action,words,ok", [
    ("Mother does not open the door.", "Mẹ mở cửa.", False),
    ("Mother does not open the door.", "Mẹ không mở cửa.", True),
    ("Mother does not open the door.", "Con gái mở cửa.", True),
    ("Mother does not open the door.", "Mẹ đặt tay lên cửa.", True),
    ("Mother opens the door.", "Mẹ mở cửa.", True),
])
def test_negative_instruction_is_scoped_to_actor_and_action(project_client, monkeypatch, action, words, ok):
    assert ask(project_client, monkeypatch, action, [("", words)], "vi") == (200 if ok else 502)


@pytest.mark.parametrize("what,action,ok", [
    ("box", "Con gái nhìn chiếc hộp trên bàn.", False),
    ("lamp", "Mẹ đặt chiếc đèn lên bàn, cạnh chiếc hộp.", True),
    ("box", "Mẹ cầm chiếc hộp lên rồi đặt lại lên bàn.", True),
])
def test_established_prop_state_is_not_a_new_action(project_client, monkeypatch, what, action, ok):
    status = ask(project_client, monkeypatch, action,
                 [("", f"Mother puts the {what} on the table."), ("", "Her daughter looks at it.")],
                 previous="Mẹ đặt chiếc hộp lên bàn và để nó ở đó.")
    assert status == (200 if ok else 502)


@pytest.mark.parametrize("reverse", [False, True])
def test_keep_explicit_action_order_across_languages(project_client, monkeypatch, reverse):
    action = "Mẹ đặt lá thư lên bàn rồi con gái cầm lá thư."
    events = [("", "Mother puts the letter on the table."), ("", "Daughter takes the letter.")]
    status = ask(project_client, monkeypatch, action, events[::-1] if reverse else events)
    assert status == (502 if reverse else 200)


@pytest.mark.parametrize("dialogue", [False, True])
def test_the_author_can_require_silence_without_suppressing_action(project_client, monkeypatch, dialogue):
    blocks = [("", "Mother sits by the window with her daughter.")]
    if dialogue:
        blocks.append(("Mother", "I am here."))
    assert ask(project_client, monkeypatch, "Hai mẹ con ngồi bên cửa sổ. Không có lời thoại.",
               blocks) == (502 if dialogue else 200)


@pytest.mark.parametrize("speaker,words,ok", [
    ("Mẹ", "Mẹ ơi, con đang đợi.", False),
    ("Mẹ", "Con ơi, mẹ đang đợi.", True),
    ("Con gái", "Con nghe thấy tiếng mẹ.", True),
    ("Mẹ", "Mẹ, con vẫn ở đây.", False),
])
def test_family_addresses_follow_the_participants(project_client, monkeypatch, speaker, words, ok):
    status = ask(project_client, monkeypatch, "Mother and Daughter wait together.",
                 [("", "Mẹ đứng chờ con gái."), (speaker, words)], "vi")
    assert status == (200 if ok else 502)


@pytest.mark.parametrize("action,rendered,ok", [
    ("Mẹ mở cửa.", "Daughter opens the door.", False),
    ("Mẹ mở cửa.", "Daughter opens the box.", True),
    ("Mẹ mở cửa. Con gái mở cửa.", "Daughter opens the door.", True),
    ("Mẹ nhìn ra cửa.", "Daughter opens the door.", True),
    ("Mẹ nói “Con gái mở cửa.”", "Mother opens the door.", True),
    ("Mẹ đặt lá thư lên bàn.", "Mother puts the book on the table.", False),
    ("Mẹ đặt lá thư lên bàn.", "Mother puts the letter on the table.", True),
    ("Mẹ không mở cửa.", "Mother does not open the door.", True),
    ("Mẹ không mở cửa.", "Mother opens the door.", False),
    ("Mẹ nhìn con gái mở cửa.", "Daughter opens the door.", True),
])
def test_match_only_unambiguous_events_without_overreading_quotes(project_client, monkeypatch, action, rendered, ok):
    status = ask(project_client, monkeypatch, action, [("", rendered)])
    assert status == (200 if ok else 502)


@pytest.mark.parametrize("action", ["Mẹ nói: “Không có lời thoại.”", "Có thể không có lời thoại."])
def test_reported_or_optional_silence_is_not_a_ban(project_client, monkeypatch, action):
    assert ask(project_client, monkeypatch, action, [("Mother", "Please come over and help.")]) == 200


@pytest.mark.parametrize("words,ok", [
    ("Mẹ ơi, ngồi với con nhé.", True),
    ("Cha ơi, ngồi với con nhé.", False),
])
def test_explicit_voice_and_address_apply_to_named_speakers(project_client, monkeypatch, words, ok):
    status = ask(project_client, monkeypatch, "Minh and Lan are in the room.",
                 [("Minh", words)], "vi", cast="Minh, Lan", constraints=["Minh xưng con, gọi Lan là mẹ."])
    assert status == (200 if ok else 502)


@pytest.mark.parametrize("marker,ok", [("Scene 1", True), ("Scene 2", False)])
def test_a_no_dialogue_rule_does_not_silence_every_scene(project_client, monkeypatch, marker, ok):
    status = ask(project_client, monkeypatch, "Hai mẹ con ngồi bên cửa.",
                 [("Mother", "We can stay here.")], previous="Mẹ ngồi một mình.",
                 constraints=[marker + ": no dialogue."])
    assert status == (200 if ok else 502)


@pytest.mark.parametrize("action,ok", [
    ("An puts the key on the table.", True),
    ("Bình puts the key on the table.", False),
    ("An does not put the key on the table.", False),
])
def test_direct_event_is_bound_to_a_named_performer(project_client, monkeypatch, action, ok):
    status = ask(project_client, monkeypatch, "An đặt chìa khóa lên bàn.", [("", action)], cast="An, Bình")
    assert status == (200 if ok else 502)


@pytest.mark.parametrize("rule,ok", [
    ("Mẹ không mở cửa.", False),
    ("Cảnh 1: Mẹ không mở cửa.", False),
    ("Scene 1: Mother must not open the door.", False),
    ("Scene 2: Mother must not open the door.", True),
    ("Mother does not open the box.", True),
    ("If the light goes out, Mother does not open the door.", True),
])
def test_direct_prohibition_must_apply_to_the_current_action(project_client, monkeypatch, rule, ok):
    status = ask(project_client, monkeypatch, "Mẹ đứng cạnh cửa.",
                 [("", "Mother opens the door.")], constraints=[rule])
    assert status == (200 if ok else 502)


@pytest.mark.parametrize("words,ok", [
    ("Mother, please stay here.", True),
    ("Mother, please stay here!", False),
])
def test_a_quoted_vocative_is_read_verbatim_not_used_as_an_address(project_client, monkeypatch, words, ok):
    status = ask(project_client, monkeypatch, "Mẹ đọc nguyên văn “Mother, please stay here.”",
                 [("Mother", words)])
    assert status == (200 if ok else 502)


@pytest.mark.parametrize("prior,ok", [
    ("Mẹ đặt chiếc hộp lên bàn. Con gái lấy chiếc hộp.", True),
    ("Mẹ đặt chiếc hộp lên bàn.", False),
])
def test_an_intervening_pickup_changes_the_previous_state(project_client, monkeypatch, prior, ok):
    status = ask(project_client, monkeypatch, "Mẹ đứng cạnh chiếc hộp.",
                 [("", "Mother puts the box on the table.")], previous=prior)
    assert status == (200 if ok else 502)


@pytest.mark.parametrize("words,ok", [
    ("Mother hands her daughter a cup.", True),
    ("Mother opens the door.", False),
])
def test_reversing_an_explicit_closed_state_needs_source_support(project_client, monkeypatch, words, ok):
    status = ask(project_client, monkeypatch, "Cửa vẫn đóng.", [("", words)])
    assert status == (200 if ok else 502)


@pytest.mark.parametrize("constraint,ok", [
    ("Scene 1: Mother sits. No dialogue.", True),
    ("Cảnh một: Mẹ ngồi. Không thoại. Cảnh hai: Không thoại.", False),
    ("Không có lời thoại?", True),
    ("Scene 2: No dialogue.", False),
])
def test_keep_the_scope_across_sentences_and_do_not_decide_a_question(project_client, monkeypatch, constraint, ok):
    status = ask(project_client, monkeypatch, "Mẹ đi tới cửa.", [("Mother", "We should leave soon.")],
                 previous="Mẹ ngồi im.", constraints=[constraint])
    assert status == (200 if ok else 502)


@pytest.mark.parametrize("words,ok", [
    ("Con đang học ở nhà.", True),
    ("Tôi đang học ở nhà.", False),
    ("Con chờ anh của con.", True),
])
def test_a_named_speaker_uses_the_authors_explicit_first_person(project_client, monkeypatch, words, ok):
    status = ask(project_client, monkeypatch, "Minh talks to Lan.", [("Minh", words)], "vi",
                 cast="Minh, Lan", constraints=["Minh xưng con, gọi Lan là mẹ."])
    assert status == (200 if ok else 502)
