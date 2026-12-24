"""Enforce the selected author's relative order before opening a screenplay."""
import json
from uuid import uuid4

import pytest
from test_author_action_sequence import BOX, COUNTER, HALL, PLACES, YARD, brief, project_with_prose
from test_scene_suggestions import SceneProvider, suggest
from test_draft_runs import drafting  # noqa: F401
from test_projects import develop_project, project_client  # noqa: F401
from test_scene_outline import scene, update

from app.api.routes import projects as routes
from app.api.schemas.scenes import Scene
from app.application import draft_workflow as flow
from app.application.ai_provider import StructuredResult
from app.application.outline_cuts import outline_cut_problem

SALE = "Linh xin mua hai vé. Ba xé vé và trao cả hai cho con."
WAIT = "Linh vào trước, ngồi một mình. Ghế cạnh Linh vẫn gập. "
VALID = WAIT + "Ba bước vào. Ba bấm hai tấm vé rồi ngồi xuống bên con."
BOX_RULE = "Đúng hai cảnh. " + PLACES


def pair(first=SALE, second=VALID, *, who="Linh, Ba", here="Quầy vé", there="Khán phòng"):
    return [Scene(id=str(uuid4()), action=a, location=p, characters=who)
            for a, p in [(first, here), (second, there)]]


@pytest.mark.parametrize("early", [
    "Ba bấm hai tấm vé ngay tại quầy.",
    "Ba lấy kìm, bấm lỗ cả hai chiếc vé.",
    "Ba dập lỗ hai vé rồi trao cho Linh.",
    "Linh đục lỗ vào hai vé.",
    "Ba cầm bấm vé trong tay và bấm lỗ hai tấm vé.",
])
def test_reject_performed_action_before_scene_two_even_if_repeated_later(early):
    assert "Cảnh 1" in outline_cut_problem(brief(), pair(SALE + " " + early))


@pytest.mark.parametrize("first", [
    SALE, "Ba lau chiếc kìm bấm vé.", "Ba chưa bấm hai tấm vé.", "Ba định bấm vé nhưng dừng.",
    "Linh hỏi: “Ba bấm hai vé nhé?”", "Ba đưa hai vé cho con. Tiếng máy bấm vé vang từ ngoài phố.",
    "Ba kể chuyện bấm vé ngày trước.", "Ba giơ kìm, nhưng không bấm vé.",
])
def test_a_reference_tool_or_intention_is_not_an_early_action(first):
    assert outline_cut_problem(brief(), pair(first)) is None


@pytest.mark.parametrize("wrong", [
    "Ba bước vào rồi ngồi xuống.",
    "Ba bước vào, tay cầm kìm bấm vé rồi ngồi xuống.",
    "Ba bước vào. Linh bấm hai vé. Ba ngồi xuống.",
    "Ba bước vào, ngồi xuống rồi mới bấm cả hai vé.",
    "Ba bước vào. Ba bấm một tấm vé. Ba ngồi xuống.",
    "Ba bước vào. Ba bấm hai tờ giấy rồi ngồi xuống.",
    "Ba bước vào rồi bấm hai vé. Linh ngồi xuống.",
    "Ba bấm hai vé rồi mới bước vào và ngồi.",
    "Ba bước vào rồi không bấm vé. Ba ngồi xuống.",
    "Ba bước vào. Ba bấm hai vé. Ông lại bấm hai vé rồi ngồi.",
    "Linh bước vào. Ba dập cả hai vé rồi ngồi.",
    "Ba bước vào. Linh nói: “Ba bấm hai tấm vé”. Ba ngồi.",
    "Ba bước vào rồi bấm hai vé.",
])
def test_reject_missing_duplicate_wrong_actor_object_or_order(wrong):
    assert "Cảnh 2" in outline_cut_problem(brief(), pair(second=WAIT + wrong))


@pytest.mark.parametrize("good", [
    "Ba đi vào. Ông dập lỗ cả hai vé rồi ngồi bên Linh.",
    "Ba bước qua cửa. Ba nhận hai tấm vé từ tay Linh, khẽ bấm một tiếng rồi ngồi cạnh con.",
    "Ba bước vào, cầm kìm bấm vé. Ba đục lỗ vào cả 2 tấm vé và ngồi xuống.",
    "Ba bước vào, đón hai tấm vé. Ba bấm cả hai rồi ngồi.",
])
def test_equivalent_wording_same_agency_and_quantity(good):
    assert outline_cut_problem(brief(), pair(second=WAIT + good)) is None


