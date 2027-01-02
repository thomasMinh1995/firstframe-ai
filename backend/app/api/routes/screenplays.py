from datetime import UTC, datetime
from typing import Literal
from uuid import uuid4

from pydantic import ValidationError

from fastapi import APIRouter, HTTPException, Request

from app.api.ai_usage import AI_REQUEST_DEPENDENCIES
from app.api.assistant_stream import assistant_stream, save_item
from app.application.stream_control import cancellation_point
from app.application.stream_operations import CancellationRequested
from app.api.routes import projects, scene_sketches
from app.api.schemas.projects import ProjectResponse, RevisionRequest, Screenplay, ScreenplayProposal, ScreenplaySelection
from app.api.schemas.screenplays import (
    ScriptScene, StartManualScreenplay, SceneWritingRequest, SelectScreenplay, WritingConfirmation,
)
from app.api.schemas.scenes import SceneId
from app.api.schemas.provenance import TextProvenance

from app.application.ai_provider import ProviderRequestError
from app.application.workflow_tracing import TRACE_ID_HEADER, action, milestone, TracedStoryProvider
from app.application.dataset import capture_workflow, recording_provider
from app.application.progress import progress_listener, progress_step
from app.application.language import resolve_writing_target
from app.application.screenplay_writing import PROMPT_VERSION, ScreenplayContextTooLarge, write_scene
from app.application.outline_cuts import manual_outline_check, outline_cut_problem
from app.application.scene_count import scene_count_bounds
from app.application.screenplay_composition import SceneSourceConflict
from app.api.error_codes import CodedError
from app.application.screenplay_revisions import validate_request
from app.application.screenplay_image_source import screenplay_image_source_matches
from app.infrastructure.provider_factory import create_provider


def get_screenplay_provider():
    return create_provider("writer")


router = APIRouter(prefix="/api/projects", tags=["screenplays"])


def read_source(project: ProjectResponse, source_version_id: str) -> Screenplay:
    script = project.screenplay if source_version_id == "current" else next(
        (v.screenplay for v in project.screenplay_versions if v.id == source_version_id), None)
    if script is None:
        raise HTTPException(404, "Không tìm thấy bản kịch bản đã lưu trong dự án.")
    return script


def kept_illustrations(project: ProjectResponse, script: Screenplay) -> dict[str, str]:
    scenes = {scene.id for scene in script.scenes}
    result = {}
    for sketch in project.screenplay_sketches:
        scene_id = sketch.source.target_scene_id
        if (scene_id in scenes and project.selected_screenplay_sketches.get(scene_id) == sketch.id
                and sketch.status == "ready" and sketch.asset_id
                and screenplay_image_source_matches(sketch.source, script)):
            result[scene_id] = sketch.id
    return result


@router.get("/{project_id}/screenplay-illustrations")
def preview_screenplay_illustrations(project_id: str, source_version_id: Literal["current"] | SceneId):
    with projects.project_errors():
        project = projects.load_project(project_id)
        script = read_source(project, source_version_id)
        return {"revision": project.revision, "source_version_id": source_version_id,
                "screenplay_sketch_ids": kept_illustrations(project, script)}


@router.post("/{project_id}/screenplay-selections", response_model=ProjectResponse)
def select_screenplay(project_id: str, request: SelectScreenplay):
    with projects.project_errors():
        project = projects.load_project(project_id)
        existing = next((s for s in project.screenplay_selections if s.id == request.request_id), None)
        if existing:
            if existing.source_version_id != request.source_version_id:
                raise HTTPException(409, "ID chọn bản đã dùng cho nguồn khác.")
            return project
        if project.revision != request.revision:
            raise projects.ProjectConflict
        script = read_source(project, request.source_version_id)
        incomplete = [str(i + 1) for i, s in enumerate(script.scenes)
            if not s.heading.strip() or not s.blocks or any(
                not b.text.strip() or (b.kind == "dialogue" and not b.speaker.strip()) for b in s.blocks)]
        if incomplete:
            raise CodedError(422, "incomplete_screenplay", "Cảnh chưa hoàn tất: " + ", ".join(incomplete)
                + ". Cần tên cảnh, nội dung khối và người nói cho lời thoại. Bạn vẫn lưu nháp được.")
        if len(project.screenplay_selections) >= 100:
            raise CodedError(422, "selection_limit", "Đã đủ 100 lần chọn nguồn; nguồn đã chọn vẫn giữ, bạn vẫn tự sửa và lưu được.")
        project.screenplay_selections.append(ScreenplaySelection(id=request.request_id,
            created_at=datetime.now(UTC).isoformat(), source_revision=project.revision,
            source_version_id=request.source_version_id, screenplay=script.model_copy(deep=True),
            document_language=script.writing_language, screenplay_sketch_ids=kept_illustrations(project, script)))
        saved = projects.save_project(project)
        milestone("selection", script.source_outline.source.workflow_trace_id, script=script, selection=request.request_id,
                  value=script.scenes, images=saved.screenplay_selections[-1].screenplay_sketch_ids)
        return saved


