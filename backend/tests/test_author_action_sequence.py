"""Two locations named by the author, independent of the plan's three sections."""
import json
import unicodedata
from types import SimpleNamespace
from uuid import uuid4

import pytest
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_draft_runs import begin, drafting  # noqa: F401

from app.api.routes import draft_runs
from app.api.routes import projects as routes
from app.api.schemas.projects import AuthorContext
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.author_sequence import author_order, plan_order_problem
from app.application.outline_cuts import authored_plan_sections, scene_requirements

COUNTER = "Linh về dọn quầy vé. Linh đưa tiền xin hai vé."
HALL = "Trong khán phòng tối, ghế bên cạnh vẫn gập. Ba bước vào, bấm hai tấm vé rồi ngồi xuống bên con."
LIMIT = "Đúng 2 cảnh. Cảnh đầu ở quầy vé, cảnh sau trong khán phòng."
YARD = "Trong sân, An bước vào, mở hộp rồi ngồi xuống."
BOX = "Lan đợi ở quầy. " + YARD
PLACES = "Cảnh đầu tại quầy, cảnh cuối ở sân."


def brief(idea=COUNTER + " " + HALL, limit=LIMIT, answers=()):
    return AuthorContext(idea=idea, constraints=[limit], pending_questions=[],
                         clarifications=[dict(question=q, answer=a) for q, a in answers])


@pytest.mark.parametrize("limit", [LIMIT, "Đúng hai cảnh. Cảnh đầu tiên tại quầy vé. Cảnh cuối ở khán phòng."])
def test_scope_preserves_verbatim_events_without_locking_story_sections(limit):
    ctx = brief(unicodedata.normalize("NFD", COUNTER + "\n" + HALL), limit)
    assert scene_requirements(ctx) == {"1": [COUNTER], "2": [HALL]}
    assert not authored_plan_sections(ctx)


def test_selected_author_answers_can_define_and_change_the_scope():
    ctx = brief(BOX, "", [("Bao nhiêu cảnh?", "2"), ("Ở đâu?", PLACES)])
    assert scene_requirements(ctx) == {"1": ["Lan đợi ở quầy."], "2": [YARD]}
    ctx.clarifications[1].answer = "Cảnh đầu ở quầy, cảnh sau ở nhà."
    assert not scene_requirements(ctx)


def test_event_sources_bind_actor_object_and_relative_order_to_the_selected_version():
    order = author_order(scene_requirements(brief()))
    assert (order.scene, order.actor, order.entry, order.verb, order.object, order.after) == (
        2, "Ba", "bước vào", "bấm", "hai tấm vé", "ngồi xuống bên con")
    assert order.source in HALL
    changed = brief(BOX, "Đúng hai cảnh. " + PLACES)
    order = author_order(scene_requirements(changed))
    assert (order.scene, order.actor, order.verb, order.object) == (2, "An", "mở", "hộp")


@pytest.mark.parametrize("text", [
    "Ba bước vào, không bấm hai tấm vé rồi ngồi.",
    "Ba muốn bước vào, bấm hai tấm vé rồi ngồi.",
    "Ba bước vào, định bấm hai tấm vé rồi ngồi.",
    "Linh kể: “Ba bước vào, bấm hai tấm vé rồi ngồi.”",
    "Ba bước vào, bấm hai tấm vé rồi Linh ngồi xuống.",
    "Ba bước vào, bấm hai tấm vé hoặc xé vé rồi ngồi.",
    "Ba bước vào, Linh bấm hai tấm vé rồi ngồi.",
    "Ba bước vào, có lẽ bấm hai tấm vé rồi ngồi.",
])
def test_reported_or_ambiguous_actions_remain_verbatim_without_an_inferred_order(text):
    req = scene_requirements(brief(COUNTER + " Trong khán phòng, " + text))
    assert text in req["2"][0] and author_order(req) is None


@pytest.mark.parametrize("first,second,conflict", [
    ("Ba bước khỏi quầy, tự tay bấm hai tấm vé.", "Ba bước vào khán phòng và ngồi.", True),
    ("Ba dập lỗ cả hai vé tại quầy.", "Ba bước vào khán phòng.", True),
    ("Ba cầm kìm bấm vé.", "Ba bước vào, bấm hai vé rồi ngồi.", False),
    ("Ba chưa bấm hai vé.", "Ba bước vào rồi bấm cả hai vé.", False),
    ("Ba muốn bấm hai vé.", "Ba bước vào rồi bấm hai vé.", False),
    ("Ba bước vào, bấm hai tấm vé.", "Hai cha con ngồi bên nhau.", False),
    ("Ba bước vào khán phòng.", "Ba ngồi xuống rồi mới bấm hai tấm vé.", True),
    ("Linh mua vé.", "Ba tới muộn.", False),
])
def test_planner_checks_observed_order_across_sections_not_section_numbers(first, second, conflict):
    sections = [SimpleNamespace(title="Middle", content=first), SimpleNamespace(title="Ending", content=second),
                SimpleNamespace(title="Production Notes", content="Ba bấm hai tấm vé. Ba bước vào.")]
    assert plan_order_problem(author_order(scene_requirements(brief())), sections) is conflict


@pytest.mark.parametrize("change", ["Cho Ba bấm cả hai tấm vé ở quầy.", "Ba bấm hai vé trước khi vào rạp."])
def test_a_new_author_choice_can_withdraw_the_old_automatic_assignment(change):
    ctx = brief(answers=[("Chốt lại hành động?", change)])
    assert not scene_requirements(ctx)
    assert ctx.clarifications[0].answer == change


