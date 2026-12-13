import json
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.api.routes import projects as routes
from app.application.ai_provider import ProviderMetadata, StructuredResult
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_scene_outline import scene, update


def brief(client):
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    project = client.put(url, json={**payload(project),
        "idea": "Phim ngắn trong bếp. Cảnh một dừng khi Hà buông tay khỏi chén. "
                "Cảnh hai, mẹ hỏi “Mai con đi à?”. Cắt ngay sau câu này.",
        "constraints": ["Đúng hai cảnh.", "Cảnh một chỉ có Hà."]}).json()
    return url, develop_project(client, project)


@pytest.mark.parametrize(("first", "second", "message"), [
    ("Hà buông tay khỏi chén. Hà quay đi.", "Bà Lan hỏi: “Mai con đi à?”.", "Cảnh 1"),
    ("Hà buông tay khỏi chén.", "Bà Lan hỏi: “Mai con đi à?”. Hà quay đi.", "Cảnh 2"),
    ("Hà buông tay khỏi chén.", "Bà Lan ngồi xuống.", "Cảnh 2"),
    ("Hà buông tay khỏi chén.", "Bà Lan ngồi xuống. Bà hỏi: “Mai con đi à?”.", "Cảnh 2"),
])
def test_handoff_rejects_lost_cut_before_creating_writer(project_client, first, second, message):
    client, _ = project_client
    url, project = brief(client)
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()
    scenes = [
        {**scene("Cảnh một"), "characters": "Hà", "action": first},
        {**scene("Cảnh hai"), "characters": "Hà, Bà Lan", "action": second},
    ]
    saved = client.put(url, json=update(outline, scenes)).json()
    result = client.post(url + "/screenplay", json={"revision": saved["revision"], "request_id": str(uuid4())})
    assert result.status_code == 422 and message in result.json()["detail"]
    assert client.get(url).json()["scene_outline"]["scenes"] == saved["scene_outline"]["scenes"]


def test_model_retries_conflicting_generated_outline_with_cut_feedback(project_client, monkeypatch):
    client, _ = project_client
    url, project = brief(client)
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()
    calls = []

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "scenes")
            calls.append(json.loads(request.input_text))
            final_action = "Bà Lan hỏi: “Mai con đi à?”."
            if len(calls) == 1:
                final_action += " Hà quay đi."
            return StructuredResult(request.response_model(closing_speaker="Bà Lan", scenes=[
                {"title": "Trong bếp", "characters": "Hà", "action": "Hà buông tay khỏi chén."},
                {"title": "Câu hỏi", "characters": "Hà, Bà Lan", "action": final_action},
            ]), "scenes")

    monkeypatch.setattr(routes, "get_scene_provider", Provider)
    result = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert result.status_code == 200, result.text
    assert len(calls) == 2
    assert "Cảnh 2" in calls[-1]["handoff_feedback"]
    assert result.json()["scene_proposals"][-1]["scenes"][-1]["action"].endswith("đi à?”.")


def test_generated_story_plan_cannot_replace_author_scene_count(project_client, monkeypatch):
    client, provider = project_client
    original = provider.request_structured

    def contradict(request):
        response = original(request)
        if request.stage == "planning":
            response.output.story_plan.production_notes.notes = "Sử dụng một cảnh duy nhất. Dùng ánh đèn bàn."
        return response

    monkeypatch.setattr(provider, "request_structured", contradict)
    _, project = brief(client)
    notes = next(section["content"] for section in project["draft"]["sections"]
                 if section["title"] == "Production Notes")
    assert "Đúng 2 cảnh" in notes
    assert "một cảnh duy nhất" not in notes
    assert "Dùng ánh đèn bàn" in notes


def test_story_plan_and_critic_keep_the_authored_scene_ending(project_client, monkeypatch):
    client, provider = project_client
    original = provider.request_structured
    critic_inputs = []

    def contradict(request):
        response = original(request)
        if request.stage == "planning":
            response.output.story_plan.ending.final_image = "Lan đọc thư rồi chạy ra ngõ."
        elif request.stage == "evaluation":
            critic_inputs.append(request.input_text)
        return response

    monkeypatch.setattr(provider, "request_structured", contradict)
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    project = client.put(url, json={**payload(project), "response_language": "vi",
        "idea": "Lan mang một lá thư về nhà.", "constraints": ["Đúng hai cảnh.",
        "Cảnh một kết khi Lan đặt phong thư còn niêm phong xuống bàn.",
        "Cảnh hai, cha tự mở thư. Cắt ở tiếng giấy bật lên. Lan chưa đọc thư."]}).json()
    project = develop_project(client, project)
    parts = {section["title"]: section["content"] for section in project["draft"]["sections"]}
    assert "phong thư còn niêm phong" in parts["Beginning"]
    assert "cha tự mở thư" in parts["Middle"]
    assert "tiếng giấy bật lên" in parts["Ending"] and "Lan chưa đọc thư" in parts["Ending"]
    assert "chạy ra ngõ" not in parts["Ending"]
    assert critic_inputs and all("chạy ra ngõ" not in evidence for evidence in critic_inputs)


