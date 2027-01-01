import asyncio
import json
import logging
from collections import deque
from contextvars import copy_context
from functools import partial
from hashlib import sha256
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from threading import Lock
from typing import TYPE_CHECKING, Literal
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from app.api.ai_usage import AI_REQUEST_DEPENDENCIES
from app.api.story_stream import StoryStream
from app.api.routes.generate import _to_response, get_story_generation_service
from app.api.schemas.projects import (
    AuthorContext,
    ClarificationVersion,
    DraftVersion,
    FeedbackSource,
    PlanGeneration,
    ProjectResponse,
    ProjectSummary,
    ProjectUpdate, FeatureOutlineEdit, FeatureScreenplayEdit,
    RevisionRequest,
    StoryDraft,
    ScreenplayVersion,
    SceneOutline,
    SceneOutlineVersion,
    ScenePlanSource,
    SceneProposal,
    author_context,
)
from app.api.schemas.scenes import StartSceneOutline, SceneSuggestionRequest
from app.application.scene_staging import PROMPT_VERSION as STAGING_PROMPT_VERSION, suggest_staging
from app.api.schemas.story import AnalysisNoteResponse, AnalysisResponse, EvaluationResponse
from app.application.adoption_language import check_outline_choice, check_screenplay_choice, check_staging_choice
from app.application.ai_provider import (
    MalformedProviderResponseError,
    MissingProviderConfigurationError,
    ProviderRequestError,
    ProviderTimeoutError,
    ProviderError,
)
from app.application.dataset import capture_workflow, recording_provider
from app.application.draft_run_store import DraftUnavailable
from app.application.outline_cuts import align_production_scene_count
from app.application.scene_suggestions import PROMPT_VERSION, suggest_scenes
from app.application.provenance import attribute_edits, scene_fields, draft_fields, ai_draft
from app.infrastructure.provider_factory import create_provider, outline_reviewer
from app.runtime import InvalidStageModel
from app.application.clarification import MAX_CHOICES, conversation_questions
from app.api.error_codes import CodedError, error_payload
from app.application.language import LanguageSelectionRequired, resolve_writing_target, writing_language_name
from app.application.progress import checkpoint_listener, progress_listener, report_progress, progress_step
from app.application.stream_control import StreamCancelled, cancellation_point
from app.application.stream_operations import CancellationRequested
from app.application.project_store import ProjectConflict, ProjectNotFound, ProjectStore
from app.application.review_failure import critic_error_code
from app.application.revision_review import review_context
from app.application.film_duration import target_for
from app.application.workflow_tracing import (
    action, milestone, workflow_enabled, TracedStoryProvider,
    TRACE_ID_HEADER, PlanTrace, prepare_plan_trace, trace_plan_request, trace_saved_plan, trace_step, tracing_enabled,
)
from app.core.artifacts import Constraint, PlanSection, StoryPlanArtifact

if TYPE_CHECKING:
    from app.api.assistant_stream import AssistantCall

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.post("/{project_id}/scene-suggestions/stream", dependencies=AI_REQUEST_DEPENDENCIES)
async def stream_scene_suggestions(project_id: str, request: SceneSuggestionRequest, http: Request):
    from app.api.assistant_stream import assistant_stream
    return await assistant_stream(http, project_id, request, "scene-suggestions", _prepare_suggestions,
                                  supports_cancel=True)


@router.post("/{project_id}/{operation}/stream", dependencies=AI_REQUEST_DEPENDENCIES)
async def stream_project_operation(
    project_id: str, operation: Literal["analyze", "clarify", "plan", "review"], request: RevisionRequest,
    checkpoints: bool = False, proposal_only: bool = False, http: Request = None,
):
    trace = (await asyncio.to_thread(prepare_project_trace, project_id)
             if operation == "plan" and tracing_enabled() else PlanTrace())

    async def start():
        with project_errors():
            call = await asyncio.to_thread(StoryStream.start, http, get_project_store(), project_id,
                                           operation, request, checkpoints, proposal_only) if http else None
        if operation == "plan":
            work = partial(_plan_project, project_id, request, proposal_only, _trace=trace, stream=call)
        elif operation == "review":
            work = partial(_review_project, project_id, request, stream=call)
        else:
            work = partial(_analyze_project, project_id, request, operation == "clarify", stream=call)
        return project_stream(partial(call.run, work) if call else work, protocol=call,
                              checkpoints=checkpoints and operation == "plan", trace_id=trace.id)

    # Once admitted, losing the HTTP request cannot strand a running claim.
    return await asyncio.shield(start())


