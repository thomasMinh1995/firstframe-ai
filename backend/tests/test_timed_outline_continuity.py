"""Timed drafts should expand the work with the supplied people and objects."""
import json
from uuid import uuid4

import pytest

from app.api.routes import projects
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import outline_cut_problem
from test_draft_runs import drafting  # noqa: F401
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_scene_development import BEFORE, END, basket, develop
from test_scene_dialogue_timing import deliver, scene
from test_scene_outline import scene as outline_row, update
from test_staging_scene_evidence import scene as row, source


def prepare(client, *constraints, idea="Lan cùng mẹ san nước ra hai ca."):
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    result = client.put(url, json={**payload(project), "response_language": "vi", "idea": idea,
                                   "constraints": ["Đúng hai cảnh.", *constraints]})
    assert result.status_code == 200, result.text
    return url, develop_project(client, result.json())


@pytest.mark.parametrize("duration,seconds", [
    ("2 phút", 120), ("127 giây", 127), ("2–3 phút", 150), ("3 phút", 180), ("", None),
])
@pytest.mark.parametrize("in_idea", [True, False])
def test_automatic_scene_request_respects_budget_and_count(drafting, duration, seconds, in_idea):  # noqa: F811
    client, providers = drafting
    description = f"Phim ngắn {duration}." if duration else "Phim ngắn."
    idea = "Lan cùng mẹ san nước ra hai ca."
    url, p = (prepare(client, idea=description + " " + idea) if in_idea else prepare(client, description))
    result = client.post(url + "/draft-runs", json={"revision": p["revision"], "request_id": str(uuid4())})
    assert result.status_code == 200
    request = providers[1].requests[0]
    data = json.loads(request.input_text)
    assert data["scene_count"] == {"minimum": 2, "maximum": 2}
    assert "minimum of two" in data["author_request"]
    if seconds is None:
        assert "target_film_seconds" not in data and "concise" in data["author_request"]
        return
    assert data["target_film_seconds"] == sum(data["target_scene_seconds"]) == seconds
    assert "concise" not in data["author_request"].lower()
    assert "target_film_seconds" in data["author_request"] and "scene_pacing" in data["author_request"]
    assert "suggested_beats" in request.instructions
    assert "full name" not in request.instructions.lower()


@pytest.mark.parametrize("lead", [
    "Lan xoa vành ly.", "Lan nhìn quai cốc.", "Lan siết quai túi.", "Lan miết mép giấy.",
    "Lan day nhẹ nắp hộp.", "Lan miết mép túi.", "Lan xoa miệng ca.", "Lan miết vành chiếc đĩa.",
    "Lan xoa ly.", "Lan miết thìa.", "Lan bấu chặt khăn.", "Lan siết lấy chai.",
    "Lan chờ đợi điều gì.", "Lan chờ điều gì đó.", "Lan nhìn đâu đó.", "Lan nhìn vào khoảng không vô định.",
    "Lan nhìn một thứ gì đó.", "Lan chờ đợi.", "Lan mím.", "Lan ngước nhìn.", "Lan nghiêng.",
    "Nguyễn Thị Lan nhìn khung đan.", "Lan nhìn ông Đức.", "Lan miết vành ly rồi buông tay.",
])
def test_vague_or_unseen_detail_does_not_displace_a_filmable_response(lead):
    blocks, _ = develop(basket(), [lead + " " + BEFORE[0], *BEFORE[1:]])
    assert blocks == [a + " " + b for a, b in zip(BEFORE, END, strict=True)]