def test_generated_outline_reserves_exact_author_dialogue(project_client, monkeypatch):
    client, _ = project_client
    url, project = brief(client)
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(
                    problem="Bà Lan rời bếp sau khi nói.", scene=2,
                    requirement="Cắt ngay sau câu này.", evidence="Bà Lan rời bếp."
                ), "scenes")
            return StructuredResult(request.response_model(
                **({"closing_speaker": "Bà Lan"} if "closing_speaker" in request.response_model.model_fields else {}), scenes=[
                {"title": "Trong bếp", "characters": "Hà", "action": "Hà buông tay khỏi chén."},
                {"title": "Câu hỏi", "characters": "Hà, Bà Lan", "action": "Bà Lan ngồi cạnh Hà."},
            ]), "scenes")

    monkeypatch.setattr(routes, "get_scene_provider", Provider)
    result = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert result.status_code == 200, result.text
    action = result.json()["scene_proposals"][-1]["scenes"][-1]["action"]
    assert action == "Bà Lan ngồi cạnh Hà. Bà Lan hỏi: “Mai con đi à?”."


def test_outline_keeps_order_and_prop_state_from_saved_author_source(project_client, monkeypatch):
    client, _ = project_client
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    first = "Cảnh một dừng khi Mai dừng tay vì con trượt mắc vào vải."
    second = "Cảnh hai, ba gỡ mép vải rồi chà nến trước khi Mai kéo thử."
    state = "Ở cảnh hai, va-li vẫn nằm phía trong ngưỡng cửa."
    project = client.put(url, json={**payload(project),
        "idea": "Mai thu xếp va-li ở lối vào nhà.", "response_language": "vi",
        "constraints": ["Đúng hai cảnh.", first, second, state]}).json()
    project = develop_project(client, project)
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()
    calls = []

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "scenes")
            calls.append(json.loads(request.input_text))
            return StructuredResult(request.response_model(scenes=[
                {"title": "Khóa mắc", "characters": "Mai", "action": "Mai dừng tay."},
                {"title": "Ba giúp", "characters": "Mai, Ba", "action": "Ba gỡ mép vải rồi chà nến. Mai kéo thử."},
            ]), "scenes")

    monkeypatch.setattr(routes, "get_scene_provider", Provider)
    result = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert result.status_code == 200, result.text
    assert calls[0]["author_scene_requirements"] == {"1": [first], "2": [second, state]}


@pytest.mark.parametrize(("before", "after", "status"), [
    ("", "", 200),
    ("", " Người mẹ nhìn con.", 422),
    ("Cuốn sách chạm mặt bàn phía sáng. ", "", 422),
    ("Người mẹ cầm cuốn sách rồi đặt nó xuống chỗ có nắng. ", "", 422),
    ("Người mẹ hạ sách và chạm vào câu cuối. ", "", 422),
    ('Người mẹ hỏi: "Chỗ này sáng hơn à?". ', "", 422),
    ("Cuốn sách chưa chạm mặt bàn phía sáng. ", "", 200),
])
def test_writer_checks_the_saved_action_cut(project_client, before, after, status):
    client, _ = project_client
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    project = client.put(url, json={**payload(project), "response_language": "vi",
        "idea": "Phim ngắn 2–3 phút. Người mẹ và con trai tìm chỗ đọc sách cạnh cửa sổ.",
        "constraints": ["Đúng một cảnh.", "Cắt lúc cuốn sách vừa chạm mặt bàn phía sáng."]}).json()
    project = develop_project(client, project)
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()
    saved = client.put(url, json=update(outline, [
        {**scene("Chỗ đọc mới"), "action": before + "Cuốn sách vừa chạm mặt bàn phía sáng." + after},
    ])).json()
    response = client.post(url + "/screenplay", json={"revision": saved["revision"], "request_id": str(uuid4())})
    assert response.status_code == status
    if status == 422:
        assert "Cảnh 1" in response.json()["detail"]