def test_transition_and_target_scope_are_checked_without_counting_a_recap_twice():
    a, b = pair()
    assert "Cảnh 1" in outline_cut_problem(brief(), [a, b], transitions={a.id: "Ba bấm vé."})
    assert not outline_cut_problem(brief(), [a, b], transitions={b.id: "Ba đã bấm hai vé rồi ngồi."})
    assert "Cảnh 2" in outline_cut_problem(brief(), [a, b], transitions={b.id: "Ba bấm vé lần nữa."})
    b.action = "Ba bước vào."
    assert not outline_cut_problem(brief(), [a, b], target=1)
    assert "Cảnh 2" in outline_cut_problem(brief(), [a, b], target=2)


def test_two_scenes_in_one_place_or_changed_decision_do_not_inherit_the_rule():
    together = brief(limit="Đúng hai cảnh. Cảnh đầu ở quầy vé, cảnh sau ở quầy vé.")
    changed = brief(idea=COUNTER + " Ba bấm hai vé. Trong khán phòng, Ba ngồi xuống.")
    early = pair("Ba bấm hai vé.", "Ba ngồi.", there="Quầy vé")
    assert not outline_cut_problem(together, early)
    assert not outline_cut_problem(changed, early)
    assert "Cảnh 2" in outline_cut_problem(brief(), early, target=2)


def test_other_locations_objects_and_actors():
    source = brief(BOX, BOX_RULE)
    scenes = pair("Lan đợi.", "An đi vào, khui chiếc hộp rồi ngồi.", who="Lan, An", here="Quầy", there="Sân")
    assert not outline_cut_problem(source, scenes)
    scenes[0].action = "An mở hộp."
    assert "Cảnh 1" in outline_cut_problem(source, scenes)
    scenes[0].action = "Lan chờ."
    scenes[1].action = "An bước vào. Lan mở hộp. An ngồi xuống."
    assert "Cảnh 2" in outline_cut_problem(source, scenes)


def test_a_translation_is_not_evidence_of_dropping_the_vietnamese_words():
    scenes = pair("Lan waits by the counter.", "An comes into the yard, opens the box and sits down.",
                  who="Lan, An", here="Counter", there="Yard")
    assert not outline_cut_problem(brief(BOX, BOX_RULE), scenes)


def test_unspoken_recollection_and_hypothesis_do_not_count_as_an_action():
    for line in ("Ba tưởng tượng mình bấm hai vé.", "Ba dự định bấm cả hai vé.", "Ba suýt bấm vé."):
        assert not outline_cut_problem(brief(), pair(line))


@pytest.mark.parametrize("cue,second,valid", [
    ("màn ảnh sáng lên", VALID + " Màn ảnh bừng sáng.", True),
    ("màn ảnh sáng lên", VALID + " Ánh sáng từ màn hình chiếu lên hai cha con.", True),
    ("màn ảnh sáng lên", VALID + " Hai người nhìn nhau khi bộ phim bắt đầu chiếu.", True),
    ("màn ảnh sáng lên", "Màn ảnh sáng lên. " + VALID, False),
    ("đèn bật lên", VALID + " Đèn vừa được bật.", True),
    ("đèn bật lên", VALID + " Đèn chưa bật lên.", False),
    ("đèn bật lên", VALID, False),
])
def test_authored_final_cue_must_follow_the_action(cue, second, valid):
    source = brief(COUNTER + " " + HALL[:-1] + " khi " + cue + ".")
    assert (outline_cut_problem(source, pair(second=second)) is None) == valid


def test_location_cannot_move_the_required_action_back_to_the_first_place():
    assert "Cảnh 2" in outline_cut_problem(brief(), pair(there="Quầy vé cũ"))
    assert "Cảnh 2" in outline_cut_problem(brief(), pair(second=VALID.replace("rồi ngồi", "ở quầy vé rồi ngồi")))


def test_an_implicit_object_cannot_change_the_number_of_items():
    wrong = "Ba bước vào. Ba cầm một tấm vé, bấm một tiếng rồi ngồi."
    assert "Cảnh 2" in outline_cut_problem(brief(), pair(second=wrong))
    ok = "Ba bước vào. Ba nhận hai vé. Ba bấm một tiếng rồi ngồi."
    assert not outline_cut_problem(brief(), pair(second=ok))


