"""Independently written counterexamples for the staging cut gate."""
import json
from types import SimpleNamespace
from uuid import uuid4

import pytest
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401

from app.api.routes import projects
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import authored_plan_sections, outline_cut_problem, scene_requirements
from app.application.scene_suggestions import repair_action_cuts


def source(idea, *constraints):
    return SimpleNamespace(idea=idea, constraints=list(constraints), clarifications=[])


def scene(action, characters="Lan, Ông Hải"):
    return SimpleNamespace(action=action, characters=characters, id="one")


@pytest.mark.parametrize("action,ok", [
    ("Lan dùng tay kéo dây. Lan giật nhẹ dây. Cô dùng tay kéo dây thêm lần nữa.", False),
    ("Lan kéo dây hai lần rồi giật thêm.", False),
    ("Lan kéo dây một lần.", False),
    ("Lan kéo dây ba lần.", False),
    ("Lan kéo dây. Lan chưa giật dây lần nữa.", False),
    ("Lan kéo dây. Ông Hải kéo dây.", False),
    ("Lan kéo dây. Lan nhìn khóa kéo. Lan dùng tay giật dây lần nữa.", True),
    ("Lan chưa kéo dây. Lan dùng tay kéo dây hai lần.", True),
    ("Lan kéo rồi giật nhẹ dây.", True),
    ("Lan định kéo dây. Lan nói: “Cứ kéo đi”. Cô kéo dây hai lần.", True),
])
def test_performed_attempts(action, ok):
    ctx = source("Lan kéo hai lần. Cảnh một kết khi Lan dừng tay.")
    assert (outline_cut_problem(ctx, [scene(action + " Lan dừng tay.")]) is None) is ok


def test_merge_same_placement_by_only_actor_once():
    stop = "cô đặt rổ xuống nền, hai tay vẫn giữ rổ"
    ctx = source("Cảnh một chỉ có Lan và dừng khi " + stop + ".")
    start = "Lan hạ thấp người. Lan đặt rổ xuống nền, hai tay vẫn giữ rổ."
    row = scene(start + " Cô đặt rổ xuống nền, hai tay vẫn giữ rổ.", "Lan")
    assert outline_cut_problem(ctx, [row])
    repair_action_cuts([row], {}, {"1": [stop]}, ctx, {"author_cut_instructions": {}},
                       None, reserved_dialogue=False)
    assert row.action == "Lan hạ thấp người. Cô đặt rổ xuống nền, hai tay vẫn giữ rổ."
    assert not outline_cut_problem(ctx, [row])
    row.action = "Lan chưa đặt rổ xuống nền. Lan đặt đèn xuống nền. " + row.action
    assert not outline_cut_problem(ctx, [row])


RULE = "Cảnh hai chỉ bắt đầu thu sau khi ông Hải đồng ý."
ASK = "Lan, 30 tuổi, nhờ bố cho thu tiếng đàn."
PREP = "Cảnh một kết khi Lan mở ứng dụng."
END = "Cảnh kết khi Lan bấm dừng."
BEGIN = "Lan chạm tay vào nút ghi âm trên màn hình để bắt đầu ghi."
NOD = "Ông Hải nhìn chiếc đàn rồi gật đầu đồng ý."


@pytest.mark.parametrize("action,ok", [
    (NOD + " " + BEGIN, True), ("Ông Hải gật đầu. Lan bắt đầu ghi âm.", True),
    ("Ông Hải đồng ý. Lan bấm nút ghi âm.", True),
    ("Ông Hải đồng ý. Lan chuẩn bị bấm nút ghi âm.", False),
    ("Ông Hải đồng ý. Lan tìm nút để bắt đầu ghi.", False),
    ("Lan nhìn ông Hải gật đầu. " + BEGIN, False),
    ("Ông Hải nhìn Lan rồi Lan đồng ý. " + BEGIN, False),
    ("Ông Hải chưa gật đầu. " + BEGIN, False),
    ("Lan nói: “Ông Hải đồng ý.” " + BEGIN, False),
    ("Lan bắt đầu ghi. " + NOD, False),
    (NOD + " Lan không bắt đầu ghi.", False),
])
def test_performed_consent_and_recording(action, ok):
    ctx = source(RULE)
    assert (outline_cut_problem(ctx, [scene("Lan chờ."), scene(action)]) is None) is ok


