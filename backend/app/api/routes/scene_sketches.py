import time
from contextlib import ExitStack
from datetime import UTC, datetime
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from app.api.error_codes import CodedError
from fastapi.responses import Response

from app.application.workflow_tracing import action, update_trace
from app.api.ai_usage import AI_REQUEST_DEPENDENCIES
from app.api.routes import projects
from app.api.assistant_stream import assistant_stream, save_item
from app.api.schemas.projects import (
    ProjectResponse,
    RevisionRequest,
    SceneSketch,
    ScreenplaySketch,
    SketchAttempt,
)
from app.api.schemas.scenes import SceneId, SketchRequest
from app.application.ai_provider import (
    MissingProviderConfigurationError,
    ProviderError,
    ProviderTimeoutError,
)
from app.application.progress import progress_step
from app.application.stream_control import cancellation_point
from app.application.stream_operations import CancellationRequested
from app.application.screenplay_image_source import capture_screenplay_image_source
from app.infrastructure.scene_images import (
    SCREENPLAY_SKETCH_PROMPT_VERSION,
    SKETCH_PROMPT_VERSION,
    MfluxSceneProvider,
    SceneImageStore,
    screenplay_sketch_prompt,
    sketch_prompt,
)

router = APIRouter(prefix="/api/projects", tags=["scene-sketches"])


def get_image_provider():
    return MfluxSceneProvider()


def get_image_store():
    return SceneImageStore(projects.get_project_store().path.parent / "scene-images")


@router.post("/{project_id}/scene-sketches/stream", dependencies=AI_REQUEST_DEPENDENCIES)
async def stream_sketch(project_id: str, request: SketchRequest, http: Request):
    return await assistant_stream(http, project_id, request, "scene-sketches", _prepare_sketch,
                                  supports_cancel=True)


@router.post("/{project_id}/scene-sketches", response_model=ProjectResponse, dependencies=AI_REQUEST_DEPENDENCIES)
def create_sketch(project_id: str, request: SketchRequest):
    return _prepare_sketch(project_id, request)()


def _prepare_sketch(project_id, request, call=None):
    with projects.project_errors():
        project = projects.load_project(project_id)
        projects.require_scene_ai(project)
        existing = next((s for s in project.scene_sketches if s.id == request.request_id), None)
        if existing:
            if (existing.scene_id, existing.instructions) != (request.scene_id, request.instructions):
                raise HTTPException(409, "ID yêu cầu đã dùng cho cảnh hoặc yêu cầu khác.")
            if call:
                call.register(existing, replay=True)
            return lambda: project
        if project.revision != request.revision:
            raise projects.ProjectConflict
        outline = project.scene_outline
        scene = next((s for s in outline.scenes if s.id == request.scene_id), None) if outline else None
        if scene is None or not scene.action.strip():
            raise CodedError(422, "sketch_source", "Cần chọn cảnh và lưu diễn tiến trước khi phác hình.")
        check_sketch_slots(project.scene_sketches)
        provider = get_image_provider()
        sketch = SceneSketch(id=request.request_id, scene_id=scene.id, created_at=datetime.now(UTC).isoformat(),
            source_revision=project.revision, source_content=project.content_key(),
            source_outline=outline.model_copy(deep=True), instructions=request.instructions,
            prompt=sketch_prompt(scene, outline.source.context, request.instructions, outline=outline),
            prompt_version=SKETCH_PROMPT_VERSION,
            model=provider.model, parameters=dict(provider.parameters))
        project.scene_sketches.append(sketch)
        if call:
            call.register(sketch)
        projects.save_project(project, "sketch_checkpoint", assistant=call)
    return lambda: complete_sketch(project_id, sketch, provider, "scene_sketches", call)


def check_sketch_slots(sketches):
    if len(sketches) >= 20:
        raise CodedError(422, "sketch_limit", "Đã có 20 lượt phác trong dự án; vẫn có thể lưu và viết tiếp không cần ảnh.")
    if any(s.status == "pending" for s in sketches):
        raise CodedError(409, "sketch_pending", "Có yêu cầu ảnh chưa rõ kết quả. Kiểm tra hoặc bỏ yêu cầu đó trước; không tự chạy lại.")