def selected_pdf_images(project: ProjectResponse, selection: ScreenplaySelection) -> dict[str, bytes | None]:
    sketches = {sketch.id: sketch for sketch in project.screenplay_sketches}
    store = scene_sketches.get_image_store()
    images: dict[str, bytes | None] = {}
    for scene in selection.screenplay.scenes:
        sketch_id = selection.screenplay_sketch_ids.get(scene.id)
        if sketch_id is None:
            continue
        images[scene.id] = None
        sketch = sketches.get(sketch_id)
        if not sketch or sketch.status != "ready" or not sketch.asset_id or sketch.source.target_scene_id != scene.id:
            continue
        try:
            images[scene.id] = store.read(project.id, sketch.asset_id)
        except (OSError, ProviderRequestError):
            continue
    return images


@router.get("/{project_id}/screenplay-selections/{selection_id}/print-review")
def review_print_selection(project_id: str, selection_id: SceneId):
    from fastapi.responses import JSONResponse
    from app.application.print_review import preflight

    with projects.project_errors():
        project = projects.load_project(project_id)
        selection = next((s for s in project.screenplay_selections if s.id == selection_id), None)
        if selection is None:
            raise HTTPException(404, "Không tìm thấy bản kịch bản đã chọn trong dự án.")
        return JSONResponse(preflight(selection), headers={"Cache-Control": "no-store"})


@router.get("/{project_id}/screenplay-selections/{selection_id}/pdf")
def export_screenplay_pdf(project_id: str, selection_id: SceneId, include_images: bool = False):
    from fastapi.responses import Response
    from reportlab.pdfbase.ttfonts import TTFError
    from app.application.screenplay_pdf import render_pdf, filename
    with projects.project_errors():
        project = projects.load_project(project_id)
        selection = next((s for s in project.screenplay_selections if s.id == selection_id), None)
        if selection is None:
            raise HTTPException(404, "Không tìm thấy bản kịch bản đã chọn trong dự án.")
        illustrated = include_images and bool(selection.screenplay_sketch_ids)
        try:
            with action("pdf", selection.screenplay.source_outline.source.workflow_trace_id,
                        selection=selection_id, script=selection.screenplay) as trace:
                images = selected_pdf_images(project, selection) if illustrated else {}
                data = render_pdf(selection, illustrations=images) if illustrated else render_pdf(selection)
                included = {k: selection.screenplay_sketch_ids[k] for k, v in images.items() if v}
                trace.evidence.update(pdf=data, images=included)
        except ValueError as error:
            raise HTTPException(422, str(error)) from error
        except (OSError, TTFError) as error:
            raise CodedError(503, "pdf_download", "Chưa xuất được PDF. Bản đã chọn vẫn giữ; hãy kiểm tra font PDF và thử lại.") from error
        return Response(data, media_type="application/pdf", headers={
            "Content-Disposition": f'attachment; filename="{filename(selection, illustrated=illustrated)}"',
            "Cache-Control": "no-store",
            **({TRACE_ID_HEADER: trace.id} if trace.id else {}),
            "Access-Control-Expose-Headers": "Content-Disposition" + (f", {TRACE_ID_HEADER}" if trace.id else ""),
        })


def _check_manual_start(project: ProjectResponse, confirmation: WritingConfirmation | None) -> None:
    outline = project.scene_outline
    context = outline.source.context
    if confirmation and (confirmation.revision, confirmation.outline_id, confirmation.outline_version) != (
        project.revision, outline.id, outline.version
    ):
        raise projects.ProjectConflict
    if project.import_version_id or outline.source.import_version_id:
        if confirmation:
            raise HTTPException(422, "Không áp dụng xác nhận viết tay cho bản nhập.")
        problem, warnings = outline_cut_problem(context, outline.scenes), {}
    else:
        problem, warnings = manual_outline_check(context, outline.scenes)
    if problem:
        raise HTTPException(422, problem)
    if confirmation:
        if confirmation.codes != list(warnings):
            raise projects.ProjectConflict
        return
    if not warnings:
        return
    expected = WritingConfirmation(revision=project.revision, outline_id=outline.id,
                                   outline_version=outline.version, codes=list(warnings))
    raise CodedError(422, "manual_writing_warning", " ".join(warnings.values()), params={
        "confirmation": expected.model_dump(), "scene_count": len(outline.scenes),
        "minimum_scenes": scene_count_bounds(context)[0],
    })