def test_opening_request_precedes_later_consent():
    ctx = source(ASK, "Đúng hai cảnh.", PREP, RULE + " " + END)
    assert ASK in scene_requirements(ctx)["1"]
    assert ASK in authored_plan_sections(ctx)["Beginning"]
    second = scene("Ông Hải đồng ý. Lan bắt đầu thu. Lan bấm dừng.")
    for prefix in ("", "Lan định nhờ bố cho thu. ", "Ông Hải nhờ Lan thu. "):
        scenes = [scene(prefix + "Lan mở ứng dụng."), second]
        assert "Cảnh 1" in outline_cut_problem(ctx, scenes, target=1)
        assert not outline_cut_problem(ctx, scenes, target=2)
    assert not outline_cut_problem(ctx, [scene("Lan đề nghị bố cho thu tiếng đàn. Lan mở ứng dụng."), second])
    assert "1" not in scene_requirements(source(ASK, RULE))


PAIR = "Cảnh hai, Lan chuyển đèn khỏi kệ rồi đẩy hộp về phía trái."


@pytest.mark.parametrize("action,ok", [
    ("Lan chuyển đèn. Lan đẩy hộp sang phải.", False),
    ("Lan chuyển đèn. Lan đẩy hộp về phía phải. Lan nhìn sang trái.", False),
    ("Lan đẩy hộp sang trái. Lan chuyển đèn.", False),
    ("Lan dời đèn rồi đẩy hộp sang trái.", True),
])
def test_movement_direction_is_local_to_action(action, ok):
    ctx = source(PAIR)
    assert (outline_cut_problem(ctx, [scene("Lan vào."), scene(action)], target=2) is None) is ok


def test_invalid_direction_must_not_be_preserved(project_client, monkeypatch):  # noqa: F811
    client, _ = project_client
    p = start_project(client)
    url = f"/api/projects/{p['id']}"
    p = client.put(url, json={**payload(p), "response_language": "vi",
        "idea": "Lan thu dọn.", "constraints": ["Đúng hai cảnh.",
        "Cảnh một kết khi Lan dừng dịch sách.", PAIR.replace("trái", "sáng")]}).json()
    p = develop_project(client, p)
    outline = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    received = []

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "test")
            data = json.loads(request.input_text)
            received.append(data)
            retry = "handoff_feedback" in data
            opening = ("Lan dịch sách. " if retry else "") + "Lan dừng dịch sách."
            direction = "vùng có nắng" if retry else "vùng khuất sáng"
            actions = [opening, f"Lan dời đèn rồi đẩy hộp về phía {direction}."]
            return StructuredResult(request.response_model(scenes=[
                dict(title="Kệ", characters="Lan", action=a) for a in actions]), "test")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    response = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert response.status_code == 200, response.text
    assert len(received) == 2 and not received[-1].get("preserve_scenes")
    assert "Cảnh 2" in received[-1]["handoff_feedback"]
    scenes = response.json()["scene_proposals"][-1]["scenes"]
    assert "có nắng" in scenes[1]["action"]


def test_single_name_equivalence_requires_same_action_and_state():
    from app.application.scene_suggestions import cut_sentence

    stop = "cô đặt rổ xuống nền, hai tay còn giữ"
    row = scene("Lan đặt rổ xuống nền, hai tay còn giữ. Cô đặt rổ xuống nền, hai tay còn giữ.", "Lan")
    assert outline_cut_problem(source("Cảnh một kết khi " + stop + "."), [row])
    assert cut_sentence(["Lan đặt rổ xuống nền, hai tay còn giữ."], stop, scene=row) == 0
    assert cut_sentence(["Lan đặt rổ xuống nền rồi buộc dây."], stop, scene=row) is None
    assert cut_sentence(["Nam đặt rổ xuống nền, hai tay còn giữ."], stop, scene=row) is None
    assert cut_sentence(["Lan đặt rổ xuống nền, hai tay còn giữ."], stop, scene=scene("")) is None


@pytest.mark.parametrize("action,ok", [
    ("Lan buông tay. Lan bước ra.", False), ("Ông Hải thả tay.", False),
    ("Lan chưa buông tay.", False), ("Lan đặt đèn vững. Lan buông tay.", True),
])
def test_separate_final_hand_stop(action, ok):
    ctx = source("Lan dọn kệ.", "Dừng khi Lan buông tay.")
    assert (outline_cut_problem(ctx, [scene(action)]) is None) is ok


