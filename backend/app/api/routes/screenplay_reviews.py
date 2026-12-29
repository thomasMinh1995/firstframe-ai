from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, Request

from app.api.ai_usage import AI_REQUEST_DEPENDENCIES
from app.api.assistant_stream import assistant_stream, save_item
from app.application.stream_control import cancellation_point
from app.application.stream_operations import CancellationRequested
from app.api.routes import projects
from app.api.schemas.projects import ProjectResponse, RevisionRequest, ScreenplayReview
from app.api.schemas.screenplays import ReviewAssessment, SceneWritingRequest
from app.api.schemas.scenes import SceneId
from app.application.workflow_tracing import action, TracedStoryProvider
from app.application.dataset import capture_workflow, recording_provider
from app.application.progress import progress_step
from app.application.language import resolve_writing_target
from app.application.screenplay_context import ScreenplayContextTooLarge
from app.application.screenplay_review import PROMPT_VERSION, review_scene, review_sources
from app.application.scene_review_batches import VERSION as GEMINI_REVIEW_VERSION
from app.infrastructure.provider_factory import create_provider

router = APIRouter(prefix="/api/projects", tags=["screenplay-reviews"])


def get_review_provider():
    return create_provider("critic")


@router.post("/{project_id}/screenplay-reviews/stream", dependencies=AI_REQUEST_DEPENDENCIES)
async def stream_review(project_id: str, request: SceneWritingRequest, http: Request):
    return await assistant_stream(http, project_id, request, "screenplay-reviews", _prepare_review,
                                  supports_cancel=True)


@router.post("/{project_id}/screenplay-reviews", response_model=ProjectResponse, dependencies=AI_REQUEST_DEPENDENCIES)
def create_review(project_id: str, request: SceneWritingRequest):
    return _prepare_review(project_id, request)()


def _prepare_review(project_id, request, call=None):
    with projects.project_errors():
        with progress_step("screenplay_review_source"):
            project = projects.load_project(project_id)
            projects.require_scene_ai(project)
            existing = next((r for r in project.screenplay_reviews if r.id == request.request_id), None)
            if existing:
                if (existing.target_scene_id, existing.instructions) != (request.target_scene_id, request.instructions):
                    raise HTTPException(409, "ID góp ý đã dùng cho yêu cầu khác.")
                if call:
                    call.register(existing, replay=True)
                return lambda: project
            if project.revision != request.revision:
                raise projects.ProjectConflict
            script = project.screenplay
            target = next((s for s in script.scenes if s.id == request.target_scene_id), None) if script else None
            if target is None or not any(b.text.strip() for b in target.blocks):
                raise HTTPException(422, "Cần chọn cảnh và lưu ít nhất một khối có nội dung để nhận góp ý. Bạn vẫn lưu nháp được.")
            if any(r.status == "pending" for r in [*project.screenplay_reviews, *project.screenplay_proposals]):
                raise HTTPException(409, "Có lượt AI chưa rõ kết quả; kiểm tra hoặc bỏ trước khi chủ động gọi lượt mới.")
            if len(project.screenplay_reviews) >= 100:
                raise HTTPException(422, "Đã đủ 100 lượt góp ý; bạn vẫn tự sửa và lưu được.")
            review = ScreenplayReview(id=request.request_id, created_at=datetime.now(UTC).isoformat(),
                target_language=resolve_writing_target(script.source_outline.source.context.idea, project.response_language),
                source_revision=project.revision, source_content=project.content_key(),
                source_screenplay=script.model_copy(deep=True),
                source_outline=project.scene_outline.model_copy(deep=True) if project.scene_outline else None,
                target_scene_id=target.id, instructions=request.instructions, prompt_version=PROMPT_VERSION)
            review.sources = review_sources(review)
            if call:
                call.register(review)
            project.screenplay_reviews.append(review)
            projects.save_project(project, "screenplay_review_checkpoint", assistant=call)
        trace_id = script.source_outline.source.workflow_trace_id

    @projects.project_errors()
    def run():
        nonlocal project, review
        try:
            with action("feedback", trace_id, scene=request.target_scene_id), \
                    capture_workflow("screenplay_review", {"id": project.id, "review": review.model_dump(mode="json")}) as dataset:
                cancellation_point()
                provider = TracedStoryProvider(recording_provider(get_review_provider()), request.target_scene_id)
                metadata = provider.metadata
                review.provider, review.model, review.parameters = metadata.provider, metadata.model, metadata.parameters
                if metadata.provider == "gemini":
                    review.prompt_version = GEMINI_REVIEW_VERSION
                save_item(project_id, review, call)
                review = review_scene(review, provider)
                with progress_step("screenplay_review_save"):
                    project = ProjectResponse.model_validate(save_item(project_id, review, call, "completed"))
                stored = next(r for r in project.screenplay_reviews if r.id == review.id)
                if dataset is not None:
                    dataset.complete({"id": project.id, "review": stored.model_dump(mode="json")}, workflow_complete=False)
        except CancellationRequested:
            raise
        except Exception as error:
            review.status, review.error = "failed", type(error).__name__
            save_item(project_id, review, call, "failed")
            if isinstance(error, ScreenplayContextTooLarge):
                raise HTTPException(422, str(error)) from error
            raise
        return project

    return run


def find_review(project, review_id):
    review = next((r for r in project.screenplay_reviews if r.id == review_id), None)
    if review is None:
        raise HTTPException(404, "Không tìm thấy góp ý trong dự án.")
    return review


@router.post("/{project_id}/screenplay-reviews/{review_id}/discard", response_model=ProjectResponse)
def discard_review(project_id: str, review_id: SceneId, request: RevisionRequest):
    with projects.project_errors():
        project = projects.load_project(project_id, request.revision)
        find_review(project, review_id).status = "discarded"
        return projects.save_project(project)


@router.post("/{project_id}/screenplay-reviews/{review_id}/notes/{note_id}/assessment", response_model=ProjectResponse)
def assess_note(project_id: str, review_id: SceneId, note_id: SceneId, request: ReviewAssessment):
    with projects.project_errors():
        project = projects.load_project(project_id, request.revision)
        review = find_review(project, review_id)
        note = next((n for n in review.notes if n.id == note_id), None)
        if review.status != "ready" or note is None:
            raise HTTPException(404, "Không tìm thấy nhận xét đã lưu.")
        note.assessment = request.assessment
        return projects.save_project(project)