def test_cut_review_recognizes_quotes_and_two_people_releasing():
    from types import SimpleNamespace
    from app.application.scene_suggestions import OutlineCutReview

    requirement = "Dừng khi chậu đã đứng vững phía trong hiên và hai người buông tay."
    action = "Hai bố con đặt chậu vững phía trong hiên. Họ buông tay."
    scenes = [SimpleNamespace(action=action, characters="Hà, Ông Bình", goal="", transition="")]
    review = OutlineCutReview(problem="Chỉ Hà buông tay.", scene=1, requirement=requirement,
                             evidence=action)
    assert review.grounded_problem(scenes, {"final": [requirement]}) is None
    scenes[0].action = "Hà buông tay."
    review.evidence = "'Hà buông tay.'"
    assert review.grounded_problem(scenes, {"final": [requirement]}) == "Cảnh 1. Chỉ Hà buông tay."


def test_cut_review_requires_evidence_other_than_the_exact_valid_terminal_action():
    from types import SimpleNamespace
    from app.application.scene_suggestions import OutlineCutReview

    requirement = "Cắt lúc tiếng chuông đầu tiên vang lên."
    ending = "Tiếng chuông đầu tiên vang lên."
    scene = SimpleNamespace(action="Lan đặt tay lên nút chuông. " + ending, characters="Lan", goal="")
    review = OutlineCutReview(problem="Thiếu mốc cắt.", scene=1, requirement=requirement, evidence=ending)
    assert review.grounded_problem([scene], {"final": [requirement]}) is None
    review.evidence = scene.action
    assert review.grounded_problem([scene], {"final": [requirement]}) is None
    scene.action += " Lan quay lại."
    review.evidence = "Lan quay lại."
    assert review.grounded_problem([scene], {"final": [requirement]}) == "Cảnh 1. Thiếu mốc cắt."


def test_cut_repair_keeps_the_action_before_an_attached_sound_onset():
    from app.application.scene_suggestions import OutlineCutReview, before_cut

    action = "Lan nhấn nút phát, và âm thanh bắt đầu vang lên."
    assert before_cut([action], 0, "tiếng đầu tiên phát lại") == ["Lan nhấn nút phát."]
    assert before_cut(["Lan đặt chiếc cốc lên bàn."], 0, "chiếc cốc chạm bàn") == ["Lan đưa chiếc cốc về phía bàn."]
    assert OutlineCutReview(problem="Không thấy lỗi. " * 60, scene=0).grounded_problem([], {}) is None


def test_same_placement_before_the_required_prop_state_cannot_reach_writer():
    from app.application.outline_cuts import action_cut_problems

    cut = "Lan đặt chiếc hộp đã cài nắp xuống bàn"
    scene = SimpleNamespace(action=f"Lan đặt hộp lên mặt bàn gỗ rồi cài nắp. {cut}.")
    assert action_cut_problems([scene], {"final": [cut]}, None)


@pytest.mark.parametrize(("stop", "action", "repeats"), [
    ("Lan bấm dừng theo hiệu tay", "Lan nhanh chóng nhấn nút dừng trên máy.", True),
    ("Lan bấm dừng máy chiếu", "Lan nhấn nút dừng đồng hồ.", False),
    ("tiếng đàn đầu tiên phát lại", "Tiếng đàn đầu tiên của bản thu vang lên.", True),
    ("tiếng đàn đầu tiên phát lại", "Tiếng chuông đầu tiên của đồng hồ vang lên.", False),
    ("tiếng đầu tiên phát lại", "Âm thanh bắt đầu vang lên từ loa.", True),
    ("Lan dừng dịch cuốn sổ và giữ ngón tay đánh dấu trang", "Lan dừng dịch sổ.", True),
    ("Lan dừng dịch cuốn sổ và giữ ngón tay đánh dấu trang", "Lan dừng nỗ lực dịch sổ.", True),
    ("chiếc cốc chạm mặt bàn phía cửa", "Lan hạ chiếc cốc xuống mặt bàn ở phía cửa.", True),
    ("chiếc cốc chạm mặt bàn phía cửa", "Lan hạ chiếc cốc đến gần mặt bàn ở phía cửa.", False),
])
def test_cut_repetition_distinguishes_the_event_from_neighbors(stop, action, repeats):
    from app.application.outline_cuts import repeats_cut

    assert repeats_cut(action, stop) is repeats


