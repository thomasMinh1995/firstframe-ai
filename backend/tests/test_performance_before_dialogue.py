from uuid import uuid4

import pytest

from app.api.routes import projects as routes
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import authored_plan_sections, scene_requirements
from test_staging_scene_evidence import source
from test_outline_cut_handoff import brief
from test_projects import project_client  # noqa: F401
from test_scene_development import BEFORE, END, basket, develop
from test_scene_dialogue_timing import scene, deliver


@pytest.mark.parametrize(("tail", "last"), [
    ("Bà Lan hỏi.", "Bà Lan hỏi"),
    ("Bà Lan hỏi:", "Bà Lan hỏi"),
    ("Bà Lan nhìn Hà và hỏi.", "Bà Lan nhìn Hà và hỏi"),
    ("Bà Lan nhìn vào chén, rồi hỏi.", "Bà Lan nhìn vào chén, rồi hỏi"),
    ("Bà Lan quay sang Hà, hỏi.", "Bà Lan quay sang Hà, hỏi"),
    ("Bà Lan nhìn Hà.", "Bà Lan nhìn Hà. Bà Lan hỏi"),
    ("Hà nhìn sang mẹ.", "Hà nhìn sang mẹ. Bà Lan hỏi"),
    ("Bà Lan hỏi Hà đặt chén ở đâu.", "Bà Lan hỏi Hà đặt chén ở đâu. Bà Lan hỏi"),
    ("Bà Lan hỏi chuyện Hà.", "Bà Lan hỏi chuyện Hà. Bà Lan hỏi"),
    ("Hà hỏi.", None),
    ("Bà Lan nhìn Hà rồi Hà hỏi.", None),
    ("Bà Lan nhìn Hà, rồi cô hỏi.", None),
    ("Bà Lan nói.", None), (" ", None), ("B" * 9999, None),
    ("Bà Lan nhìn Hà nhưng Hà quay lại và hỏi.", None),
    ("Bà Lan nhìn Hà và cô bước lên rồi hỏi.", None),
    ("Bà Lan nhìn Hà và Hà hỏi.", None),
])
def test_only_complete_an_empty_cue_of_the_locked_speaker(project_client, monkeypatch, tail, last):
    client, _ = project_client
    url, project = brief(client)
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()
    prefix = "" if not tail.strip() or len(tail) > 9000 else "Bà Lan đến bên cạnh Hà. "

    class Provider:
        metadata = ProviderMetadata("fake", "scene", {})

        def request_structured(self, req):
            if req.stage == "outline_cut_review":
                return StructuredResult(req.response_model(problem=""), "review")
            return StructuredResult(req.response_model(closing_speaker="Bà Lan", scenes=[
                {"title": "Cạnh bếp", "characters": "Hà", "action": "Hà buông tay khỏi chén."},
                {"title": "Trước giờ đi", "characters": "Hà, Bà Lan", "action": prefix + tail},
            ]), "scene")

    monkeypatch.setattr(routes, "get_scene_provider", Provider)
    response = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    if not tail.strip():
        assert response.status_code == 502
        return
    if last is None:
        assert response.status_code == 422 and "câu cuối" in response.json()["detail"]
        return
    assert response.status_code == 200, response.text
    rows = response.json()["scene_proposals"][-1]["scenes"]
    assert rows[0]["action"] == "Hà buông tay khỏi chén."
    assert rows[1]["action"] == prefix + last + ': “Mai con đi à?”.'


@pytest.mark.parametrize("duration", ("135 giây", "2 phút", "3 phút"))
def test_the_beat_budget_reserves_time_for_work_and_protects_the_cut(duration):
    p = basket(duration=duration)
    _, data = develop(p, BEFORE)
    beats = data["approved_beats"]
    assert all("reaction_slots" in b for b in beats)
    assert all(0 <= b["reaction_slots"] <= 4 and
               b["reaction_slots"] * 4 < b["seconds"] for b in beats)
    assert sum(b["seconds"] for b in beats) == data["target_scene_seconds"]
    assert beats[-1]["reaction_slots"] <= 1
    if duration.startswith("3"):
        assert beats[1]["reaction_slots"] >= 3


def test_no_one_present_means_no_pre_entry_reactions():
    p = basket()
    p.source_screenplay.scenes[0].blocks = []
    texts, data = develop(p, BEFORE)
    intro = data["approved_beats"][0]
    assert intro["before_cast"] == [] and intro.get("reaction_slots") == 0
    assert texts[0] == END[0]


@pytest.mark.parametrize("entry", ["Cô ngừng tay.", "Cô cúi mặt.", "Cô ngước lên."])
def test_reaction_before_parent_arrives_belongs_to_the_child_already_there(entry):
    p = scene()
    p.source_screenplay.scenes[0].blocks[0].text = entry
    p.source_screenplay.source_outline.scenes[-1].action = (
        "Bà Tâm bước đến gần. " + " ".join(END[1:]))
    line = "Lan mím môi."
    blocks, data, _ = deliver(p, [], [line + " Bà Tâm mỉm cười.", *BEFORE[1:]])
    assert data["approved_beats"][0]["before_cast"] == ["Lan"]
    assert blocks[0].text == line + " Bà Tâm bước đến gần."


