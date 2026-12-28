"""Only show a bounded diagnostic for a saved, blocked plan."""
from uuid import uuid4

import pytest
from test_draft_runs import drafting, project_client  # noqa: F401
from test_family_story_turns import parts
from test_projects import payload, start_project
from test_stream_story_transition import CHOICE, CUE, IDEA, RULE, TURN

from app.api.routes import draft_runs as api
from app.application.ai_provider import ProviderUnavailableError
from app.application.story_turns import PENDING

OPENING = ("Huy đạp xe trên đường về, hai túi vải treo hai bên tay lái chứa vải đầu mùa. "
           "Một túi trượt ra ngoài, ghi đông lệch hẳn sang trái khiến Huy phải bóp phanh, chống chân xuống đất.")
PLACED = "Huy đặt hai túi vải lên bàn rồi xoa vết hằn đỏ trên tay."
QUOTE = CUE[CUE.index("“"):]


def automatic(drafting, monkeypatch, turn, idea, base=CHOICE):
    client, providers = drafting
    original = providers[0].request_structured

    def respond(request):
        result = original(request)
        if request.stage == "reasoning":
            result.output.missing_information = []
        if request.stage == "planning":
            story = result.output.story_plan
            lead, event = OPENING.split(". ")
            story.beginning.setup, story.beginning.key_event = lead + ".", event
            story.middle.escalation, story.middle.turning_point = base, turn
            story.ending.resolution, story.ending.final_image = PLACED, CUE
        return result

    monkeypatch.setattr(providers[0], "request_structured", respond)
    providers[1].failure = ProviderUnavailableError("Stop at first outline")
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    source = client.put(url, json={**payload(project), "idea": idea, "title": "Vải đầu mùa",
        "constraints": ["Thời lượng mục tiêu: 120 giây.", RULE], "response_language": "vi"}).json()
    uid = str(uuid4())
    path = url + "/draft-runs/" + uid
    assert client.post(url + "/draft-runs", json={"revision": source["revision"], "request_id": uid}).status_code == 200
    assert client.get(url).json() == source
    assert not providers[2].requests
    candidate = client.get(path + "/candidate").json()["project"]
    return client, path, candidate, api.store().get_run(project["id"], uid)

@pytest.mark.parametrize("turn,code", [
    (None, "missing"), (CHOICE, "repeated"), (QUOTE, "closing_quote"),
    (CUE, "closing_quote"), (TURN + " " + CUE, "closing_quote"),
    ("PRIVATE Mở thêm tuyến phụ.", "outside_source"),
])
def test_pending_reason_survives_reads_without_changing_the_draft(drafting, monkeypatch, turn, code):
    client, path, project, saved = automatic(drafting, monkeypatch, turn, IDEA.replace(TURN, ""))
    plan = parts(project)
    assert PENDING in plan["Middle"] and "PRIVATE" not in plan["Middle"]
    assert not drafting[1][1].requests
    assert not any(r.stage == "evaluation" for r in drafting[1][0].requests)
    for _ in range(2):
        result = client.get(path)
        info = result.json()
        assert info["continue_block_reason"] == "pending_turn" and not info["can_continue"]
        assert info.get("pending_turn_reason") == code
        assert info["error_code"] == "source_conflict"
        assert "PRIVATE" not in result.text and "Ngồi xuống" not in result.text
    assert saved["pending_turn_reason"] == code
    assert client.get(path + "/candidate").json()["project"] == project


def test_old_forged_and_stale_diagnostics_are_not_public(drafting, monkeypatch):
    _, _, _, saved = automatic(drafting, monkeypatch, None, IDEA.replace(TURN, ""))
    for forged in [None, {}, ["missing"], 1, "PRIVATE", "missing ", "constructor"]:
        info = api.brief(dict(saved, pending_turn_reason=forged))
        assert info.get("pending_turn_reason") is None and "PRIVATE" not in str(info)
    saved.pop("pending_turn_reason", None)
    assert api.brief(saved).get("pending_turn_reason") is None
    for change in ({"cancel_requested": True}, {"step": "outline"}, {"status": "ready"}, {"source_conflict": False}):
        assert api.brief(dict(saved, pending_turn_reason="missing", **change)).get("pending_turn_reason") is None


def test_automatically_restored_turn_has_no_pending_reason(drafting, monkeypatch):
    client, path, project, saved = automatic(drafting, monkeypatch, None, IDEA)
    assert TURN in parts(project)["Middle"]
    assert not saved.get("pending_turn_reason")
    assert "pending_turn_reason" not in client.get(path).json()


@pytest.mark.parametrize("turn,extra,reason", [
    ("Huy đặt túi lên bàn.", ["Cắt khi Huy đặt túi lên bàn."], "reserved_cut"),
    ("Huy dắt xe cho đến khi vào sân đặt sách xuống ghế.", [], "unverified"),
    ("Lặng. " * 1700, [], "too_long"),
])
def test_reason_tracks_the_same_guard_that_blocks_the_turn(turn, extra, reason):
    from types import SimpleNamespace

    from app.api.schemas.projects import AuthorContext
    from app.application.story_turns import story_sections_with_reason
    from test_performed_action_order import Section

    context = AuthorContext(idea=IDEA, constraints=[RULE, *extra], clarifications=[], pending_questions=[])
    plan = SimpleNamespace(middle=SimpleNamespace(escalation=CHOICE, turning_point=turn),
                           ending=SimpleNamespace(resolution=PLACED, final_image=CUE))
    sections = [Section("Beginning", OPENING), Section("Middle"), Section("Ending", PLACED + " " + CUE),
                Section("Production Notes")]
    result, diagnostic = story_sections_with_reason(sections, plan, context, {}, SimpleNamespace(target=120))
    assert diagnostic == reason
    assert PENDING in result[1].content