def complete_sketch(project_id: str, sketch: SketchAttempt, provider, collection: str, call=None) -> ProjectResponse:
    if isinstance(sketch, SceneSketch):
        outline, scene = sketch.source_outline, sketch.scene_id
    else:
        outline, scene = sketch.source.source_screenplay.source_outline, sketch.source.target_scene_id
    with projects.project_errors(), ExitStack() as files, action("image", outline.source.workflow_trace_id,
                                           prompt=sketch.prompt, scene=scene) as trace:
        update_trace(trace.span, model=sketch.model)

        def referenced(asset_id):
            raw = projects.get_project_store().get(project_id)
            return any(item.get("asset_id") == asset_id for field in ("scene_sketches", "screenplay_sketches")
                       for item in raw.get(field, []))

        started = time.monotonic()
        try:
            with progress_step("sketch_generation"):
                cancellation_point()
                image = provider.generate(sketch.prompt)
                cancellation_point()
            with progress_step("sketch_validation"):
                asset_id, images, publish = str(uuid4()), get_image_store(), None
                if call:
                    publish = files.enter_context(images.stage(project_id, sketch.id, asset_id, image, referenced))
                else:
                    images.save(project_id, asset_id, image)
                sketch.asset_id, sketch.status = asset_id, "ready"
            sketch.duration_seconds = round(time.monotonic() - started, 3)
            with progress_step("sketch_save"):
                raw = save_item(project_id, sketch, call, "completed", collection=collection, publish=publish)
            if any(item.get("asset_id") == asset_id for item in raw[collection]):
                trace.evidence.update(images=sketch.id, value=asset_id)
        except CancellationRequested:
            raise
        except Exception as failure:
            sketch.status, sketch.error, sketch.asset_id = "failed", type(failure).__name__, None
            if isinstance(failure, MissingProviderConfigurationError):
                sketch.diagnostic = "runtime_unavailable"
            elif isinstance(failure, ProviderTimeoutError):
                sketch.diagnostic = "timeout"
            else:
                sketch.diagnostic = "generation_failed"
            sketch.duration_seconds = round(time.monotonic() - started, 3)
            with progress_step("sketch_save"):
                save_item(project_id, sketch, call, "failed", collection=collection)
            if isinstance(failure, MissingProviderConfigurationError):
                raise CodedError(503, "sketch_runtime_unavailable", "Chưa sẵn sàng MFLUX local/model cache. Bản đang viết vẫn giữ; kiểm tra lượt ảnh đã lưu.") from failure
            if isinstance(failure, ProviderTimeoutError):
                raise CodedError(504, "sketch_timeout", "Phác hình vượt 180 giây. Kiểm tra lượt ảnh đã lưu; không tự retry.") from failure
            if isinstance(failure, (ProviderError, OSError)):
                raise CodedError(502, "sketch_generation_failed", "Chưa tạo/lưu được ảnh hợp lệ. Text và ảnh đã giữ vẫn nguyên; kiểm tra lượt ảnh đã lưu.") from failure
            raise
        return ProjectResponse.model_validate(raw)


def find_sketch(sketches, sketch_id):
    sketch = next((s for s in sketches if s.id == sketch_id), None)
    if sketch is None:
        raise HTTPException(404, "Không tìm thấy ảnh trong dự án này.")
    return sketch


@router.post("/{project_id}/scene-sketches/{sketch_id}/keep", response_model=ProjectResponse)
def keep_sketch(project_id: str, sketch_id: SceneId, request: RevisionRequest):
    with projects.project_errors():
        project = projects.load_project(project_id, request.revision)
        sketch = find_sketch(project.scene_sketches, sketch_id)
        if sketch.id not in project.applicable_sketch_ids or not sketch.asset_id:
            raise CodedError(409, "sketch_stale", "Ảnh chưa sẵn sàng, đã bỏ hoặc nguồn đã đổi; không chọn kết quả cũ.")
        verify_image_for_keep(project.id, sketch.asset_id)
        project.selected_scene_sketches[sketch.scene_id] = sketch.id
        return projects.save_project(project)


@router.post("/{project_id}/scene-sketches/{sketch_id}/discard", response_model=ProjectResponse)
def discard_sketch(project_id: str, sketch_id: SceneId, request: RevisionRequest):
    with projects.project_errors():
        project = projects.load_project(project_id, request.revision)
        sketch = find_sketch(project.scene_sketches, sketch_id)
        sketch.status = "discarded"
        if project.selected_scene_sketches.get(sketch.scene_id) == sketch.id:
            del project.selected_scene_sketches[sketch.scene_id]
        return projects.save_project(project)


@router.get("/{project_id}/scene-sketches/{sketch_id}/image")
def read_sketch(project_id: str, sketch_id: SceneId):
    with projects.project_errors():
        project = projects.load_project(project_id)
        sketch = find_sketch(project.scene_sketches, sketch_id)
        return image_response(project.id, sketch.asset_id)


