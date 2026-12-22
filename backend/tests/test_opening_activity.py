"""The first actor's ongoing work must survive the plan and outline handoff."""
import json
import unicodedata
from uuid import uuid4

import pytest

from app.api.routes import projects
from app.application.outline_cuts import authored_plan_sections, outline_cut_problem, scene_requirements
from test_family_story_turns import REPLY, instrument, parts
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_scene_outline import scene as editable, update
from test_scene_suggestions import SceneProvider, StructuredResult
from test_staging_scene_evidence import scene, source


START = "Lan làm việc ở bàn ngoài hiên."
CUT = "Ông Hải đặt thư xuống bàn."
END = "Lan mở thư. Tờ giấy bung ra."
RULES = ["Đúng hai cảnh.", "Cảnh một kết khi ông Hải đặt thư xuống bàn.",
         "Cảnh hai, Lan mở thư. Cắt khi tờ giấy bung ra."]


def context(line=START, *rules):
    return source("Phim ngắn 2–3 phút. " + line + " Ông Hải đến đưa thư.", *RULES, *rules)


@pytest.mark.parametrize("first,expected", [
    ("Lan, 31 tuổi, làm việc ở bàn ngoài hiên.", START),
    (unicodedata.normalize("NFD", "Lan đang vá áo ở bàn ngoài hiên."), "Lan đang vá áo ở bàn ngoài hiên."),
    ("Bà Yến đang đọc báo bên cửa.", "Bà Yến đang đọc báo bên cửa."),
])
def test_explicit_setup_is_source_for_first_scene_only(first, expected):
    ctx = context(first)
    assert scene_requirements(ctx)["1"][0] == expected
    plan = authored_plan_sections(ctx)
    assert plan["Beginning"].startswith(expected) and plan["Beginning"].count(expected) == 1
    assert expected not in plan["Middle"] + plan["Ending"]


@pytest.mark.parametrize("line", [
    "Lan chưa làm việc ở hiên.", "Lan muốn làm việc ở hiên.", "Lan đang định vá áo ở hiên.",
    "Lan đang kể chuyện về hôm qua ở hiên.", "Lan làm việc ở hiên vào ngày mai.",
    "Ông Hải nhớ Lan làm việc ở hiên.", "Ông Hải nói “Lan làm việc ở hiên.”",
    "Nếu Lan làm việc ở hiên.", "Lan làm việc ở hiên hay ở bếp?",
    "Lan đang vá áo ở hiên rồi xếp áo.", "Lan và An đang vá áo ở hiên.",
])
def test_no_new_lock_on_past_future_dialogue_or_unclear_subject(line):
    assert scene_requirements(context(line))["1"] == [RULES[1]]


def test_do_not_override_author_or_leak_into_a_later_scene():
    for correction in ("Cảnh một chỉ có ông Hải.", "Lan không làm việc ở hiên nữa.",
                       "Cảnh hai, Lan mới làm việc ở bàn ngoài hiên."):
        assert START not in scene_requirements(context(START, correction))["1"]
    assert not outline_cut_problem(context(), [scene(CUT), scene(END)], target=2)


@pytest.mark.parametrize("opening,cast", [
    ("Máy tính của Lan nằm trên bàn.", "Lan, Ông Hải"),
    ("Lan chưa làm việc.", "Lan, Ông Hải"),
    ("Lan nói “Lan làm việc ở bàn ngoài hiên.”", "Lan, Ông Hải"),
    ("Ông Hải làm việc ở bàn ngoài hiên.", "Lan, Ông Hải"),
    ("Ông Hải đến. Lan làm việc ở bàn ngoài hiên.", "Lan, Ông Hải"),
    (START, "Ông Hải"),
])
def test_a_prop_or_late_mention_is_not_the_opening_activity(opening, cast):
    problem = outline_cut_problem(context(), [scene(opening + " " + CUT, cast), scene(END)])
    assert problem and "Cảnh 1" in problem and "làm việc" in problem


def test_generated_omission_is_restored_but_manual_scene_is_not_edited(project_client, monkeypatch):
    client, provider = project_client
    instrument(provider, monkeypatch, REPLY)
    p = start_project(client)
    url = f"/api/projects/{p['id']}"
    ctx = context("Lan, 31 tuổi, làm việc ở bàn ngoài hiên.")
    p = client.put(url, json={**payload(p), "idea": ctx.idea, "constraints": ctx.constraints,
                               "response_language": "vi"}).json()
    p = develop_project(client, p)
    assert parts(p)["Beginning"].startswith(START)
    outline = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()

    class Proposed(SceneProvider):
        def request_structured(self, request):
            self.requests.append(request)
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "fake")
            return StructuredResult(request.response_model(scenes=[
                {"title": "Lá thư", "action": CUT, "characters": "Lan, Ông Hải"},
                {"title": "Mở thư", "action": END, "characters": "Lan, Ông Hải"},
            ]), "fake")

    proposals = Proposed()
    monkeypatch.setattr(projects, "get_scene_provider", lambda: proposals)
    response = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list"})
    assert response.status_code == 200, response.text
    data = json.loads(proposals.requests[0].input_text)
    assert data["author_scene_requirements"]["1"][0] == START
    assert response.json()["scene_proposals"][-1]["scenes"][0]["action"] == START + " " + CUT
    manual = [{**editable("Thư"), "characters": "Lan, Ông Hải", "action": a} for a in (CUT, END)]
    p = client.put(url, json=update(client.get(url).json(), manual)).json()
    result = client.post(url + "/screenplay", json={"revision": p["revision"], "request_id": str(uuid4())})
    assert result.status_code == 422 and "làm việc" in result.json()["detail"]
    assert client.get(url).json()["scene_outline"]["scenes"][0]["action"] == CUT