def test_both_people_must_release_when_explicit():
    ctx = source("Lan dọn kệ.", "Cắt khi hai người buông tay.")
    assert outline_cut_problem(ctx, [scene("Lan buông tay.")])
    assert not outline_cut_problem(ctx, [scene("Họ cùng thả tay.")])
    assert not outline_cut_problem(ctx, [scene("Lan và ông Hải cùng thả tay.")])
    assert outline_cut_problem(ctx, [scene("Lan nhìn ông Hải thả tay.")])


def test_mixed_action_and_hand_cuts_reach_plan():
    ctx = source("Lan dọn kệ.", "Đúng hai cảnh.",
                 "Cảnh một chỉ có Lan và dừng khi cô đặt hộp lên kệ.",
                 "Cảnh hai, hai người nhấc đèn.", "Dừng khi hai người buông tay.")
    plan = authored_plan_sections(ctx)
    assert "đặt hộp" in plan["Beginning"] and "nhấc đèn" in plan["Middle"]
    assert "buông tay" in plan["Ending"]


def test_early_start_is_rejected_before_later_consent():
    ctx = source(RULE)
    assert outline_cut_problem(ctx, [scene("Lan bắt đầu ghi âm."), scene(NOD + " " + BEGIN)], target=1)
    assert not outline_cut_problem(ctx, [scene("Lan mở trình ghi âm, chưa bắt đầu ghi."), scene(NOD + " " + BEGIN)])

@pytest.mark.parametrize("last,ok", [
    ("Bàn tay Lan buông nhẹ khỏi quai.", True),
    ("Bàn tay ông Hải buông khỏi quai.", False),
    ("Lan thả tay rồi nhặt hộp lên.", False),
    ('Lan nói: “Lan thả tay.”', False),
    ("Lan thả tay và nhìn ông Hải.", False),
])
def test_physical_release_ends_action(last, ok):
    ctx = source("Lan cầm quai.", "Dừng khi Lan thả tay.")
    assert (outline_cut_problem(ctx, [scene(last)]) is None) is ok


def test_first_scene_setup_in_order_before_obstacle():
    idea = "Lan thử dịch hộp để lấy đèn. Một thanh gỗ chắn lối."
    ctx = source(idea, "Cảnh một kết khi Lan dừng dịch hộp.")
    end = " Lan dừng dịch hộp."
    assert not outline_cut_problem(ctx, [scene(idea + end)])
    reversed_scene = scene("Thanh gỗ chắn ngang lối. Lan dịch hộp." + end)
    assert outline_cut_problem(ctx, [reversed_scene], target=1)
    assert not outline_cut_problem(source("Lan đã thấy gỗ chắn lối.", *ctx.constraints), [reversed_scene])


def test_opening_before_explicit_scene_two_and_only_one_final_release():
    intro = "Lan mở hộp. Cô thấy hai cuộn dây."
    ctx = source(intro + " Sang cảnh hai, cha rút một cuộn. Cắt khi Lan buông tay khỏi cuộn đỏ.",
                 "Đúng hai cảnh.", "Cảnh một chỉ có Lan và dừng khi cô đặt hộp cạnh ghế.",
                 "Cảnh hai, cha đưa cuộn đỏ cho Lan.", "Dừng khi Lan buông tay khỏi cuộn dây đỏ.")
    plan = authored_plan_sections(ctx)
    assert intro in plan["Beginning"] and "đặt hộp" in plan["Beginning"]
    assert "cha đưa" in plan["Middle"] and "buông tay" not in plan["Middle"]
    assert plan["Ending"].count("buông tay") == 1


def test_negated_intent_does_not_create_an_opening_request():
    ctx = source("Lan định nhờ bố cho thu tiếng đàn.", PREP, RULE)
    assert scene_requirements(ctx)["1"] == [PREP]

def test_attempted_search_still_precedes_obstruction():
    ctx = source("Lan mang hộp lại, thử tìm chỗ đặt. Một thanh gỗ chắn lối.",
                 "Cảnh một kết khi Lan dừng dịch hộp.")
    assert outline_cut_problem(ctx, [scene("Thanh gỗ chắn lối. Lan dịch hộp. Lan dừng dịch hộp.")])
    assert not outline_cut_problem(ctx, [scene("Lan dịch hộp. Thanh gỗ chắn lối. Lan dừng dịch hộp.")])


def test_release_is_not_a_plan_or_a_negative():
    ctx = source("Lan cầm quai.", "Dừng khi Lan thả tay.")
    for line in ["Bàn tay Lan chưa buông.", "Lan dự định buông tay.", "Lan chưa hề thả tay."]:
        assert outline_cut_problem(ctx, [scene(line)])