@pytest.mark.parametrize("detail", [
    "Lan xoa vành tai.", "Lan day nhẹ thái dương.", "Lan miết mép nan.", "Lan xoa đầu ngón tay.",
    "Lan xoa vệt đỏ trên cổ tay.", "Lan siết chặt nan.", "Lan miết chiếc nan.", "Lan nhìn khe hở giữa hai nan.",
    "Lan ngước nhìn bà Tâm.", "Lan lắng nghe.", "Lan hơi nghiêng đầu.", "Lan nhìn mẹ.",
])
def test_keep_named_people_existing_props_and_readable_posture(detail):
    blocks, _, _ = deliver(scene(), [], [BEFORE[0], detail, *BEFORE[2:]])
    assert blocks[1].text == detail + " " + END[1]
    assert blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("lead", [
    "Lan miết miệng ly.", "Lan xoa vành chiếc ly.", "Lan siết chặt ly.", "Lan xoa chiếc ly.",
    "Lan nhìn vành ly.", "Lan miết vành ly.", "Lan siết chặt chiếc ly.",
])
def test_a_prop_becomes_available_when_its_name_is_established(lead):
    p = basket()
    events = p.source_screenplay.source_outline.scenes[1]
    events.action = "Bà Tâm cầm chiếc ly tới gần Lan. " + events.action
    texts, _ = develop(p, ["", lead, *BEFORE[1:]])
    assert texts[1] == lead + " " + END[0]
    assert texts[-1].endswith(END[-1])


def test_writer_uses_the_supplied_identity_only_and_no_filler_to_meet_a_time_target():
    blocks, data, request = deliver(scene(), [], ["", "Lan nhìn bà Tâm.", *BEFORE[2:]])
    assert "Gọi tên đầy đủ" not in request.instructions
    assert "nguyên văn" in request.instructions and "before_cast" in request.instructions
    assert "reaction_slots" in request.instructions and "responder" in request.instructions
    assert data["approved_beats"][0]["before_cast"] == ["Lan"]
    assert blocks[0].text == END[0]
    assert blocks[1].text.startswith("Lan nhìn bà Tâm.")


OPENING = "Lan đẩy ca nước về phía mẹ."
BAD = "Mẹ rót nước từ ca lớn sang hai ca nhỏ."
GOOD = "Mẹ rót bớt nước từ ca lớn sang ca trống."
FINISH = "Mẹ buông tay."
LIMIT = "Cảnh hai, mẹ san nước bằng hai ca có sẵn."


@pytest.mark.parametrize("verb", ["rót", "đổ", "chia", "san", "múc", "chuyển"])
@pytest.mark.parametrize("amount,unit,total", [("hai", "ca", "hai"), ("2", "chai", "2"),
                                             ("ba", "hộp", "ba"), ("4", "ly", "hai")])
def test_source_container_is_one_of_the_explicit_total(verb, amount, unit, total):
    ctx = source("Mẹ con san nước.", f"Cảnh hai, mẹ san nước bằng {total} {unit} có sẵn.")
    transfer = f"Mẹ {verb} nước từ một {unit} to sang {amount} {unit} nhỏ."
    rows = [row(OPENING), row(f"Mẹ gật đầu. {transfer} {FINISH}")]
    problem = outline_cut_problem(ctx, rows)
    assert problem and "Cảnh 2, câu 2" in problem and transfer in problem
    assert not outline_cut_problem(ctx, rows, target=1)
    assert outline_cut_problem(ctx, rows, target=2) == problem


