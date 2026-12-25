"""A numbered source can be clear even with no cut or location lock."""
import json
from types import SimpleNamespace

import pytest
from test_author_action_sequence import brief
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_scene_outline import scene, update
from test_screenplay_writing import WritingProvider
from test_screenplays import start
from test_writer_action_sequence import offer, output
from app.api.routes import screenplays as routes
from app.application.outline_cuts import cut_instructions, outline_cut_problem, scene_requirements

FIRST = "Cảnh một. Cúc đếm tiền ở quầy."
SECOND = "Cảnh hai. Dung gấp báo rồi gài vào giỏ."
SOURCE = {"1": [FIRST], "2": [SECOND]}


def prepare(client):
    initial = start_project(client)
    url = f"/api/projects/{initial['id']}"
    p = client.put(url, json={**payload(initial), "idea": "Hai chị em cùng về nhà.",
        "constraints": ["Đúng hai cảnh.", FIRST, SECOND]}).json()
    return url, develop_project(client, p)


def test_planner_keeps_numbered_actions_without_production_or_cut_note(project_client):
    client, provider = project_client
    _, p = prepare(client)
    assert p["plan_generations"][-1].get("evidence_warning") == "writing_evidence_uncertain"
    plan, = [r for r in provider.requests if r.stage == "planning"]
    assert "Author scene requirements (JSON data)" in plan.input_text
    mapped = json.loads(plan.input_text.split("Author scene requirements (JSON data):\n")[1].split("\n\n")[0])
    assert mapped["author_scene_requirements"] == SOURCE
    assert not mapped["actions"]
    assert FIRST not in plan.instructions


@pytest.mark.parametrize("number", [1, 2])
def test_writer_gets_only_this_numbered_requirement_with_approved_scene(project_client, monkeypatch, number):
    client, _ = project_client
    url, p = prepare(client)
    shell = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    items = [{**scene("Quầy"), "characters": "Cúc", "action": "Cúc đếm tiền ở quầy."},
             {**scene("Sân"), "characters": "Dung", "action": "Dung gấp báo rồi gài vào giỏ."}]
    saved = client.put(url, json=update(shell, items)).json()
    p = start(client, saved).json()
    engine = WritingProvider()
    engine.output = output([items[number-1]["action"]])
    monkeypatch.setattr(routes, "get_screenplay_provider", lambda: engine)
    result = offer(client, p, number)
    assert result.status_code == 200, result.text[:160]
    request, = engine.requests
    data = json.loads(request.input_text)
    assert data.get("author_scene_requirements") == SOURCE[str(number)]
    assert data["source_scene"]["action"] == items[number-1]["action"]
    assert client.get(url).json()["screenplay"] == p["screenplay"]


def test_optional_questions_and_quoted_headings_do_not_create_mandatory_actions():
    line = 'Cảnh 1. Chi hỏi “Đi nhé? Cảnh hai thế nào?”.'
    answer = "Cảnh 2. Yến vặn nắp trong khi ông giữ can."
    c = brief(line + " Có thể Chi đi ra.", "Đúng hai cảnh.", [("Ai giúp?", answer)])
    assert scene_requirements(c) == {"1": [line], "2": [answer]}
    for undecided in ["Cảnh một mình Chi.", "Cảnh 1. Giả sử Chi đi?", "Cảnh 1. Liệu Chi ở lại?",
                      "Cảnh 0. Dì bê nước.", "Cảnh " + "9"*5000 + ". Dì bê nước."]:
        assert not scene_requirements(brief(undecided, "Đúng hai cảnh."))


def test_earlier_open_state_does_not_turn_into_positive_action():
    lines = ["Cảnh 1. Chi chưa chọn ở hay đi.", "Cảnh 2. Dì không được mở giỏ."]
    assert scene_requirements(brief(" ".join(lines), "Đúng hai cảnh.")) == {"1": lines[:1], "2": lines[1:]}


@pytest.mark.parametrize("valid", [False, True])
def test_numbered_order_rechecked_before_writer_after_approval(project_client, monkeypatch, valid):
    client, _ = project_client
    initial = start_project(client)
    url = f"/api/projects/{initial['id']}"
    lines = ["Cảnh một. Lan nhìn ra sân.", "Cảnh hai. An bước vào, mở hộp rồi ngồi xuống."]
    data = {**payload(initial), "idea": "Hai chị em về nhà.", "constraints": ["Đúng hai cảnh.", *lines]}
    p = develop_project(client, client.put(url, json=data).json())
    shell = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    items = [{**scene("Hiên"), "characters": "Lan", "action": "Lan nhìn ra sân."},
             {**scene("Sân"), "characters": "An", "action": "An bước vào. An mở hộp. An ngồi xuống."}]
    saved = client.put(url, json=update(shell, items)).json()
    p = start(client, saved).json()
    provider = WritingProvider()
    provider.output = output(["An bước vào.", "An khui chiếc hộp." if valid else "An nhặt nắp.", "An ngồi xuống."])
    monkeypatch.setattr(routes, "get_screenplay_provider", lambda: provider)
    result = offer(client, p, 2)
    assert result.status_code == (200 if valid else 502), result.text[:150]
    assert client.get(url).json()["screenplay"] == p["screenplay"]


