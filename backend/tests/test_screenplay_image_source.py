from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.api.schemas.projects import ProjectResponse
from app.api.schemas.provenance import TextProvenance
from app.application.project_store import ProjectConflict


@pytest.fixture
def project():
    first, second, target = (str(uuid4()) for _ in range(3))
    outline = {
        "id": str(uuid4()),
        "version": 1,
        "scenes": [{"id": first}, {"id": second}],
        "source": {
            "id": str(uuid4()),
            "project_revision": 2,
            "version_id": "current",
            "response_language": "vi",
            "draft": {
                "title": "Cuộc gọi",
                "logline": "",
                "sections": [{"title": "Ending", "purpose": "", "content": "Cắt."}],
            },
            "context": {
                "idea": "Một cuộc gọi.",
                "constraints": ["Giữ kết mở."],
                "clarifications": [],
                "pending_questions": [],
            },
        },
    }
    return ProjectResponse.model_validate(
        {
            "id": str(uuid4()),
            "revision": 7,
            "updated_at": "now",
            "idea": "Ý tưởng mới chưa thuộc nguồn kịch bản.",
            "scene_outline": outline,
            "screenplay": {
                "id": str(uuid4()),
                "version": 3,
                "source_revision": 5,
                "source_outline": outline,
                "scenes": [
                    {
                        "id": target,
                        "source_scene_id": first,
                        "heading": "NỘI. NHÀ",
                        "blocks": [
                            {"id": str(uuid4()), "kind": "action", "text": "  An úp máy.\n"},
                            {
                                "id": str(uuid4()),
                                "kind": "dialogue",
                                "speaker": "An",
                                "text": "Dạ.",
                            },
                        ],
                    },
                    {"id": str(uuid4()), "source_scene_id": second, "blocks": []},
                ],
            },
            "scene_sketches": [
                {
                    "id": str(uuid4()),
                    "scene_id": first,
                    "source_revision": 4,
                    "created_at": "now",
                    "source_content": "m2 snapshot",
                    "source_outline": outline,
                    "prompt": "Phác cảnh dàn cảnh.",
                }
            ],
        }
    )


def test_captures_exact_saved_screenplay_without_relabeling_m2(project):
    from app.application.screenplay_image_source import capture_screenplay_image_source

    script = project.screenplay
    assert script is not None
    scene = script.scenes[0]
    scene_id = scene.id
    provenance_key = f"block:{scene.blocks[0].id}:text"
    script.provenance[provenance_key] = TextProvenance(origin="ai_proposal")
    before = project.model_dump()
    source = capture_screenplay_image_source(project, project.revision, scene_id)
    assert project.model_dump() == before
    assert source.target_scene_id == scene_id != scene.source_scene_id
    assert source.source_revision == project.revision
    assert source.source_screenplay == script
    assert source.source_screenplay.source_outline.source.context.idea == "Một cuộc gọi."
    assert not source.source_screenplay.provenance[provenance_key].is_author_choice

    script.scenes[0].blocks[0].text = "An bước ra cửa."
    script.source_outline.source.context.constraints.clear()
    script.provenance[provenance_key].author_confirmed = True
    assert source.source_screenplay.scenes[0].blocks[0].text == "  An úp máy.\n"
    assert source.source_screenplay.source_outline.source.context.constraints == ["Giữ kết mở."]
    assert not source.source_screenplay.provenance[provenance_key].is_author_choice
    assert project.model_dump()["scene_sketches"] == before["scene_sketches"]


