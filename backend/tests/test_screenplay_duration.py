from io import BytesIO
import json
from uuid import uuid4

import pytest
from pypdf import PdfReader

from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_scene_outline import scene, update
from test_scene_suggestions import SceneProvider
from test_screenplay_pdf import exported
from test_screenplay_selection import select
from test_screenplays import block, edit, start
from test_screenplay_writing import WritingProvider
from app.api.routes import projects, screenplays


@pytest.mark.parametrize(("choice", "target", "label"), [
    ("Thời lượng mục tiêu: 120 giây.", 120, "2:00"),
    ("Thời lượng mục tiêu: 150 giây.", 150, "2:30"),
    ("Thời lượng mục tiêu: 180 giây.", 180, "3:00"),
    ("Thời lượng mục tiêu: 240 giây.", 240, "4:00"),
    ("Thời lượng mục tiêu: 300 giây.", 300, "5:00"),
    ("Thời lượng mục tiêu: 360 giây.", 360, "6:00"),
    ("Thời lượng mục tiêu: 420 giây.", 420, "7:00"),
    ("Thời lượng mục tiêu: 240-301 giây.", 270, "4:00–5:01"),
    ("Phim ngắn 2–3 phút.", 150, "2:00–3:00"),
    ("Phim ngắn 2 phút 15 giây.", 135, "2:15"),
])
def test_duration_from_author_brief_to_frozen_pdf(project_client, monkeypatch, choice, target, label):
    client, planning = project_client
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    project = client.put(url, json={**payload(project), "response_language": "vi", "constraints": [choice]}).json()
    project = develop_project(client, project)
    plan_request = next(request for request in planning.requests if request.stage == "planning")
    assert f"Plan for {target} seconds." in plan_request.input_text
    result = client.post(url + "/scene-outline", json={"revision": project["revision"]})
    assert result.status_code == 200, result.text
    project = result.json()
    outlining = SceneProvider()
    monkeypatch.setattr(projects, "get_scene_provider", lambda: outlining)
    proposal = client.post(url + "/scene-suggestions", json={
        "revision": project["revision"], "request_id": str(uuid4()), "mode": "list",
    })
    assert proposal.status_code == 200, proposal.text
    assert json.loads(outlining.requests[0].input_text)["target_film_seconds"] == target
    project = client.put(url, json=update(proposal.json(), [scene("Bên bàn ăn")])).json()
    result = start(client, project)
    assert result.status_code == 200, result.text
    project = result.json()

    provider = WritingProvider()
    monkeypatch.setattr(screenplays, "get_screenplay_provider", lambda: provider)
    result = client.post(url + "/screenplay-proposals", json={
        "revision": project["revision"], "request_id": str(uuid4()),
        "target_scene_id": project["screenplay"]["scenes"][0]["id"],
    })
    assert result.status_code == 200, result.text
    project = result.json()
    options = edit(project)
    options["screenplay"]["scenes"][0]["blocks"] = [block()]
    project = client.put(url, json=options).json()
    project = select(client, project)[0].json()
    result = exported(client, project)
    assert result.status_code == 200, result.text
    assert f"Thời lượng mục tiêu · {label}" in PdfReader(BytesIO(result.content)).pages[0].extract_text()
    assert project["screenplay_proposals"][-1]["parameters"]["target_scene_seconds"] == target
    changed = client.put(url, json={**payload(project), "constraints": ["Thời lượng mục tiêu: 150 giây."]}).json()
    assert exported(client, changed).content == result.content


@pytest.mark.parametrize("value", ["119 giây", "421 giây", "420–300 giây", "120.5 giây",
                                    "2 phút 60 giây", "300–421 giây", "5 phút hoặc 6 phút", ""])
def test_reject_bad_duration_before_persistence(project_client, value):
    client, _ = project_client
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    response = client.put(url, json={**payload(project), "constraints": [f"Thời lượng mục tiêu: {value}"]})
    assert response.status_code == 422
    assert client.get(url).json()["revision"] == project["revision"]


def test_edit_clear_and_restore_duration(project_client):
    client, _ = project_client
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    choice = "Target duration: 301 seconds."
    for constraints in ([choice], ["Thời lượng mục tiêu: 4–7 phút."], []):
        response = client.put(url, json={**payload(project), "constraints": constraints})
        assert response.status_code == 200
        project = client.get(url).json()
        assert project["constraints"] == constraints
    conflict = [choice, "Thời lượng mục tiêu: 120–180 giây."]
    assert client.put(url, json={**payload(project), "constraints": conflict}).status_code == 422


def test_explicit_overrides_inferred_and_legacy_is_readable():
    from app.application.film_duration import FilmDuration, film_duration
    assert film_duration("Phim 2–3 phút.", ["Target duration: 7 minutes."]) == FilmDuration(420, 420)
    assert film_duration("Phim ngắn 5 phút 10 giây.", []) == FilmDuration(310, 310)
    assert film_duration("Phim ngắn 2–3 phút.", []) == FilmDuration(120, 180)
    assert film_duration("Chờ 150 giây.", []) is None
    assert film_duration("Phim 150 giây.", ["Phim 300 giây."]) is None
    assert film_duration("Phim 2 phút.", ["Target duration: 421 seconds."]) is None


def test_free_text_labels_do_not_erase_the_authors_selection():
    from app.application.film_duration import FilmDuration, film_duration
    idea = "Thời lượng mục tiêu: 150 giây. Cha về muộn."
    assert film_duration(idea, []) == FilmDuration(150, 150)
    assert film_duration(idea, ["Target duration: 300 seconds."]) == FilmDuration(300, 300)
    assert film_duration("Phim ngắn 2.5 phút.", []) is None
