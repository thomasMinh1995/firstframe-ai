"""An action cut and a spoken cut can close two different scenes."""
import json
from uuid import uuid4

import pytest

from app.application.outline_cuts import authored_plan_sections
from test_draft_runs import drafting
from test_family_story_turns import parts
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_staging_scene_evidence import source

OPEN = "Lan thu xếp thùng giấy ở hiên nhà. Cô kéo hai lần, dây bị kẹt rồi tay cô dừng lại."
HELP = "Cha của Lan là ông Sơn nhìn thấy. Ông tháo nút rồi nới dây."
REPLY = "Lan giữ đầu dây cho cha."
QUOTE = "Con mang theo chứ?"
IDEA = f"{OPEN} {HELP} Cha hỏi Lan “{QUOTE}”. Cắt ngay sau câu hỏi."
RULES = ["Đúng hai cảnh. Cảnh một dừng khi Lan chịu dừng tay vì dây kẹt. Cảnh hai là cha giúp tháo nút.",
         f"Câu thoại cuối do cha nói nguyên văn “{QUOTE}”. Cắt ngay sau câu này, thùng vẫn ở trong hiên."]


@pytest.mark.parametrize("automatic", [False, True])
def test_manual_and_automatic_share_the_boundary(drafting, monkeypatch, automatic):
    client, providers = drafting
    provider, outline = providers[:2]
    original = provider.request_structured

    def respond(request):
        result = original(request)
        if request.stage == "planning":
            plan = result.output.story_plan
            plan.beginning.setup, plan.beginning.key_event = OPEN, HELP
            plan.middle.escalation, plan.middle.turning_point = "Cha tháo nút.", REPLY
            plan.ending.resolution, plan.ending.final_image = f"Lan hỏi “{QUOTE}”", "Ông Sơn lắc đầu."
        return result

    monkeypatch.setattr(provider, "request_structured", respond)
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    p = client.put(url, json={**payload(project), "idea": IDEA, "response_language": "vi",
                             "constraints": ["Phim ngắn 150 giây.", *RULES]}).json()
    if automatic:
        uid = str(uuid4())
        client.post(url + "/draft-runs", json={"revision": p["revision"], "request_id": uid})
        run = url + "/draft-runs/" + uid
        if client.get(run).json()["status"] == "needs_input":
            candidate = client.get(run + "/candidate").json()
            client.post(run + "/continue", json={"candidate_revision": candidate["revision"],
                                                 "answers": [""] * len(candidate["project"]["answers"])})
        p = client.get(run + "/candidate").json()["project"]
        assert json.loads(outline.requests[0].input_text)["story_plan"] == p["draft"]
    else:
        p = develop_project(client, p)
        p = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    s = parts(p)
    assert s["Beginning"] == OPEN
    assert s["Middle"] == f"{HELP} {REPLY}"
    assert s["Ending"] == f"Ông Sơn hỏi Lan “{QUOTE}”"
    assert p["scene_outline"]["source"]["draft"] == p["draft"]
    assert RULES[-1] in p["scene_outline"]["source"]["context"]["constraints"]
    assert OPEN in next(r.input_text for r in provider.requests if r.stage == "evaluation")


def test_ambiguous_scope_does_not_assign_a_section_per_scene():
    assert not authored_plan_sections(source(IDEA, RULES[-1]))
    assert not authored_plan_sections(source(IDEA, *RULES, "Cảnh một kết khi Lan nhấc thùng."))
    assert not authored_plan_sections(source(IDEA, *RULES, "Cha nói “Chờ nhé.” Cắt ngay sau câu này."))


@pytest.mark.parametrize("bad", ["Lan chưa dừng tay.", "Ông Sơn dừng tay.", "Lan dừng tay rồi ra ngoài.",
                                 "Lan dừng tay. Lan dừng tay."])
def test_unreliable_synopsis_never_displaces_the_explicit_cut(bad):
    fixed = authored_plan_sections(source(IDEA.replace(OPEN, bad), *RULES))
    assert "Lan chịu dừng tay" in fixed["Beginning"]
    assert bad not in fixed["Beginning"] and "cha giúp tháo nút" in fixed["Middle"]
    assert "Ending" not in fixed


@pytest.mark.parametrize("turn,extra", [
    ("Ông nhẹ nhàng tháo nút thắt rồi từ từ nới sợi dây.", ""),
    ("Cha tháo nút rồi nới dây. " + REPLY, " " + REPLY),
    ("Lan tháo rèm rồi nới áo.", " Lan tháo rèm rồi nới áo."),
    ("Lan tháo băng dính.", " Lan tháo băng dính."),
])
def test_the_planner_cannot_repeat_a_completed_action_or_reply_after_the_quote(turn, extra):
    from dataclasses import make_dataclass
    from types import SimpleNamespace

    from app.api.schemas.projects import AuthorContext
    from app.application.story_turns import story_sections

    card = make_dataclass("Card", ["title", "content"])
    sections = [card(s, "") for s in ("Beginning", "Middle", "Ending", "Production Notes")]
    ctx = AuthorContext(idea=IDEA, constraints=RULES, clarifications=[], pending_questions=[])
    state = "Thùng vẫn ở trong hiên."
    ending = SimpleNamespace(resolution=f"Ông tháo nút. {state} Ông Sơn hỏi Lan “{QUOTE}”", final_image=None)
    plan = SimpleNamespace(middle=SimpleNamespace(escalation="Cha tháo nút.", turning_point=turn), ending=ending)
    out = story_sections(sections, plan, ctx, authored_plan_sections(ctx), None)
    assert out[1].content == HELP + extra
    assert out[2].content == f"{state} Ông Sơn hỏi Lan “{QUOTE}”"
