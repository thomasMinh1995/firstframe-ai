"""Duration, scene intent, and filmable responses before the approved event."""
import json
from uuid import uuid4

import pytest

from app.api.routes import projects
from app.application.outline_cuts import outline_cut_problem
from app.application.scene_development import timed_beats
from app.application.scene_suggestions import repair_action_cuts
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_scene_suggestions import SceneProvider
from test_scene_development import BEFORE, END, OPEN, basket, develop
from test_scene_dialogue_timing import ANSWER, ASK, deliver, scene, spoken
from test_staging_scene_evidence import scene as row, source


def verify_budget(pacing, seconds):
    preparation, interaction, cut = (pacing[k] for k in ("setup_seconds", "development_seconds", "cut_seconds"))
    assert 0 < cut <= preparation < interaction
    assert preparation + interaction + cut == seconds
    assert 2 <= pacing["suggested_beats"] <= 14


@pytest.mark.parametrize("duration,target", [("2 phút", 120), ("2–3 phút", 150), ("3 phút", 180), ("127 giây", 127)])
def test_story_and_outline_use_the_same_duration_for_the_turn(project_client, monkeypatch, duration, target):  # noqa: F811
    client, planner = project_client
    p = start_project(client)
    url = f"/api/projects/{p['id']}"
    brief = "Lan học đan rổ bên mẹ. Cô thường giấu những chỗ nan gãy."
    constraints = [f"Phim ngắn {duration}. Đúng hai cảnh."]
    p = client.put(url, json={**payload(p), "idea": brief, "constraints": constraints,
                              "response_language": "vi"}).json()
    p = develop_project(client, p)
    result = client.post(url + "/scene-outline", json={"revision": p["revision"]})
    assert result.status_code == 200
    scenes = SceneProvider()
    monkeypatch.setattr(projects, "get_scene_provider", lambda: scenes)
    r = client.post(url + "/scene-suggestions", json={
        "revision": result.json()["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert r.status_code == 200, r.text
    plan = next(r for r in planner.requests if r.stage == "planning")
    assert f"Plan for {target} seconds." in plan.input_text
    assert "middle.turning_point" in plan.input_text and "other person" in plan.input_text
    request = scenes.requests[0]
    data = json.loads(request.input_text)
    assert data["author_intent"]["idea"] == brief
    assert data["author_intent"]["constraints"] == constraints
    assert "scene_pacing" in request.instructions
    assert sum(data["target_scene_seconds"]) == target
    assert len(data.get("scene_pacing", [])) == 2
    for pacing, seconds in zip(data["scene_pacing"], data["target_scene_seconds"], strict=True):
        verify_budget(pacing, seconds)
    assert data["scene_pacing"][0]["suggested_beats"] >= target // 20


@pytest.mark.parametrize("seconds", [50, 60, 75, 90])
def test_focused_repair_still_develops_the_setup_and_stops_at_the_supplied_cut(seconds):
    cut = "Lan đặt rổ xuống nền"
    context = source("Lan tập đan rổ.", "Cảnh một kết khi " + cut + ".")
    data = {"author_cut_instructions": {}, "author_request": "", "response_language": "Vietnamese",
            "target_scene_seconds": [seconds]}
    original = row("Lan nhìn mẹ.")
    original.location = original.time = ""

    class Inspector:
        def request_structured(self, request):
            item = json.loads(request.input_text)
            assert item["closing_beat"] == cut
            verify_budget(item.get("scene_pacing", {}), seconds)
            assert "scene_pacing" in request.instructions
            raise Inspected

    class Inspected(Exception):
        pass

    with pytest.raises(Inspected):
        repair_action_cuts([original], {}, {"1": [cut]}, context, data, Inspector(), reserved_dialogue=False)


@pytest.mark.parametrize("duration", ["2 phút", "2–3 phút", "3 phút"])
@pytest.mark.parametrize("index", [0, 1])
def test_writer_receives_why_the_scene_changes_without_touching_authored_words(index, duration):
    p = basket(index, duration)
    source_scene = p.source_screenplay.source_outline.scenes[index]
    source_scene.purpose = "Từ giấu chỗ gãy đến chủ động đón sự giúp đỡ."
    texts, data = develop(p, BEFORE if index else [""] * len(OPEN))
    verify_budget(data.get("scene_pacing", {}), data["target_scene_seconds"])
    assert data.get("scene_purpose") == source_scene.purpose
    actions = END if index else OPEN
    assert all(t.endswith(a) for t, a in zip(texts, actions, strict=True))
    assert sum(x["seconds"] for x in data["approved_beats"]) == data["target_scene_seconds"]
    assert data["approved_beats"][-1]["reaction_slots"] <= 1


def test_purpose_cannot_reveal_locked_words_or_crowd_out_the_author():
    quote = "Con mang theo à?"
    for purpose in ("Viết câu kết " + quote, "Lặp lại. " * 1000):
        p = scene()
        o = p.source_screenplay.source_outline
        o.source.context.constraints[-2] = f'Câu cuối do mẹ hỏi “{quote}”. Cắt ngay sau câu này.'
        o.scenes[-1].action += f' Bà Tâm hỏi: “{quote}”.'
        o.scenes[-1].purpose = purpose
        blocks, data, req = deliver(p, [(1, *ASK), (1, *ANSWER)])
        assert quote not in req.input_text and len(data.get("scene_purpose", "")) < 500
        assert spoken(blocks) == [ASK, ANSWER, ("Bà Tâm", quote)]
        assert blocks[-1].text == quote


@pytest.mark.parametrize("seconds", [60, 75, 90])
def test_member_who_can_respond_is_grounded_in_the_previous_action(seconds):
    beats = timed_beats(END, ["Lan", "Bà Tâm"], seconds, False, True, "Lan dừng tay.")
    assert [b.get("responder") for b in beats] == [None, "Lan", "Lan", "Bà Tâm"]
    for beat in beats:
        if beat.get("responder"):
            assert beat["responder"] in beat["before_cast"] and beat["reaction_slots"]


@pytest.mark.parametrize("previous", ["Cả hai chờ.", "Mẹ đến cạnh Lan.", "Lan và bà Tâm chọn nan.", "Hai tay đưa lên."])
def test_no_listener_assignment_by_guessing(previous):
    beats = timed_beats([previous, END[2]], ["Lan", "Bà Tâm"], 80, False, False, "Lan nhìn bà Tâm.")
    assert not beats[1].get("responder")
    solo = timed_beats(OPEN, ["Lan"], 80, True, False, "")
    assert not any(b.get("responder") for b in solo)


@pytest.mark.parametrize("response", [
    "Lan quay mặt về phía bà Tâm.", "Lan hơi khựng người.", "Lan hé môi.",
    "Lan ngoảnh lại nhìn bà Tâm.", "Lan ngập ngừng nhìn bà Tâm.", "Lan rụt vai.",
    "Lan dõi mắt theo ngón tay bà Tâm.", "Lan nín thở nhìn bàn tay bà Tâm.",
])
def test_small_response_to_the_other_person_remains_filmable(response):
    texts, _ = develop(basket(), [BEFORE[0], BEFORE[1], response, BEFORE[3]])
    assert texts[2] == response + " " + END[2]


@pytest.mark.parametrize("outside", [
    "Lan cúi.", "Lan khẽ nhìn.", "Lan hơi cúi.", "Lan nhìn.", "Lan ngừng nhìn bà Tâm.", "Lan hơi khựng người rồi thả tay.", "Lan hé môi định hỏi.",
    "Lan ngoảnh lại nhìn cô bán hàng.", "Lan quay mặt về phía ông Thịnh.",
    "Lan quay đầu ra hiệu cho bà Tâm.", "Lan ngập ngừng đưa nan cho bà Tâm.",
    "Lan nhìn mẹ bước vào.", "Lan rụt tay khỏi nan rồi bỏ đi.", "Lan nhìn xuống chiếc máy lạ.",
    "Lan cúi và cầm lấy nan.", "Lan lùi ra cửa.", "Lan chưa nói gì.", "Lan day.",
])
def test_an_incomplete_or_out_of_scope_gesture_cannot_expand_a_scene(outside):
    texts, _ = develop(basket(), [BEFORE[0], BEFORE[1], outside, BEFORE[3]])
    assert texts[2] == END[2]
    assert texts[-1].endswith(END[-1])


@pytest.mark.parametrize("repeated", [
    "Lan nhẹ nhàng mím môi.", "Lan khẽ mím môi.", "Lan chậm rãi mím môi.", "Lan lại mím môi.",
])
def test_same_gesture_with_a_different_modifier_does_not_fill_time(repeated):
    texts, _ = develop(basket(), ["Lan mím môi.", repeated, "Bà Tâm mím môi.", BEFORE[3]])
    assert texts[0].startswith("Lan mím môi.")
    assert texts[1] == END[1]
    assert texts[2] == "Bà Tâm mím môi. " + END[2]


@pytest.mark.parametrize("line", [
    "Mẹ sẽ giữ đầu nan tre cho thật gọn gàng.", "Mẹ đang giữ một đầu nan tre.",
    "Mẹ giữ một đầu nan tre.", "Mẹ sẽ giữ nan tre để chuẩn bị cho bước tiếp theo.",
    "Mẹ giúp con ngồi xuống đây để chuẩn bị đan nhé.", "Mẹ ngồi xuống đây nhé.",
    "Mẹ sẽ vào đây.", "Mẹ làm vậy là vì yêu con.", "Mẹ vừa giữ đầu nan tre.",
])
def test_optional_speech_cannot_narrate_or_restart_the_action(line):
    p = scene()
    s = p.source_screenplay.source_outline.scenes[-1]
    s.action = s.action.replace(END[0], "Bà Tâm ngồi xuống cạnh Lan.")
    blocks, data, _ = deliver(p, [(1, "Bà Tâm", line), (1, *ASK), (1, *ANSWER)])
    assert spoken(blocks) == [ASK, ANSWER]
    assert blocks[0].text.endswith("Bà Tâm ngồi xuống cạnh Lan.")
    assert blocks[-1].text.endswith(END[-1])
    assert data.get("dialogue_after_action")


@pytest.mark.parametrize("line", ["Mẹ giữ giúp con bên này nhé?", "Mẹ đang giữ à?", "Mẹ, có đau không?", "Bên này à mẹ?", "Mẹ chờ con một chút."])
def test_do_not_filter_short_offers_or_questions_as_narration(line):
    blocks, _, _ = deliver(scene(), [(1, "Lan", line), (1, *ANSWER)])
    assert spoken(blocks) == [("Lan", line), ANSWER]


def test_instructions_do_not_force_talk_or_let_reactions_displace_dialogue():
    p = scene("Cảnh hai chỉ có hành động, không thêm lời thoại.")
    blocks, data, request = deliver(p, [(1, *ASK), (1, *ANSWER)])
    assert not spoken(blocks)
    assert "dialogue" not in request.response_model.model_fields
    assert "responder" in request.instructions
    assert "action" in request.response_model.model_json_schema()["properties"]["lead_ins"].get("description", "")
    assert "scene_pacing" in data and blocks[-1].text.endswith(END[-1])


@pytest.mark.parametrize("scope", ["hành động", "một câu thoại", "1 câu", "khoảng lặng", "âm thanh"])
def test_restriction_on_sound_or_dialogue_is_not_a_list_of_characters(scope):
    p = scene("Cảnh hai chỉ có " + scope + ".")
    o = p.source_screenplay.source_outline
    assert not outline_cut_problem(o.source.context, o.scenes)
    blocks, _, request = deliver(p, [(1, *ASK), (1, *ANSWER)])
    assert blocks[-1].text.endswith(END[-1])
    assert not spoken(blocks)
    assert "dialogue" not in request.response_model.model_fields
    o.source.context.constraints.append("Cảnh hai chỉ có Lan.")
    assert "chỉ có Lan" in (outline_cut_problem(o.source.context, o.scenes) or "")


@pytest.mark.parametrize("seconds", [2, 3, 4, 7, 13])
def test_short_slices_never_ask_for_a_reaction_when_there_is_no_time(seconds):
    beats = timed_beats(END, ["Lan", "Bà Tâm"], seconds, False, True, "Lan dừng tay.")
    assert sum(b["seconds"] for b in beats) == seconds
    assert all(b["reaction_slots"] > 0 or "responder" not in b for b in beats)


@pytest.mark.parametrize("line", [
    "Mẹ giữ đầu nan này nhé.", "Để mẹ giữ.", "Mẹ sẽ giữ bên này nhé?", "Mẹ giữ cho con nhé.", "Mẹ giữ bên này được không?", "Mẹ giữ bên này, con nhé.",
])
def test_keep_natural_first_person_offers_of_help(line):
    blocks, _, _ = deliver(scene(), [(1, "Bà Tâm", line)])
    assert spoken(blocks) == [("Bà Tâm", line)]


@pytest.mark.parametrize("line", ["Mẹ ngồi xuống đây nhé?", "Mẹ ngồi xuống đây với con.", "Con ngồi xuống bên này nhé."])
def test_an_invitation_is_timely_before_the_next_posture(line):
    p = scene()
    s = p.source_screenplay.source_outline.scenes[-1]
    s.action = s.action.replace(END[1], "Bà Tâm ngồi xuống cạnh Lan." if line.startswith("Mẹ") else "Lan ngồi xuống cạnh bà Tâm.")
    blocks, _, _ = deliver(p, [(1, "Lan", line)])
    assert spoken(blocks) == [("Lan", line)]


@pytest.mark.parametrize("line", ["Mẹ ngồi xuống bên này nhé?", "Mẹ giúp con ngồi xuống đây.", "Mẹ sẽ vào đây nhé?"])
def test_cannot_repeat_a_posture_after_it_is_done_or_invent_an_entrance(line):
    p = scene()
    s = p.source_screenplay.source_outline.scenes[-1]
    s.action = s.action.replace(END[0], "Bà Tâm ngồi xuống cạnh Lan.")
    blocks, _, _ = deliver(p, [(1, "Lan", line)])
    assert not spoken(blocks)
