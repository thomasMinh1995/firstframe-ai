"""The screen must light at the seated beat. The projected light may be the subject."""
import json
from io import BytesIO
from uuid import uuid4

import pytest
from pypdf import PdfReader
from test_author_action_sequence import COUNTER, HALL, brief
from test_draft_runs import drafting  # noqa: F401
from test_outline_action_sequence import SALE, VALID, pair
from test_projects import project_client  # noqa: F401
from test_screenplay_pdf import exported
from test_screenplay_selection import select
from test_writer_action_sequence import DONE, cinema_brief, output

from app.application.ai_provider import StructuredResult
from app.application.outline_cuts import outline_cut_problem

LIGHT = ("Đúng lúc đó, luồng sáng mạnh mẽ từ phía sau phóng thẳng lên màn ảnh rộng phía trước, "
         "thắp sáng cả khán phòng.")
SOURCE = COUNTER + " " + HALL[:-1] + " khi màn ảnh sáng lên."


def check(end):
    return outline_cut_problem(brief(SOURCE), pair(second=VALID + " " + end))


@pytest.mark.parametrize("end", [
    LIGHT, "Ánh sáng máy chiếu rọi lên màn chiếu.",
    "Luồng sáng trắng từ phía sau chiếu thẳng vào màn hình.",
    "Màn ảnh rộng từ từ sáng lên.", "Đúng lúc ấy, màn ảnh được chiếu sáng.",
    "Ánh sáng từ màn ảnh chiếu lên hai khuôn mặt.",
])
def test_screen_is_illuminated(end):
    assert check(end) is None


@pytest.mark.parametrize("end", [
    "Luồng sáng rọi lên hai gương mặt.",
    "Luồng sáng từ máy chiếu soi rõ gương mặt của hai cha con.",
    "Luồng sáng rọi lên hành lang. Màn hình vẫn tối.",
    "Đèn trong phòng bật sáng bên cạnh màn ảnh.",
    "Màn ảnh vẫn tối bên luồng sáng bạc.",
    "Ánh sáng không rọi lên màn ảnh.",
    "Ánh sáng chưa chiếu lên màn hình.",
    "Ba nhìn màn ảnh. Năm phút sau, màn ảnh sáng lên.",
    "Sau đó màn ảnh mới sáng lên.", "Linh nói “Màn ảnh sáng lên”.",
    "Màn ảnh sẽ sáng lên.", "Màn ảnh phản chiếu ánh sáng trong hành lang.",
])
def test_no_substitute_for_the_screen_or_the_timing(end):
    assert check(end)


def test_light_before_seating_is_not_the_authored_cue():
    early = VALID.replace("rồi ngồi", "khi màn ảnh sáng lên. Ba ngồi")
    assert outline_cut_problem(brief(SOURCE), pair(second=early))


@pytest.mark.parametrize("link", ["đúng lúc", "khi", "ngay khi"])
def test_simultaneous_light_may_be_named_first(link):
    text = VALID.replace("rồi ngồi", f". Màn ảnh bừng sáng {link} Ba ngồi")
    assert not outline_cut_problem(brief(SOURCE), pair(second=text))


@pytest.mark.parametrize("action,light", [
    ("Ba cầm hai tấm vé. Hai tiếng tách vang giữa không gian yên ắng khi ba bấm một lỗ trên mỗi tấm vé.",
     "Đúng lúc đó, ánh sáng từ máy chiếu phía sau quét qua đầu họ, rọi luồng sáng trắng rực rỡ lên màn ảnh."),
    ("Ba đưa hai tấm vé giấy lên, cẩn thận bấm một tiếng “tách” dứt khoát vào từng tờ.", LIGHT),
])
def test_automatic_draft_retains_the_generated_scene_through_selected_pdf(drafting, monkeypatch, action, light):
    client, providers = drafting
    url, project = cinema_brief(client)
    lines = [*DONE[:2], action, "Ba ngồi xuống bên con.", light]

    def outline(request):
        return StructuredResult(request.response_model(scenes=[
            dict(title="Quầy vé", location="Quầy vé", action=SALE, characters="Linh, Ba"),
            dict(title="Khán phòng", location="Khán phòng", action=" ".join(lines), characters="Linh, Ba"),
        ]), "scenes")

    def write(request):
        providers[2].requests.append(request)
        first = json.loads(request.input_text)["scene_position"]["number"] == 1
        return StructuredResult(output([SALE] if first else lines, "Quầy vé" if first else "Khán phòng"), "writer")

    monkeypatch.setattr(providers[1], "request_structured", outline)
    monkeypatch.setattr(providers[2], "request_structured", write)
    key = str(uuid4())
    run = url + "/draft-runs/" + key
    assert client.post(url + "/draft-runs", json={"revision": project["revision"], "request_id": key}).is_success
    revision = client.get(run).json()["candidate_revision"]
    assert client.post(run + "/continue", json={"candidate_revision": revision}).is_success
    status = client.get(run).json()
    assert status["status"] == "ready", status
    assert len(providers[2].requests) == 2
    saved = client.post(run + "/adopt", json={"revision": project["revision"],
                        "candidate_revision": status["candidate_revision"]}).json()
    chosen = select(client, saved)[0].json()
    blocks = chosen["screenplay_handoff"]["screenplay"]["scenes"][1]["blocks"]
    assert [b["text"] for b in blocks] == lines
    pdf = PdfReader(BytesIO(exported(client, chosen).content))
    text = " ".join(" ".join(p.extract_text() for p in pdf.pages).split())
    assert action in text and light in text