def saved_outline(client, early=True):
    url, project = project_with_prose(client)
    project = develop_project(client, project)
    shell = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()
    items = [{**scene("Quầy"), "location": "Quầy", "characters": "Lan, An",
              "action": "Lan đợi ở quầy." + (" An mở hộp." if early else "")},
             {**scene("Sân"), "location": "Sân", "characters": "An, Lan", "action": YARD}]
    return url, client.put(url, json=update(shell, items)).json()


def test_manual_writer_refuses_early_event_but_the_author_can_correct_it(project_client):
    client, provider = project_client
    url, p = saved_outline(client)
    before = len(provider.requests)
    result = client.post(url + "/screenplay", json={"revision": p["revision"], "request_id": str(uuid4())})
    assert result.status_code == 422 and "Cảnh 1" in result.json()["detail"]
    assert client.get(url).json() == p
    items = p["scene_outline"]["scenes"]
    items[0]["action"] = "Lan đợi ở quầy."
    saved = client.put(url, json=update(p, items)).json()
    result = client.post(url + "/screenplay", json={"revision": saved["revision"], "request_id": str(uuid4())})
    assert result.status_code == 200 and len(provider.requests) == before


def test_single_scene_retry_changes_only_the_requested_scene(project_client, monkeypatch):
    client, _ = project_client
    url, p = saved_outline(client, early=False)
    provider = SceneProvider()
    calls = []

    def answer(request):
        calls.append(json.loads(request.input_text))
        action = "An bước vào rồi ngồi xuống." if len(calls) == 1 else YARD
        return StructuredResult(request.response_model(scenes=[
            dict(title="Sân", location="Sân", action=action, characters="Lan, An")]), "scenes")

    monkeypatch.setattr(routes, "get_scene_provider", lambda: provider)
    monkeypatch.setattr(provider, "request_structured", answer)
    response, _ = suggest(client, p, "develop", p["scene_outline"]["scenes"][1]["id"])
    assert response.status_code == 200, response.text
    assert len(calls) == 2 and "Cảnh 2" in calls[1]["handoff_feedback"]
    assert client.get(url).json()["scene_outline"]["scenes"] == p["scene_outline"]["scenes"]


def test_cleanup_cannot_replace_a_rejected_action_with_a_silent_fix(project_client, monkeypatch):
    from app.application import scene_suggestions as generation

    client, _ = project_client
    url, p = project_with_prose(client)
    p = develop_project(client, p)
    p = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    provider = SceneProvider()
    calls = []

    def generate(request):
        calls.append(request)
        return wrong_answer(request)

    monkeypatch.setattr(routes, "get_scene_provider", lambda: provider)
    monkeypatch.setattr(provider, "request_structured", generate)
    monkeypatch.setattr(generation, "_hand_action", lambda s, _: s.action.replace(" An mở hộp.", ""))
    reply, _ = suggest(client, p)
    assert len(calls) == 2 and not reply.is_success, (reply.status_code, reply.text[:100])
    assert client.get(url).json()["scene_outline"]["scenes"] == p["scene_outline"]["scenes"]


@pytest.mark.parametrize("opened", [False, True])
def test_resume_revalidates_the_checkpoint_before_any_writer_request(drafting, monkeypatch, opened):
    client, providers = drafting
    url, saved = saved_outline(client, early=not opened)
    if opened:
        saved = client.post(url + "/screenplay", json={
            "revision": saved["revision"], "request_id": str(uuid4())}).json()

    def resume(store, project_id, run_id, providers):
        candidate = json.loads(json.dumps(saved))
        if opened:
            candidate["screenplay"]["source_outline"]["scenes"][0]["action"] = "An mở hộp."
        store.change(project_id, run_id, lambda run: run.update(candidate=candidate, step="outline"))
        flow.execute(store, project_id, run_id, providers)

    monkeypatch.setattr(flow, "launch", resume)
    uid = str(uuid4())
    assert client.post(url + "/draft-runs", json={"revision": saved["revision"], "request_id": uid}).is_success
    run = url + "/draft-runs/" + uid
    info = client.get(run).json()
    assert info["status"] == "partial" and "Cảnh 1" in info["error"]
    assert not providers[2].requests
    script = client.get(run + "/candidate").json()["project"]["screenplay"]
    assert not script or not any(s["blocks"] for s in script["scenes"])
    assert client.get(url).json() == saved