@pytest.mark.parametrize("previous", [None, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25])
def test_incompatible_planning_checkpoint_remains_readable_without_any_new_call(drafting, previous):
    client, providers, project, _, url, body = begin(drafting)
    store = draft_runs.store()
    candidate = client.get(url + "/candidate").json()
    before = [len(p.requests) for p in providers]

    def use_previous_policy(run):
        if previous is None:
            run["config"].pop("author_scene_policy", None)
        else:
            run["config"]["author_scene_policy"] = previous

    store.change(project["id"], body["request_id"], use_previous_policy)
    assert client.get(url).json()["continue_block_reason"] == "configuration_changed"
    assert client.post(url + "/continue", json={"candidate_revision": candidate["revision"]}).status_code == 409
    assert [len(p.requests) for p in providers] == before and client.get(url + "/candidate").json() == candidate


@pytest.mark.parametrize("idea,limit", [
    (BOX, "Tối đa hai cảnh. " + PLACES),
    (BOX, "Đúng 2 cảnh. Cảnh đầu ở quầy, cảnh sau ở quầy."),
    (BOX, "Đúng 2 cảnh. Cảnh đầu ở quầy."),
    (BOX + " Trong sân, Lan đợi.", "Đúng hai cảnh. " + PLACES),
    (BOX, "Đúng hai cảnh. " + PLACES + " Cảnh sau ở bếp."),
    ("Lan nói về sân. " + YARD, "Đúng hai cảnh. " + PLACES),
    ("Lan ở quầy. An kể về sân.", "Đúng hai cảnh. " + PLACES),
    ("Lan ở quầy. “Trong sân, An mở hộp.”", "Đúng hai cảnh. " + PLACES),
])
def test_ambiguous_evidence_never_creates_a_scene_assignment(idea, limit):
    assert scene_requirements(brief(idea, limit)) == {}


def test_numbered_author_breaks_keep_precedence():
    first, second = "Cảnh 1. Lan đợi ở quầy.", "Cảnh 2. " + YARD
    assert scene_requirements(brief(first + " " + second, "Đúng hai cảnh. " + PLACES)) == {
        "1": [first], "2": [second]}


def project_with_prose(client):
    p = start_project(client)
    url = f"/api/projects/{p['id']}"
    return url, client.put(url, json={**payload(p), "idea": BOX, "constraints": ["Đúng hai cảnh. " + PLACES]}).json()


def test_planner_and_outline_receive_identical_sources_even_when_the_saved_plan_is_incomplete(
        project_client, monkeypatch):
    client, provider = project_client
    url, p = project_with_prose(client)
    project = develop_project(client, p)
    plan, = [r for r in provider.requests if r.stage == "planning"]
    expected = {"1": ["Lan đợi ở quầy."], "2": [YARD]}
    data = json.loads(plan.input_text.split("Author scene requirements (JSON data):\n")[1].split("\n\n")[0])
    assert data["author_scene_requirements"] == expected and data["actions"][0]["scene"] == 2
    assert "Lan đợi ở quầy" not in plan.instructions
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()
    calls = []

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, request):
            calls.append(json.loads(request.input_text))
            return StructuredResult(request.response_model(scenes=[
                dict(title="Quầy", action="Lan đợi ở quầy.", location="Quầy", characters="Lan"),
                dict(title="Sân", action=YARD, location="Sân", characters="An"),
            ]), "scenes")

    monkeypatch.setattr(routes, "get_scene_provider", Provider)
    response = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert response.status_code == 200, response.text
    assert len(calls) == 1 and calls[0]["author_scene_requirements"] == expected
    assert client.get(url).json()["draft"] == project["draft"]


def test_early_action_in_a_proposed_story_stops_before_review_without_overwriting_work(
        project_client, monkeypatch):
    client, provider = project_client
    url, p = project_with_prose(client)
    p = develop_project(client, p)
    original = provider.request_structured
    provider.requests.clear()

    def wrong(request):
        result = original(request)
        if request.stage == "planning":
            plan = result.output.story_plan
            plan.middle.escalation = "An mở hộp ở quầy."
            plan.ending.resolution = "An bước vào sân, ngồi xuống."
        return result

    monkeypatch.setattr(provider, "request_structured", wrong)
    result = client.post(url + "/plan", json={"revision": p["revision"]})
    assert result.status_code == 502 and "cảnh 2" in result.json()["detail"]
    assert [r.stage for r in provider.requests] == ["planning"]
    assert client.get(url).json() == p


@pytest.mark.parametrize("action,detail,number", [
    ("Ba bấm một vé.", "quantity", 3),
    ("Ba bấm hai tấm vé.", "closing_cue", 4),
])
def test_diagnostic_block_counts_dialogue_without_using_it_as_evidence(action, detail, number):
    from app.application.scene_sequence import SequenceViolation, sequence_problem

    order = author_order(scene_requirements(brief(COUNTER + " " + HALL[:-1] + " khi màn ảnh sáng lên.")))
    blocks = [SimpleNamespace(kind="action", text="Ba bước vào."),
              SimpleNamespace(kind="dialogue", text="Ba bấm hai tấm vé."),
              SimpleNamespace(kind="action", text=action),
              SimpleNamespace(kind="action", text="Ba ngồi xuống bên con.")]
    text = ". ".join(b.text for b in blocks if b.kind == "action")
    with pytest.raises(SequenceViolation) as caught:
        sequence_problem(order, 2, text, ["Ba", "Linh"], diagnose=True, blocks=blocks)
    assert caught.value.detail == caught.value.code == detail
    assert caught.value.block_number == number