@router.post("/{project_id}/screenplay", response_model=ProjectResponse)
def start_screenplay(project_id: str, request: StartManualScreenplay):
    with projects.project_errors():
        project = projects.load_project(project_id)
        # A lost response must never create a second blank draft, even after later edits.
        known = [v.screenplay.id for v in project.screenplay_versions]
        if project.screenplay:
            known.append(project.screenplay.id)
        if request.request_id in known:
            return project
        if project.revision != request.revision:
            raise projects.ProjectConflict
        if not project.scene_handoff:
            raise HTTPException(422, "Cần lưu tên và diễn tiến của mọi cảnh trong dàn cảnh trước khi bắt đầu viết kịch bản.")
        outline = project.scene_outline
        projects.require_duration(project, outline.source)
        with action("cut_check", outline.source.workflow_trace_id, timing=outline.source.context,
                    value=outline.scenes, status="unverified" if request.confirmation else "completed"):
            _check_manual_start(project, request.confirmation)
        projects.archive_screenplay(project)
        if request.confirmation:
            project.manual_warning_screenplay_ids.append(request.request_id)
        project.screenplay = Screenplay(
            writing_language=project.writing_targets.outline,
            id=request.request_id, version=1, source_revision=project.revision,
            source_outline=project.scene_outline.model_copy(deep=True),
            scenes=[ScriptScene(id=str(uuid4()), source_scene_id=s.id, heading=s.title)
                    for s in project.scene_outline.scenes])
        project.screenplay.provenance = {
            f"script:{scene.id}:heading": project.scene_outline.provenance.get(
                f"m2:{scene.source_scene_id}:title", TextProvenance())
            for scene in project.screenplay.scenes}
        return projects.save_project(project)


@router.post("/{project_id}/screenplay-versions/{version_id}/restore", response_model=ProjectResponse)
def restore_screenplay(project_id: str, version_id: SceneId, request: RevisionRequest):
    with projects.project_errors():
        project = projects.load_project(project_id, request.revision)
        version = next((v for v in project.screenplay_versions if v.id == version_id), None)
        if version is None or project.screenplay is None:
            raise HTTPException(404, "Không tìm thấy phiên bản kịch bản trong dự án.")
        next_version = max([project.screenplay.version, *[v.screenplay.version for v in project.screenplay_versions]]) + 1
        projects.archive_screenplay(project)
        project.screenplay = version.screenplay.model_copy(deep=True, update={"version": next_version})
        return projects.save_project(project)


@router.post("/{project_id}/screenplay-proposals/stream", dependencies=AI_REQUEST_DEPENDENCIES)
async def stream_scene_writing(project_id: str, request: SceneWritingRequest, http: Request):
    return await assistant_stream(http, project_id, request, "screenplay-proposals", _prepare_writing,
                                  supports_cancel=True)


@router.post("/{project_id}/screenplay-proposals", response_model=ProjectResponse, dependencies=AI_REQUEST_DEPENDENCIES)
def propose_scene(project_id: str, request: SceneWritingRequest):
    return _prepare_writing(project_id, request)()