@pytest.mark.parametrize("change", ["Lan mở hộp.", "An mở cửa."])
def test_contradictory_numbered_plan_never_becomes_saved_author_work(project_client, monkeypatch, change):
    client, provider = project_client
    initial = start_project(client)
    url = f"/api/projects/{initial['id']}"
    lines = ["Cảnh một. An mở hộp.", "Cảnh hai. Lan về."]
    data = {**payload(initial), "idea": "Hai chị em về nhà.", "constraints": ["Đúng hai cảnh.", *lines]}
    p = develop_project(client, client.put(url, json=data).json())
    original = provider.request_structured
    provider.requests.clear()

    def wrong(request):
        response = original(request)
        if request.stage == "planning":
            response.output.story_plan.middle.escalation = "Cảnh một. " + change
        return response

    monkeypatch.setattr(provider, "request_structured", wrong)
    result = client.post(url + "/plan", json={"revision": p["revision"]})
    assert result.status_code == 502
    assert [r.stage for r in provider.requests] == ["planning"]
    assert client.get(url).json() == p


def test_optional_or_quoted_scene_numbers_cannot_add_a_cut():
    for line in ['Chi đọc “Im đi. Cảnh hai cắt khi Hạnh đi.”', "Cảnh 2 có thể cắt khi Hạnh đi."]:
        assert cut_instructions(brief(line, "Đúng hai cảnh.")) == {}


def test_fixed_story_sections_do_not_erase_scene_identity(project_client):
    from test_outline_cut_handoff import brief as fixed_brief
    from app.application.outline_cuts import authored_plan_sections
    from app.api.schemas.projects import AuthorContext

    client, provider = project_client
    _, p = fixed_brief(client)
    ctx = AuthorContext.model_validate(p["author_context"])
    assert authored_plan_sections(ctx)
    plan, = [r for r in provider.requests if r.stage == "planning"]
    assert "Author scene requirements (JSON data)" in plan.input_text
    data = json.loads(plan.input_text.split("Author scene requirements (JSON data):\n")[1].split("\n\n")[0])
    assert data["author_scene_requirements"] == scene_requirements(ctx)
    assert "Mai con đi à?" in str(data["author_scene_requirements"]["2"])


@pytest.mark.parametrize("option", ["có thể ngồi hoặc đứng", "nếu muốn thì ngồi"])
def test_comma_boundary_and_optional_suffix_agree_with_passage_offsets(option):
    from app.application.author_evidence import from_context

    text = f"Cảnh 1. Dì lấy thư, cảnh 2. Lam phải mở hộp, {option}."
    ctx = brief(text, "Đúng hai cảnh.")
    assert scene_requirements(ctx) == {"1": ["Cảnh 1. Dì lấy thư"], "2": ["cảnh 2. Lam phải mở hộp"]}
    assert [(p.scene, p.original(text)) for p in from_context(ctx) if p.source_ref == "idea" and not p.uncertain] == [
        (1, "Dì lấy thư"), (2, "Lam phải mở hộp")]


@pytest.mark.parametrize("text", [
    "Ví dụ, cảnh 2 dừng khi Hạnh đi.",
    "Chi đọc “Im đi. Cảnh hai chỉ có Nam. Nhìn kìa.”",
    "Dì nói “Xong. Cảnh hai dừng khi An buông tay.”",
    "Chi đọc ‘Im đi. Cảnh hai chỉ có Nam. Nhìn kìa.’",
])
def test_examples_do_not_become_restrictions_at_handoff(text):
    ctx = brief(text, "Đúng hai cảnh.")
    rows = [SimpleNamespace(**scene(), characters="Dì, Chi", location="Vườn") for _ in range(2)]
    assert not cut_instructions(ctx)
    assert not outline_cut_problem(ctx, rows)


def test_repeated_author_action_allows_neutral_transition_only():
    actions = ["Lan mở hộp.", "An bước vào, mở hộp rồi ngồi xuống."]
    ctx = brief("Cảnh 1. " + actions[0] + " Cảnh 2. " + actions[1], "Đúng hai cảnh.")
    rows = [SimpleNamespace(action=x, id=str(n), location="Sân", characters="Lan, An") for n, x in enumerate(actions)]
    assert not outline_cut_problem(ctx, rows, transitions={"0": "Lan nhìn ra cổng."})
    assert outline_cut_problem(ctx, rows, transitions={"0": "An mở hộp."})
    rows[0].action = "An mở hộp."
    assert outline_cut_problem(ctx, rows)
    rows[0].action = "Lan mở cửa rồi khui chiếc hộp."
    assert not outline_cut_problem(ctx, rows)
    rows[0].action = "Lan mở cửa. Lan nhặt chiếc hộp."
    assert outline_cut_problem(ctx, rows)