def project_stream(action, *, checkpoints: bool = False, trace_id: str | None = None,
                   protocol=None, preview=None) -> StreamingResponse:
    events = deque(maxlen=32 if protocol else None)
    ready = asyncio.Event()
    lock = Lock()
    closed = False
    loop = asyncio.get_running_loop()

    def work():
        def publish(event):
            if protocol and event["type"] == "progress":
                protocol.progress(event)
            with lock:
                if closed:
                    return
                if preview and preview.enabled and not preview.enqueue(events, event):
                    return
                if not events:
                    loop.call_soon_threadsafe(ready.set)
                if protocol and len(events) == events.maxlen:
                    # Only progress can be evicted. A committed checkpoint must reach a slow reader.
                    del events[next(i for i, queued in enumerate(events) if queued["type"] == "progress")]
                events.append(event)

        if preview:
            protocol.offer_preview = partial(preview.offer, publish)
        token = progress_listener.set(publish)
        checkpoint_token = checkpoint_listener.set(publish if checkpoints else None)
        try:
            result = action()
            publish({"type": "result", "project": result.model_dump(mode="json")})
        except StreamCancelled:
            if protocol and "cancel" in protocol.meta["capabilities"]:
                publish({"type": "cancelled"})
            else:
                publish({"type": "error", "code": "request_failed"})
        except HTTPException as error:
            payload = error_payload(error)
            if protocol:
                payload.pop("detail", None)
            publish({"type": "error", **payload})
        except Exception:
            if not protocol:
                logging.getLogger(__name__).exception("Streamed project operation failed")
            publish({"type": "error", "code": "request_failed", "detail": "Không hoàn tất được thao tác. Hãy mở lại dự án để kiểm tra nội dung đã lưu."})
        finally:
            if preview:
                preview.offer(None, False)
                protocol.offer_preview = None
            checkpoint_listener.reset(checkpoint_token)
            progress_listener.reset(token)

    # A v2 checkpoint has already been committed. Start even if nobody reads the first byte.
    started = loop.run_in_executor(None, copy_context().run, work) if protocol else None

    async def stream():
        nonlocal closed
        task = started or asyncio.create_task(asyncio.to_thread(work))
        try:
            if preview:
                await preview.negotiate()
            if protocol:
                sequence = 0
                yield json.dumps(protocol.meta) + "\n"
            while True:
                try:
                    await asyncio.wait_for(ready.wait(), timeout=15)
                except TimeoutError:
                    yield "\n"
                    if not preview or not preview.enabled or preview.revoked:
                        continue
                    event = {"type": "heartbeat"}
                else:
                    with lock:
                        event = events.popleft()
                        if not events:
                            ready.clear()
                frames = [event]
                if preview and preview.enabled and event["type"] != "progress":
                    frames = await asyncio.to_thread(preview.deliver, event)
                for frame in frames:
                    if len(frames) > 1 and frame["type"] == "result":
                        # A slow reader may have lost access while receiving the retraction.
                        frame, = await asyncio.to_thread(preview.deliver, frame)
                    if protocol:
                        sequence += 1
                        frame = dict(frame, sequence=sequence, request_id=protocol.request.request_id)
                    yield json.dumps(frame, ensure_ascii=False) + "\n"
                    if frame["type"] in {"result", "error", "cancelled"}:
                        return
        finally:
            with lock:
                closed = True
                events.clear()
            # The existing operation finishes saving even if the browser disconnects.
            await asyncio.shield(task)

    headers = {"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}
    if protocol:
        headers["Cache-Control"] = "no-store, no-transform"
    if trace_id is not None:
        headers[TRACE_ID_HEADER] = trace_id
    return StreamingResponse(stream(), media_type="application/x-ndjson", headers=headers)


def prepare_project_trace(project_id):
    trace = prepare_plan_trace()
    if trace.id and workflow_enabled():
        try:
            trace.id = load_project(project_id).workflow_trace_id or trace.id
        except Exception:  # noqa: BLE001
            return PlanTrace()  # The handler performs the authoritative read and reports errors.
    return trace


def get_project_store() -> ProjectStore:
    return ProjectStore(Path(__file__).resolve().parents[3] / ".data" / "projects.sqlite3")


@contextmanager
def project_errors():
    from app.application.author_sequence import PlanActionConflict
    from app.application.scene_count import SceneCountConflict
    try:
        yield
    except ProjectNotFound as error:
        raise HTTPException(404, "Project not found.") from error
    except LanguageSelectionRequired as error:
        raise HTTPException(422, str(error)) from error
    except SceneCountConflict as error:
        raise HTTPException(422, str(error)) from error
    except DraftUnavailable as error:
        raise HTTPException(503, str(error), headers={"Retry-After": "15"}) from error
    except CancellationRequested:
        raise
    except ProjectConflict as error:
        raise HTTPException(
            409, "Dự án đã thay đổi ở cửa sổ khác. Hãy tải bản sao trước khi mở lại dự án."
        ) from error
    except InvalidStageModel as error:
        raise HTTPException(503, "Cấu hình FIRSTFRAME_STAGE_MODELS thiếu, sai hoặc trùng công đoạn.") from error
    except MissingProviderConfigurationError as error:
        raise HTTPException(
            503, "Chưa cấu hình AI hoặc chưa cài model Ollama. Hãy kiểm tra cấu hình backend."
        ) from error
    except ProviderTimeoutError as error:
        raise HTTPException(
            504, "AI phản hồi quá lâu. Nội dung đã lưu vẫn được giữ; hãy thử lại."
        ) from error
    except PlanActionConflict as error:
        raise HTTPException(502, str(error)) from error
    except (ProviderRequestError, MalformedProviderResponseError) as error:
        raise HTTPException(502, "Chưa nhận được phản hồi hợp lệ từ AI. Hãy thử lại.") from error


def load_project(project_id: str, revision: int | None = None) -> ProjectResponse:
    project = ProjectResponse.model_validate(get_project_store().get(project_id))
    if workflow_enabled() and not project.workflow_trace_id:
        # Pre-tracing projects have no stored run until the first successful save.
        project.workflow_trace_id = sha256(f"manual/{project_id}".encode()).hexdigest()[:32]
    if revision is not None and project.revision != revision:
        raise ProjectConflict
    return project


def save_project(project: ProjectResponse, stage: str = "saving", *, stream: StoryStream | None = None,
                 assistant: "AssistantCall | None" = None) -> ProjectResponse:
    with progress_step(stage):
        if stage != "autosaving":
            project.edit_sessions = {}
        data = project.model_dump(exclude_computed_fields=True)
        if assistant:
            if not assistant.worker:
                raise ProjectConflict
            return ProjectResponse.model_validate(assistant.store.save_pending(
                assistant.request.request_id, assistant.worker, data))
        if stream:
            return ProjectResponse.model_validate(stream.store.save_story(
                stream.request.request_id, stream.worker, data, checkpoint=stage == "plan_checkpoint"))
        return ProjectResponse.model_validate(get_project_store().save(data, project.revision))


def dataset_snapshot(project: ProjectResponse) -> dict[str, object]:
    return project.model_dump(mode="json", exclude={
        "writing_targets",
        "last_save_id", "last_save_revision", "last_save_fingerprint", "edit_sessions",
        "versions", "clarification_history", "plan_generations", "applicable_plan_ids",
        "scene_proposals", "staging_proposals", "applicable_scene_proposal_ids",
        "scene_sketches", "selected_scene_sketches", "applicable_sketch_ids",
        "screenplay_sketches", "selected_screenplay_sketches", "applicable_screenplay_sketch_ids",
        "screenplay", "screenplay_versions", "screenplay_source_is_current", "manual_warning_screenplay_ids",
        "screenplay_proposals", "applicable_screenplay_proposal_ids",
        "screenplay_reviews", "current_screenplay_review_ids",
        "screenplay_selections", "screenplay_handoff",
    })


def constraints_for(project: ProjectResponse) -> tuple[Constraint, ...]:
    return tuple(
        Constraint(name=f"constraint-{i}", value=value)
        for i, value in enumerate(project.constraints)
    )


def attach_feedback_source(project: ProjectResponse, context: AuthorContext) -> None:
    assert project.feedback is not None and project.draft is not None
    project.reviewed_content = project.content_key()
    project.feedback_source = FeedbackSource(
        project_id=project.id, artifact_id=project.feedback.artifact_id,
        revision=project.revision, content_key=project.reviewed_content,
        context=context.model_copy(deep=True), draft=project.draft.model_copy(deep=True),
    )


def add_version(project: ProjectResponse) -> None:
    if project.draft is not None:
        version = DraftVersion(
            workflow_trace_id=project.workflow_trace_id,
            response_language=project.response_language,
            id=str(uuid4()),
            created_at=datetime.now(UTC).isoformat(),
            idea=project.idea,
            constraints=project.constraints,
            questions=project.analysis.missing_information if project.analysis else [],
            answers=project.answers,
            clarifications=dict(project.creator_answers()),
            draft=project.draft.model_copy(deep=True),
            draft_provenance=project.draft_provenance.copy(),
            feedback=project.feedback if project.feedback_is_current else None,
            feedback_source=project.feedback_source.model_copy(deep=True)
            if project.feedback_is_current and project.feedback_source else None,
        )
        if project.versions and project.versions[-1].model_dump(
            exclude={"id", "created_at"}
        ) == version.model_dump(exclude={"id", "created_at"}):
            return
        project.versions.append(version)


def archive_clarifications(project: ProjectResponse, answers: list[str] | None = None) -> None:
    answers = project.answers if answers is None else answers
    clarifications = dict(project.creator_answers(answers))
    if not clarifications:
        return
    version = ClarificationVersion(
        response_language=project.response_language,
        id=str(uuid4()),
        created_at=datetime.now(UTC).isoformat(),
        idea=project.idea,
        constraints=project.constraints,
        questions=project.analysis.missing_information if project.analysis else [],
        answers=answers,
        clarifications=clarifications,
    )
    if project.clarification_history and project.clarification_history[-1].model_dump(
        exclude={"id", "created_at"}
    ) == version.model_dump(exclude={"id", "created_at"}):
        return
    project.clarification_history.append(version)


@router.get("", response_model=list[ProjectSummary])
def list_projects(request: Request):
    return get_project_store().list(owner_uid=request.state.owner_uid)


@router.post("", response_model=ProjectResponse, status_code=201)
def create_project(request: Request):
    project = ProjectResponse(id=str(uuid4()), updated_at=datetime.now(UTC).isoformat())
    return get_project_store().create(project.model_dump(exclude_computed_fields=True), owner_uid=request.state.owner_uid)


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: str):
    with project_errors():
        return load_project(project_id)