def test_existing_performance_still_needs_the_original_stop():
    start = "Lan đang ngồi làm việc ở bàn ngoài hiên. "
    assert not outline_cut_problem(context(), [scene(start + CUT), scene(END)])
    assert outline_cut_problem(context(), [scene(start + CUT + " Lan đứng lên."), scene(END)])


@pytest.mark.parametrize("line", [
    "Hôm Qua Lan làm việc ở hiên.", "Lan làm việc ở đây từ năm trước.",
    "Lan làm việc bên mẹ mỗi tối.", "Lan đang viết đơn để xin nghỉ ở hiên.",
    "Lan đang vá áo ở hiên tới mai.", "Lan làm việc ở đây ngày trước.",
])
def test_no_routine_or_ambiguous_subject(line):
    assert scene_requirements(context(line))["1"] == [RULES[1]]


def test_conditional_or_denied_work_in_description_is_not_a_missing_activity():
    from app.application.opening_activity import opening_activity
    ctx = context()
    entry = opening_activity(ctx, scene_requirements(ctx))
    for text in ["Lan bước ra từ trong nhà. ", "Lan còn vắng mặt. ", "Lan không tới. ",
                 "Ông Hải làm việc ở hiên. ", "Lan vừa rời khỏi bàn. "]:
        candidate = scene(text + CUT)
        entry.establish(candidate)
        assert candidate.action == text + CUT


def test_preserve_existing_work_and_cut_whenever_possible():
    from app.application.opening_activity import opening_activity
    ctx = context()
    entry = opening_activity(ctx, scene_requirements(ctx))
    for action in [START + " " + CUT, "Lan đang làm việc tại bàn ngoài hiên. " + CUT]:
        proposal = scene(action)
        entry.establish(proposal)
        assert proposal.action == action
    too_long = scene("X" * 9995)
    entry.establish(too_long)
    assert len(too_long.action) == 9995
    for opening in ["Lan làm việc ở tầng hầm.", "Lan làm việc chưa xong thì mới đến hiên."]:
        assert outline_cut_problem(ctx, [scene(opening + " " + CUT), scene(END)])


def test_explicit_brief_edit_wins_over_inference():
    for text in ["Cảnh một mở đầu khi ông Hải đi vào.", "Lan cũng chưa có mặt ở đây.",
                 "Cảnh 1 bắt đầu bằng cảnh sân vắng."]:
        assert START not in scene_requirements(context(START, text))["1"]


@pytest.mark.parametrize("description", [
    "Lan làm việc xong.", "Lan làm việc hồi sáng.", "Lan làm việc không?",
    "Lan làm việc ở bàn ngoài hiên?", "Lan làm việc ở bàn ngoài hiên từ hôm qua rồi nghỉ.",
    "Lan làm việc ở bàn ngoài hiên hôm qua.", "Lan làm việc ở bàn ngoài hiên nhà hàng xóm.",
])
def test_first_clause_must_be_an_actual_ongoing_activity(description):
    assert outline_cut_problem(context(), [scene(description + " " + CUT), scene(END)])


def test_tomorrow_is_also_a_common_given_name():
    first = "Mai đang vá áo bên cửa."
    assert scene_requirements(context(first))["1"][0] == first


def test_direct_writer_and_preview_cannot_bypass_the_handoff():
    from app.application.screenplay_composition import SceneSourceConflict
    from app.application.screenplay_writing import validate_preview, write_scene
    from test_multiscene_writing import proposal
    from test_scene_development import Writer

    ctx = context()
    p = proposal(dict(title="Lá thư", idea=ctx.idea, language="vi", origin="ai_proposal",
                      constraints=[*ctx.constraints, "Không có lời thoại."],
                      scenes=[dict(title="Lá thư", characters="Lan, Ông Hải", action=CUT),
                              dict(title="Mở thư", characters="Lan, Ông Hải", action=END)]))
    writer = Writer([""])
    with pytest.raises(SceneSourceConflict, match="mở đầu"):
        write_scene(p, writer)
    assert not writer.calls
    p.source_screenplay.source_outline.scenes[0].action = START + " " + CUT
    good = write_scene(p, Writer(["Lan nhíu mày.", ""])).scene
    assert good.blocks[0].text == START and good.blocks[-1].text == CUT
    good.blocks[0].text = "Lan ở bên chiếc bàn."
    with pytest.raises(ValueError, match="mở đầu"):
        validate_preview(p, good)