def test_requires_current_revision_and_written_action_in_target(project):
    from app.application.screenplay_image_source import capture_screenplay_image_source

    script = project.screenplay
    assert script is not None
    scene = script.scenes[0]
    with pytest.raises(ProjectConflict):
        capture_screenplay_image_source(project, project.revision - 1, scene.id)
    with pytest.raises(ValueError, match="Không tìm thấy cảnh"):
        capture_screenplay_image_source(project, project.revision, scene.source_scene_id)
    with pytest.raises(ValueError, match="Cần lưu hành động"):
        capture_screenplay_image_source(project, project.revision, script.scenes[1].id)
    scene.blocks[0].text = " \n "
    with pytest.raises(ValueError, match="Cần lưu hành động"):
        capture_screenplay_image_source(project, project.revision, scene.id)
    project.screenplay = None
    with pytest.raises(ValueError, match="Chưa có kịch bản"):
        capture_screenplay_image_source(project, project.revision, scene.id)


def test_reloaded_source_requires_a_screenplay_scene_with_written_action(project):
    from app.api.schemas.projects import ScreenplayImageSource
    from app.application.screenplay_image_source import (
        capture_screenplay_image_source,
        screenplay_image_source_matches,
    )

    script = project.screenplay
    assert script is not None
    scene = script.scenes[0]
    source = capture_screenplay_image_source(project, project.revision, scene.id)
    reloaded = ScreenplayImageSource.model_validate_json(source.model_dump_json())
    assert reloaded == source
    assert screenplay_image_source_matches(reloaded, script)

    stored = source.model_dump()
    with pytest.raises(ValidationError, match="Không tìm thấy cảnh"):
        ScreenplayImageSource.model_validate({**stored, "target_scene_id": scene.source_scene_id})
    with pytest.raises(ValidationError, match="Cần lưu hành động"):
        ScreenplayImageSource.model_validate({**stored, "target_scene_id": script.scenes[1].id})


def test_target_must_link_to_its_frozen_outline_before_and_after_storage(project):
    from app.api.schemas.projects import ScreenplayImageSource
    from app.application.screenplay_image_source import capture_screenplay_image_source

    script = project.screenplay
    assert script is not None
    target = script.scenes[0]
    source = capture_screenplay_image_source(project, project.revision, target.id)
    stored = source.model_dump()
    stored["source_screenplay"]["scenes"][0]["source_scene_id"] = str(uuid4())
    with pytest.raises(ValidationError, match="Thiếu cảnh gốc trong dàn cảnh"):
        ScreenplayImageSource.model_validate(stored)

    target.source_scene_id = str(uuid4())
    with pytest.raises(ValidationError, match="Thiếu cảnh gốc trong dàn cảnh"):
        capture_screenplay_image_source(project, project.revision, target.id)


def test_ignores_save_counters_but_checks_screenplay_content_and_provenance(project):
    from app.application.screenplay_image_source import (
        capture_screenplay_image_source,
        screenplay_image_source_matches,
    )

    script = project.screenplay
    assert script is not None and project.scene_outline is not None
    source = capture_screenplay_image_source(project, project.revision, script.scenes[0].id)
    project.scene_outline.scenes[0].action = "Sửa dàn cảnh riêng."
    script.version += 1
    script.source_revision += 1
    script.source_outline.version += 1
    assert screenplay_image_source_matches(source, script)
    assert not screenplay_image_source_matches(source, None)

    for change in (
        lambda s: setattr(s, "id", str(uuid4())),
        lambda s: s.scenes.reverse(),
        lambda s: setattr(s.scenes[0], "heading", "NGOẠI. SÂN"),
        lambda s: setattr(s.scenes[0].blocks[0], "text", "An cất máy."),
        lambda s: setattr(s.scenes[0].blocks[1], "text", "Em nghe."),
        lambda s: setattr(s.scenes[0].blocks[1], "speaker", "Mẹ"),
        lambda s: setattr(s.scenes[0].blocks[1], "kind", "action"),
        lambda s: s.source_outline.source.context.constraints.clear(),
        lambda s: s.provenance.update(
            {f"block:{s.scenes[0].blocks[0].id}:text": TextProvenance(origin="author_input")}
        ),
    ):
        changed = script.model_copy(deep=True)
        change(changed)
        assert not screenplay_image_source_matches(source, changed)
