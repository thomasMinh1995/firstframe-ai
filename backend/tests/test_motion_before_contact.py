"""Unrelated family stories for the plan → outline → Writer boundary."""
import json
from uuid import uuid4

import pytest
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_staging_scene_evidence import scene, source

from app.api.routes import projects
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import (
    authored_plan_sections, contact_placement, outline_cut_problem, repeats_cut, scene_requirements,
)
from app.application.scene_suggestions import repair_action_cuts


CUT = "Cảnh một kết khi ông Hải dừng dịch hộp và giữ tay trên dây."
EFFECT = "Cảnh hai, Lan dời đèn khỏi kệ rồi đẩy thùng về phía trái."
LAST = "Cắt lúc hộp vừa chạm mặt kệ phía trái."
NOTICE = "Lan thấy ba vẫn giữ tay trên dây"
TASK = ", dời đèn khỏi kệ rồi đẩy thùng sang trái."
OPENING = "Ông Hải dịch hộp. Ông Hải dừng dịch hộp và giữ tay trên dây."
MOVE = "Lan dời đèn. Lan đẩy thùng sang trái."
FINISH = "Ông Hải đưa hộp tới gần kệ. Hộp vừa chạm mặt kệ phía trái."


def two_scenes(idea):
    return source(idea, "Đúng hai cảnh. Ông Hải là ba của Lan.", CUT, EFFECT, LAST)


@pytest.mark.parametrize("notice", [
    NOTICE, "Lan nhìn thấy ba còn giữ tay trên dây", "Lan để ý bố vẫn giữ ngón tay trên dây",
    "Lan nhận ra ông Hải đang giữ tay trên dây",
])
def test_copy_only_the_confirmed_reason_for_the_next_action(notice):
    ctx = two_scenes(notice + TASK)
    assert scene_requirements(ctx)["2"] == [notice + ".", EFFECT]
    assert authored_plan_sections(ctx) == {
        "Beginning": CUT, "Middle": notice + ". " + EFFECT, "Ending": LAST,
    }


@pytest.mark.parametrize("idea", [
    "Lan chưa thấy ba vẫn giữ tay trên dây" + TASK, "Nếu " + NOTICE + TASK,
    NOTICE.replace("Lan", "Nam") + TASK, NOTICE.replace("dây", "gấu áo") + TASK,
    NOTICE + TASK.replace("đèn", "tủ"), NOTICE + TASK.replace("thùng", "bàn"),
    NOTICE + TASK.replace("dời", "chưa dời"), NOTICE + TASK.replace("đẩy", "định đẩy"),
    NOTICE + " rồi ba buông tay" + TASK, NOTICE + TASK + " " + NOTICE + TASK,
    NOTICE + ", Lan nghĩ đến việc phải làm.", "Lan nói: “" + NOTICE + TASK + "”",
])
def test_do_not_assign_an_unrelated_or_ambiguous_reason_to_the_scene(idea):
    assert scene_requirements(two_scenes(idea))["2"] == [EFFECT]


def test_do_not_overwrite_a_numbered_setup():
    ctx = two_scenes("Cảnh hai, " + NOTICE + TASK)
    assert authored_plan_sections(ctx)["Middle"].count(NOTICE) == 1


@pytest.mark.parametrize("before,ok", [
    (NOTICE + ".", True), ("Lan nhìn xuống bàn tay ba đang giữ dây.", True),
    ("Lan để ý đến ngón tay ông Hải còn trên dây.", True),
    ("Lan nhìn sợi dây trong tay bố.", True), ("", False),
    ("Ông Hải nhìn vào tay Lan.", False), ("Lan nhìn bóng đèn.", False),
    ("Lan chưa nhìn thấy tay ba.", False), ("Lan định nhìn xuống sợi dây.", False),
    ('Lan nói “con thấy tay ba”.', False),
])
def test_the_observation_belongs_to_the_right_person_before_moving(before, ok):
    action = f"{before} {MOVE} {FINISH}"
    ctx = two_scenes(NOTICE + TASK)
    matches = [scene(OPENING), scene(action)]
    assert not outline_cut_problem(ctx, matches, target=1)
    issue = outline_cut_problem(ctx, matches, target=2)
    assert (issue is None) is ok
    if not ok:
        assert "Cảnh 2" in issue and NOTICE in issue


def test_repeating_the_observation_later_is_not_an_entry():
    rows = [scene(OPENING), scene(f"{MOVE} {NOTICE}. {FINISH}")]
    assert outline_cut_problem(two_scenes(NOTICE + TASK), rows)


