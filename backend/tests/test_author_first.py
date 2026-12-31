"""Author-first API contract, starting without generated analysis or seeded projects."""

from io import BytesIO
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfReader
from test_projects import payload
from test_scene_outline import update
from test_screenplay_selection import select
from test_screenplays import edit, start

from app.application import draft_workflow
from app.infrastructure.gemini_provider import GeminiProvider
from app.infrastructure.ollama_provider import OllamaProvider
from app.infrastructure.openai_provider import OpenAIProvider
from app.infrastructure.scene_images import MfluxSceneProvider
from app.main import create_app

TITLE = "Chiếc ô cũ"
ALLEY = "NGOẠI. NGÕ – CHIỀU"
SHOP = "NỘI. TIỆM XE – CHIỀU"
ARRIVAL = "Lan khép chiếc ô cũ."
RETURN = "Bác treo ô cạnh chiếc áo mưa của con gái."
SPEAKER = "BÁC"
LINE_A = "Mai lại ghé nhé."
LINE_B = "Mai ghé uống trà."


@pytest.fixture(params=["disabled", "ollama"])
def no_generation(request, monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", request.param)
    monkeypatch.setenv("FIRSTFRAME_SCREENPLAY_IMPORT", "false")
    calls = []

    def guard(target, method):
        def reject(*args, **kwargs):
            calls.append(f"{target.__name__}.{method}")
            raise AssertionError(f"Unexpected generation on the manual path: {calls[-1]}")

        monkeypatch.setattr(target, method, reject)

    for provider in (GeminiProvider, OpenAIProvider, OllamaProvider):
        guard(provider, "request_structured")
        guard(provider, "stream_structured")
    guard(OllamaProvider, "local_model_digest")
    guard(MfluxSceneProvider, "generate")
    guard(draft_workflow, "launch")
    yield
    # A caller may catch a provider error and still return a successful response.
    assert calls == []


def checked(response, status=200):
    assert response.status_code == status, response.text
    return response.json()


def write_by_hand(client):
    project = checked(client.post("/api/projects"), 201)
    url = f"/api/projects/{project['id']}"
    for field in ("analysis", "draft", "scene_outline", "screenplay"):
        assert project[field] is None

    idea = "Trời tạnh. Lan đem chiếc ô cũ trả bác sửa xe. " + RETURN
    project = checked(client.put(url, json={**payload(project), "title": "Bài tập", "idea": idea}))
    draft = {
        "title": TITLE,
        "logline": "",
        "sections": [
            {"title": "Beginning", "purpose": "", "content": ARRIVAL},
            {"title": "Middle", "purpose": "", "content": "Lan trả ô cho bác."},
            {"title": "Ending", "purpose": "", "content": RETURN},
        ],
    }
    project = checked(client.put(url, json={**payload(project), "draft": draft}))
    assert project["analysis"] is None
    project = checked(
        client.post(
            f"{url}/scene-outline",
            json={"revision": project["revision"], "source_version_id": "current"},
        )
    )
    scenes = [
        {"id": str(uuid4()), "title": ALLEY, "action": ARRIVAL},
        {"id": str(uuid4()), "title": SHOP, "action": RETURN},
    ]
    project = checked(client.put(url, json=update(project, scenes)))
    project = checked(start(client, project))
    script = project["screenplay"]
    assert script["source_outline"]["source"]["draft"] == draft
    assert script["source_outline"]["source"]["context"]["idea"] == idea
    assert [s["source_scene_id"] for s in script["scenes"]] == [s["id"] for s in scenes]
    assert all(not s["blocks"] for s in script["scenes"])

    body = edit(project)
    first, second = body["screenplay"]["scenes"]
    first["blocks"] = [{"id": str(uuid4()), "kind": "action", "text": ARRIVAL}]
    second["blocks"] = [
        {"id": str(uuid4()), "kind": "action", "text": RETURN},
        {"id": str(uuid4()), "kind": "dialogue", "speaker": SPEAKER, "text": LINE_A},
    ]
    return checked(client.put(url, json=body))


def assert_pdf(client, url, selection_id, line):
    response = client.get(f"{url}/screenplay-selections/{selection_id}/pdf")
    assert response.status_code == 200, response.text
    assert response.headers["content-type"] == "application/pdf"
    pdf = PdfReader(BytesIO(response.content))
    assert pdf.metadata.title == TITLE
    lines = []
    for number, page in enumerate(pdf.pages, start=1):
        page_number, *content = page.extract_text().splitlines()
        assert page_number.strip() == str(number)
        lines.extend(text.strip() for text in content if text.strip())
    assert lines == [TITLE, ALLEY, ARRIVAL, SHOP, RETURN, SPEAKER, line]


def test_manual_project_to_two_saved_pdfs(no_generation):
    with TestClient(create_app()) as client:
        written = write_by_hand(client)
        url = f"/api/projects/{written['id']}"

    with TestClient(create_app()) as client:
        project = checked(client.get(url))
        assert project["screenplay"] == written["screenplay"]
        assert project["screenplay_source_is_current"]
        selected = checked(select(client, project)[0])
        first = selected["screenplay_handoff"]
        assert first["screenplay"] == written["screenplay"]
        assert_pdf(client, url, first["id"], LINE_A)

        body = edit(selected)
        dialogue = body["screenplay"]["scenes"][1]["blocks"][1]
        dialogue["text"] = LINE_B
        revised = checked(client.put(url, json=body))
        assert revised["screenplay"]["scenes"] == body["screenplay"]["scenes"]
        origin = revised["screenplay"]["provenance"][f"block:{dialogue['id']}:text"]
        assert origin["origin"] == "author_input"
        second = checked(select(client, revised)[0])["screenplay_handoff"]
        assert second["id"] != first["id"]
        assert second["screenplay"] == revised["screenplay"]

    with TestClient(create_app()) as client:
        reopened = checked(client.get(url))
        assert reopened["screenplay_selections"] == [first, second]
        assert reopened["screenplay"] == second["screenplay"]
        assert reopened["analysis"] is None
        assert not reopened["answers"] and not reopened["plan_generations"]
        assert checked(client.get(f"{url}/draft-runs")) == []
        assert_pdf(client, url, second["id"], LINE_B)
        assert_pdf(client, url, first["id"], LINE_A)
