from copy import deepcopy
from uuid import uuid4

import pytest
from pydantic import ValidationError
from test_projects import project_client  # noqa: F401

from app.api.routes import projects
from app.api.schemas.projects import ProjectResponse, Screenplay
from app.api.schemas.scenes import SceneOutlineEdit
from app.api.schemas.screenplay_import import ScreenplayImport
from app.api.schemas.screenplays import ScreenplayEdit
from app.application.import_project import build_project
from scripts.long_screenplay_budget import build


def long_snapshot(count=94, blocks=25):
    """Construct stored JSON independently of any future v2 create endpoint."""
    base = build_project(ScreenplayImport.model_validate(build(1, 2, 120, 3, "ề")))
    data = base.model_dump(mode="json", exclude_computed_fields=True)
    outline = data["scene_outline"]
    script = data["screenplay"]
    outline["source"]["import_schema_version"] = 2
    scene = outline["scenes"].pop()
    scene_script = script["scenes"].pop()
    outline["provenance"] = script["provenance"] = {}
    for i in range(count):
        key = str(uuid4())
        title = f"INT. ROOM {i}"
        outline["scenes"].append({**scene, "title": title, "id": key})
        items = [{**scene_script["blocks"][n % 2], "id": str(uuid4())} for n in range(blocks)]
        script["scenes"].append(
            {
                "id": str(uuid4()),
                "source_scene_id": key,
                "heading": title,
                "blocks": items,
            }
        )
    script["source_outline"] = deepcopy(outline)
    data["screenplay_versions"][0]["screenplay"] = deepcopy(script)
    return data


def test_read_stored_long_feature_and_history(project_client, monkeypatch):  # noqa: F811
    monkeypatch.setenv("FIRSTFRAME_SCREENPLAY_IMPORT", "false")
    client, provider = project_client
    data = long_snapshot()
    projects.get_project_store().create(data)
    response = client.get(f"/api/projects/{data['id']}")
    assert response.status_code == 200
    project = response.json()
    assert project["screenplay"]["scenes"] == data["screenplay"]["scenes"]
    assert project["screenplay_versions"][0]["screenplay"] == project["screenplay"]
    assert len(project["scene_outline"]["scenes"]) == 94
    assert project["scene_outline"]["source"]["import_schema_version"] == 2
    assert not provider.requests


def test_v1_and_client_models_do_not_accept_large_snapshots():
    data = long_snapshot(61, 1)
    for key, model in (("screenplay", ScreenplayEdit), ("scene_outline", SceneOutlineEdit)):
        edit = {k: data[key][k] for k in ("id", "version", "scenes")}
        with pytest.raises(ValidationError):
            model.model_validate(edit)
    data["scene_outline"]["source"].pop("import_schema_version")
    with pytest.raises(ValidationError):
        ProjectResponse.model_validate(data)


def test_v1_response_keeps_exact_shape():
    base = build_project(ScreenplayImport.model_validate(build(1, 2, 120, 3, "ề")))
    assert "import_schema_version" not in base.model_dump_json()
    assert (
        ProjectResponse.model_validate_json(base.model_dump_json(exclude_computed_fields=True))
        == base
    )


@pytest.mark.parametrize(
    "count,blocks,valid",
    [
        (300, 1, True),
        (301, 1, False),
        (1, 500, True),
        (1, 501, False),
        (20, 500, True),
        (21, 500, False),
    ],
)
def test_stored_bounds(count, blocks, valid):
    script = long_snapshot(count, blocks)["screenplay"]
    if valid:
        assert len(Screenplay.model_validate(script).scenes) == count
    else:
        with pytest.raises(ValidationError):
            Screenplay.model_validate(script)


@pytest.mark.parametrize("change", ["v1", "missing_id", "duplicate", "single_limit", "total_limit"])
def test_invalid_feature(change):
    script = long_snapshot(4, 201)["screenplay"]
    source = script["source_outline"]["source"]
    if change == "v1":
        del source["import_schema_version"]
    elif change == "missing_id":
        del source["import_version_id"]
    elif change == "duplicate":
        script["scenes"][-1]["blocks"][0]["id"] = script["scenes"][0]["blocks"][0]["id"]
    elif change == "single_limit":
        for block in script["scenes"][0]["blocks"][:20]:
            block["text"] = "a" * 10000
    else:
        for scene in script["scenes"]:
            for block in scene["blocks"][:15]:
                block["text"] = "a" * 10000
    with pytest.raises(ValidationError):
        Screenplay.model_validate(script)


@pytest.mark.parametrize("target", ["current", "history", "selection", "outline"])
def test_source_cannot_reference_another_import(target):
    data = long_snapshot(61, 1)
    current = data["screenplay"]
    if target == "selection":
        data["screenplay_selections"] = [
            {
                "id": str(uuid4()),
                "created_at": data["updated_at"],
                "source_revision": 0,
                "source_version_id": "current",
                "screenplay": deepcopy(current),
            }
        ]
    outline = {
        "current": lambda: current["source_outline"],
        "history": lambda: data["screenplay_versions"][0]["screenplay"]["source_outline"],
        "selection": lambda: data["screenplay_selections"][0]["screenplay"]["source_outline"],
        "outline": lambda: data["scene_outline"],
    }[target]()
    outline["source"]["import_version_id"] = str(uuid4())
    with pytest.raises(ValidationError, match="import reference"):
        ProjectResponse.model_validate(data)