@pytest.mark.parametrize("initial,ok", [
    ("Ông Hải cầm hộp dịch sang trái.", True), ("Ông Hải nắm chiếc hộp xê ra ngoài.", True),
    ("Ông Hải cầm hộp di chuyển hộp qua phải.", True), ("Ông Hải cầm hộp rồi dịch hộp.", True),
    ("Ông Hải cầm quai hộp đẩy hộp về phía kệ.", True), ("Ông Hải dịch hộp.", True),
    ("Ông Hải chỉ cầm hộp.", False), ("Ông Hải cầm đèn dịch sang trái.", False),
    ("Ông Hải cầm hộp dịch đèn sang trái.", False), ("Ông Hải chưa cầm hộp dịch sang trái.", False),
    ("Ông Hải cầm hộp chờ Lan dịch sang trái.", False), ("Lan cầm hộp dịch sang trái.", False),
    ("Ông Hải cầm hộp định dịch sang trái.", False), ("Ông Hải cầm hộp nhờ Lan dịch hộp.", False),
    ("Ông Hải nhìn Lan cầm hộp dịch sang trái.", False), ("Ông Hải chưa dịch hộp.", False),
])
def test_grip_is_not_motion_until_the_right_owner_moves_the_right_object(initial, ok):
    row = scene(initial + " Ông Hải dừng dịch hộp và giữ tay trên dây.")
    assert (outline_cut_problem(source(CUT), [row]) is None) is ok


@pytest.mark.parametrize("motion,ok", [
    ("Lan dời đèn. Lan cầm quai thùng đẩy thùng về bên trái.", True),
    ("Lan cầm đèn dời sang bên. Lan nắm mép thùng đẩy sang trái.", True),
    ("Lan cầm thùng đẩy thùng sang trái. Lan dời đèn.", False),
    ("Lan dời đèn. Lan cầm quai thùng đẩy thùng sang phải.", False),
    ("Lan dời đèn. Lan nắm quai thùng chưa đẩy thùng sang trái.", False),
    ("Lan dời đèn. Ông Hải cầm thùng đẩy thùng sang trái.", False),
    ("Lan dời đèn. Lan cầm thùng đẩy thùng sang trái. Lan đẩy thùng sang trái.", False),
    ("Lan dời đèn. Lan cầm thùng đẩy thùng sang phải. Lan nhìn sang trái.", False),
    ("Lan dời đèn. Lan nắm mép thùng đẩy rổ sang trái.", False),
])
def test_grip_preserves_order_ownership_and_direction(motion, ok):
    problem = outline_cut_problem(source(EFFECT), [scene("Lan đứng chờ."), scene(motion)])
    assert (problem is None) is ok


@pytest.mark.parametrize("link", [True, False])
def test_do_not_keep_an_early_move_hidden_in_a_grip(link):
    early = "Lan nắm quai thùng đẩy thùng sang trái."
    first = scene("Lan đứng chờ." if link else early)
    assert outline_cut_problem(source(EFFECT), [first, scene(MOVE)], target=1,
                               transitions={first.id: early if link else ""})


@pytest.mark.parametrize("light,ok", [
    ("sang vùng có ánh sáng", True), ("về phía vùng có nắng", True),
    ("về phía vùng khuất sáng", False), ("ra chỗ tối", False),
])
def test_after_a_grip_the_destination_still_matters(light, ok):
    action = f"Lan dời đèn. Lan nắm đáy thùng đẩy thùng dịch {light}."
    problem = outline_cut_problem(source(EFFECT.replace("trái", "sáng")), [scene("Lan đợi."), scene(action)])
    assert (problem is None) is ok


STOP = "chiếc cốc vừa chạm mặt tủ phía phải"


@pytest.mark.parametrize("put", [
    "Lan đặt chiếc cốc xuống mặt tủ.", "Lan hạ cốc lên tủ.", "Lan đặt cái cốc lên mặt tủ phía phải.",
])
def test_on_the_same_surface_placement_and_contact_happen_only_once(put):
    keep = scene("Lan nhìn sang phải.")
    action = put + " Chiếc cốc vừa chạm mặt tủ phía phải."
    last = scene(action)
    last.id = "two"
    rows = [keep, last]
    ctx = source("Lan dọn phòng.", "Cắt lúc " + STOP + ".")
    assert outline_cut_problem(ctx, rows, target=2)
    repair_action_cuts(rows, {}, {"final": [STOP]}, ctx, {"author_cut_instructions": {}},
                       None, reserved_dialogue=False)
    assert rows[0] is keep and keep.action == "Lan nhìn sang phải."
    assert rows[1].action.startswith("Lan đưa ")
    assert rows[1].action.endswith("Chiếc cốc vừa chạm mặt tủ phía phải.")
    assert not outline_cut_problem(ctx, rows)