def _screenplay_text(scenes):
    # Changing block IDs or inserting an empty editor row doesn't change the written text.
    return [(s.heading, [(b.speaker, b.text) for b in s.blocks if b.speaker or b.text]) for s in scenes]


def require_scene_ai(project: ProjectResponse):
    outline = project.scene_outline
    script = project.screenplay
    if ((outline and outline.source.import_schema_version == 2)
            or (script and script.source_outline.source.import_schema_version == 2)):
        raise CodedError(422, "feature_ai_unavailable", "AI chưa hỗ trợ cảnh nhập từ PDF.")


def _check_edit_limits(project: ProjectResponse, request: ProjectUpdate):
    # The union first tries the original DTO. Only a stored v2 source can authorize
    # its larger fallback. Check before any checkpoint, preview or provider call.
    if isinstance(request.scene_outline, FeatureOutlineEdit):
        if not project.scene_outline or project.scene_outline.source.import_schema_version != 2:
            raise HTTPException(422, "Dàn cảnh vượt giới hạn của dự án.")
    if isinstance(request.screenplay, FeatureScreenplayEdit):
        if not project.screenplay or project.screenplay.source_outline.source.import_schema_version != 2:
            raise HTTPException(422, "Kịch bản vượt giới hạn của dự án.")


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(project_id: str, request: ProjectUpdate):
    with project_errors():
        project = load_project(project_id)
        _check_edit_limits(project, request)
        fingerprint = sha256(json.dumps(request.model_dump(exclude={"revision"}, exclude_unset=True),
            sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        if request.save_id and request.save_id == project.last_save_id:
            if fingerprint != project.last_save_fingerprint:
                raise HTTPException(409, "Mã lưu đã dùng cho nội dung khác.")
            return project
        if project.revision != request.revision:
            raise ProjectConflict
        # Keep the fingerprint of the original request for idempotent retries by older clients.
        if "response_language" not in request.model_fields_set:
            request = request.model_copy(update={"response_language": project.response_language})
        if request.save_mode == "autosave" and request.edit_session_id is None:
            raise HTTPException(422, "Lưu tự động cần mã phiên chỉnh sửa.")
        boundary = bool(request.scene_proposal_id or request.staging_use
                        or request.screenplay_proposal_id or request.restore_draft_id)
        def checkpoint(artifact):
            needed = (boundary or request.save_mode != "autosave"
                      or project.edit_sessions.get(artifact) != request.edit_session_id)
            if request.edit_session_id:
                project.edit_sessions[artifact] = request.edit_session_id
            return needed
        ai_scene_fields, ai_script_fields, confirmed = None, None, set()
        questions = project.analysis.missing_information if project.analysis else []
        if len(request.answers) != len(questions):
            raise HTTPException(422, "Câu trả lời phải khớp với bộ câu hỏi hiện tại.")
        if request.staging_use is not None:
            use = request.staging_use
            proposal = next((p for p in project.staging_proposals if p.id == use.proposal_id), None)
            idea = next((i for i in proposal.staging_ideas if i.id == use.idea_id), None) if proposal else None
            if (proposal is None or proposal.mode != "staging" or idea is None or idea.status != "available"
                    or use.proposal_id not in project.applicable_scene_proposal_ids):
                raise HTTPException(409, "Ý góp ý đã dùng/bỏ hoặc nguồn đã đổi. Bản đang sửa vẫn được giữ.")
            if request.scene_proposal_id is not None or request.scene_outline is None or not use.value.strip():
                raise HTTPException(422, "Chỉ dùng một ý góp ý có nội dung mỗi lần lưu.")
            expected = project.scene_outline.model_copy(deep=True)
            target = next(s for s in expected.scenes if s.id == proposal.target_scene_id)
            target.staging_choices[idea.field] = use.value
            if (request.scene_outline.id != expected.id or request.scene_outline.version != expected.version
                    or request.scene_outline.scenes != expected.scenes
                    or any(getattr(request, key) != getattr(project, key)
                           for key in ("idea", "constraints", "answers", "draft", "response_language"))):
                raise HTTPException(409, "Dùng ý chỉ thay đúng mục đã nêu. Giữ thành bản tự chỉnh nếu muốn sửa các phần khác.")
            check_staging_choice(proposal, idea, use.value)
            idea.status = "applied"
            idea.applied_text = use.value
            idea.applied_revision = project.revision + 1
            key = f"m2:{proposal.target_scene_id}:staging:{idea.field}"
            ai_scene_fields = {key: idea.suggestion}
            confirmed.add(key)
        for idea_id, text in request.staging_idea_edits.items():
            owner = next((p for p in project.staging_proposals if any(i.id == idea_id for i in p.staging_ideas)), None)
            idea = next((i for i in owner.staging_ideas if i.id == idea_id), None) if owner else None
            if (owner is None or owner.status != "ready" or idea is None
                    or (idea.status != "available" and not (request.staging_use and request.staging_use.idea_id == idea_id))):
                raise HTTPException(409, "Ý góp ý đã đổi trạng thái; phần tự chỉnh vẫn được giữ.")
            idea.preview_text = text
        for proposal_id, scenes in request.scene_proposal_previews.items():
            proposal = next((p for p in project.scene_proposals if p.id == proposal_id), None)
            if proposal is None or proposal.mode == "staging" or proposal.status != "ready":
                raise HTTPException(409, "Đề xuất đã đổi trạng thái; bản xem trước đang sửa vẫn được giữ.")
            ids = [s.id for s in scenes]
            if len(set(ids)) != len(ids) or not set(ids) <= {s.id for s in proposal.scenes}:
                raise HTTPException(422, "Bản xem trước phải giữ ID cảnh của đề xuất.")
            proposal.preview_scenes = scenes
        if request.scene_proposal_id is not None:
            if any(p.id == request.scene_proposal_id for p in project.staging_proposals):
                raise HTTPException(422, "Chọn từng ý dàn cảnh, không áp dụng cả lô.")
            if request.scene_proposal_id not in project.applicable_scene_proposal_ids or request.scene_outline is None:
                raise HTTPException(409, "Đề xuất đã dùng hoặc nguồn đã đổi. Bản đang sửa vẫn được giữ.")
            if any(getattr(request, key) != getattr(project, key)
                   for key in ("idea", "constraints", "answers", "draft", "response_language")):
                raise HTTPException(409, "Ý đồ hoặc story plan đã đổi; hãy lưu riêng và đối chiếu lại đề xuất.")
            proposal = next(p for p in project.scene_proposals if p.id == request.scene_proposal_id)
            if proposal.mode == "staging":
                raise HTTPException(422, "Chọn từng ý dàn cảnh, không áp dụng cả lô.")
            if proposal.parameters.get("qwen_writing_rules"):
                if (request.scene_outline.id, request.scene_outline.version) != (
                    proposal.source_outline.id, proposal.source_outline.version
                ):
                    raise ProjectConflict
                allowed = {s.id for s in [*proposal.scenes, *proposal.source_outline.scenes]}
                if any(s.id not in allowed for s in request.scene_outline.scenes):
                    raise HTTPException(409, "Giữ ID cảnh khi nhận đề xuất hoặc lưu riêng bản tự chỉnh.")
            check_outline_choice(proposal, request.scene_outline.scenes)
            proposal.status = "applied"
            proposal.applied_revision = project.revision + 1
            ai_scene_fields = scene_fields(proposal.scenes)
        if "scene_outline" in request.model_fields_set:
            edit, outline = request.scene_outline, project.scene_outline
            if edit is None:
                if outline is not None:
                    raise HTTPException(422, "Không xóa nguồn dàn cảnh; bạn có thể bỏ từng cảnh.")
            elif outline is None:
                raise HTTPException(422, "Chọn nguồn story plan trước khi sửa dàn cảnh.")
            elif edit.id != outline.id or edit.version != outline.version:
                raise ProjectConflict
            elif edit.scenes != outline.scenes or confirmed:
                if checkpoint("scene_outline"):
                    archive_scene_outline(project)
                project.scene_outline = outline.model_copy(update={
                    "scenes": edit.scenes, "version": outline.version + 1,
                    "provenance": attribute_edits(outline.provenance, scene_fields(outline.scenes),
                        scene_fields(edit.scenes), ai_scene_fields, confirmed),
                })
                from app.application.scene_timing import approved_seconds
                project.scene_outline.scene_budgets = approved_seconds(project.scene_outline)
        for proposal_id, scene in request.screenplay_proposal_previews.items():
            proposal = next((p for p in project.screenplay_proposals if p.id == proposal_id), None)
            if proposal is None or proposal.status != "ready" or proposal.scene is None:
                raise HTTPException(409, "Phương án đã đổi trạng thái; bản tự chỉnh vẫn giữ.")
            if (scene.id, scene.source_scene_id) != (proposal.scene.id, proposal.scene.source_scene_id):
                raise HTTPException(422, "Giữ ID cảnh đích của phương án.")
            from app.application.screenplay_writing import validate_preview
            try:
                validate_preview(proposal, scene)
            except ValueError as error:
                raise HTTPException(422, str(error)) from error
            proposal.preview_scene = scene
        if request.screenplay_proposal_id is not None:
            proposal = next((p for p in project.screenplay_proposals if p.id == request.screenplay_proposal_id), None)
            if proposal is None or proposal.id not in project.applicable_screenplay_proposal_ids or proposal.scene is None:
                raise HTTPException(409, "Phương án đã dùng/bỏ hoặc ngữ cảnh đã đổi; không nhận bản cũ.")
            expected = project.screenplay.model_copy(deep=True)
            replacement = proposal.preview_scene or proposal.scene
            from app.application.screenplay_writing import validate_preview
            try:
                validate_preview(proposal, replacement)
            except ValueError as error:
                raise HTTPException(422, str(error)) from error
            expected.scenes = [replacement if s.id == proposal.target_scene_id else s for s in expected.scenes]
            if (request.screenplay is None or request.screenplay.model_dump() != expected.model_dump(include={"id", "version", "scenes"})
                    or any(getattr(request, key) != getattr(project, key) for key in ("idea", "constraints", "answers", "draft", "response_language"))
                    or (request.scene_outline is not None and request.scene_outline.model_dump() != project.scene_outline.model_dump(include={"id", "version", "scenes"}))
                    or request.scene_proposal_id is not None or request.staging_use is not None):
                raise HTTPException(409, "Dùng phương án chỉ thay đúng cảnh đã nêu. Giữ thành bản tự chỉnh nếu sửa các phần khác.")
            check_screenplay_choice(proposal, replacement)
            proposal.status, proposal.applied_revision = "applied", project.revision + 1
            proposal.applied_scene = replacement.model_copy(deep=True)
            ai_script_fields = scene_fields([proposal.scene], screenplay=True)
        if "screenplay" in request.model_fields_set:
            edit, current = request.screenplay, project.screenplay
            if edit is None:
                if current is not None:
                    raise HTTPException(422, "Không xóa bản kịch bản hoặc nguồn; hãy sửa nội dung từng khối.")
            elif current is None:
                raise HTTPException(422, "Chọn bản dàn cảnh đã lưu trước khi viết kịch bản.")
            elif edit.id != current.id or edit.version != current.version:
                raise ProjectConflict
            elif [(s.id, s.source_scene_id) for s in edit.scenes] != [(s.id, s.source_scene_id) for s in current.scenes]:
                raise HTTPException(422, "Giữ thứ tự và liên kết cảnh nguồn; thay cấu trúc ở phần Dàn cảnh rồi bắt đầu bản khác.")
            elif edit.scenes != current.scenes:
                owners = {b.id: s.id for s in current.scenes for b in s.blocks}
                if any(b.id in owners and owners[b.id] != s.id for s in edit.scenes for b in s.blocks):
                    raise HTTPException(422, "Không chuyển ID khối sang cảnh khác.")
                if checkpoint("screenplay"):
                    archive_screenplay(project)
                language = current.writing_language
                if request.screenplay_proposal_id:
                    language = proposal.target_language or language
                elif _screenplay_text(edit.scenes) != _screenplay_text(current.scenes):
                    try:
                        language = resolve_writing_target(current.source_outline.source.context.idea, request.response_language)
                    except LanguageSelectionRequired:
                        pass  # Ambiguous auto does not prevent manual editing or erase the last known language.
                project.screenplay = current.model_copy(update={"scenes": edit.scenes, "version": current.version + 1,
                    "writing_language": language,
                    "provenance": attribute_edits(current.provenance, scene_fields(current.scenes, True),
                        scene_fields(edit.scenes, True), ai_script_fields)})
        brief_changed = project.idea != request.idea or project.constraints != request.constraints
        if brief_changed:
            archive_clarifications(project, request.answers)
        language_changed = project.response_language != request.response_language
        new_target = brief_changed and target_for(project) != target_for(request)
        archive_plan = new_target and project.draft is not None and request.draft == project.draft
        if new_target:
            add_version(project)
        elif project.draft != request.draft or language_changed:
            if checkpoint("draft"):
                add_version(project)
        restored = next((v for v in project.versions if v.id == request.restore_draft_id), None)
        if request.restore_draft_id and (restored is None or restored.draft != request.draft):
            raise HTTPException(409, "Bản khôi phục không khớp phiên bản đã lưu.")
        project.draft_provenance = (restored.draft_provenance.copy() if restored else
            attribute_edits(project.draft_provenance, draft_fields(project.draft), draft_fields(request.draft)))
        for key in ("title", "idea", "constraints", "draft"):
            setattr(project, key, getattr(request, key))
        if archive_plan and not restored:
            # The old plan remains selectable by version, never silently retarget it.
            project.draft = project.feedback = project.feedback_source = project.reviewed_content = None
            project.draft_provenance = {}
        project.response_language = request.response_language
        if brief_changed:
            project.workflow_trace_id = uuid4().hex if workflow_enabled() else None
            project.analysis = None
            project.answers = []
            project.clarifications = {}
        else:
            project.answers = request.answers
        project.last_save_id = request.save_id
        project.last_save_revision = project.revision + 1 if request.save_id else None
        project.last_save_fingerprint = fingerprint if request.save_id else None
        saved = save_project(project, "autosaving" if request.save_mode == "autosave" and not boundary else "saving")
        if brief_changed:
            milestone("brief", saved.workflow_trace_id, timing=saved, value=[saved.idea, saved.constraints])
        edited = (request.scene_outline and saved.scene_outline
                  and request.scene_outline.version < saved.scene_outline.version)
        if request.scene_proposal_id or request.staging_use or edited:
            milestone("outline_applied", saved.scene_outline.source.workflow_trace_id,
                      status="applied", timing=saved.scene_outline.source.context, value=saved.scene_outline.scenes)
        if request.screenplay_proposal_id:
            milestone("scene_applied", saved.screenplay.source_outline.source.workflow_trace_id,
                      status="applied", script=saved.screenplay, scene=replacement.id, value=replacement)
        return saved


def require_duration(project, source):
    if source.version_id != "current":
        return  # The author deliberately chose this historical snapshot.
    current, previous = target_for(project), target_for(source.context)
    if current == previous:
        return
    # Some legacy scripts only retain timing in their own source. Clearing a
    # saved brief, in contrast, archives its timed plan before changing it.
    if current is not None or any(target_for(v) == previous for v in project.versions):
        raise HTTPException(409, "Thời lượng đã đổi. Tạo bản nháp mới hoặc chọn lại đúng thời lượng của bản nguồn.")


def archive_screenplay(project: ProjectResponse) -> None:
    # The immutable import is already in the library when the first edit arrives.
    if project.import_version_id and any(
        v.id == project.import_version_id and v.screenplay == project.screenplay
        for v in project.screenplay_versions
    ):
        return
    if project.screenplay is not None:
        project.screenplay_versions.append(ScreenplayVersion(
            id=str(uuid4()), created_at=datetime.now(UTC).isoformat(),
            screenplay=project.screenplay.model_copy(deep=True)))


def archive_scene_outline(project: ProjectResponse) -> None:
    if project.scene_outline is not None:
        project.scene_versions.append(SceneOutlineVersion(
            id=str(uuid4()), created_at=datetime.now(UTC).isoformat(),
            outline=project.scene_outline.model_copy(deep=True),
        ))


@router.post("/{project_id}/scene-outline", response_model=ProjectResponse)
def start_scene_outline(project_id: str, request: StartSceneOutline):
    with project_errors():
        project = load_project(project_id, request.revision)
        if request.replace_outline_id:
            if (not project.scene_target_changed or project.scene_outline.id != request.replace_outline_id
                    or request.source_version_id != "current"):
                raise ProjectConflict
            archive_scene_outline(project)
            archive_screenplay(project)
            project.screenplay = None
        elif project.scene_outline is not None:
            raise HTTPException(409, "Dự án đã có dàn cảnh. Bản hiện tại được giữ nguyên.")
        if request.source_version_id == "current":
            draft, context, language = project.draft, project.author_context, project.response_language
        else:
            version = next((v for v in project.versions if v.id == request.source_version_id), None)
            if version is None:
                raise HTTPException(404, "Không tìm thấy phiên bản story plan đã chọn.")
            draft, language = version.draft, version.response_language
            choices = {**version.clarifications, **dict(zip(version.questions, version.answers))}
            context = author_context(version.idea, version.constraints,
                                     ((q, a) for q, a in choices.items() if a.strip()),
                                     version.questions, version.answers)
        if draft is None:
            raise HTTPException(422, "Cần một bản story plan đã lưu để bắt đầu dàn cảnh.")
        from app.application.story_turns import pending_turn
        if reason := pending_turn(draft):
            raise HTTPException(422, reason)
        project.scene_outline = SceneOutline(
            id=str(uuid4()), version=1, scenes=[], source=ScenePlanSource(
                id=str(uuid4()), project_revision=project.revision,
                workflow_trace_id=(project if request.source_version_id == "current" else version).workflow_trace_id,
                version_id=request.source_version_id, draft=draft.model_copy(deep=True),
                context=context.model_copy(deep=True), response_language=language,
                draft_provenance=(project.draft_provenance.copy() if request.source_version_id == "current"
                                  else version.draft_provenance.copy()),
            ),
        )
        return save_project(project)


@router.post("/{project_id}/scene-versions/{version_id}/restore", response_model=ProjectResponse)
def restore_scene_outline(project_id: str, version_id: str, request: RevisionRequest):
    with project_errors():
        project = load_project(project_id, request.revision)
        version = next((v for v in project.scene_versions if v.id == version_id), None)
        if project.scene_outline is None or version is None:
            raise HTTPException(404, "Không tìm thấy bản dàn cảnh đã lưu.")
        current_version = project.scene_outline.version
        archive_scene_outline(project)
        project.scene_outline = version.outline.model_copy(deep=True, update={
            "version": current_version + 1,
        })
        return save_project(project)


def get_scene_provider():
    return create_provider("scene_generation")


@router.post("/{project_id}/scene-suggestions", response_model=ProjectResponse, dependencies=AI_REQUEST_DEPENDENCIES)
def scene_suggestions(project_id: str, request: SceneSuggestionRequest):
    return _prepare_suggestions(project_id, request)()


def _prepare_suggestions(project_id, request, call=None):
    from app.api.assistant_stream import save_item
    with project_errors():
        with progress_step("scene_source"):
            project = load_project(project_id)
            require_scene_ai(project)
            pool_name = "staging_proposals" if request.mode == "staging" else "scene_proposals"
            pool = getattr(project, pool_name)
            existing = next((p for p in [*project.scene_proposals, *project.staging_proposals] if p.id == request.request_id), None)
            if existing:
                if (existing.mode, existing.target_scene_id, existing.instructions) != (
                    request.mode, request.target_scene_id, request.instructions
                ):
                    raise HTTPException(409, "ID tác vụ đã được dùng cho yêu cầu khác.")
                if call:
                    call.register(existing, replay=True)
                return lambda: project
            if request.revision != project.revision:
                raise ProjectConflict
            outline = project.scene_outline
            if outline is None:
                raise CodedError(422, "scene_source_required", "Chọn nguồn story plan trước khi nhận gợi ý cảnh.")
            require_duration(project, outline.source)
            if request.mode == "list" and (outline.scenes or request.target_scene_id is not None):
                raise CodedError(422, "scene_list_not_empty", "Chỉ gợi ý danh sách ban đầu khi dàn cảnh chưa có cảnh.")
            if request.mode == "append" and len(outline.scenes) >= 60:
                raise CodedError(422, "scene_limit", "Dàn cảnh đã có tối đa 60 cảnh.")
            if (request.target_scene_id is not None or request.mode in {"develop", "staging"}) and not any(
                s.id == request.target_scene_id for s in outline.scenes
            ):
                raise CodedError(422, "scene_missing", "Không tìm thấy cảnh đích trong bản nguồn.")
            if any(p.status == "pending" for p in [*project.scene_proposals, *project.staging_proposals]):
                raise CodedError(409, "scene_pending", "Đang có yêu cầu chưa rõ kết quả; mở lại đề xuất, không tự chạy thêm.")
            proposal = SceneProposal(
                target_language=resolve_writing_target(outline.source.context.idea, project.response_language),
                id=request.request_id, created_at=datetime.now(UTC).isoformat(),
                prompt_version=STAGING_PROMPT_VERSION if request.mode == "staging" else PROMPT_VERSION,
                source_revision=project.revision, source_content=project.content_key(),
                source_outline=outline.model_copy(deep=True), mode=request.mode,
                target_scene_id=request.target_scene_id, instructions=request.instructions,
            )
            pool.append(proposal)
            if call:
                call.register(proposal)
            project = save_project(project, "scene_checkpoint", assistant=call)

    @project_errors()
    def work():
        nonlocal proposal, project

        try:
            cancellation_point()
            with action("outline_proposal", outline.source.workflow_trace_id, timing=outline.source.context), capture_workflow("scene_suggestions", {"id": project.id, "revision": project.revision,
                                                       "proposal": proposal.model_dump(mode="json")}) as dataset:
                generator = get_scene_provider()
                reviewer = outline_reviewer(generator) if request.mode == "list" else None
                provider = TracedStoryProvider(recording_provider(generator), request.target_scene_id)
                metadata = provider.metadata
                proposal.provider, proposal.model, proposal.parameters = metadata.provider, metadata.model, metadata.parameters
                if request.mode == "staging":
                    proposal = suggest_staging(proposal, provider)
                else:
                    check = TracedStoryProvider(recording_provider(reviewer)) if reviewer else None
                    proposal = suggest_scenes(proposal, provider, reviewer=check)
                with progress_step("scene_proposal_save"):
                    project = ProjectResponse.model_validate(
                        save_item(project_id, proposal, call, "completed", collection=pool_name))
                stored = next(p for p in getattr(project, pool_name) if p.id == proposal.id)
                if dataset is not None:
                    dataset.complete(
                        {"id": project.id, "revision": project.revision,
                         "proposal": stored.model_dump(mode="json")},
                        workflow_complete=False,
                    )
        except CancellationRequested:
            raise
        except Exception as error:
            proposal.status = "failed"
            from app.application.intent_validation import CONFLICT, IntentConflict, IntentLocation
            from app.application.screenplay_context import ScreenplayContextTooLarge
            proposal.error = type(error).__name__
            if isinstance(error, IntentConflict):
                proposal.error = CONFLICT
                proposal.error_params = IntentLocation(**error.params)
            save_item(project_id, proposal, call, "failed", collection=pool_name)
            if isinstance(error, ScreenplayContextTooLarge):
                raise HTTPException(422, str(error)) from error
            raise
        return project

    return work


@router.post("/{project_id}/scene-proposals/{proposal_id}/discard", response_model=ProjectResponse)
def discard_scene_proposal(project_id: str, proposal_id: str, request: RevisionRequest):
    with project_errors():
        project = load_project(project_id, request.revision)
        proposal = next((p for p in [*project.scene_proposals, *project.staging_proposals] if p.id == proposal_id), None)
        if proposal is None:
            raise HTTPException(404, "Không tìm thấy đề xuất cảnh.")
        if proposal.status != "applied":
            proposal.status = "discarded"
        return save_project(project)


@router.post("/{project_id}/scene-proposals/{proposal_id}/ideas/{idea_id}/discard", response_model=ProjectResponse)
def discard_staging_idea(project_id: str, proposal_id: str, idea_id: str, request: RevisionRequest):
    with project_errors():
        project = load_project(project_id, request.revision)
        proposal = next((p for p in project.staging_proposals if p.id == proposal_id and p.mode == "staging"), None)
        idea = next((i for i in proposal.staging_ideas if i.id == idea_id), None) if proposal else None
        if idea is None:
            raise HTTPException(404, "Không tìm thấy ý góp ý trong bản nguồn này.")
        if idea.status == "applied":
            raise HTTPException(409, "Ý đã dùng được giữ trong lịch sử; không đổi thành đã bỏ.")
        idea.status = "discarded"
        return save_project(project)


@router.post("/{project_id}/analyze", response_model=ProjectResponse, dependencies=AI_REQUEST_DEPENDENCIES)
def analyze_project(project_id: str, request: RevisionRequest):
    return _analyze_project(project_id, request)


@router.post("/{project_id}/clarify", response_model=ProjectResponse, dependencies=AI_REQUEST_DEPENDENCIES)
def clarify_project(project_id: str, request: RevisionRequest):
    return _analyze_project(project_id, request, conversation=True)


def _analyze_project(project_id: str, request: RevisionRequest, conversation: bool = False, *, stream=None):
    with project_errors():
        project = load_project(project_id, request.revision)
        if not project.idea.strip():
            raise HTTPException(422, "Hãy nhập ý tưởng trước khi bắt đầu.")
        existing = list(project.analysis.missing_information) if conversation and project.analysis else []
        if len(existing) >= MAX_CHOICES:
            raise HTTPException(422, "Đã có đủ 20 lượt làm rõ. Bạn có thể sửa các lựa chọn trước khi xác nhận.")
        target = resolve_writing_target(project.idea, project.response_language)
        with action("clarification", project.workflow_trace_id), capture_workflow("analyze", dataset_snapshot(project)) as dataset:
            known_answers = project.creator_answers()
            reasoning = get_story_generation_service().analyze(
                project.idea, constraints_for(project), answers=known_answers,
                response_language=target,
            )
            previous_answers = dict(known_answers)
            archive_clarifications(project)
            project.clarifications = previous_answers
            project.analysis = AnalysisResponse(
                evidence_warning=getattr(reasoning, "evidence_warning", None),
                target_language=target,
                artifact_id=reasoning.metadata.artifact_id,
                ai_suggestions=list(getattr(reasoning, "ai_suggestions", ())),
                summary=next(
                    (note.content for note in reasoning.notes if note.label == "Analysis summary"), ""
                ),
                notes=[
                    AnalysisNoteResponse(label=note.label, content=note.content)
                    for note in reasoning.notes
                ],
                missing_information=conversation_questions(reasoning.open_questions, existing, previous_answers,
                    writing_language_name(target)) if conversation else list(reasoning.open_questions[:3]),
            )
            project.answers = [
                previous_answers.get(question, "") for question in project.analysis.missing_information
            ]
            saved = save_project(project, stream=stream)
            if dataset is not None:
                dataset.complete(dataset_snapshot(saved))
            return saved


@router.post("/{project_id}/plan", response_model=ProjectResponse, dependencies=AI_REQUEST_DEPENDENCIES)
def plan_project(project_id: str, request: RevisionRequest, proposal_only: bool = False):
    return _plan_project(project_id, request, proposal_only)


@partial(trace_plan_request, prepare=prepare_project_trace)
def _plan_project(project_id: str, request: RevisionRequest, proposal_only: bool, *, stream=None):
    with project_errors():
        project = load_project(project_id, request.revision)
        with progress_step("plan_choices"):
            if project.analysis is None:
                raise HTTPException(422, "Hãy làm rõ ý tưởng trước khi tạo bản phát triển.")
            questions = project.analysis.missing_information
            if len(questions) != len(project.answers):
                raise HTTPException(422, "Câu trả lời phải khớp với bộ câu hỏi hiện tại.")
        target = resolve_writing_target(project.idea, project.response_language)
        generation_id = None

        def apply_first(generation):
            if project.draft is None and not proposal_only:
                project.draft = generation.draft.model_copy(deep=True)
                project.draft_provenance = ai_draft(generation.draft)
                project.feedback = project.feedback_source = project.reviewed_content = None
                generation.applied_revision = project.revision + 1

        def keep_plan(plan: StoryPlanArtifact) -> None:
            nonlocal project, generation_id
            generation = PlanGeneration(
                evidence_warning=plan.evidence_warning,
                target_language=target,
                id=plan.metadata.artifact_id, created_at=datetime.now(UTC).isoformat(),
                source_revision=project.revision, source_content=project.content_key(),
                context=project.author_context,
                draft=align_production_scene_count(StoryDraft(
                    title=plan.title or "Phim ngắn chưa đặt tên", logline=plan.logline or "",
                    sections=[{"title": section.title, "purpose": section.purpose,
                               "content": section.content} for section in plan.sections],
                ), project.author_context, writing_language_name(target)),
            )
            if not stream:
                apply_first(generation)
            project.plan_generations.append(generation)
            project = save_project(project, "plan_checkpoint", stream=stream)
            trace_saved_plan(generation, checkpoint=True)
            if generation.applied_revision:
                milestone("plan_applied", status="applied", timing=project, value=generation.draft)
            generation_id = generation.id
            listener = checkpoint_listener.get()
            if listener is not None:
                listener({"type": "checkpoint", "stage": "plan_checkpoint",
                          "generation_id": generation_id, "project": project.model_dump(mode="json")})

        try:
            with capture_workflow("plan", dataset_snapshot(project)) as dataset:
                run = get_story_generation_service().plan(
                    project.idea, project.creator_answers(), constraints_for(project),
                    response_language=target, on_planned=keep_plan,
                    structured_review=True,
                    pending_questions=tuple(project.author_context.unanswered_questions()),
                )
                generation = project.plan_generations[-1]
                generation.feedback = _to_response(run, target).evaluation
                generation.critic_status = "reviewed"
                # A proposal's critic reads its draft, never the working draft it may replace.
                reviewed = project.model_copy(deep=True)
                reviewed.draft = generation.draft.model_copy(deep=True)
                reviewed.feedback = generation.feedback
                attach_feedback_source(reviewed, generation.context)
                generation.feedback_source = reviewed.feedback_source
                if stream:
                    apply_first(generation)
                if generation.applied_revision is not None:
                    project.feedback = reviewed.feedback
                    project.feedback_source = reviewed.feedback_source
                    project.reviewed_content = reviewed.reviewed_content
                    add_version(project)
                project = save_project(project, "plan_save", stream=stream)
                if stream and generation.applied_revision:
                    milestone("plan_applied", status="applied", timing=project, value=generation.draft)
                trace_saved_plan(project.plan_generations[-1])
                if dataset is not None:
                    dataset.complete(
                        {**dataset_snapshot(project), "plan_generation": generation.model_dump(mode="json")},
                        workflow_complete=generation.applied_revision is not None,
                    )
        except ProviderError as error:
            if generation_id is None:
                raise
            trace_step("plan_critic_failed", error=error)
            project.plan_generations[-1].critic_status = "failed"
            project.plan_generations[-1].critic_error_code = critic_error_code(error)
            # Use only the checkpoint revision: a late critic must not overwrite a newer save.
            project = save_project(project, "plan_save", stream=stream)
            trace_saved_plan(project.plan_generations[-1])
        return project


@router.post("/{project_id}/plans/{generation_id}/accept", response_model=ProjectResponse)
def accept_plan(project_id: str, generation_id: str, request: RevisionRequest):
    with project_errors():
        project = load_project(project_id, request.revision)
        generation = next((item for item in project.plan_generations if item.id == generation_id), None)
        if generation is None:
            raise HTTPException(404, "Không tìm thấy bản đề xuất trong dự án này.")
        if generation.id not in project.applicable_plan_ids:
            raise HTTPException(
                409, "Bản đề xuất đã được nhận hoặc nguồn đã thay đổi. Bản đang viết vẫn được giữ.",
            )
        add_version(project)
        project.draft = generation.draft.model_copy(deep=True)
        project.draft_provenance = ai_draft(generation.draft)
        source = generation.feedback_source
        project.feedback = generation.feedback if source is not None else None
        project.feedback_source = source.model_copy(deep=True) if source is not None else None
        project.reviewed_content = source.content_key if source is not None else None
        generation.applied_revision = project.revision + 1
        add_version(project)
        saved = save_project(project)
        milestone("plan_applied", saved.workflow_trace_id, status="applied", timing=saved, value=saved.draft)
        return saved


@router.post("/{project_id}/review", response_model=ProjectResponse, dependencies=AI_REQUEST_DEPENDENCIES)
def review_project(project_id: str, request: RevisionRequest):
    return _review_project(project_id, request)


def _review_project(project_id: str, request: RevisionRequest, *, stream=None):
    with project_errors():
        project = load_project(project_id, request.revision)
        if project.draft is None:
            raise HTTPException(422, "Chưa có bản phát triển để nhận phản hồi.")
        if not any(section.content.strip() for section in project.draft.sections):
            raise HTTPException(422, "Hãy viết ít nhất một phần trước khi nhận phản hồi.")
        target = resolve_writing_target(project.idea, project.response_language)
        with action("plan_review", project.workflow_trace_id), capture_workflow("review", dataset_snapshot(project)) as dataset:
            context = project.author_context
            previous_draft = project.feedback_source.draft if project.feedback_source else None
            if previous_draft == project.draft:
                previous_draft = next((version.draft for version in reversed(project.versions)
                                       if version.draft != project.draft), None)
            evaluation = get_story_generation_service().review(
                project.idea,
                project.draft.title,
                project.draft.logline,
                tuple(
                    PlanSection(
                        section_id=f"section-{i}",
                        title=section.title,
                        purpose=section.purpose,
                        content=section.content,
                    )
                    for i, section in enumerate(project.draft.sections)
                ),
                json.dumps(context.ai_context(), ensure_ascii=False),
                response_language=target,
                review_context=review_context(
                    project.draft.model_dump(),
                    previous_draft.model_dump() if previous_draft else None,
                    context.model_dump(),
                    target == "vi",
                    open_questions=context.unanswered_questions(),
                ),
            )
            project.feedback = EvaluationResponse(
                target_language=target,
                artifact_id=evaluation.metadata.artifact_id,
                revision_notes=evaluation.revision_notes,
                passed=evaluation.passed,
                rubric_scores={
                    item.criterion_id: item.score
                    for item in evaluation.findings
                    if item.score is not None
                },
                findings=[item.__dict__ for item in evaluation.findings],
            )
            attach_feedback_source(project, context)
            add_version(project)
            saved = save_project(project, stream=stream)
            if dataset is not None:
                dataset.complete(dataset_snapshot(saved))
            return saved
