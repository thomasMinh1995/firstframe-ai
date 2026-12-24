"""An introductory movement is allowed only with the same actor, prop and terminal state."""
import json
import unicodedata

import pytest

from app.api.routes import projects
from test_projects import project_client  # noqa: F401
from test_scene_suggestions import SceneProvider, StructuredResult, suggest
from test_timed_outline_continuity import prepare
from app.application.outline_cuts import action_cut_problems, contact_placement, outline_cut_problem
from app.application.scene_suggestions import repair_action_cuts
from test_performed_action_handoff import CUT, FINAL, HERE, PAIR, TRIAL, WHO
from test_staging_scene_evidence import scene, source

PUT = "đặt máy đã mở trình ghi âm xuống bàn, chưa bắt đầu thu"
STOP = "Lan " + PUT
BEND = "Lan cúi người xuống và " + PUT
LOCK = {"1": [STOP]}
IDEA = source("Lan chuẩn bị một món quà.", "Cảnh một kết khi " + STOP + ".")


@pytest.mark.parametrize("form", ["NFC", "NFD"])
@pytest.mark.parametrize("prefix", ["Lan cúi người xuống và ", "Lan khẽ cúi xuống rồi ", "Lan cúi người rồi "])
def test_a_preparatory_gesture_needs_no_rewrite_or_second_placement(prefix, form):
    line = unicodedata.normalize(form, prefix + PUT + ".")
    rows = [scene(line)]
    assert not outline_cut_problem(IDEA, rows)
    for target in (None, 1):
        repair_action_cuts(rows, {}, LOCK, IDEA, {"author_cut_instructions": {}},
                           None, reserved_dialogue=False, target=target)
        assert rows[0].action == line


@pytest.mark.parametrize("line", [
    BEND + " rồi ngồi xuống.", BEND + ". Ông Hải gật đầu.", "Lan chưa cúi người và " + PUT,
    "Lan cúi người và định " + PUT, "Ông Hải cúi người và " + PUT, "Cô cúi người và " + PUT,
    "Lan cúi người rồi ông Hải " + PUT, BEND.replace("xuống bàn", "xuống ghế"),
    BEND.replace("chưa bắt đầu thu", "bắt đầu thu"), BEND.split(",")[0],
    BEND + ". " + STOP, STOP + ". " + BEND, BEND + ". " + BEND,
])
def test_still_require_one_exact_action_and_state_as_the_ending(line):
    assert action_cut_problems([scene(line)], LOCK, None)


def test_the_placement_cannot_be_repeated_in_another_scene_or_invent_the_subject():
    assert action_cut_problems([scene(STOP), scene(BEND)], LOCK, 1)
    assert action_cut_problems([scene(BEND, "Ông Hải")], LOCK, 1)

BLOCK = "Cành cây chắn tầm nhìn."


@pytest.mark.parametrize("move", [
    "Bà Ngọc nhấc hộp và dịch nó.", "Bà nhấc hộp lên và dịch nó sang phải.",
    "Bà Ngọc nhấc chiếc hộp lên và dịch nó qua lại.", "Bà nâng hộp rồi khẽ dời nó sang bên.",
    "Bà Ngọc nhấc hộp lên rồi di chuyển nó qua phải.",
])
def test_lift_and_move_precede_obstruction(move):
    ctx = source(TRIAL, CUT)
    assert not outline_cut_problem(ctx, [scene(f"{HERE} {move} {BLOCK} {FINAL}", WHO)])
    assert outline_cut_problem(ctx, [scene(f"{HERE} {BLOCK} {move} {FINAL}", WHO)])


@pytest.mark.parametrize("move", [
    "Bà Ngọc nhấc chiếc hộp lên.", "Bà Ngọc nhấc đèn lên và dịch nó qua lại.",
    "Bà Hảo nhấc hộp lên và dịch nó.", "Bà Ngọc nhấc hộp và dịch nóc thùng.",
    "Thảo nhấc hộp lên và dịch nó qua lại.", "Bà Ngọc chỉ định nhấc hộp rồi dịch nó.",
    "Bà Ngọc nhấc hộp rồi chờ Thảo dịch nó.", "Bà Ngọc nhấc hộp rồi chưa dịch nó.",
    "Bà Ngọc nhấc hộp và đèn rồi dịch nó.", "Bà Ngọc nhấc hộp lên và dịch đèn.",
    "Bà Ngọc nhấc hộp lên và Thảo dịch nó.", "Bà Ngọc nhấc hộp rồi nhìn Thảo. Bà dịch nó.",
])
def test_no_movement_by_guessing_a_pronoun(move):
    assert outline_cut_problem(source(TRIAL, CUT), [scene(f"{HERE} {move} {BLOCK} {FINAL}", WHO)])