@pytest.mark.parametrize("other", [
    "Lan đưa cốc tới gần tủ.", "Lan đặt chiếc cốc lên ghế.", "Lan đặt đèn lên tủ.",
    "Lan sắp đặt cốc lên tủ.", "Lan chưa hạ cốc xuống tủ.", "Lan đặt cốc xuống tủ phía trái.",
    "Lan định đặt cái cốc lên mặt tủ.", "Lan đặt cốc khác lên tủ.", "Lan đặt đĩa lên tủ.",
])
def test_other_events_are_not_silently_rewritten_to_the_cut(other):
    assert not contact_placement(other, STOP)
    assert not repeats_cut(other, STOP)


@pytest.mark.parametrize("action, ok", [
    ("Lan cầm chiếc cốc rồi đặt nó xuống tủ.", True),
    ("Lan dùng cùng cái cốc và đặt nó lên tủ phía phải.", True),
    ("Lan đặt nó lên tủ phía phải.", False),
    ("Lan cầm chiếc cốc rồi đặt nó xuống ghế.", False),
    ("Lan cầm chiếc cốc rồi đặt chai lên tủ.", False),
    ("Lan cầm cốc rồi đưa đũa cho bà và đặt nó lên tủ.", False),
    ("Lan cầm cốc rồi chưa đặt nó xuống tủ.", False),
    ("Lan không đặt chiếc cốc lên tủ.", False),
    ("Lan muốn đặt chiếc cốc lên tủ.", False),
])
def test_contact_pronoun_requires_an_immediate_unambiguous_antecedent(action, ok):
    assert bool(contact_placement(action, STOP)) is ok


@pytest.mark.parametrize("lead", [
    "Lan nhìn ba, không thấy tay ba.", "Lan nhìn ba nhưng tay Lan vẫn đưa ra sau.",
    "Lan nhìn mẹ vẫn giữ sợi dây.", "Lan nhìn sang ba rồi nhìn tay mình.",
    "Lan thấy ba đã buông tay.", "Lan nhìn về phía ba và nhờ ba buông tay.",
])
def test_related_words_do_not_prove_the_observation(lead):
    rows = [scene(OPENING), scene(f"{lead} {MOVE} {FINISH}")]
    assert outline_cut_problem(two_scenes(NOTICE + TASK), rows)


@pytest.mark.parametrize("mention", ["mẹ", "Nam", "ông Phong", "Lan"])
def test_do_not_substitute_someone_else_at_the_previous_cut(mention):
    assert scene_requirements(two_scenes(NOTICE.replace("ba", mention) + TASK))["2"] == [EFFECT]


@pytest.mark.parametrize("prefix", ["", "Lan nhìn xuống tay ông Hải. "])
def test_generated_list_only_fills_a_missing_entry_when_the_first_action_matches(prefix):
    first, last = scene(OPENING), scene(f"{prefix}{MOVE} {FINISH}")
    last.id = "two"
    ctx = two_scenes(NOTICE + TASK)
    rows = [first, last]
    data = {"author_cut_instructions": {}, "author_scene_requirements": scene_requirements(ctx)}
    for _ in range(2):
        repair_action_cuts(rows, {}, {"final": ["hộp vừa chạm mặt kệ phía trái"]}, ctx, data,
                           None, reserved_dialogue=False)
        assert rows[0] is first and first.action == OPENING
        assert rows[1].action == (prefix or NOTICE + ". ") + MOVE + " " + FINISH
        assert not outline_cut_problem(ctx, rows)


@pytest.mark.parametrize("intro", [
    "Lan không thấy dây.", "Lan định dời đèn.", "Lan bảo ba đợi.", "Lan thấy ba đã buông dây.",
    "Ông Hải dời đèn.", "Lan nhìn tay mình.", "Lan nói với ba.", "Lan đi về phía dây.",
])
def test_conflicting_or_ambiguous_entry_needs_review_not_a_silent_rewrite(intro):
    wrong = f"{intro} {MOVE} {FINISH}"
    rows = [scene(OPENING), scene(wrong)]
    ctx = two_scenes(NOTICE + TASK)
    repair_action_cuts(rows, {}, {"final": ["hộp vừa chạm mặt kệ phía trái"]}, ctx,
                       {"author_cut_instructions": {}, "author_scene_requirements": scene_requirements(ctx)},
                       None, reserved_dialogue=False)
    assert rows[1].action == wrong
    assert outline_cut_problem(ctx, rows, target=2)