def verify_image_for_keep(project_id: str, asset_id: SceneId):
    try:
        get_image_store().read(project_id, asset_id)
    except (OSError, ProviderError) as error:
        raise CodedError(409, "sketch_missing", "Tệp ảnh thiếu hoặc lỗi; text và ảnh đã giữ vẫn nguyên.") from error


def image_response(project_id: str, asset_id: SceneId | None):
    if not asset_id:
        raise HTTPException(404, "Chưa có tệp ảnh.")
    try:
        data = get_image_store().read(project_id, asset_id)
    except (OSError, ProviderError) as error:
        raise HTTPException(404, "Tệp ảnh thiếu hoặc lỗi; vẫn có thể lưu và viết tiếp.") from error
    return Response(content=data, media_type="image/png", headers={"Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff", "Content-Security-Policy": "default-src 'none'; sandbox"})


@router.post("/{project_id}/screenplay-sketches/stream", dependencies=AI_REQUEST_DEPENDENCIES)
async def stream_screenplay_sketch(project_id: str, request: SketchRequest, http: Request):
    return await assistant_stream(http, project_id, request, "screenplay-sketches", _prepare_screenplay_sketch,
                                  supports_cancel=True)


def _prepare_screenplay_sketch(project_id, request, call=None):
    with projects.project_errors():
        project = projects.load_project(project_id)
        projects.require_scene_ai(project)
        existing = next((s for s in project.screenplay_sketches if s.id == request.request_id), None)
        if existing:
            saved_request = (existing.source.target_scene_id, existing.source.source_revision, existing.instructions)
            if saved_request != (request.scene_id, request.revision, request.instructions):
                raise HTTPException(409, "ID yêu cầu đã dùng cho nguồn hoặc yêu cầu khác.")
            if call:
                call.register(existing, replay=True)
            return lambda: project
        try:
            source = capture_screenplay_image_source(project, request.revision, request.scene_id)
        except ValueError as error:
            raise CodedError(422, "sketch_source", "Cần chọn cảnh hợp lệ có hành động đã lưu trong kịch bản.") from error
        check_sketch_slots(project.screenplay_sketches)
        screenplay = source.source_screenplay
        scene = next(s for s in screenplay.scenes if s.id == source.target_scene_id)
        provider = get_image_provider()
        sketch = ScreenplaySketch(
            id=request.request_id, created_at=datetime.now(UTC).isoformat(), source=source,
            instructions=request.instructions, prompt=screenplay_sketch_prompt(scene, screenplay, request.instructions),
            prompt_version=SCREENPLAY_SKETCH_PROMPT_VERSION, model=provider.model, parameters=dict(provider.parameters),
        )
        project.screenplay_sketches.append(sketch)
        if call:
            call.register(sketch)
        projects.save_project(project, "sketch_checkpoint", assistant=call)
    return lambda: complete_sketch(project_id, sketch, provider, "screenplay_sketches", call)


@router.get("/{project_id}/screenplay-sketches/{sketch_id}/image")
def read_screenplay_sketch(project_id: str, sketch_id: SceneId):
    with projects.project_errors():
        project = projects.load_project(project_id)
        sketch = find_sketch(project.screenplay_sketches, sketch_id)
        if sketch.status != "ready":
            raise HTTPException(404, "Chưa có ảnh để xem.")
        return image_response(project.id, sketch.asset_id)


@router.post("/{project_id}/screenplay-sketches/{sketch_id}/keep", response_model=ProjectResponse)
def keep_screenplay_sketch(project_id: str, sketch_id: SceneId, request: RevisionRequest):
    with projects.project_errors():
        project = projects.load_project(project_id, request.revision)
        sketch = find_sketch(project.screenplay_sketches, sketch_id)
        if sketch.id not in project.applicable_screenplay_sketch_ids or not sketch.asset_id:
            raise CodedError(409, "sketch_stale", "Ảnh chưa sẵn sàng, đã bỏ hoặc nguồn kịch bản đã đổi.")
        verify_image_for_keep(project.id, sketch.asset_id)
        project.selected_screenplay_sketches[sketch.source.target_scene_id] = sketch.id
        return projects.save_project(project)


@router.post("/{project_id}/screenplay-sketches/{sketch_id}/discard", response_model=ProjectResponse)
def discard_screenplay_sketch(project_id: str, sketch_id: SceneId, request: RevisionRequest):
    with projects.project_errors():
        project = projects.load_project(project_id, request.revision)
        sketch = find_sketch(project.screenplay_sketches, sketch_id)
        sketch.status = "discarded"
        selected = project.selected_screenplay_sketches
        if selected.get(sketch.source.target_scene_id) == sketch.id:
            del selected[sketch.source.target_scene_id]
        return projects.save_project(project)
