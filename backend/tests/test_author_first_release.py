"""CI smoke for the existing pytest job. No prerequisite PR or generated fixture."""
from io import BytesIO

import pytest
from pypdf import PdfReader
from test_projects import payload, project_client  # noqa: F401
from test_scene_outline import scene, update
from test_screenplay_selection import select
from test_screenplays import block, edit, start


def ok(response):
    assert response.status_code in (200, 201), response.text
    return response.json()


@pytest.mark.parametrize("language,idea,title,headings,action,speaker,a,b", [
    ("vi", "Lan trả ô.", "Chiếc ô cũ", ["NGOẠI. NGÕ", "NỘI. TIỆM XE"],
     "Lan khép ô.", "BÁC", "Mai lại ghé nhé.", "Mai ghé uống trà."),
    ("en", "Lan returns an umbrella.", "Rain", ["EXT. STREET", "INT. SHOP"],
     "Lan closes her umbrella.", "SAM", "Come back tomorrow.", "Come back for tea."),
    ("vi", "Lan", "Mưa", ["Ngõ", "Tiệm"], "Lan dừng lại.", "LAN", "Chào bác.", "Cảm ơn bác."),
])
def test_manual_pdf_snapshots_survive_restore(project_client, language, idea, title, headings,
                                              action, speaker, a, b):
    client, provider = project_client
    p = ok(client.post("/api/projects"))
    url = "/api/projects/" + p["id"]
    draft = {"title": title, "logline": "", "sections": [
        {"title": "Beginning", "purpose": "", "content": action}]}
    p = ok(client.put(url, json={**payload(p), "response_language": language,
                                 "idea": idea, "draft": draft}))
    p = ok(client.post(url + "/scene-outline", json={"revision": p["revision"]}))
    scenes = [{**scene(h), "action": action, "staging_choices": {}} for h in headings]
    p = ok(client.put(url, json=update(p, scenes)))
    choices = []
    p = ok(start(client, p))
    for line in (a, b):
        data = edit(p)
        first, last = data["screenplay"]["scenes"]
        first["blocks"] = [block(text=action)]
        last["blocks"] = [{**block("dialogue", line), "speaker": speaker}]
        p = ok(client.put(url, json=data))
        p = ok(select(client, p)[0])
        choices.append(p["screenplay_handoff"])
    assert choices[0]["id"] != choices[1]["id"]
    old = next(v for v in p["screenplay_versions"] if v["screenplay"] == choices[0]["screenplay"])
    p = ok(client.post(url + "/screenplay-versions/" + old["id"] + "/restore",
                       json={"revision": p["revision"]}))
    assert p["screenplay"]["scenes"] == choices[0]["screenplay"]["scenes"]
    assert p["screenplay_selections"] == choices
    for choice, line in zip(choices, (a, b)):
        response = client.get(url + "/screenplay-selections/" + choice["id"] + "/pdf")
        assert response.status_code == 200
        pdf = PdfReader(BytesIO(response.content))
        assert pdf.metadata.title == title
        assert [s.strip() for page in pdf.pages for s in page.extract_text().splitlines() if s.strip()] == [
            "1", title, headings[0], action, headings[1], speaker, line]
    assert ok(client.get(url)) == p
    assert p["analysis"] is None and not p["plan_generations"]
    assert not provider.requests