def _prepare_writing(project_id, request, call=None):
    with projects.project_errors():
        with progress_step("screenplay_source"):
            project = projects.load_project(project_id)
            projects.require_scene_ai(project)
            existing = next((p for p in project.screenplay_proposals if p.id == request.request_id), None)
            if existing:
                if (existing.target_scene_id, existing.instructions, existing.scope, existing.block_ids, existing.review_id, existing.note_id, existing.dialogue_only) != (request.target_scene_id, request.instructions, request.scope, request.block_ids, request.review_id, request.note_id, request.dialogue_only):
                    raise HTTPException(409, "ID tác vụ đã dùng cho cảnh hoặc yêu cầu khác.")
                if call:
                    call.register(existing, replay=True)
                return lambda: project
            if project.revision != request.revision:
                raise projects.ProjectConflict
            script = project.screenplay
            if script is None or not any(s.id == request.target_scene_id for s in script.scenes):
                raise HTTPException(422, "Chọn cảnh trong bản kịch bản đã lưu trước khi viết thử.")
            if any(p.status == "pending" for p in [*project.screenplay_proposals, *project.screenplay_reviews]):
                raise CodedError(409, "revision_pending", "Có lượt viết chưa rõ kết quả. Kiểm tra hoặc bỏ lượt đó trước; không tự chạy lại.")
            if len(project.screenplay_proposals) >= 100:
                raise CodedError(422, "revision_limit", "Đã đủ 100 lượt viết thử; vẫn tự viết và lưu kịch bản được.")
            projects.require_duration(project, script.source_outline.source)
            # Writer uses the frozen source, even after the live outline has been completed.
            frozen = script.source_outline
            if script.id in project.manual_warning_screenplay_ids and (
                problem := outline_cut_problem(frozen.source.context, frozen.scenes)
            ):
                raise HTTPException(422, problem)
            instructions, evidence = validate_request(project, request)
            proposal = ScreenplayProposal(id=request.request_id, created_at=datetime.now(UTC).isoformat(),
                target_language=resolve_writing_target(script.source_outline.source.context.idea, project.response_language),
                source_revision=project.revision, source_content=project.content_key(),
                source_screenplay=script.model_copy(deep=True),
                source_outline=project.scene_outline.model_copy(deep=True) if project.scene_outline else None,
                target_scene_id=request.target_scene_id, instructions=request.instructions, prompt_version=PROMPT_VERSION,
                scope=request.scope, block_ids=request.block_ids, review_id=request.review_id, note_id=request.note_id,
                dialogue_only=request.dialogue_only)
            project.screenplay_proposals.append(proposal)
            if call:
                with progress_step("screenplay_checkpoint"):
                    call.register(proposal, pending=project)
            else:
                projects.save_project(project, "screenplay_checkpoint")
        trace_id = script.source_outline.source.workflow_trace_id

    @projects.project_errors()
    def run():
        nonlocal project, proposal
        try:
            # Preparation committed before the v2 stream listener existed. Relay just that milestone.
            if call and (publish := progress_listener.get()):
                publish({"type": "progress", "stage": "screenplay_checkpoint", "status": "completed"})
            with action("writer", trace_id, script=script, scene=request.target_scene_id), \
                    capture_workflow("screenplay_writing", {"id": project.id, "proposal": proposal.model_dump(mode="json")}) as dataset:
                cancellation_point()
                provider = TracedStoryProvider(recording_provider(get_screenplay_provider()), request.target_scene_id)
                metadata = provider.metadata
                proposal.provider, proposal.model, proposal.parameters = metadata.provider, metadata.model, metadata.parameters
                save_item(project_id, proposal, call)
                with progress_step("screenplay_generation"):
                    generated = write_scene(proposal.model_copy(update={"instructions": instructions}),
                                            provider, review_evidence=evidence, author_instructions=request.instructions,
                                            offer_preview=call.offer_preview if call else None)
                    proposal = generated.model_copy(update={"instructions": request.instructions})
                with progress_step("screenplay_proposal_save"):
                    project = ProjectResponse.model_validate(save_item(project_id, proposal, call, "completed"))
                stored = next(p for p in project.screenplay_proposals if p.id == proposal.id)
                milestone("scene_ready", scene=stored.target_scene_id, value=stored.scene)
                if dataset is not None:
                    dataset.complete({"id": project.id, "proposal": stored.model_dump(mode="json")}, workflow_complete=False)
        except CancellationRequested:
            raise
        except Exception as error:
            from app.application.intent_validation import CONFLICT, IntentConflict, IntentLocation
            proposal.status, proposal.error = "failed", type(error).__name__
            if call and "preview" in call.meta["capabilities"]:
                proposal.scene = None
            if isinstance(error, IntentConflict):
                proposal.error, proposal.error_params = CONFLICT, IntentLocation(**error.params)
            save_item(project_id, proposal, call, "failed")
            if isinstance(error, (ScreenplayContextTooLarge, SceneSourceConflict)):
                raise HTTPException(422, str(error)) from error
            raise
        return project

    return run