@pytest.mark.parametrize("limit,action", [
    (LIMIT, GOOD), (LIMIT, "Mẹ chia nước vào hai ca."), (LIMIT, "Mẹ rót nước từ can sang hai ca."),
    (LIMIT, "Mẹ dùng hai ca đong nước."), (LIMIT, "Mẹ rót nước từ ca to sang một ca nhỏ."),
    (LIMIT, "Mẹ chưa rót nước từ ca lớn sang hai ca nhỏ."),
    (LIMIT, "Mẹ định rót nước từ ca lớn sang hai ca nhỏ."),
    (LIMIT, "Mẹ nói: Rót nước từ ca lớn sang hai ca nhỏ."),
    (LIMIT, "Mẹ rót nước từ ca này sang ca kia hai lần."),
    ("Cảnh hai, mẹ san nước bằng ba ca có sẵn.", BAD),
    ("Cảnh hai, mẹ rót thành hai phần.", BAD),
    ("Cảnh hai, mẹ chọn hai ca từ một bộ sáu ca.", BAD),
    ("Cảnh một, mẹ san nước bằng hai ca có sẵn.", BAD),
    ("Cảnh hai, mẹ lấy thêm hai ca có sẵn.", BAD),
    ("Cảnh hai, mẹ không dùng hai ca có sẵn.", BAD),
    ("Cảnh hai, Lan cầm hai chiếc ca.", BAD),
    (LIMIT, "Mẹ không rót nước từ ca lớn sang hai ca nhỏ."),
    (LIMIT, "Lan hỏi mẹ có rót nước từ ca lớn sang hai ca nhỏ không."),
    (LIMIT, "Mẹ cầm vòi nước. Mẹ nhìn từ ca lớn sang hai ca nhỏ."),
    (LIMIT, "Mẹ nhìn từ ca này sang hai ca khác."),
    (LIMIT, "Mẹ rót nước từ ca thứ nhất sang ca thứ hai."),
    (LIMIT, "Mẹ rót nước từ ca lớn sang hai chai nhỏ."),
])
def test_do_not_infer_inventory_from_portions_or_a_different_source(limit, action):
    ctx = source("Lan tới gần.", limit)
    assert not outline_cut_problem(ctx, [row(OPENING), row(action)])


@pytest.mark.parametrize("mode", ["good", "repair", "still_bad"])
def test_wrong_total_retries_only_that_scene_before_writer(project_client, monkeypatch, mode):  # noqa: F811
    client, _ = project_client
    url, p = prepare(client, "Phim 127 giây.", LIMIT)
    o = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    calls = []

    class Provider:
        metadata = ProviderMetadata("fake", "scene", {})

        def request_structured(self, request):
            assert request.stage == "scene_generation"
            data = json.loads(request.input_text)
            calls.append((data, request.instructions))
            retry = "handoff_feedback" in data
            correct = mode == "good" or mode == "repair" and retry
            return StructuredResult(request.response_model(scenes=[
                dict(title="Nước", characters="Lan", action="Lan ra về." if retry else OPENING,
                     transition="" if retry else "Cùng một mâm."),
                dict(title="San nước", characters="Lan, Mẹ", action=GOOD if correct else BAD),
            ]), "scene")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    r = client.post(url + "/scene-suggestions", json={
        "revision": o["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert len(calls) == (1 if mode == "good" else 2)
    if mode != "good":
        data, instructions = calls[1]
        assert BAD in data["handoff_feedback"] and data["preserve_scenes"] == [1]
        assert "Use full cast names" not in instructions
        for field in ("author_intent", "author_scene_requirements", "scene_pacing", "target_scene_seconds"):
            assert data[field] == calls[0][0][field]
    if mode == "still_bad":
        assert r.status_code == 422
    else:
        assert r.status_code == 200, r.text
        proposal = r.json()["scene_proposals"][-1]
        assert proposal["transitions"][proposal["scenes"][0]["id"]] == "Cùng một mâm."
        assert proposal["scenes"][0]["action"] == OPENING and proposal["scenes"][1]["action"] == GOOD
    assert not client.get(url).json().get("screenplay")


def test_saved_scene_with_a_third_container_cannot_open_writer(project_client):  # noqa: F811
    client, _ = project_client
    url, p = prepare(client, "Phim 2 phút.", LIMIT)
    o = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    saved = client.put(url, json=update(o, [
        {**outline_row("Chờ"), "characters": "Lan", "action": OPENING},
        {**outline_row("Rót"), "characters": "Lan, Mẹ", "action": BAD},
    ])).json()
    result = client.post(url + "/screenplay", json={"revision": saved["revision"], "request_id": str(uuid4())})
    assert result.status_code == 422 and BAD in result.json()["detail"]
    kept = client.get(url).json()
    assert kept["scene_outline"] == saved["scene_outline"]
    assert not kept.get("screenplay")
