"""A stopped slider is distinct from a moved bag and from a release in a later beat."""
import json
import unicodedata
from uuid import uuid4

import pytest

from app.api.routes import projects
from app.application import scene_suggestions
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import outline_cut_problem
from app.application.scene_evidence import pull_count
from app.application.screenplay_composition import sentences
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_staging_scene_evidence import scene, source


IDEA = "Lan sửa chiếc túi. Cô kéo hai lần, khóa mắc vào vải."
LOCK = "Cảnh một dừng khi Lan chịu dừng tay vì khóa mắc."
FIRST = "Lan dùng ngón tay kéo thanh trượt của khóa kéo dọc đường răng khóa."
SECOND = "Lan kéo mạnh thanh trượt thêm một lần nữa."
STUCK = "Mép vải càng bị kẹp chặt vào rãnh của thanh trượt."
END = "Lan buông tay khỏi thanh trượt và ngồi im lặng."
BODY = f"{FIRST} {SECOND} {STUCK}"
CUT = "Lan dừng tay."


@pytest.mark.parametrize("form", ["NFC", "NFD"])
@pytest.mark.parametrize("instrument", ["ngón tay", "ngón tay cái", "hai ngón tay", "đầu ngón tay"])
def test_instrument_is_not_a_new_subject(form, instrument):
    line = unicodedata.normalize(form, BODY.replace("ngón tay", instrument))
    assert pull_count(sentences(line), "lan") == 2
    assert outline_cut_problem(source(IDEA, LOCK), [scene(line + " " + CUT, "Lan")]) is None


@pytest.mark.parametrize("lead", ["Lan muốn", "Lan không", "Ông Tâm", "Lan nói rằng mình", "Lan chưa"])
def test_unperformed_pull_or_another_actor_does_not_count(lead):
    assert pull_count(sentences(BODY.replace("Lan dùng", lead + " dùng")), "lan") == 1


@pytest.mark.parametrize("stop", [END, "Lan dừng tay và ngồi im lặng.", "Lan dừng tay rồi đứng dậy."])
def test_stored_overrun_is_still_an_error_with_a_useful_location(stop):
    error = outline_cut_problem(source(IDEA, LOCK), [scene(f"{BODY} {stop}", "Lan")])
    assert error and "câu 4" in error and "sau mốc" in error


def repaired(action, lock=LOCK, cast="Lan", idea=IDEA):
    draft = scene(action, cast)
    scene_suggestions.align_generated_hand_stop(draft, [lock.split("khi ")[1][:-1]], [idea, lock])
    return draft.action


@pytest.mark.parametrize("release", ["buông", "thả"])
@pytest.mark.parametrize("part", ["thanh trượt", "con trượt", "đầu khóa"])
@pytest.mark.parametrize("tail", ["", " và ngồi im lặng"])
def test_only_replace_an_overshoot_at_the_named_working_part(release, part, tail):
    body = BODY.replace("thanh trượt", part)
    line = f"{body} Lan {release} tay khỏi {part}{tail}."
    assert repaired(line) == f"{body} {CUT}"


@pytest.mark.parametrize("bad", [
    f"{SECOND} {STUCK} {END}", f"{FIRST} {BODY} {END}",
    f"{FIRST} {SECOND} {END}", f"{BODY} Lan nhìn lên. {END}",
    f"{BODY} {END} Lan khép túi.", f"{BODY} Lan thả tay khỏi quai túi.",
    f"{BODY} Lan buông tay khỏi thanh trượt và kéo thêm một lần.",
    f"{BODY} Lan chưa buông tay khỏi thanh trượt.", f"{BODY} Mẹ thả tay khỏi thanh trượt.",
    f"{BODY} Lan siết tay.", f"{BODY} {CUT} {END}", f"{BODY} {END} {END}",
    f"{BODY} {END}".replace("dùng ngón tay kéo thanh trượt", "kéo cả nắp túi"),
    f"{BODY} {END}".replace("kéo mạnh thanh trượt", "kéo mạnh tay áo"),
    f"{BODY} {END}".replace(STUCK, "Thanh trượt không bị kẹt."),
    f"{BODY} {END}".replace(STUCK, "Thanh trượt đã hết mắc vào vải."),
    f"{BODY} {END}".replace(STUCK, "Thanh trượt mắc vào mép vải rồi tuột ra."),
    f"{BODY} {END}".replace("Lan kéo mạnh", "Mẹ kéo mạnh"),
    f"{BODY} {END}".replace("Lan dùng", "Lan chưa dùng"),
    f"{BODY} {END}".replace(FIRST, f'Lan nói: “{FIRST}”'),
])
def test_insufficient_or_conflicting_evidence_cannot_license_substitution(bad):
    assert repaired(bad) == bad


@pytest.mark.parametrize("kwargs", [
    {"idea": IDEA + " Lan buông tay khỏi thanh trượt trước khi dừng tay."},
    {"idea": "Lan kéo hai lần để mở túi."}, {"cast": "Lan, Ông Hải"},
    {"lock": "Cảnh một dừng khi Lan thả tay khỏi túi."},
    {"lock": "Cảnh một dừng khi Lan dừng tay vì có người đi vào."},
    {"lock": "Cảnh một dừng khi Lan dừng tay và nhìn ba."},
    {"lock": "Cảnh một dừng khi Lan dừng tay vì khóa mắc và đóng túi."},
])
def test_author_condition_cannot_be_replaced_by_a_simpler_one(kwargs):
    line = f"{BODY} {END}"
    assert repaired(line, **kwargs) == line


@pytest.mark.parametrize("bad", [
    "Lan dùng ngón tay kéo cả chiếc túi hai lần.",
    "Lan dùng ngón tay kéo nắp túi. Lan kéo khóa.",
    "Lan dùng ngón tay kéo khóa hai lần. Lan dùng ngón tay kéo khóa lần nữa.",
    "Lan dùng ngón tay kéo khóa hai lần. Lan dừng tay và dùng ngón tay kéo khóa.",
])
def test_negative_examples_at_the_existing_outline_gate(bad):
    assert outline_cut_problem(source(IDEA, LOCK), [scene(bad + " " + CUT, "Lan")])


def test_do_not_invent_a_different_terminal_verb():
    lock = LOCK.replace("chịu dừng tay", "ngừng tay")
    assert repaired(f"{BODY} {END}", lock) == BODY + " Lan ngừng tay."


def test_generated_outline_is_reviewed_once_after_repair_and_other_scene_is_intact(project_client, monkeypatch):
    client, _ = project_client
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    project = client.put(url, json={**payload(project), "idea": IDEA, "response_language": "vi",
        "constraints": ["Đúng hai cảnh.", LOCK, "Cảnh hai, mẹ ngồi xuống."]}).json()
    project = develop_project(client, project)
    outline = client.post(url + "/scene-outline", json={"revision": project["revision"]}).json()
    calls = []
    second = "Bà An ngồi xuống cạnh Lan."

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, request):
            calls.append(request.stage)
            if request.stage == "outline_cut_review":
                scenes = json.loads(request.input_text)["scenes"]
                assert [s["action"] for s in scenes] == [f"{BODY} {CUT}", second]
                return StructuredResult(request.response_model(problem=""), "scenes")
            return StructuredResult(request.response_model(scenes=[
                {"title": "Thử", "characters": "Lan", "action": f"{BODY} {END}"},
                {"title": "Giúp", "characters": "Lan, Bà An", "action": second},
            ]), "scenes")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    result = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert result.status_code == 200, result.text
    assert calls == ["scene_generation", "outline_cut_review"]