def wrong_answer(request):
    items = [dict(title="Đợi", location="Quầy", action="Lan đợi. An mở hộp.", characters="An, Lan"),
             dict(title="Đến", location="Sân", action=YARD, characters="An, Lan")]
    return StructuredResult(request.response_model(scenes=items), "scenes")


def test_automatic_list_stops_after_the_existing_single_retry(drafting, monkeypatch):
    client, providers = drafting
    url, p = project_with_prose(client)
    calls = []

    def send(request):
        calls.append(json.loads(request.input_text))
        return wrong_answer(request)

    monkeypatch.setattr(providers[1], "request_structured", send)
    uid = str(uuid4())
    assert client.post(url + "/draft-runs", json={"revision": p["revision"], "request_id": uid}).is_success
    run = url + "/draft-runs/" + uid
    rev = client.get(run).json()["candidate_revision"]
    assert client.post(run + "/continue", json={"candidate_revision": rev}).is_success
    info = client.get(run).json()
    assert len(calls) == 2 and "Cảnh 1" in calls[-1]["handoff_feedback"]
    assert calls[-1]["preserve_scenes"] == [2]
    assert info["status"] == "partial" and info["continue_block_reason"] == "outline_rejected"
    saved = client.get(run + "/candidate").json()["project"]
    assert saved["draft"] and not saved["screenplay"] and not providers[2].requests


@pytest.mark.parametrize("phrase", ["từng tấm", "mỗi tấm", "từng tấm vé"])
def test_local_classifier_refers_to_explicit_group(phrase):
    action = ("Ba bước vào. Ba đưa hai tấm vé giấy cũ lên, bấm một lỗ tròn nhỏ trên "
              + phrase + " rồi cất vào túi áo. Ba ngồi xuống bên con.")
    assert not outline_cut_problem(brief(), pair(second=WAIT + action))


@pytest.mark.parametrize("action", [
    "Ba bấm từng tấm.", "Ba đưa ba tấm vé lên, bấm từng tấm.",
    "Ba cầm hai tấm vé, bấm từng tấm ảnh.", "Ba cầm hai tấm vé, bấm từng chiếc.",
    "Ba cầm hai tấm vé và hai tấm ảnh, bấm từng tấm.",
    "Ba cầm hai tấm ảnh và hai tấm vé, bấm từng tấm.",
    "Ba cầm hai tấm vé và tấm ảnh, bấm từng tấm.",
    "Ba đưa hai tấm vé cho Linh. Ba bấm từng tấm.",
    "Ba cầm hai tấm vé, trao cho Linh. Linh bấm từng tấm.",
    "Ba cầm hai tấm vé, không bấm từng tấm.",
])
def test_unresolved_classifier_is_not_evidence(action):
    assert outline_cut_problem(brief(), pair(second=WAIT + "Ba bước vào. " + action + " Ba ngồi xuống bên con."))


def test_classifier_for_boxes():
    ctx = brief(BOX.replace("mở hộp", "mở hai chiếc hộp"), BOX_RULE)
    scenes = pair("Lan đợi ở quầy.", "An bước vào. An lấy hai chiếc hộp, mở từng chiếc rồi ngồi xuống.",
                  who="Lan, An", here="Quầy", there="Sân")
    assert not outline_cut_problem(ctx, scenes)


@pytest.mark.parametrize("action", [
    "Bố cầm kìm bấm hai tấm vé giấy trên tay.",
    "Bố dùng kìm bấm hai tấm vé.",
    "Ba dùng máy dập hai vé.",
    "Ba cầm kìm, bấm hai vé.",
    "Ba cầm kìm rồi bấm hai vé.",
    "Ba bấm hai tấm vé bằng kìm.",
])
def test_instrument_action_keeps_actor_object_and_count(action):
    second = WAIT + "Ba bước vào. " + action + " Ba ngồi xuống bên con."
    assert outline_cut_problem(brief(), pair(second=second)) is None
    assert "Cảnh 1" in outline_cut_problem(brief(), pair(first=SALE + " " + action))


