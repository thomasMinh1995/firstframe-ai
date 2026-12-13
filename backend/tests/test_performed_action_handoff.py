"""Regression tests for the outline shown to Writer. No private cases or scoring data."""
import json
import unicodedata
from uuid import uuid4

import pytest

from app.api.routes import projects
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import outline_cut_problem
from app.application.scene_suggestions import cut_sentence, repair_action_cuts
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_staging_scene_evidence import scene, source


END = "cô đặt rổ xuống nền, hai tay vẫn giữ rổ"
SOLO = source("Cảnh một chỉ có Thảo và dừng khi " + END + ".")
CANONICAL = END.capitalize() + "."
OPEN = "Thảo thử nâng rổ."
PLACE = "Thảo đặt rổ xuống nền, hai tay vẫn giữ rổ."


@pytest.mark.parametrize("link", [" và ", " rồi ", ", và "])
@pytest.mark.parametrize("tail", [PLACE, CANONICAL])
def test_attached_solo_cut_keeps_the_complete_preparation(link, tail):
    lead = "Hai vai Thảo run lên"
    row = scene(OPEN + " " + lead + link + tail[0].lower() + tail[1:], "Thảo")
    repair_action_cuts([row], {}, {"1": [END]}, SOLO, {"author_cut_instructions": {}},
                       None, reserved_dialogue=False)
    assert row.action == f"{OPEN} {lead}. {CANONICAL}"
    assert not outline_cut_problem(SOLO, [row])


@pytest.mark.parametrize("tail", [
    "Thảo đặt rổ xuống nền, hai tay vẫn giữ rổ.",
    "Thao đặt rổ xuống nền, hai tay vẫn giữ rổ.",
    "Thảo dat ro xuong nen, hai tay van giu ro.",
    "Thao đặt rổ xuống nền, hai tay vẫn giữ rổ.",
    "Hai tay run lên và cô đặt rổ xuống nền, hai tay vẫn giữ rổ.",
    "Thảo cúi xuống rồi Thảo đặt rổ xuống nền, hai tay vẫn giữ rổ.",
])
def test_earlier_contact_cannot_hide_behind_another_subject_or_missing_diacritics(tail):
    assert outline_cut_problem(SOLO, [scene(f"{OPEN} {tail} {CANONICAL}", "Thảo")])


@pytest.mark.parametrize("prior", [
    "Thảo chưa đặt rổ xuống nền, hai tay vẫn giữ rổ.",
    "Thảo chưa dat ro xuong nen, hai tay van giu ro.",
    "Thảo đặt túi xuống nền, hai tay vẫn giữ rổ.",
    "Thảo đặt rổ xuống kệ, hai tay vẫn giữ rổ.",
    "Thảo định đặt rổ xuống nền, hai tay vẫn giữ rổ.",
])
def test_different_or_pending_event_is_not_a_repeat(prior):
    row = scene(f"{prior} {CANONICAL}", "Thảo")
    assert not outline_cut_problem(SOLO, [row])


@pytest.mark.parametrize("lead", [
    "Hoa khom lưng rồi cô đặt rổ xuống nền, hai tay vẫn giữ rổ.",
    "Thảo cúi xuống rồi Hoa đặt rổ xuống nền, hai tay vẫn giữ rổ.",
    "Thảo định cúi xuống rồi cô đặt rổ xuống nền, hai tay vẫn giữ rổ.",
    "Thảo cúi xuống rồi cô đặt rổ xuống ghế, hai tay vẫn giữ rổ.",
    "Thảo cúi xuống rồi cô đặt rổ xuống nền, hai tay đã rời rổ.",
])
def test_joined_clause_no_guessing_with_multiple_people_or_changed_state(lead):
    assert cut_sentence([lead], END, scene=scene("", "Thảo, Hoa")) is None


def test_ascii_prose_in_a_replacement_does_not_count_as_new_vietnamese_action():
    row = scene(f"Thao buoc ra ngo va dung lai ben ong. Co om lay quai ro. {CANONICAL}", "Thảo")
    assert "có dấu" in outline_cut_problem(SOLO, [row])


CUT = "Cảnh một kết khi bà Ngọc dừng dịch hộp và giữ tay trên nắp."
PAIR = "Cảnh hai, Thảo chuyển đèn khỏi kệ rồi đẩy khay về phía trái."
CONTACT = "Cắt khi hộp vừa chạm mặt kệ phía trái."
HERE = "Bà Ngọc mang hộp tới cạnh kệ."
FINAL = "Bà Ngọc dừng dịch hộp và giữ tay trên nắp."
TRIAL = "Bà Ngọc mang hộp tới thử tìm chỗ trống. Cành cây chắn tầm nhìn."
WHO = "Bà Ngọc, Thảo"


@pytest.mark.parametrize("move", [
    "Bà dịch chuyển chiếc hộp qua lại trên kệ.", "Bà dời hộp sang bên.",
    "Bà thử dịch hộp sang trái.", "Bà đẩy hộp.", "Bà cầm hộp dịch qua phải.",
])
@pytest.mark.parametrize("obstacle", ["Cành cây chặn tầm nhìn.", "Cành cây che phía trước."])
def test_unambiguous_family_title_continues_the_previous_subject(move, obstacle):
    row = scene(f"{HERE} {move} {obstacle} {FINAL}", WHO)
    assert not outline_cut_problem(source(TRIAL, CUT), [row])


