"""A hand that comes to rest and an unambiguous listener should not cause a resample."""
import json
import unicodedata
from uuid import uuid4

import pytest

from app.api.routes import projects
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import outline_cut_problem
from app.application.scene_suggestions import _complete_cue
from app.application.short_film_beats import _split_closing
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_staging_scene_evidence import scene, source
from test_stopped_slider import BODY, CUT, IDEA, LOCK, repaired


ATTEMPT = "Lan nắm cần kéo của con trượt khóa và kéo mạnh lên phía trên mép vải."
STUCK = "Con trượt khóa khựng lại ngay đoạn vải gấp khúc."
SECOND = "Lan dùng hai ngón tay giật mạnh cần kéo lần thứ hai."
JAM = "Cần kéo vẫn kẹt chặt vào lớp vải dày của mép va-li."
LEAD = f"{ATTEMPT} {STUCK} {SECOND} {JAM}"
HALT = "Lan thả lỏng tay và dừng hẳn lại."
CAST = ["Lan", "Ông Hải"]
QUESTION = "Khi nào con về?"
GESTURE = "Ông Hải nhìn chiếc va-li rồi ngẩng đầu lên"


@pytest.mark.parametrize("base", [
    LEAD, BODY, LEAD.replace("cần kéo", "tay kéo").replace("Cần kéo", "Tay kéo"),
    LEAD.replace(STUCK + " ", ""), LEAD.replace("con trượt khóa", "thanh trượt khóa"),
])
@pytest.mark.parametrize("name", ["Lan", "Minh"])
@pytest.mark.parametrize("form", ["NFC", "NFD"])
def test_performed_stop_is_grounded_in_the_two_attempts(base, name, form):
    line = unicodedata.normalize(form, (base + " " + HALT).replace("Lan", name))
    idea, lock = IDEA.replace("Lan", name), LOCK.replace("Lan", name)
    result = repaired(line, lock=lock, cast=name, idea=idea)
    assert unicodedata.normalize("NFC", result) == (base + " " + CUT).replace("Lan", name)
    assert not outline_cut_problem(source(idea, lock), [scene(result, name)])


@pytest.mark.parametrize("line", [
    LEAD.replace(ATTEMPT, ""), LEAD.replace(SECOND, ""), LEAD + " Lan kéo cần kéo lần ba.",
    LEAD.replace("nắm", "không nắm"), LEAD.replace("con trượt khóa", "va-li"),
    LEAD.replace("cần kéo lần", "quai túi lần"), LEAD.replace("cần kéo lần", "tay kéo lần"),
    LEAD.replace("Lan dùng", "Tuấn dùng"), LEAD.replace("Lan nắm", "Tuấn nắm"),
    LEAD.replace("Lan dùng", "Lan chưa dùng"), LEAD.replace("vẫn kẹt", "không còn kẹt"),
    LEAD.replace("Cần kéo", "Quai túi"), LEAD.replace("kẹt chặt", "trượt qua"),
    LEAD.replace("lần thứ hai", "ba lần"), LEAD.replace("lần thứ hai", "lần thứ ba"),
    LEAD.replace(JAM, ""), LEAD.replace(JAM, "Lan sắp đặt va-li xuống."),
    LEAD.replace(JAM, JAM + " Lan dừng tay."), LEAD.replace(STUCK, "Lan kéo va-li ra cửa."),
    LEAD.replace(STUCK, "Lan đứng lên bỏ đi."), LEAD.replace(STUCK, "Ông Hải kéo cần kéo."),
    LEAD.replace("và kéo mạnh", "và định kéo mạnh"), LEAD.replace("và kéo mạnh", "và kéo cả va-li"),
    LEAD.replace("và kéo mạnh", "và kéo mạnh quai túi"), LEAD.replace("và kéo mạnh", "và kéo mạnh mép vải"),
    LEAD.replace("và kéo mạnh", "và kéo mạnh hai lần"),
    LEAD.replace("vào lớp vải", "vào dây xích"), LEAD.replace("kẹt chặt", "kẹt nhưng đã thông"),
    LEAD.replace(SECOND, SECOND + " Lan buông tay."),
])
def test_wrong_grip_person_count_or_state_is_not_proof(line):
    action = f"{line.strip()} {HALT}"
    assert repaired(action) == action