@pytest.mark.parametrize("line", [
    "Lan nhìn sang mẹ.", "Lan nhìn bàn tay của mẹ.", "Lan dõi theo ngón tay mẹ.",
    "Bà Tâm nhìn sang con.", "Lan ngước mắt nhìn mẹ.", "Lan khẽ thả lỏng vai.",
    "Lan buông thõng hai vai.", "Lan nhìn cổ tay rồi buông thõng vai.", "Lan thả lỏng đôi vai.",
    "Lan mỉm cười với mẹ.", "Lan xoa nhẹ cổ tay.", "Lan hít một hơi dài.", "Lan đưa tay xoa trán.",
])
def test_after_arrival_keep_only_reactions_to_the_known_partner(line):
    blocks, _, _ = deliver(scene(), [], [line, line, *BEFORE[2:]])
    if "mẹ" in line or "Bà Tâm" in line:
        assert blocks[0].text == END[0] and blocks[1].text == line + " " + END[1]
    else:
        assert blocks[0].text == line + " " + END[0]
        assert blocks[1].text == END[1]


@pytest.mark.parametrize("line", [
    "Lan buông thõng hai tay.", "Lan buông thõng vai rồi thả tay.", "Lan thả lỏng vai và buông tay.",
    "Lan miết cổ tay, ra hiệu cho người kia.", "Lan nhìn vào một chiếc đèn lạ.",
    "Lan nhìn mẹ của bà Tâm.", "Lan dõi theo người lạ.", "Bà Tâm nhìn mẹ.",
    "Lan nhìn con.", "Lan nhìn con mèo.", "Lan nhìn bố.", "Lan nhìn chú Nam.",
    "Lan nhìn mẹ thả tay.", "Lan nhìn mẹ rồi tự ý cắt nan.", "Lan thả lỏng tay khỏi nan.",
    "Lan nhìn nan tre đã được đan xong.", "Lan nhìn thấy chiếc rổ đã hoàn thành.", "Lan nhìn bàn tay bà Tâm đang buông lực.",
    "Lan nhìn bà Tâm và đoán ý.", "Lan nhìn sang mẹ, nghe bà hỏi.",
    "Lan nhìn vào tờ giấy lạ.", "Lan nhìn thấy kết quả rồi mỉm cười.", "Lan nhìn bà Tâm rồi nhấc chiếc rổ lên.",
])
def test_no_extras_early_result_or_cut_hidden_in_a_reaction(line):
    blocks, _, _ = deliver(scene(), [], [BEFORE[0], line, *BEFORE[2:]])
    assert blocks[1].text == END[1]
    assert blocks[-1].text.endswith(END[-1])


def test_choose_valid_sentences_before_counting_towards_the_budget():
    lines = "Lan nói lớn. Lan nghĩ đến việc đi xa. Thêm một cảnh. Lan quay phim. Lan mím môi."
    texts, _ = develop(basket(), [lines, *BEFORE[1:]])
    assert texts[0] == "Lan mím môi. " + END[0]


def test_do_not_pad_the_last_beat_or_lose_a_legal_reaction():
    tail = "Lan thở ra. Bà Tâm nghiêng đầu. Lan nhìn lên. Lan nghe ngóng."
    texts, data = develop(basket(duration="3 phút"), [*BEFORE[:3], tail])
    assert data["approved_beats"][-1]["phase"] == "end"
    assert texts[-1] == "Lan thở ra. " + END[-1]


@pytest.mark.parametrize("line", ["Lan nhìn sang mẹ.", "Bà Tâm nhìn con."])
def test_explicit_silence_keeps_the_family_roles_for_nonverbal_reactions(line):
    blocks, data, request = deliver(scene("Không thêm thoại."), [], [BEFORE[0], line, *BEFORE[2:]])
    assert "dialogue" not in request.response_model.model_fields
    assert blocks[1].text == line + " " + END[1]
    assert all(b.kind == "action" for b in blocks)


@pytest.mark.parametrize(("beat", "spoken"), [
    ("Lan xin mẹ cho mượn khung.", "Mẹ cho con mượn khung được không?"),
    ("Lan hỏi: Mẹ muốn thử không?", "Mẹ muốn thử không?"),
])
def test_keep_a_breath_before_an_approved_spoken_request_without_inventing_an_answer(beat, spoken):
    p = scene()
    p.source_screenplay.source_outline.scenes[-1].action = " ".join([END[0], beat, END[-1]])
    blocks, _, _ = deliver(p, [], ["", "Lan hít một hơi.", ""])
    assert [(b.kind, b.text) for b in blocks] == [
        ("action", END[0]), ("action", "Lan hít một hơi."),
        ("dialogue", spoken), ("action", END[-1]),
    ]