@pytest.mark.parametrize("line,expected", [
    ("An mở hộp.", 502), ("Lan mở cửa.", 502), ("Lan mở cửa. Lan mở chiếc hộp.", 200),
    ("An tự mở hộp.", 502), ("An mở hộp ra.", 502), ("Lan tự mở hộp ra.", 200),
])
def test_writer_distinguishes_explicit_action_in_each_scene(project_client, monkeypatch, line, expected):
    client, _ = project_client
    initial = start_project(client)
    url = f"/api/projects/{initial['id']}"
    lines = ["Cảnh 1. Lan mở hộp.", "Cảnh 2. An bước vào, mở hộp rồi ngồi xuống."]
    data = {**payload(initial), "idea": "Hai chị em về nhà.", "constraints": ["Đúng hai cảnh.", *lines]}
    p = develop_project(client, client.put(url, json=data).json())
    shell = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    actions = ["Lan mở hộp.", "An bước vào. An mở hộp. An ngồi xuống."]
    items = [{**scene("Sân"), "characters": "An, Lan", "action": a} for a in actions]
    saved = client.put(url, json=update(shell, items)).json()
    result = start(client, saved)
    assert result.status_code == 200, result.text[:150]
    provider = WritingProvider()
    provider.output = output([line])
    monkeypatch.setattr(routes, "get_screenplay_provider", lambda: provider)
    response = offer(client, result.json(), 1)
    assert response.status_code == expected, response.text[:150]
    assert client.get(url).json()["screenplay"] == result.json()["screenplay"]
    if expected == 200:
        from app.application.screenplay_writing import validate_preview
        from app.api.schemas.projects import ScreenplayProposal
        proposal = ScreenplayProposal.model_validate(response.json()["screenplay_proposals"][-1])
        proposal.source_screenplay.scenes[0].blocks = proposal.scene.model_copy(deep=True).blocks
        proposal.scope, proposal.block_ids = "blocks", [proposal.scene.blocks[0].id]
        proposal.scene.blocks[0].text = "An mở hộp."
        with pytest.raises(ValueError):
            validate_preview(proposal, proposal.scene)


@pytest.mark.parametrize("source,action,bad", [
    ("Bà Lan đưa thư cho An.", "An đưa thư cho bà Lan.", True),
    ("Bà Lan mở hộp.", "Lan mở hộp.", False),
    ("Bà mở hộp.", "Bà tự mở hộp.", False),
    ("Ông mở hộp.", "Ông không mở hộp.", True),
    ("Ông Hiếu đưa thư cho Hà.", "Hà trao thư cho ông Hiếu.", True),
    ("Mây đưa thư cho bố.", "Mây đưa thư cho ông Hân.", False),
    ("Mây đưa thư cho bà Nga.", "Mây đưa thư cho bà Hân.", True),
    ("An mở cửa.", "An mở hộp, rồi mở cửa.", False),
    ("Mây đưa thư cho mẹ.", "Mây đưa thư cho bà Hân đang đứng ở cổng.", False),
    ("Mây đưa thư cho mẹ.", "Mây đưa thư cho mẹ đang đứng ở cổng.", False),
    ("Mây đưa thư cho mẹ.", "Mây đưa thư cho bố đang đứng ở cổng.", True),
    ("Mây đưa thư cho Tuấn.", "Huy đưa thư cho bà Hân đang đứng ở cổng.", True),
    ("Mây mở cửa.", "Mây chưa mở cửa. Mây đợi Huy. Mây mở cửa.", False),
    ("Mây mở cửa.", "Mây mở cửa. Mây chưa mở cửa.", True),
    ("Mây mở cửa.", "Mây chưa mở cửa. Huy mở cửa.", True),
    ("Mây không được mở cửa.", "Mây chưa mở cửa. Mây mở cửa.", True),
])
def test_only_decisive_conflicts_block_the_numbered_action(source, action, bad):
    from app.application.outline_cuts import numbered_conflict

    assert bool(numbered_conflict({"1": ["Cảnh 1. " + source]}, 1, action)) is bad


@pytest.mark.parametrize("second,wrong", [("An đóng cửa.", True), ("Lan mở hộp.", False)])
def test_swapped_actions_or_an_explicit_repeat(second, wrong):
    from app.application.outline_cuts import numbered_conflict

    ctx = brief("Cảnh một. Lan mở hộp. Cảnh hai. " + second, "Đúng hai cảnh.")
    rows = [SimpleNamespace(action=s, characters="Lan, An", location="Hiên") for s in (second, "Lan mở hộp.")]
    for n, row in enumerate(rows, 1):
        assert bool(numbered_conflict(scene_requirements(ctx), n, row.action)) == wrong
        assert bool(outline_cut_problem(ctx, rows, target=n)) == wrong
    assert not outline_cut_problem(ctx, rows[::-1])
