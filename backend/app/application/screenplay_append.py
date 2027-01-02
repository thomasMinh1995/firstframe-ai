"""Continue a short screenplay without reconciling edits to earlier scenes."""
from uuid import uuid4

from app.api.schemas.projects import ProjectResponse, Screenplay
from app.api.schemas.provenance import TextProvenance
from app.api.schemas.screenplays import AppendScreenplay, ScriptScene
from app.application.project_store import ProjectConflict
from app.application.provenance import scene_fields


def check_append_replay(project: ProjectResponse, request: AppendScreenplay) -> None:
    # Each replacement archives the previous draft before installing its successor.
    # Use the first occurrence, even if an author later restored an older draft.
    previous = None
    for script in [*(v.screenplay for v in project.screenplay_versions), project.screenplay]:
        if script and script.id == request.request_id:
            target = script.source_outline
            if (previous and (previous.id, previous.version) == (request.screenplay_id, request.screenplay_version)
                    and script.source_revision == request.revision
                    and (target.id, target.version) == (request.outline_id, request.outline_version)
                    and len(script.scenes) > len(previous.scenes)
                    and [s.id for s in script.scenes[:len(previous.scenes)]] == [s.id for s in previous.scenes]):
                return
            raise ProjectConflict
        previous = script
    raise ProjectConflict


def append_screenplay(project: ProjectResponse, request: AppendScreenplay) -> Screenplay:
    current, target = project.screenplay, project.scene_outline
    if (not current or not target or project.import_version_id or target.source.import_version_id
            or (current.id, current.version) != (request.screenplay_id, request.screenplay_version)
            or (target.id, target.version) != (request.outline_id, request.outline_version)):
        raise ProjectConflict

    frozen = current.source_outline
    count = len(frozen.scenes)
    if (target.id != frozen.id or target.source != frozen.source
            or target.version <= frozen.version or len(target.scenes) <= count
            or target.scenes[:count] != frozen.scenes
            or [s.source_scene_id for s in current.scenes] != [s.id for s in frozen.scenes]
            or any(target.provenance.get(k) != frozen.provenance.get(k) for k in scene_fields(frozen.scenes))):
        raise ProjectConflict

    scenes = [s.model_copy(deep=True) for s in current.scenes]
    provenance = current.provenance.copy()
    for source in target.scenes[count:]:
        scene = ScriptScene(id=str(uuid4()), source_scene_id=source.id, heading=source.title)
        scenes.append(scene)
        provenance[f"script:{scene.id}:heading"] = target.provenance.get(
            f"m2:{source.id}:title", TextProvenance())

    # Construct (rather than model_copy/update) to check aggregate text and block limits.
    # The saved target includes the newly allocated time for every scene.
    return Screenplay(id=request.request_id, version=1, source_revision=project.revision,
                      writing_language=current.writing_language, source_outline=target.model_copy(deep=True),
                      scenes=scenes, provenance=provenance)