def test_dialogue_prefix_does_not_keep_a_dangling_conjunction_before_the_last_line():
    p = scene()
    o = p.source_screenplay.source_outline
    o.source.context.constraints.append('Câu cuối do mẹ hỏi “Con còn ở đây chứ?”. Cắt ngay sau câu này.')
    o.scenes[-1].action += ' Bà Tâm nhìn Lan, rồi hỏi: “Con còn ở đây chứ?”.'
    blocks, _, _ = deliver(p, [], [])
    assert blocks[-2].text.endswith("Bà Tâm nhìn Lan.")
    assert blocks[-1].text == "Con còn ở đây chứ?" and blocks[-1].speaker == "Bà Tâm"


@pytest.mark.parametrize("unearned", [
    "Lan nhìn mẹ, biết bà sắp về.", "Lan nhìn Lan rồi hiểu chuyện.", "Lan nhìn sang mẹ và sắp khóc.",
    "Lan nhìn nan tre đã liền hẳn.", "Lan hít một hơi, tự nhủ sẽ thử lại.",
    "Lan thở ra, biết rằng mình đã thắng.", "Lan nhìn mẹ, chờ bà gật đầu.",
])
def test_do_not_invent_the_resolution_inside_a_look(unearned):
    blocks, _, _ = deliver(scene(), [], [BEFORE[0], unearned, *BEFORE[2:]])
    assert blocks[1].text == END[1]

SOLO = "Cảnh một chỉ có Vân và dừng khi cô hạ kệ xuống, tay vẫn giữ kệ."
JOINT = "Cảnh hai, Vân và bà Minh bàn cách xoay kệ."
END_CUT = "Dừng khi cả hai buông tay."
PROBLEM = "Kệ vướng chân cầu thang khi Vân đẩy một mình."
ARRIVAL = "Bà Minh, mẹ Vân, thấy con đang giữ kệ và sang giúp."


@pytest.mark.parametrize("arrival", [
    ARRIVAL, "Bà Minh thấy Vân vẫn giữ kệ rồi bước tới đỡ.",
    "Bà Minh nhìn thấy con đang giữ chiếc kệ liền lại gần giúp.",
])
def test_keep_the_authored_obstacle_and_reason_for_joining_in_the_assigned_scene(arrival):
    ctx = source(f"Phim ngắn. {PROBLEM} {arrival} Họ cùng xoay kệ.", "Đúng hai cảnh.", SOLO, JOINT, END_CUT)
    assert scene_requirements(ctx) == {"1": [PROBLEM, SOLO], "2": [arrival, JOINT]}
    assert authored_plan_sections(ctx) == {
        "Beginning": PROBLEM + " " + SOLO,
        "Middle": arrival + " " + JOINT,
        "Ending": END_CUT,
    }


@pytest.mark.parametrize("variation", [
    "Nếu " + ARRIVAL, ARRIVAL.replace("thấy", "chưa thấy"), ARRIVAL.replace("sang", "định sang"),
    ARRIVAL.replace("kệ", "rèm"), ARRIVAL.replace("Minh", "Phương"), ARRIVAL.replace("Vân", "Như"),
    ARRIVAL.replace("con", "Tuyết"), ARRIVAL.replace("giúp.", "giúp rồi cả hai buông tay."),
    "Có lẽ " + ARRIVAL, "Cắt khi " + ARRIVAL, ARRIVAL + " " + ARRIVAL,
])
def test_do_not_infer_the_meeting_from_ambiguous_or_conflicting_events(variation):
    ctx = source(f"{PROBLEM} {variation}", "Đúng hai cảnh.", SOLO, JOINT, END_CUT)
    if variation.startswith("Cắt khi"):
        assert authored_plan_sections(ctx) == {}  # An extra cut makes the assignment ambiguous.
    else:
        assert authored_plan_sections(ctx)["Middle"] == JOINT


@pytest.mark.parametrize("opening", [
    "Cảnh một dừng khi cô hạ kệ xuống, tay vẫn giữ kệ.",
    SOLO.replace("Vân", "Vân và bà Minh"), SOLO.replace("kệ", "rổ"),
    SOLO.replace("tay vẫn giữ kệ", "tay không còn giữ kệ"),
    SOLO.replace("tay vẫn giữ kệ", "tay buông khỏi kệ"),
])
def test_no_cast_or_prop_inference_from_an_unspecified_or_conflicting_first_scene(opening):
    ctx = source(f"{PROBLEM} {ARRIVAL}", "Đúng hai cảnh.", opening, JOINT, END_CUT)
    assert scene_requirements(ctx) == {"1": [opening], "2": [JOINT]}


def test_do_not_duplicate_numbered_instructions():
    ctx = source(f"{PROBLEM} {ARRIVAL}", "Đúng hai cảnh.", SOLO, f"Cảnh hai, {ARRIVAL} Hai người xoay kệ.", END_CUT)
    assert authored_plan_sections(ctx)["Middle"].count(ARRIVAL) == 1