def test_an_existing_observation_after_the_move_must_be_reordered():
    wrong = f"{MOVE} {NOTICE}. {FINISH}"
    rows = [scene(OPENING), scene(wrong)]
    ctx = two_scenes(NOTICE + TASK)
    repair_action_cuts(rows, {}, {"final": ["hộp vừa chạm mặt kệ phía trái"]}, ctx,
                       {"author_cut_instructions": {}, "author_scene_requirements": scene_requirements(ctx)},
                       None, reserved_dialogue=False)
    assert rows[1].action == wrong and outline_cut_problem(ctx, rows, target=2)


@pytest.mark.parametrize("first,second", [
    ("Lan cầm đèn dời sang phải.", "Lan đẩy thùng sang trái."),
    ("Lan dời đèn khỏi kệ.", "Lan cầm quai thùng đẩy thùng sang trái."),
])
def test_api_keeps_approved_scene_and_applies_matching_author_observation_once(project_client, monkeypatch, first, second):
    client, _ = project_client
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    ctx = two_scenes(NOTICE + TASK)
    project = client.put(url, json={**payload(project), "response_language": "vi",
        "idea": ctx.idea, "constraints": ctx.constraints}).json()
    project = develop_project(client, project)
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()
    seen = []
    initial = "Ông Hải cầm hộp dịch sang trái. Ông Hải dừng dịch hộp và giữ tay trên dây."
    contact = "Ông Hải đặt hộp lên kệ. Hộp vừa chạm mặt kệ phía trái."

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, request):
            seen.append(request.stage)
            data = json.loads(request.input_text)
            if request.stage == "outline_cut_review":
                assert data["scenes"][0]["action"] == initial
                assert data["scenes"][1]["action"].startswith(NOTICE + ". " + first)
                return StructuredResult(request.response_model(problem=""), "review")
            assert data["author_scene_requirements"]["2"] == [NOTICE + ".", EFFECT]
            return StructuredResult(request.response_model(scenes=[
                dict(title="Trước", characters="Lan, Ông Hải", action=initial),
                dict(title="Sau", characters="Lan, Ông Hải", action=f"{first} {second} {contact}"),
            ]), "outline")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    response = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert response.status_code == 200, response.text
    rows = response.json()["scene_proposals"][-1]["scenes"]
    assert rows[0]["action"] == initial
    assert rows[1]["action"] == f"{NOTICE}. {first} {second} Ông Hải đưa hộp về phía kệ. Hộp vừa chạm mặt kệ phía trái."
    assert seen == ["scene_generation", "outline_cut_review"]


@pytest.mark.parametrize("cast", ["Lan", "Lan, Ông Quang", "Ông Hải", "Nam, Ông Hải"])
def test_do_not_supply_an_observation_with_inconsistent_cast(cast):
    ctx = two_scenes(NOTICE + TASK)
    rows = [scene(OPENING), scene(MOVE + " " + FINISH, cast)]
    repair_action_cuts(rows, {}, {"final": ["hộp vừa chạm mặt kệ phía trái"]}, ctx,
                       {"author_cut_instructions": {}, "author_scene_requirements": scene_requirements(ctx)},
                       None, reserved_dialogue=False)
    assert rows[1].action == MOVE + " " + FINISH
    rows[1].action = NOTICE + ". " + rows[1].action
    assert outline_cut_problem(ctx, rows, target=2)


@pytest.mark.parametrize("variant", ["Lan chưa thấy dây.", "Lan dời đèn.", "Lan kéo thùng sang trái."])
def test_never_modify_a_single_scene_edit(variant):
    ctx = two_scenes(NOTICE + TASK)
    original = f"{variant} Lan đẩy thùng sang trái. {FINISH}"
    rows = [scene(OPENING), scene(original)]
    repair_action_cuts(rows, {}, {"final": ["hộp vừa chạm mặt kệ phía trái"]}, ctx,
                       {"author_cut_instructions": {}, "author_scene_requirements": scene_requirements(ctx)},
                       None, reserved_dialogue=False, target=2)
    assert rows[1].action == original


@pytest.mark.parametrize("variant", [
    "Lan định nhấc chiếc cốc rồi đặt nó trên kệ.", "Lan giữ cốc và chưa đặt nó lên tủ.",
    "Lan lắc đầu khi ông Hải định đặt cốc lên tủ.", "Lan hỏi ai sẽ đặt chiếc cốc lên tủ.",
    "Lan nói sẽ đặt cốc lên tủ.", "Lan hỏi ông Hải có đặt chiếc cốc lên tủ.",
])
def test_intention_or_question_is_not_completed_contact(variant):
    assert not contact_placement(variant, STOP)


def test_unrestricted_background_cast_does_not_invalidate_a_named_pair():
    ctx = two_scenes(NOTICE + TASK)
    rows = [scene(OPENING), scene(f"{NOTICE}. {MOVE} {FINISH}", "Hạ, Ông Hải, Lan")]
    assert not outline_cut_problem(ctx, rows)
