"""A movement or invitation is valid only in its physical and conversational context."""
import json
from uuid import uuid4

import pytest

from app.api.routes import projects
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import outline_cut_problem
from test_projects import project_client  # noqa: F401
from test_scene_outline import scene as outline_row, update
from test_staging_scene_evidence import scene as row, source
from test_timed_outline_continuity import prepare
from test_timed_replies import between

FIRST = "Lan xếp hai hộp lên kệ."
RULE = "Cảnh hai, Lan chia hạt với hai hộp có sẵn."
MISMATCH = "Lan đổ hạt từ hộp to vào hai chiếc hộp còn trống."
VALID = "Lan đổ bớt hạt từ chiếc hộp to vào chiếc hộp trống."


@pytest.mark.parametrize("link", ["vào", "sang", "qua", "ra"])
@pytest.mark.parametrize("count,origin,dest", [
    ("hai hộp", "hộp to", "hai chiếc hộp nhỏ"),
    ("hai chiếc hộp", "chiếc hộp đầy", "2 hộp"),
    ("hai cái hộp", "một cái hộp", "hai cái hộp"),
    ("2 hộp", "hộp", "hai hộp"),
])
def test_all_containers_including_the_source_must_fit_the_authors_inventory(link, count, origin, dest):
    rule = f"Cảnh hai, Lan dùng {count} có sẵn."
    ctx = source("Lan san hạt.", rule)
    action = f"Lan san hạt từ {origin} {link} {dest}."
    scenes = [row(FIRST), row("Lan cúi xuống. " + action)]
    message = outline_cut_problem(ctx, scenes)
    assert message and "Cảnh 2, câu 2" in message and action in message and rule in message
    assert outline_cut_problem(ctx, scenes, target=2) == message
    assert not outline_cut_problem(ctx, scenes, target=1)


@pytest.mark.parametrize("rule,action", [
    (RULE, VALID),
    (RULE, "Lan đổ hạt từ túi vào hai chiếc hộp."),
    (RULE, "Lan đổ hạt từ hộp lớn vào hai chiếc túi."),
    (RULE, "Lan chia hạt vào hai chiếc hộp."),
    (RULE, "Lan đổ từ hộp lớn ra hai phần bằng nhau."),
    (RULE, "Lan múc hạt từ một hộp vào một hộp khác."),
    (RULE, "Lan không đổ hạt từ hộp vào hai hộp mới."),
    (RULE, "Lan muốn đổ hạt từ hộp vào hai chiếc hộp nhỏ."),
    (RULE, "Lan nói: Đổ hạt từ hộp to vào hai chiếc hộp nhỏ."),
    (RULE, "Lan nhìn từ hộp to qua hai chiếc hộp nhỏ."),
    ("Cảnh hai, Lan dùng ba hộp có sẵn.", MISMATCH),
    ("Cảnh hai, Lan không dùng hai chiếc hộp có sẵn.", MISMATCH),
    ("Cảnh hai, Lan có hai phần hạt.", MISMATCH),
])
def test_no_assumed_limit_or_transfer(rule, action):
    assert not outline_cut_problem(source("Lan san hạt.", rule), [row(FIRST), row(action)])


def test_repair_keeps_the_unaffected_scene_and_blocks_a_bad_saved_version(project_client, monkeypatch):  # noqa: F811
    client, _ = project_client
    url, p = prepare(client, "Phim 2 phút.", RULE, idea="Lan chia hạt.")
    o = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    calls = []

    class Model:
        metadata = ProviderMetadata("fake", "scene", {})

        def request_structured(self, request):
            assert request.stage == "scene_generation"
            data = json.loads(request.input_text)
            calls.append(data)
            retry = len(calls) == 2
            return StructuredResult(request.response_model(scenes=[
                dict(title="Hai hộp", characters="Lan", action="Lan ra về." if retry else FIRST,
                     transition="" if retry else "Bên kệ."),
                dict(title="Chia", characters="Lan", action=VALID if retry else MISMATCH),
            ]), "scene")

    monkeypatch.setattr(projects, "get_scene_provider", Model)
    response = client.post(url + "/scene-suggestions", json={
        "revision": o["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert response.status_code == 200, response.text
    assert len(calls) == 2
    assert calls[1]["preserve_scenes"] == [1] and MISMATCH in calls[1]["handoff_feedback"]
    proposal = response.json()["scene_proposals"][-1]
    assert [s["action"] for s in proposal["scenes"]] == [FIRST, VALID]
    assert proposal["transitions"][proposal["scenes"][0]["id"]] == "Bên kệ."
    saved = client.put(url, json=update(response.json(), [
        {**outline_row("Mở"), "characters": "Lan", "action": FIRST},
        {**outline_row("San"), "characters": "Lan", "action": MISMATCH},
    ]))
    assert saved.status_code == 200, saved.text
    result = client.post(url + "/screenplay", json={"revision": saved.json()["revision"], "request_id": str(uuid4())})
    assert result.status_code == 422 and MISMATCH in result.json()["detail"]
    kept = client.get(url).json()
    assert kept["scene_outline"] == saved.json()["scene_outline"]
    assert not kept.get("screenplay")


@pytest.mark.parametrize("request_line", [
    "Mẹ vào đây ngồi cùng con.", "Mẹ sang đây ngồi cho mát.", "Mẹ lại đây ngồi nhé.",
    "Mẹ đến đây ngồi cạnh con.", "Mẹ cứ vào ngồi đi.", "Mẹ qua đây ngồi được không?",
])
@pytest.mark.parametrize("action", ["Bà Tâm nhìn khung.", "Lan ngồi xuống.", "Bà Tâm thấy Lan ngồi."])
def test_no_belated_offer_or_reply_after_the_person_sits(request_line, action):
    assert not between("Bà Tâm ngồi gần Lan.", action, [("Lan", request_line), ("Bà Tâm", "Ừ.")])


@pytest.mark.parametrize("action,line", [
    ("Bà Tâm ngồi cạnh Lan.", "Mẹ vào đây ngồi với con."),
    ("Bà Tâm bước vào rồi ngồi cạnh Lan.", "Mẹ vào đây ngồi nhé."),
    ("Bà Tâm bước tới và ngồi xuống.", "Mẹ lại đây ngồi đi."),
    ("Bà Tâm nhìn khung.", "Mẹ ngồi có thoải mái không?"),
    ("Bà Tâm nhìn khung.", "Mẹ vào đây từ lúc nào?"),
])
def test_keep_the_invitation_before_the_correct_action_and_keep_real_questions(action, line):
    assert between("Lan nhìn mẹ.", action, [("Lan", line)]) == [("Lan", line)]