@pytest.mark.parametrize("lead,move,cast", [
    (HERE, "Bà dịch hộp.", "Bà Ngọc, Bà Hảo"),
    (HERE, "Bà dịch hộp.", "Bà Hảo, Thảo"),
    (HERE, "Bà Hảo dịch hộp.", WHO),
    (HERE, "Bà chưa dịch hộp.", WHO),
    (HERE, "Bà định dịch hộp.", WHO),
    (HERE, "Bà dừng dịch hộp.", WHO),
    (HERE, "Bà nhìn Thảo dịch hộp.", WHO),
    (HERE, "Bà nói con dịch hộp.", WHO),
    (HERE, "Bà nhờ Thảo dịch hộp.", WHO),
    (HERE, "Bà lật nắp hộp.", WHO),
    (HERE, "Bà dịch đèn.", WHO),
    (HERE, "Bà dịch hộp.", "Thảo"),
    ("Thảo mang hộp đến.", "Bà dịch hộp.", WHO),
    ("Thảo nhìn bà Ngọc.", "Bà dịch hộp.", WHO),
    ("Bà Ngọc nhìn bà Hảo.", "Bà dịch hộp.", "Bà Ngọc, Bà Hảo"),
    ("Bà Ngọc bước vào. Thảo mở nắp.", "Bà dịch hộp.", WHO),
    ("", "Bà dịch hộp.", WHO),
])
def test_ambiguous_role_or_pending_attempt_cannot_establish_movement(lead, move, cast):
    row = scene(f"{lead} {move} Cành cây chặn tầm nhìn. {FINAL}", cast)
    assert outline_cut_problem(source(TRIAL, CUT), [row])


@pytest.mark.parametrize("direction,ok", [
    ("khỏi kệ", True), ("ra khỏi kệ", True), ("tới kệ", False), ("khỗi kệ", False),
    ("về phía kệ", False), ("khỏi kệ và đặt lên bệ", True),
    ("lên kệ", False), ("đến khu khác", True), ("", True),
])
def test_named_origin_is_not_a_destination(direction, ok):
    ctx = source(PAIR)
    row = scene(f"Thảo chuyển đèn {direction} rồi đẩy khay sang trái.", WHO)
    assert (outline_cut_problem(ctx, [scene(HERE), row], target=2) is None) is ok


def test_vietnamese_unicode_composition_does_not_reject_the_true_subject():
    movement = unicodedata.normalize("NFD", "Bà Ngọc dịch hộp.")
    row = scene(f"{movement} {FINAL}", WHO)
    assert not outline_cut_problem(source(CUT), [row])


@pytest.mark.parametrize("preserve", [False, True])
@pytest.mark.parametrize("suffix", [
    "", ", rồi đóng nắp", ", Thảo cúi xuống", "; bà bước đi", ", và khóa hộp",
])
def test_only_verified_rows_survive_and_second_attempt_cuts_once(project_client, monkeypatch, preserve, suffix):  # noqa: F811
    client, _ = project_client
    p = start_project(client)
    url = f"/api/projects/{p['id']}"
    p = client.put(url, json={**payload(p), "response_language": "vi",
        "idea": TRIAL, "constraints": ["Đúng hai cảnh.", CUT, PAIR, CONTACT]}).json()
    p = develop_project(client, p)
    outline = client.post(url + "/scene-outline", json={"revision": p["revision"]}).json()
    seen = []
    first = f"{HERE} Bà dịch hộp qua lại. Cành cây chặn tầm nhìn. {FINAL}"
    invalid = f"{HERE} Cành cây che phía trước. {FINAL}"
    direction = "Thảo dời đèn khỏi kệ rồi đẩy khay sang trái."
    approach = "Bà Ngọc cầm hộp và đưa nó về phía kệ. Hộp vừa chạm mặt kệ phía trái."

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, request):
            data = json.loads(request.input_text)
            seen.append(request.stage)
            if request.stage == "outline_cut_review":
                assert not suffix, "A second action after initial contact is not preparation"
                assert [s["action"] for s in data["scenes"]] == [first, direction + " " + approach]
                return StructuredResult(request.response_model(problem=""), "review")
            assert "focus_scene" not in data
            retry = "handoff_feedback" in data
            if retry:
                assert data.get("preserve_scenes", []) == ([1] if preserve else [])
                assert "Cảnh 2" in data["handoff_feedback"]
            opening = first if preserve != retry else invalid
            second = (direction + f" Bà Ngọc cầm hộp và đặt nó lên kệ{suffix}. Hộp vừa chạm mặt kệ phía trái."
                      if retry else direction.replace("khỏi", "tới") + " " + approach)
            return StructuredResult(request.response_model(scenes=[
                dict(title="Trước", characters=WHO, action=opening),
                dict(title="Sau", characters=WHO, action=second),
            ]), "outline")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    response = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    if suffix:
        assert response.status_code == 422, response.text
        assert seen == ["scene_generation", "scene_generation"]
        return
    assert response.status_code == 200, response.text
    assert seen == ["scene_generation", "scene_generation", "outline_cut_review"]
