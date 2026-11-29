"""Capture a saved screenplay scene as the source of an illustration."""

from app.api.schemas.projects import (
    ProjectResponse,
    Screenplay,
    ScreenplayImageSource,
    screenplay_content,
)
from app.application.project_store import ProjectConflict


def capture_screenplay_image_source(
    project: ProjectResponse,
    revision: int,
    target_scene_id: str,
) -> ScreenplayImageSource:
    """Capture from the saved project already loaded under the caller's access check."""
    if revision != project.revision:
        raise ProjectConflict
    screenplay = project.screenplay
    if screenplay is None:
        raise ValueError("Chưa có kịch bản đã lưu.")
    scene = next((item for item in screenplay.scenes if item.id == target_scene_id), None)
    if scene is None:
        raise ValueError("Không tìm thấy cảnh trong kịch bản đã lưu.")
    if not any(block.kind == "action" and block.text.strip() for block in scene.blocks):
        raise ValueError("Cần lưu hành động của cảnh trước khi tạo ảnh.")
    return ScreenplayImageSource(
        source_revision=project.revision,
        source_screenplay=screenplay.model_copy(deep=True),
        target_scene_id=scene.id,
    )


def screenplay_image_source_matches(
    source: ScreenplayImageSource, screenplay: Screenplay | None
) -> bool:
    return screenplay is not None and screenplay_content(
        source.source_screenplay
    ) == screenplay_content(screenplay)
