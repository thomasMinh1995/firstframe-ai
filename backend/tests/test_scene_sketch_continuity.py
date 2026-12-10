from uuid import uuid4

import pytest

from app.api.routes import projects
from test_projects import project_client  # noqa: F401
from test_scene_outline import update
from test_scene_sketches import sketches  # noqa: F401
from test_screenplays import block, edit, start


@pytest.mark.parametrize("screenplay", [False, True])
def test_image_prompt_uses_current_cast_and_keeps_same_set(sketches, screenplay):
    client, provider, project, _ = sketches
    url = f"/api/projects/{project['id']}"
    first, second = project["scene_outline"]["scenes"]
    first.update(characters="Huy, Bà Lan", title="Cúc lỏng", location="Bàn ăn", time="Tối",
                 action="Huy ngồi một mình. Huy nhìn chiếc cúc lỏng trên áo.",
                 goal="Huy muốn đem áo ra ngoài đường.",
                 staging_choices={"setting": "Bàn gỗ có vân và chiếc áo sơ mi trắng."})
    second.update(characters="Huy, Bà Lan", title="Khâu cúc", location="Bàn ăn", time="Liền sau đó",
                  action="Bà Lan khâu chiếc cúc. Huy giữ áo trên mặt bàn.", staging_choices={})
    changed = client.put(url, json=update(project, [first, second]))
    assert changed.status_code == 200, changed.text

    def mark_ai_suggestion(raw):
        outline = raw["scene_outline"]
        outline["source"]["context"]["idea"] += " FUTURE_STREET_EVENT"
        outline["provenance"][f"m2:{first['id']}:characters"] = {"origin": "ai_proposal"}

    projects.get_project_store().update(project["id"], mark_ai_suggestion)
    project = client.get(url).json()
    scenes = [first, second]
    endpoint = "scene-sketches"
    if screenplay:
        started = start(client, project)
        assert started.status_code == 200, started.text
        body = edit(started.json())
        scenes = body["screenplay"]["scenes"]
        for script_scene, source in zip(scenes, [first, second], strict=True):
            script_scene["heading"] = f"NỘI. BÀN ĂN – {source['time'].upper()}"
            script_scene["blocks"] = [block(text=source["action"])]
        saved = client.put(url, json=body)
        assert saved.status_code == 200, saved.text
        project = saved.json()
        endpoint = "screenplay-sketches/stream"

    for scene in scenes:
        response = client.post(f"{url}/{endpoint}", json={
            "revision": project["revision"], "scene_id": scene["id"],
            "request_id": str(uuid4()), "instructions": "",
        })
        assert response.status_code == 200, response.text[:350]
        project = client.get(url).json()

    opening, ending = provider.requests
    assert "FUTURE_STREET_EVENT" not in opening
    assert "Huy muốn đem áo ra ngoài đường." not in opening
    assert "Bà Lan" not in opening
    assert "Huy" in opening and "Bà Lan" in ending and "Huy" in ending
    assert all("Bàn gỗ có vân và chiếc áo sơ mi trắng." in prompt for prompt in (opening, ending))
    assert "chiếc cúc lỏng" not in ending


def test_keeps_silent_author_cast_and_avoids_reusing_costume_next_day(sketches):
    client, provider, project, _ = sketches
    first, second = project["scene_outline"]["scenes"]
    first.update(characters="Huy, Bà Lan", location="Bàn ăn", time="Tối",
                 action="Huy nhấc chiếc áo lên.",
                 staging_choices={"setting": "Bàn gỗ viền vuông.", "costume": "Huy mặc áo đỏ tối nay."})
    second.update(characters="Huy, Bà Lan", location="Bàn ăn", time="Sáng hôm sau",
                  action="Bà Lan đặt áo lên bàn.", staging_choices={})
    url = f"/api/projects/{project['id']}"
    project = client.put(url, json=update(project, [first, second])).json()
    response = client.post(url + "/scene-sketches", json={
        "revision": project["revision"], "request_id": str(uuid4()), "scene_id": second["id"], "instructions": "",
    })
    assert response.status_code == 200, response.text[:300]
    prompt, = provider.requests
    assert "Huy, Bà Lan" in prompt
    assert "Bàn gỗ viền vuông." in prompt
    assert "Huy mặc áo đỏ tối nay." not in prompt
