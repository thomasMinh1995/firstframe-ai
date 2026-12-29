from uuid import uuid4

import pytest
from test_projects import project_client  # noqa: F401
from test_screenplay_import_contract import SAMPLES
from test_screenplay_selection import select
from test_screenplays import edit

from app.api.routes import projects
from app.api.schemas.screenplay_import import ScreenplayImport


@pytest.mark.parametrize("sample", SAMPLES)
def test_imported_screenplay_lifecycle(project_client, sample):  # noqa: F811
    from app.application.import_project import build_project

    client, provider = project_client
    project = build_project(ScreenplayImport.model_validate(sample))
    assert project.scene_source_is_current and project.screenplay_source_is_current
    assert project.scene_handoff and not project.idea and not project.screenplay_handoff
    script = project.screenplay
    assert script.writing_language == sample["language"]
    assert script.source_outline is not project.scene_outline
    assert project.draft is not project.scene_outline.source.draft
    assert project.scene_outline.source.import_version_id == project.import_version_id
    assert script.scenes[0].source_scene_id == project.scene_outline.scenes[0].id
    assert not any(x.is_author_choice for x in script.provenance.values())
    data = project.model_dump(exclude_computed_fields=True)
    assert "raw_text" not in data
    projects.get_project_store().create(data)
    url = f"/api/projects/{project.id}"
    initial = client.get(url).json()
    history_id = initial["import_version_id"]
    assert initial["screenplay_versions"][0]["id"] == history_id
    payload = edit(initial)
    payload.update(save_mode="autosave", edit_session_id=str(uuid4()))
    payload["screenplay"]["scenes"][0]["blocks"][0]["text"] = "Edited"
    saved = client.put(url, json=payload).json()
    assert saved["screenplay"]["version"] == 2
    assert len(saved["screenplay_versions"]) == 1
    selected = select(client, saved, history_id)[0].json()
    frozen = selected["screenplay_handoff"]
    assert frozen["screenplay"] == initial["screenplay"]
    result = client.get(f"{url}/screenplay-selections/{frozen['id']}/pdf")
    assert result.content.startswith(b"%PDF")
    restored = client.post(
        f"{url}/screenplay-versions/{history_id}/restore", json={"revision": selected["revision"]}
    ).json()
    assert restored["screenplay"]["scenes"] == initial["screenplay"]["scenes"]
    assert restored["screenplay_versions"][-1]["screenplay"] == saved["screenplay"]
    assert client.get(url).json() == restored
    assert not provider.requests


def test_long_index_keeps_order():
    from app.application.import_project import scene_index

    titles = [str(i).ljust(200, "x") for i in range(60)]
    sections = scene_index(titles, "vi")
    assert len(sections) == 2
    assert [s for section in sections for s in section.content.splitlines()] == titles


def test_only_manual_overrides_are_author_input():
    from copy import deepcopy

    from app.application.import_project import build_project

    sample = deepcopy(SAMPLES[0])
    sample["decisions"].append({"from": 4, "speaker": "MẸ HUY"})
    scene = sample["reviewed"]["scenes"][0]
    scene["characters"] = scene["blocks"][0]["speaker"] = "MẸ HUY"
    project = build_project(ScreenplayImport.model_validate(sample))
    block = project.screenplay.scenes[0].blocks[0]
    assert project.screenplay.provenance[f"block:{block.id}:speaker"].is_author_choice
    assert not project.screenplay.provenance[f"block:{block.id}:text"].is_author_choice
