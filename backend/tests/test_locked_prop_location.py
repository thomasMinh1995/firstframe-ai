"""A location locked by the author must be visible before the first cut."""
import json
import unicodedata
from uuid import uuid4

import pytest

from app.api.routes import projects
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import outline_cut_problem
from test_family_story_turns import REPLY, instrument, parts
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_staging_scene_evidence import scene, source


OPEN = "Lan soạn chiếc túi ở lối vào nhà. Lan dừng tay."
STOP = "Cảnh một dừng khi Lan dừng tay."
POSITION = "Túi vẫn ở phía trong ngưỡng cửa."
QUESTION = "Ông Hải hỏi “Khi nào con đi?”"
CUE = "Cắt ngay sau câu này. Lan chưa trả lời và túi vẫn ở phía trong ngưỡng cửa."
RULES = ["Hai cảnh liên tiếp.", STOP, "Cảnh hai, ông Hải tới giúp.", QUESTION + ". " + CUE]
END = 'Ông Hải đứng cạnh Lan. Ông Hải hỏi: “Khi nào con đi?”.'


def plan(client, provider, monkeypatch, image):
    p = start_project(client)
    url = "/api/projects/" + p["id"]
    idea = "Phim ngắn khoảng 2–3 phút. " + OPEN + " Ông Hải đến. " + QUESTION + ". " + CUE
    p = client.put(url, json={**payload(p), "idea": idea, "constraints": RULES,
                              "response_language": "vi"}).json()
    instrument(provider, monkeypatch, REPLY, (QUESTION, image))
    return url, develop_project(client, p)


@pytest.mark.parametrize("image", [
    "Chiếc túi vẫn ở phía trong ngưỡng cửa và Lan vẫn đứng lặng chưa đáp lời.",
    "Lan lắc đầu.", "Chiếc túi nằm phía ngoài ngưỡng cửa.", None,
])
def test_author_location_is_in_opening_even_if_image_is_discarded(project_client, monkeypatch, image):
    client, provider = project_client
    _, p = plan(client, provider, monkeypatch, image)
    saved = parts(p)
    assert "phía trong ngưỡng cửa" in saved["Beginning"]
    assert saved["Beginning"].endswith("Lan dừng tay.")
    assert saved["Ending"].endswith(QUESTION)
    assert not any(term in saved["Ending"] for term in ["đáp", "lắc", "phía ngoài"])
    critique = next(r for r in provider.requests if r.stage == "evaluation")
    assert saved["Beginning"] in critique.input_text


@pytest.mark.parametrize("misplaced", ["", "Chiếc túi ở phía ngoài ngưỡng cửa. "])
def test_location_repaired_only_on_new_candidate_before_review(project_client, monkeypatch, misplaced):
    client, provider = project_client
    url, p = plan(client, provider, monkeypatch, None)
    outline = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    requests = []
    reviews = []

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, req):
            data = json.loads(req.input_text)
            if req.stage == "outline_cut_review":
                reviews.append(data["scenes"])
                return StructuredResult(req.response_model(problem=""), "fixture")
            requests.append(data)
            prefix = misplaced if len(requests) == 1 else ""
            return StructuredResult(req.response_model(closing_speaker="Ông Hải", scenes=[
                dict(title="Chờ", characters="Lan",
                     action=prefix + "Lan cúi xuống chiếc túi đặt ở ngưỡng cửa. Lan dừng tay."),
                dict(title="Đi", characters="Lan, Ông Hải", action="Ông Hải đứng cạnh Lan."),
            ]), "fixture")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    res = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list"})
    assert res.status_code == 200, res.text[:300]
    assert len(requests) == 1 + bool(misplaced)
    if misplaced:
        assert requests[1]["preserve_scenes"] == [2]
    actions = [s["action"] for s in res.json()["scene_proposals"][-1]["scenes"]]
    assert actions == [s["action"] for s in reviews[0]]
    assert actions == ["Lan cúi xuống chiếc túi đặt ở phía trong ngưỡng cửa. Lan dừng tay.", END]


def problem(first, second=END, *, rules=RULES):
    return outline_cut_problem(source(OPEN, *rules), [scene(first + " Lan dừng tay.", "Lan"), scene(second)])


@pytest.mark.parametrize("position", [
    "Chiếc túi nằm phía trong ngưỡng cửa.", "Lan nhìn chiếc túi đặt ở bên trong ngưỡng cửa.",
    unicodedata.normalize("NFD", POSITION), "Chiếc túi ở trong ngưỡng cửa.",
])
def test_accept_visible_location_once(position):
    assert not problem(position)


