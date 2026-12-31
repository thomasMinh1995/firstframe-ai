"""Build a complete project in memory. Only the import transaction persists it."""

from datetime import UTC, datetime
from uuid import uuid4

from app.api.schemas.projects import (
    DraftSection,
    ProjectResponse,
    SceneOutline,
    ScenePlanSource,
    Screenplay,
    ScreenplayVersion,
    StoryDraft,
)
from app.api.schemas.provenance import TextProvenance
from app.api.schemas.scenes import Scene
from app.api.schemas.pdf_import import PdfImport
from app.api.schemas.screenplay_import import ScreenplayImport
from app.api.schemas.screenplays import FeatureScriptScene, ScriptBlock, ScriptScene
from app.application.provenance import draft_fields, scene_fields
from app.application.screenplay_import import validate_import


def scene_index(titles, language):
    label = "Mục lục cảnh đã nhập" if language == "vi" else "Imported scene index"
    sections = []
    for title in titles:
        if not sections or len(sections[-1].content) + len(title) + 1 > 10000:
            sections.append(DraftSection(title=label, purpose="", content=title))
        else:
            sections[-1].content += "\n" + title
    return sections


def _unknown(fields):
    return {key: TextProvenance() for key, value in fields.items() if value}


def _opening_heading(request: PdfImport, heading: str) -> bool:
    """A printed heading reused after an opening action is still imported text."""
    lines = request.raw_text.split("\n")
    edited = {edit.line for edit in request.edits}
    started = False
    for row in request.segments:
        if row.scene is not None:
            if row.scene != 0 or row.role != "action":
                break
            started = True
        elif started and row.role == "source" and row.first == row.to:
            if row.first not in edited and lines[row.first - 1] == heading:
                return True
    return False


def build_project(request: ScreenplayImport | PdfImport) -> ProjectResponse:
    reviewed = validate_import(request)
    version = str(uuid4())
    draft = StoryDraft(
        title=reviewed.title,
        logline="",
        sections=scene_index([s.outline_title for s in reviewed.scenes], reviewed.language),
    )
    project = ProjectResponse(
        id=str(uuid4()),
        title=reviewed.title,
        updated_at=datetime.now(UTC).isoformat(),
        response_language=reviewed.language,
        import_version_id=version,
        draft=draft,
        draft_provenance=_unknown(draft_fields(draft)),
    )
    outline_scenes, scenes = [], []
    scene_type = FeatureScriptScene if isinstance(request, PdfImport) else ScriptScene
    for item in reviewed.scenes:
        scene = Scene(
            id=str(uuid4()),
            title=item.outline_title,
            action=item.action,
            characters=item.characters,
        )
        outline_scenes.append(scene)
        scenes.append(
            scene_type(
                id=str(uuid4()),
                source_scene_id=scene.id,
                heading=item.heading,
                blocks=[ScriptBlock(id=str(uuid4()), **b.model_dump()) for b in item.blocks],
            )
        )
    source = ScenePlanSource(
        id=str(uuid4()),
        project_revision=project.revision,
        version_id="current",
        draft=draft.model_copy(deep=True),
        context=project.author_context,
        response_language=reviewed.language,
        import_version_id=version,
        import_schema_version=2 if isinstance(request, PdfImport) else None,
        draft_provenance=project.draft_provenance.copy(),
    )
    project.scene_outline = SceneOutline(
        id=str(uuid4()),
        version=1,
        source=source,
        scenes=outline_scenes,
        provenance=_unknown(scene_fields(outline_scenes)),
    )
    project.screenplay = Screenplay(
        id=str(uuid4()),
        version=1,
        writing_language=reviewed.language,
        source_revision=project.revision,
        source_outline=project.scene_outline.model_copy(deep=True),
        scenes=scenes,
        provenance=_unknown(scene_fields(scenes, screenplay=True)),
    )
    # Approving the structure does not assert authorship of imported text.
    rows = {row.first: row for row in request.segments}
    for decision in request.decisions:
        author = TextProvenance(origin="author_input")
        if decision.scene is not None:
            scene = outline_scenes[decision.scene]
            heading = decision.heading
            if heading and decision.scene == 0 and isinstance(request, PdfImport):
                if _opening_heading(request, heading):
                    heading = None
            for name, value in (
                ("title", decision.outline_title or heading),
                ("action", decision.action),
                ("characters", decision.characters),
            ):
                if value:
                    key = f"m2:{scene.id}:{name}"
                    project.scene_outline.provenance[key] = author
                    project.screenplay.source_outline.provenance[key] = author
            if heading:
                key = f"script:{scenes[decision.scene].id}:heading"
                project.screenplay.provenance[key] = author
        elif decision.speaker:
            row = rows[decision.first]
            block = scenes[row.scene].blocks[row.block]
            project.screenplay.provenance[f"block:{block.id}:speaker"] = author
    project.screenplay_versions = [
        ScreenplayVersion(
            id=version,
            created_at=project.updated_at,
            screenplay=project.screenplay.model_copy(deep=True),
        )
    ]
    return project