@router.post("/{project_id}/screenplay-proposals/{proposal_id}/discard", response_model=ProjectResponse)
def discard_scene_writing(project_id: str, proposal_id: SceneId, request: RevisionRequest):
    with projects.project_errors():
        project = projects.load_project(project_id, request.revision)
        proposal = next((p for p in project.screenplay_proposals if p.id == proposal_id), None)
        if proposal is None:
            raise HTTPException(404, "Không tìm thấy phương án trong dự án.")
        if proposal.status != "applied":
            proposal.status = "discarded"
        return projects.save_project(project)


class ApplyProposal(RevisionRequest):
    scene: ScriptScene | None = None


@router.post("/{project_id}/screenplay-revision-target")
def revision_target(project_id: str, request: SceneWritingRequest):
    from app.application.screenplay_revisions import resolve_target
    with projects.project_errors():
        p = projects.load_project(project_id, request.revision)
        return resolve_target(p, request.instructions, request.target_scene_id)


@router.post("/{project_id}/screenplay-proposals/{proposal_id}/apply", response_model=ProjectResponse)
def apply_proposal(project_id: str, proposal_id: SceneId, request: ApplyProposal):
    from app.api.schemas.projects import ProjectUpdate
    with projects.project_errors():
        p = projects.load_project(project_id)
        proposal = next((r for r in p.screenplay_proposals if r.id == proposal_id), None)
        if proposal is None:
            raise HTTPException(404, "Không tìm thấy phương án.")
        if proposal.status == "applied":
            if request.scene is not None and request.scene != proposal.applied_scene:
                raise projects.ProjectConflict
            return p
        if p.revision != request.revision:
            raise projects.ProjectConflict
        replacement = request.scene or proposal.preview_scene or proposal.scene
        if p.screenplay is None or replacement is None:
            raise projects.ProjectConflict
        script = p.screenplay.model_copy(deep=True)
        script.scenes = [replacement if s.id == proposal.target_scene_id else s for s in script.scenes]
        body = {key:getattr(p,key) for key in ("title","idea","constraints","answers","draft","response_language")}
        try:
            update = ProjectUpdate(**body, revision=p.revision,
                screenplay=script.model_dump(include={"id","version","scenes"}), screenplay_proposal_id=proposal_id,
                screenplay_proposal_previews={proposal_id:replacement})
        except ValidationError as error:
            raise HTTPException(422, "Phương án không khớp giới hạn hoặc ID của toàn bộ kịch bản; bản đang viết vẫn giữ nguyên.") from error
        return projects.update_project(project_id, update)


@router.post("/{project_id}/screenplay-proposals/{proposal_id}/undo", response_model=ProjectResponse)
def undo_proposal(project_id: str, proposal_id: SceneId, request: RevisionRequest):
    from app.application.provenance import scene_fields
    with projects.project_errors():
        p = projects.load_project(project_id)
        proposal = next((r for r in p.screenplay_proposals if r.id == proposal_id), None)
        if proposal is None or proposal.status != "applied" or proposal.applied_scene is None:
            raise HTTPException(409, "Không có lần nhận phương án để hoàn tác.")
        if proposal.undone_revision is not None:
            return p
        if p.revision != request.revision or p.screenplay is None or p.screenplay.id != proposal.source_screenplay.id or p.content_key() != proposal.source_content:
            raise projects.ProjectConflict
        current = next((s for s in p.screenplay.scenes if s.id == proposal.target_scene_id), None)
        if current != proposal.applied_scene or p.screenplay.source_outline != proposal.source_screenplay.source_outline:
            raise CodedError(409, "revision_undo", "Cảnh hoặc nguồn đã sửa sau khi nhận; không ghi đè để hoàn tác.")
        before = next(s for s in proposal.source_screenplay.scenes if s.id == proposal.target_scene_id)
        projects.archive_screenplay(p)
        affected = set(scene_fields([current,before], True))
        p.screenplay.provenance = {**{k:v for k,v in p.screenplay.provenance.items() if k not in affected},
            **{k:v for k,v in proposal.source_screenplay.provenance.items() if k in affected}}
        p.screenplay.scenes = [before.model_copy(deep=True) if s.id == before.id else s for s in p.screenplay.scenes]
        if p.screenplay.scenes == proposal.source_screenplay.scenes:
            p.screenplay.writing_language = proposal.source_screenplay.writing_language
        p.screenplay.version += 1
        try:
            p.screenplay = Screenplay.model_validate(p.screenplay.model_dump())
        except ValidationError as error:
            raise HTTPException(409, "Các ID khối đã được dùng ở nơi khác; không thể hoàn tác an toàn.") from error
        proposal.undone_revision = p.revision + 1
        return projects.save_project(p)