@pytest.mark.parametrize("bad", [
    "Chiếc túi ở ngưỡng cửa.", "Túi ở phía ngoài ngưỡng cửa.", "Chiếc túi ở phía trong sân.",
    "Túi không ở phía trong ngưỡng cửa.", "Lan đứng ở phía trong ngưỡng cửa cạnh túi.",
    "Lan nói “Túi ở phía trong ngưỡng cửa.”", "Túi sắp nằm bên trong ngưỡng cửa.",
    "Túi ở bên ngoài ngưỡng cửa. " + POSITION,
])
def test_wrong_or_missing_location_does_not_reach_writer(bad):
    assert "Cảnh 1" in (problem(bad) or "")


@pytest.mark.parametrize("move", [
    "Ông Hải mang chiếc túi ra ngoài ngưỡng cửa.", "Túi chuyển sang phía ngoài ngưỡng cửa.",
    "Túi không còn ở phía trong ngưỡng cửa.", "Chiếc túi nằm ngoài ngưỡng cửa.",
])
def test_later_contradiction_is_not_overwritten(move):
    assert "Cảnh 2" in (problem(POSITION, move + " " + END) or "")


@pytest.mark.parametrize("other", [
    "Ông Hải đi ra ngoài ngưỡng cửa.", "Ông Hải mang hộp ra ngoài ngưỡng cửa.",
    "Lan chưa đưa chiếc túi ra ngoài ngưỡng cửa.", "Ông Hải nhìn ra ngoài ngưỡng cửa.",
])
def test_preserve_other_actor_prop_and_non_events(other):
    assert not problem(POSITION, other + " " + END)


@pytest.mark.parametrize("choice", [
    "Không yêu cầu túi vẫn ở phía trong ngưỡng cửa.", "Lan vẫn ở phía trong ngưỡng cửa.",
    "Túi ở cửa rồi ông Hải mang túi vào trong ngưỡng cửa. Túi vẫn ở phía trong ngưỡng cửa.",
    "Cảnh hai, túi vẫn ở phía trong ngưỡng cửa.", "Có thể túi vẫn ở phía trong ngưỡng cửa.",
])
def test_no_inference_of_static_opening_for_unrelated_or_scoped_choices(choice):
    assert not problem(OPEN.removesuffix(" Lan dừng tay."), rules=[STOP, QUESTION + ".", choice])


@pytest.mark.parametrize("lock", [
    "Túi vẫn ở phía trong ngưỡng cửa và Lan chưa đáp.",
    "Sau câu hỏi, túi vẫn ở phía trong ngưỡng cửa, Lan không trả lời.",
    "Chiếc túi vẫn nằm bên trong ngưỡng cửa.",
    "Túi vẫn ở phía trong ngưỡng cửa.",
])
def test_genuine_lock_is_preserved_regardless_of_position_in_the_sentence(lock):
    assert "Cảnh 1" in (problem("Lan sờ chiếc túi.", rules=[STOP, lock]) or "")


def test_transition_cannot_move_the_prop_after_the_hand_stop():
    ctx = source(OPEN, *RULES)
    first = scene(POSITION + " Lan dừng tay.", "Lan")
    second = scene(END)
    second.id = "two"
    issue = outline_cut_problem(ctx, [first, second], transitions={first.id: "Lan đưa chiếc túi ra ngoài."})
    assert issue and "Cảnh 1" in issue


@pytest.mark.parametrize("motion", [
    "Lan mang chiếc túi ra ngoài rồi quay lại.",
    "Lan xách túi qua cửa.",
    "Lan đặt túi ra bên ngoài ngưỡng cửa.",
    "Chiếc túi được chuyển ra ngoài ngưỡng cửa.",
])
def test_a_move_between_scenes_invalidates_an_otherwise_valid_state(motion):
    assert problem(POSITION, motion + " " + END)


@pytest.mark.parametrize("choice", [
    "Túi vẫn ở phía trong ngưỡng cửa?", "Lan nói “Túi vẫn ở phía trong ngưỡng cửa.”",
    "Nếu được, túi vẫn ở phía trong ngưỡng cửa.",
])
def test_a_question_or_hypothesis_is_not_an_author_assertion(choice):
    assert not problem("Lan chạm vào túi.", rules=[STOP, choice])