def test_numbered_section_keeps_its_own_action_cut():
    from types import SimpleNamespace
    from app.application.outline_cuts import action_cuts, cut_instructions

    context = SimpleNamespace(
        idea="Một người cha cùng con nghe băng cũ.", clarifications=[],
        constraints=["Cảnh một, cha lắp băng. Cảnh kết khi nút dừng bật lên. "
                     "Cảnh hai, con ấn nút nghe. Cắt ở tiếng đầu tiên phát ra."],
    )
    assert action_cuts(cut_instructions(context)) == {
        "1": ["nút dừng bật lên"], "2": ["tiếng đầu tiên phát ra"],
    }


@pytest.mark.parametrize("mode", ["list", "develop"])
def test_repairs_only_the_scene_with_an_incorrect_action_cut(project_client, monkeypatch, mode):
    client, _ = project_client
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    first = "Lan đặt phong thư xuống, vẫn để nguyên niêm phong"
    second = "tiếng giấy bật lên"
    project = client.put(url, json={**payload(project), "response_language": "vi",
        "idea": "Lan mang cho cha một phong thư.",
        "constraints": ["Đúng hai cảnh.", f"Cảnh một kết khi {first}.",
                        f"Cảnh hai, cha tự mở thư. Cắt ở {second}."]}).json()
    project = develop_project(client, project)
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()
    saved_first = {"title": "Đặt thư", "characters": "Lan", "action": f"Lan ngồi bên bàn. {first}."}
    if mode == "develop":
        outline = client.put(url, json=update(outline, [{**scene("Đặt thư"), **saved_first}, scene("Mở thư")])).json()
    target = outline["scene_outline"]["scenes"][1]["id"] if mode == "develop" else None
    calls = []

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "scenes")
            data = json.loads(request.input_text)
            calls.append(data)
            if data.get("focus_scene") == 2:
                assert data["opening_state"] == first
                assert data["closing_beat"] == second
                return StructuredResult(request.response_model(scenes=[{
                    "title": "Mở thư", "characters": "Lan, Cha",
                    "action": f"{first}. Cha lần ngón tay dưới mép thư. Tiếng giấy bật lên. Cha mỉm cười.",
                }]), "scenes")
            generated = {"title": "Mở thư", "characters": "Lan, Cha", "action": "Lan xé phong thư. Cha mỉm cười."}
            return StructuredResult(request.response_model(scenes=[saved_first, generated] if mode == "list" else [generated]), "scenes")

    monkeypatch.setattr(routes, "get_scene_provider", Provider)
    result = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": mode,
        "target_scene_id": target,
        "instructions": "Cảnh hai, chỉ cho cha mở thư. Cắt ở tiếng giấy xé bắt đầu.",
    })
    assert result.status_code == 200, result.text
    assert [data.get("focus_scene") for data in calls] == [None, 2]
    scenes = result.json()["scene_proposals"][-1]["scenes"]
    assert result.json()["scene_outline"] == outline["scene_outline"]
    if mode == "list":
        assert scenes[0]["action"] == saved_first["action"]
    assert scenes[-1]["action"] == "Cha lần ngón tay dưới mép thư. Tiếng giấy bật lên."


def test_early_action_in_saved_edit_blocks_writer_without_replacing_outline(project_client):
    client, _ = project_client
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    project = client.put(url, json={**payload(project),
        "response_language": "vi", "idea": "Phim ngắn về hai mẹ con ở nhà. Cảnh một, Mai nhìn ra sân. Cảnh hai, Mai chuyển hộp ra sân rồi kéo xe vào.",
        "constraints": ["Đúng hai cảnh."]}).json()
    project = develop_project(client, project)
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()
    scenes = [
        {**scene("Sân"), "characters": "Mai", "action": "Mai nhìn ra sân. Mai kéo xe vào."},
        {**scene("Cổng"), "characters": "Mai", "action": "Mai chuyển hộp ra sân rồi kéo xe vào."},
    ]
    saved = client.put(url, json=update(outline, scenes)).json()
    result = client.post(url + "/screenplay", json={"revision": saved["revision"], "request_id": str(uuid4())})
    assert result.status_code == 422
    assert "Cảnh 1, câu 2" in result.json()["detail"]
    state = client.get(url).json()
    assert state["scene_outline"] == saved["scene_outline"]
    assert state["revision"] == saved["revision"]