@pytest.mark.parametrize("where", ["vùng có nắng trên mặt kệ", "chỗ có nắng trên kệ", "phía sáng trên mặt kệ"])
@pytest.mark.parametrize("retry", [False, True])
def test_area_before_surface_still_needs_one_contact_at_the_cut(project_client, monkeypatch, where, retry):
    client, _ = project_client
    end = "Cái cốc vừa chạm mặt kệ phía sáng."
    url, p = prepare(client, CUT, PAIR, "Cắt lúc " + end, idea=TRIAL)
    outline = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    start = f"{HERE} Bà dịch hộp. {BLOCK} {FINAL}"
    move = "Thảo dời đèn khỏi kệ rồi đẩy khay sang trái."
    put = f"Bà Ngọc nhấc cốc. Bà Ngọc đặt cốc lên {where}. {end}"

    class Provider(SceneProvider):
        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "test")
            opening = "Bà Ngọc rời đi." if self.requests else start
            second = move.replace("khỏi", "tới") if retry and not self.requests else move
            self.requests.append(request)
            return StructuredResult(request.response_model(scenes=[
                dict(title="Kệ", characters=WHO, action=a) for a in [opening, second + " " + put]]), "test")

    provider = Provider()
    monkeypatch.setattr(projects, "get_scene_provider", lambda: provider)
    response, _ = suggest(client, outline)
    assert response.status_code == 200 and len(provider.requests) == 1 + retry, response.text
    if retry:
        feedback = json.loads(provider.requests[1].input_text)
        assert feedback.get("preserve_scenes") == [1] and "Cảnh 2" in feedback["handoff_feedback"]
    assert contact_placement(put, end[:-1])
    rows = response.json()["scene_proposals"][-1]["scenes"]
    assert [s["action"] for s in rows] == [start, f"{move} Bà Ngọc nhấc cốc. Bà Ngọc đưa cốc về phía {where}. {end}"]


@pytest.mark.parametrize("line", [
    "Lan đặt cốc lên vùng có nắng trên mặt ghế.", "Lan đặt đèn lên vùng có nắng trên mặt kệ.",
    "Lan định đặt cốc lên vùng có nắng trên kệ.", "Lan đặt cốc lên phía trái trên mặt kệ.",
    "Lan đưa cốc về phía sáng trên mặt kệ.", "Lan đặt cốc lên vùng có nắng trên mặt kệ cạnh bàn.",
])
def test_no_early_contact_for_a_different_surface_area_or_object(line):
    assert not contact_placement(line, "cái cốc vừa chạm mặt kệ phía sáng")


@pytest.mark.parametrize("action", ["Bà Ngọc dịch chiếc hộp", "Bà Ngọc di chuyển hộp sang phải"])
def test_movement_before_the_stop_in_one_sentence(action):
    row = scene(f"{HERE} {action} rồi {FINAL.lower()}", WHO)
    assert not outline_cut_problem(source(HERE, CUT), [row])
    assert outline_cut_problem(source(TRIAL, CUT), [row])
    row.action = f"{HERE} {BLOCK} {action} rồi {FINAL.lower()}"
    assert "trước trở ngại" in (outline_cut_problem(source(TRIAL, CUT), [row]) or "")


@pytest.mark.parametrize("start", ["Thảo dịch hộp", "Bà Ngọc định dịch hộp", "Bà Ngọc dịch nắp hộp",
                                   "Bà Ngọc dừng dịch hộp", "Bà Ngọc nói: “Bà Ngọc dịch hộp”"])
def test_same_sentence_still_needs_performed_movement(start):
    assert outline_cut_problem(source(HERE, CUT), [scene(f"{HERE} {start} rồi {FINAL.lower()}", WHO)])