@pytest.mark.parametrize("action", [
    "Ba cầm kìm bấm vé.", "Ba cầm chiếc kìm bấm vé và hai tấm vé.",
    "Ba cầm kìm bấm vé, hai tấm vé giấy trên tay.",
    "Ba cầm kìm bấm hai tấm vé và một chiếc hộp.",
    "Ba dùng kìm để bấm hai vé.", "Ba chưa dùng kìm bấm hai vé.",
    "Ba định cầm kìm bấm hai vé.", "Linh nói: “Ba dùng kìm bấm hai vé.”",
    "Tiếng máy bấm hai vé.", "Ba dùng kìm bấm hai tấm ảnh.",
])
def test_instrument_name_or_intent_cannot_prove_action(action):
    assert not outline_cut_problem(brief(), pair(first=SALE + " " + action))
    second = WAIT + "Ba bước vào. " + action + " Ba ngồi xuống."
    assert "Cảnh 2" in outline_cut_problem(brief(), pair(second=second))


@pytest.mark.parametrize("wrong", [
    "Ba bước vào. Linh dùng kìm bấm hai vé. Ba ngồi.",
    "Ba bước vào. Ba cầm kìm bấm một vé. Ba ngồi.",
    "Ba dùng kìm bấm hai vé. Ba bước vào rồi ngồi.",
    "Ba bước vào rồi ngồi. Ba cầm kìm bấm hai vé.",
    "Ba bước vào. Ba dùng kìm bấm một vé. Ba bấm hai vé rồi ngồi.",
])
def test_instrument_action_still_checks_order_and_quantity(wrong):
    assert "Cảnh 2" in outline_cut_problem(brief(), pair(second=WAIT + wrong))


def test_instrument_can_open_other_objects():
    source = brief(BOX.replace("mở hộp", "mở hai hộp"), BOX_RULE)
    scenes = pair("Lan đợi.", "An đi vào. An dùng kẹp mở hai hộp rồi ngồi.",
                  who="Lan, An", here="Quầy", there="Sân")
    assert outline_cut_problem(source, scenes) is None
    scenes[1].action = "An đi vào. An dùng kẹp mở một hộp rồi ngồi."
    assert "Cảnh 2" in outline_cut_problem(source, scenes)


@pytest.mark.parametrize("entry", [
    "Bố bước vào, cầm dụng cụ bấm hai tấm vé giấy rồi ngồi xuống bên con khi màn ảnh sáng lên.",
    "Ba đi vào, cầm kìm bấm hai tấm vé rồi ngồi xuống.",
    "Ba tiến vào rồi cầm kìm bấm cả hai vé và ngồi.",
    "Ba bước qua cửa, cầm máy dập hai vé rồi ngồi.",
])
def test_shared_entry_subject(entry):
    assert outline_cut_problem(brief(), pair(second=WAIT + entry)) is None
    assert "Cảnh 1" in outline_cut_problem(brief(), pair(first=entry))


@pytest.mark.parametrize("bad", [
    "Linh bước vào, cầm kìm bấm hai vé rồi ngồi.",
    "Ba bước vào, Linh cầm kìm bấm hai vé. Ba ngồi.",
    "Ba bước vào, cầm kìm bấm một vé rồi ngồi.",
    "Ba bước vào. Cầm kìm bấm hai vé. Ba ngồi.",
    "Ba bước vào, cầm kìm bấm vé và hai tấm vé rồi ngồi.",
    "Ba bước vào, cầm kìm bấm hai tấm vé và một chiếc hộp rồi ngồi.",
    "Ba bước vào, chưa cầm kìm bấm hai vé rồi ngồi.",
    "Ba chưa bước vào, cầm kìm bấm hai vé rồi ngồi.",
    "Ba bước vào, định cầm kìm bấm hai vé rồi ngồi.",
    "Ba bước vào, ngồi rồi cầm kìm bấm hai vé.",
    "Ba bước vào, nhìn Linh, cầm kìm bấm hai vé rồi ngồi.",
    "Ba nói: “Ba bước vào, cầm kìm bấm hai vé rồi ngồi.”",
])
def test_shared_entry_subject_keeps_boundaries(bad):
    assert "Cảnh 2" in outline_cut_problem(brief(), pair(second=WAIT + bad))