@pytest.mark.parametrize("halt", [
    "Ông Hải thả lỏng tay và dừng hẳn lại.", "Lan thả lỏng tay và định dừng hẳn lại.",
    "Lan thả lỏng tay và chưa dừng hẳn lại.", "Lan thả lỏng tay.", "Lan dừng hẳn lại.",
    "Lan thả lỏng tay và dừng hẳn lại rồi bước đi.", HALT + " Lan nhìn xuống.",
    "Lan thả lỏng tay và va-li dừng hẳn lại.", "Lan thả lỏng tay và dừng hẳn lại?",
    "Lan kể lại “Lan thả lỏng tay và dừng hẳn lại.”",
])
def test_no_rest_from_intent_or_another_performer(halt):
    line = LEAD + " " + halt
    assert repaired(line) == line


@pytest.mark.parametrize("options", [
    {"cast": "Lan, Ông Hải"}, {"idea": "Lan đẩy xe."},
    {"lock": LOCK.replace("dừng tay", "thả tay")}, {"lock": LOCK.replace("khóa mắc", "mệt")},
])
def test_do_not_substitute_an_unrelated_stop(options):
    line = LEAD + " " + HALT
    assert repaired(line, **options) == line


@pytest.mark.parametrize("listen", [" Lan", " con", ""])
def test_keep_full_visible_gesture_before_the_last_line(listen):
    cue = GESTURE + " hỏi" + listen
    full = _complete_cue(cue, "Ông Hải", QUESTION, CAST)
    assert full == f'{cue}: “{QUESTION}”.'
    before, final = _split_closing(full, QUESTION, CAST)
    assert before == [GESTURE + "."]
    assert (final.speaker, final.text) == ("Ông Hải", QUESTION)


@pytest.mark.parametrize("cue", [
    "Lan nhìn va-li rồi ngẩng đầu lên hỏi Ông Hải", GESTURE + " hỏi Tuấn",
    GESTURE + " hỏi Ông Hải", GESTURE + " nói Lan", GESTURE + " định hỏi Lan",
    "Ông Hải nhìn va-li rồi Lan ngẩng đầu lên hỏi", "Ông Hải nhìn Lan hỏi rồi ngẩng đầu lên hỏi",
    "Ông Hải nhìn va-li và Lan ngẩng đầu lên hỏi", "Ông Hải nhìn va-li rồi ngẩng đầu lên trả lời và hỏi",
    "Ông Hải nhìn chiếc áo rồi Lan ngẩng đầu lên hỏi", "Ông Hải nhìn cái túi rồi mẹ ngẩng đầu lên hỏi",
    "Ông Hải nhìn chiếc áo Lan rồi ngẩng đầu lên hỏi", "Ông Hải nhìn chiếc áo rồi ngẩng đầu lên hỏi Ba An",
    "Ông Hải nhìn Lan đang ngẩng đầu lên hỏi", "Ông Hải nhìn Lan vừa ngẩng đầu lên hỏi",
])
def test_compound_cue_cannot_hide_a_speaker_change(cue):
    assert _complete_cue(cue, "Ông Hải", QUESTION, CAST) is None


def test_generated_outline_reviews_two_scenes_with_one_generation(project_client, monkeypatch):
    client, _ = project_client
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    project = client.put(url, json={**payload(project), "idea": IDEA, "response_language": "vi",
        "constraints": ["Đúng hai cảnh.", LOCK, f'Câu thoại cuối do ba nói nguyên văn “{QUESTION}”. Cắt ngay sau câu này.']}).json()
    outline = client.post(url + "/scene-outline", json={"revision": develop_project(client, project)["revision"]}).json()
    calls = []

    class Provider:
        metadata = ProviderMetadata("fake", "scenes", {})

        def request_structured(self, request):
            calls.append(request.stage)
            if request.stage == "outline_cut_review":
                a, b = json.loads(request.input_text)["scenes"]
                assert a["action"] == f"{LEAD} {CUT}"
                assert b["action"].endswith(f'{GESTURE} hỏi Lan: “{QUESTION}”.')
                return StructuredResult(request.response_model(problem=""), "scenes")
            return StructuredResult(request.response_model(scenes=[
                {"title": "Thử", "characters": "Lan", "action": f"{LEAD} {HALT}"},
                {"title": "Giúp", "characters": "Lan, Ông Hải",
                 "action": f"Ông Hải gỡ mép vải. {GESTURE} hỏi Lan"},
            ], closing_speaker="Ông Hải"), "scenes")

    monkeypatch.setattr(projects, "get_scene_provider", Provider)
    result = client.post(url + "/scene-suggestions", json={
        "revision": outline["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert result.status_code == 200, result.text
    assert calls == ["scene_generation", "outline_cut_review"]
