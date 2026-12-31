import asyncio
import json
import os
from contextlib import aclosing, asynccontextmanager, suppress
from datetime import datetime
from functools import partial
from hashlib import sha256
from uuid import uuid4
from typing import Annotated, Literal, get_args

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field

from app.api import auth
from app.core.artifacts import PendingTurnReason
from app.api.ai_usage import AI_REQUEST_DEPENDENCIES, check_ai_usage
from app.api.routes import projects, screenplays, screenplay_reviews
from app.api.schemas.projects import ProjectResponse, StoryDraft
from app.api.schemas.screenplays import ScreenplayEdit
from app.api.schemas.scenes import SceneId
from app.api.schemas.draft_runs import DraftRunResponse, PendingSceneResponse
from app.application import draft_events
from app.application import draft_workflow as workflow, pending_scene
from app.application.ai_provider import MalformedProviderResponseError
from app.application.film_duration import target_for, film_duration, EXPLICIT
from app.application.workflow_tracing import draft_trace_id, milestone
from app.application import draft_progress as progress
from app.application.generated_language import MISMATCH
from app.application.intent_validation import CONFLICT
from app.application.draft_run_store import DraftRunStore, active_run
from app.application.language import resolve_writing_target
from app.application.provenance import attribute_edits, draft_fields, scene_fields
from app.application.project_store import ProjectConflict, ProjectNotFound
from app.application.workflow import create_provider
from app.infrastructure.provider_factory import outline_reviewer

router = APIRouter(prefix="/api/projects/{project_id}/draft-runs", tags=["draft-runs"])


def store():
    return DraftRunStore(projects.get_project_store().path)


def providers():
    scenes = projects.get_scene_provider()
    selected = [create_provider(), scenes, screenplays.get_screenplay_provider(), screenplay_reviews.get_review_provider()]
    # A fifth slot locks the independent checker. Preserve four-slot checkpoints by default.
    if reviewer := outline_reviewer(scenes):
        selected.append(reviewer)
    return selected


def auto_continue_at(run, block_reason):
    # Only a confirmed, non-streaming Gemini Developer rejection carries this timestamp.
    if (block_reason or run.get("auto_503_used") or os.getenv("FIRSTFRAME_DRAFT_AUTO_RETRY") != "true"
            or run["status"] not in ("partial", "failed", "interrupted")
            or run["sending"] or run.get("source_conflict") or not run["calls"]):
        return None
    last = run["calls"][-1]
    step = {
        "reasoning": "clarify", "planning": "plan", "evaluation": "plan_review",
        "scene_generation": "outline", "outline_cut_review": "outline",
        "screenplay_generation": "write",
    }.get(last["stage"])
    if (step != run["step"] or last.get("repair_of")
            or progress.confirmed_rejection(last) != "unavailable"
            or any(progress.confirmed_rejection(c) == "unavailable" for c in run["calls"][:-1])):
        return None
    return last.get("retry_not_before")


def brief(run):
    result = {k: v for k, v in run.items() if k not in (
        "auto_503_used", "candidate", "original", "source_content", "writing_source_key", "calls", "config", "owner",
        "plan_review_result", "plan_review_failure", "repair_failure", "pending_scene", "review_scenes", "review_uid",
        "review_receipt", "pending_discarded", "outline_speaker_issue", "pending_turn_reason",
    )}
    result.update(progress.public_progress(run))
    config = None
    if run["status"] in ("needs_input", "partial", "failed", "interrupted"):
        try:
            config = workflow.configuration(providers())
        except Exception:
            pass  # Reading saved work must remain available when AI is unconfigured.
    result["target_language"] = progress.run_target(run, config)
    reason = progress.continuation_block(run, config)
    result.update(can_continue=reason is None, continue_block_reason=reason,
                  continue_block_message=progress.CONTINUE_MESSAGES.get(reason))
    if reason == "pending_turn" and run.get("pending_turn_reason") in get_args(PendingTurnReason):
        result["pending_turn_reason"] = run["pending_turn_reason"]
    rejection = None
    if reason != "pending_turn" and run["status"] in ("partial", "failed", "interrupted") and run["calls"]:
        rejection = progress.confirmed_rejection(run["calls"][-1])
    result["provider_rejection"] = rejection
    result["auto_continue_at"] = auto_continue_at(run, reason)
    # Provider errors can contain prompts or raw model output. Keep them private.
    result["error_code"] = result["review_error_code"] = None
    if message := progress.outline_message(run):
        result["error_code"] = "outline_rejected"
        result["outline_speaker_issue"] = progress.outline_speaker_issue(run)
        result["error"] = message
    elif result["error"] and run.get("error_code") == CONFLICT:
        result["error_code"] = CONFLICT
        result["error"] = "Phần mới viết trái với lựa chọn của tác giả. Phần đã lưu vẫn được giữ."
    elif result["error"] and run.get("error_code") == MISMATCH:
        result["error_code"] = MISMATCH
        result["error"] = "Phần mới viết sai ngôn ngữ sáng tác. Phần đã lưu vẫn được giữ."
    elif result["error"] and run.get("source_conflict"):
        result["error_code"] = "source_conflict"
    elif result["error"]:
        result["error_code"] = rejection or "generation_failed"
        if rejection == "rate_limited":
            result["error"] = "Gemini đã đạt hạn mức (429). Phần đã lưu vẫn được giữ."
        elif rejection == "unavailable":
            result["error"] = "Gemini tạm thời quá tải (503). Phần đã lưu vẫn được giữ."
        else:
            result["error"] = "Lượt tạo gặp lỗi. Phần đã lưu vẫn được giữ; hãy kiểm tra trạng thái trước khi tiếp tục."
    if result["review_error"] and run.get("review_error_code") == MISMATCH:
        result["review_error_code"] = MISMATCH
        result["review_error"] = "Góp ý sai ngôn ngữ sáng tác. Bạn vẫn đọc được bản đã lưu."
    elif result["review_error"]:
        invalid_anchor = run["review_error"] in ("invalid_anchor", "Card review contains an invalid anchor or missing next step.")
        result["review_error_code"] = "invalid_anchor" if invalid_anchor else "incomplete"
        result["review_error"] = (
            "Góp ý Story plan có liên kết card hoặc bước sửa không hợp lệ. "
            "Bản nháp và tiến độ đã lưu vẫn được giữ. Hệ thống không tự gọi lại AI."
            if invalid_anchor
            else "Góp ý chưa hoàn tất. Bản nháp đã lưu vẫn đọc được."
        )
    return DraftRunResponse.model_validate(result).model_dump(mode="json")


class Start(BaseModel):
    review_scenes: bool = Field(default=False, strict=True)
    revision_instructions: str = Field(default="", max_length=2000)
    model_config = ConfigDict(extra="forbid")
    request_id: SceneId
    revision: int = Field(ge=0)


class Continue(BaseModel):
    auto_503: bool = Field(default=False, strict=True)
    model_config = ConfigDict(extra="forbid")
    candidate_revision: int = Field(ge=0)
    answers: list[str] | None = Field(default=None, max_length=20)


class CandidateEdit(BaseModel):
    save_id: SceneId | None = None
    model_config = ConfigDict(extra="forbid")
    revision: int = Field(ge=0)
    draft: StoryDraft | None = None
    answers: list[str] | None = Field(default=None, max_length=20)
    screenplay: ScreenplayEdit | None = None


class Adopt(Continue):
    revision: int = Field(ge=0)


@asynccontextmanager
async def lifespan(app):
    store().recover(workflow.OWNER)
    yield


@router.get("", response_model=list[DraftRunResponse])
def list_runs(project_id: str):
    with projects.project_errors():
        projects.load_project(project_id)
        return [brief(r) for r in store().rows(project_id)]


@router.post("", response_model=DraftRunResponse)
def start(project_id: str, request: Start, http_request: Request):
    with projects.project_errors():
        s = store()
        old = next((r for r in s.rows(project_id) if r["id"] == request.request_id), None)
        if old:
            if old["source_revision"] != request.revision or old.get("revision_instructions", "") != request.revision_instructions:
                raise ProjectConflict
            return brief(old)
        blocking = next((r for r in s.rows(project_id) if active_run(r)), None)
        if blocking:
            raise active_conflict(blocking)
        p = projects.load_project(project_id, request.revision)
        if not p.idea.strip():
            raise HTTPException(422, "Hãy nhập ý tưởng trước khi tạo bản nháp.")
        if request.revision_instructions and len(p.constraints) >= 20:
            raise HTTPException(422, "Hãy gộp bớt giới hạn trước khi thêm yêu cầu cấu trúc mới.")
        if request.revision_instructions:
            extra = request.revision_instructions
            if ((EXPLICIT.match(extra) and not film_duration("", [extra]))
                    or film_duration(p.idea, [*p.constraints, extra]) != target_for(p)):
                raise HTTPException(422, "Đổi thời lượng trong Chất liệu trước khi tạo bản mới.")
        target = resolve_writing_target(p.idea, p.response_language)
        check_ai_usage(http_request)
        selected = providers()
        try:
            options = {"review_scenes": True} if request.review_scenes and pending_scene.enabled() else {}
            run, created = s.create_run(project_id, request.request_id, request.revision,
                workflow.configuration(selected), workflow.OWNER, request.revision_instructions, target_language=target,
                **options)
        except ProjectConflict:
            blocking = next((r for r in s.rows(project_id) if active_run(r)), None)
            if blocking:
                raise active_conflict(blocking)
            raise
        if created:
            workflow.launch(s, project_id, run["id"], selected)
        return brief(run)


def active_conflict(run):
    return HTTPException(409, detail={"code": "active_draft_run", "run": brief(run),
        "message": "Đang có một lượt tạo chưa kết thúc. Mở tiến độ của lượt này để tiếp tục; phần đã lưu vẫn được giữ."})


@router.get("/{run_id}", response_model=DraftRunResponse)
def status(project_id: str, run_id: SceneId):
    with projects.project_errors():
        return brief(store().get_run(project_id, run_id))


HEARTBEAT = 15


class _DraftResponse(StreamingResponse):
    async def stream_response(self, send):
        # Also release the subscription when send itself fails or is cancelled.
        async with aclosing(self.body_iterator):
            await super().stream_response(send)


@router.get("/{run_id}/events")
async def events(project_id: str, run_id: SceneId, request: Request):
    if os.getenv("FIRSTFRAME_DRAFT_RUN_EVENTS") != "true":
        raise HTTPException(404)
    db, uid = store(), request.state.owner_uid
    read = partial(db.event_state, project_id, run_id, uid)
    with projects.project_errors():
        source, *_ = await asyncio.to_thread(read)

    async def stream():
        loop = asyncio.get_running_loop()
        heartbeat = loop.time() + HEARTBEAT
        seq = 0
        previous = None
        yield json.dumps({
            "type": "meta", "version": 2, "request_id": run_id, "sequence": 0, "project_id": project_id,
            "source_revision": source, "operation": "draft-runs", "capabilities": ["draft_state"],
        }) + "\n"
        with draft_events.subscribe((db.path, project_id, run_id), uid) as feed:
            while True:
                due = loop.time() >= heartbeat
                try:
                    if due and uid is not None:
                        token = request.headers["authorization"].partition(" ")[2].strip()
                        if (await asyncio.to_thread(auth.verify_google_token, token)).uid != uid:
                            return
                    state, changed, expires = await feed.snapshot(read)
                except (ProjectNotFound, HTTPException):
                    return  # No further data after access loss. GET will reconcile.
                if state[0] != source:
                    return
                if state != previous:
                    _, status, progress_revision, candidate_revision = state
                    seq += 1
                    yield json.dumps({
                        "type": "draft_state", "request_id": run_id, "run_id": run_id, "sequence": seq,
                        "status": status, "progress_revision": progress_revision, "candidate_revision": candidate_revision,
                    }) + "\n"
                    previous = state
                    if status != "running":
                        return
                elif due:
                    yield "\n"
                if due:
                    heartbeat = loop.time() + HEARTBEAT
                with suppress(TimeoutError):
                    async with asyncio.timeout_at(min(expires, heartbeat)):
                        await changed.wait()

    return _DraftResponse(stream(), media_type="application/x-ndjson",
                          headers={"Cache-Control": "no-store, no-transform", "X-Accel-Buffering": "no"})


def candidate_response(run):
    return {"revision": run["candidate_revision"], "save_id": run.get("last_candidate_save_id"),
            "project": ProjectResponse.model_validate(run["candidate"]),
            "plan_review": run.get("plan_review_result")}


class SceneDecision(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    candidate_revision: int = Field(ge=0)
    action: Literal["check", "use", "discard"]
    actions: list[Annotated[str, Field(min_length=1, max_length=10000)]] | None = Field(default=None, max_length=200)


@router.get("/{run_id}/pending-scene", response_model=PendingSceneResponse)
def read_pending(project_id: str, run_id: SceneId, request: Request):
    with projects.project_errors():
        record, revision, stale = store().pending_snapshot(project_id, run_id, request.state.owner_uid)
        numbers = [1] if record["step"] == "outline" else [
            i for i, b in enumerate(record["scene"]["blocks"], 1) if b["kind"] == "action"
        ]
        return dict(project_id=project_id, run_id=run_id, candidate_revision=revision, action_numbers=numbers,
                    step=record["step"], number=record["number"], block=record["block"],
                    requirement=record["requirement"], reason=record["reason"], verdict=record["verdict"],
                    actions=pending_scene.action_texts(record), stale=stale, enabled=pending_scene.enabled())


@router.post("/{run_id}/pending-scene", response_model=DraftRunResponse)
def decide_pending(project_id: str, run_id: SceneId, request: SceneDecision, http_request: Request):
    fingerprint = sha256(request.model_dump_json().encode()).hexdigest()

    def apply(run):
        if run.get("review_uid") != http_request.state.owner_uid:
            raise ProjectNotFound
        try:
            return pending_scene.decide(run, request.candidate_revision, request.action, request.actions, fingerprint)
        except (ValueError, MalformedProviderResponseError) as error:
            raise HTTPException(422, "Hãy kiểm tra nội dung, ngôn ngữ và giới hạn của cảnh.") from error

    with projects.project_errors():
        return brief(store().change(project_id, run_id, apply, review_source=True))


@router.get("/{run_id}/candidate")
def candidate(project_id: str, run_id: SceneId):
    with projects.project_errors():
        return candidate_response(store().get_run(project_id, run_id))


@router.put("/{run_id}/candidate")
def edit_candidate(project_id: str, run_id: SceneId, request: CandidateEdit):
    with projects.project_errors():
        fingerprint = sha256(request.model_dump_json().encode()).hexdigest()
        def edit(r):
            if r.get("pending_scene"):
                raise ProjectConflict
            if request.save_id and r.get("last_candidate_save_id") == request.save_id:
                if r.get("candidate_fingerprint") != fingerprint or r["candidate_revision"] != request.revision + 1:
                    raise ProjectConflict
                return
            if r["status"] not in ("needs_input", "ready", "partial", "failed", "interrupted", "cancelled") or r["candidate_revision"] != request.revision or r["adopted_revision"] is not None:
                raise ProjectConflict
            previous = r["candidate"]
            p = ProjectResponse.model_validate(previous)
            if p.draft is None and r["status"] != "needs_input":
                raise ProjectConflict
            if request.answers is not None:
                if len(request.answers) != len(p.answers) or any(len(a) > 2000 for a in request.answers):
                    raise ProjectConflict
                if r["status"] != "needs_input" and request.answers != p.answers:
                    raise ProjectConflict
                p.answers = request.answers
            if p.draft is not None and request.draft is None:
                raise HTTPException(422, "Giữ story plan của candidate khi sửa.")
            if p.draft is not None:
                r["original"] = r["original"] or r["candidate"]
            p.draft_provenance = attribute_edits(p.draft_provenance, draft_fields(p.draft), draft_fields(request.draft))
            p.draft = request.draft
            if request.screenplay is not None:
                edit, script = request.screenplay, p.screenplay
                if script is None or (edit.id, edit.version) != (script.id, script.version) or [(s.id, s.source_scene_id) for s in edit.scenes] != [(s.id, s.source_scene_id) for s in script.scenes]:
                    raise ProjectConflict
                owners = {b.id: s.id for s in script.scenes for b in s.blocks}
                if any(b.id in owners and owners[b.id] != s.id for s in edit.scenes for b in s.blocks):
                    raise ProjectConflict
                script.provenance = attribute_edits(script.provenance, scene_fields(script.scenes, True), scene_fields(edit.scenes, True))
                script.scenes = edit.scenes
                script.version += 1
                r["completed_scenes"] = sum(bool(s.heading.strip() and s.blocks and all(
                    b.text.strip() and (b.kind != "dialogue" or b.speaker.strip()) for b in s.blocks)) for s in script.scenes)
                if r["status"] == "ready" and r["completed_scenes"] != r["total_scenes"]:
                    r["status"] = "partial"
            r["candidate"] = p.model_dump(mode="json", exclude={"writing_targets"})
            r["candidate_revision"] += 1
            r.update(last_candidate_save_id=request.save_id, candidate_fingerprint=fingerprint)
            progress.candidate_edited(r, previous)
        r = store().change(project_id, run_id, edit)
        return candidate_response(r)


@router.post("/{run_id}/continue", response_model=DraftRunResponse, dependencies=AI_REQUEST_DEPENDENCIES)
def resume(project_id: str, run_id: SceneId, request: Continue, http_request: Request):
    with projects.project_errors():
        selected = providers()
        current = projects.load_project(project_id)
        def claim(r):
            if r["candidate_revision"] != request.candidate_revision or r["status"] not in ("needs_input", "partial", "failed", "interrupted") or r["adopted_revision"] is not None:
                raise ProjectConflict
            config = workflow.configuration(selected)
            reason = progress.continuation_block(r, config)
            if request.auto_503:
                due = auto_continue_at(r, reason)
                if request.answers is not None or not due or datetime.fromisoformat(progress.timestamp()) < datetime.fromisoformat(due):
                    raise ProjectConflict
            if reason:
                raise HTTPException(409, progress.CONTINUE_MESSAGES[reason])
            p = ProjectResponse.model_validate(r["candidate"])
            if target_for(current) != target_for(p):
                raise HTTPException(409, "Thời lượng đã đổi. Mở lại bản đang tạo hoặc bắt đầu lượt mới.")
            if request.answers is not None:
                if r["status"] != "needs_input" or p.analysis is None or len(request.answers) != len(p.analysis.missing_information) or any(len(a) > 2000 for a in request.answers):
                    raise HTTPException(422, "Câu trả lời không khớp câu hỏi của lượt này.")
                p.answers = request.answers
                r["candidate"] = p.model_dump(mode="json", exclude={"writing_targets"})
            if request.auto_503:
                # A restart before the next physical send must not offer another automatic claim.
                r["auto_503_used"] = True
            starting_plan = r["status"] == "needs_input" and r["step"] == "plan" and p.draft is None
            r.update(status="running", owner=workflow.OWNER, sending=False, error=None,
                     target_language=progress.run_target(r, config))
            r["candidate_revision"] += 1
            # A reader can leave before the worker publishes its first checkpoint.
            if starting_plan and p.analysis:
                progress.ensure_progress(r)
                progress.complete_item(r, "intent", p.analysis.artifact_id)
                progress.update_item(r, "plan", "running")
        s = store()
        guards = {"review_source": True, "expected_uid": http_request.state.owner_uid} if request.auto_503 else {}
        run = s.change(project_id, run_id, claim, **guards)
        workflow.launch(s, project_id, run_id, selected)
        return brief(run)


@router.post("/{run_id}/cancel", response_model=DraftRunResponse)
def cancel(project_id: str, run_id: SceneId):
    with projects.project_errors():
        def stop(r):
            if r["adopted_revision"] is not None:
                raise ProjectConflict
            r.pop("pending_scene", None)
            r["cancel_requested"] = True
            if r["status"] != "running":
                r["status"] = "cancelled"
                progress.end_items(r, "cancelled", "cancelled")
        return brief(store().change(project_id, run_id, stop))


@router.post("/{run_id}/adopt", response_model=ProjectResponse)
def adopt(project_id: str, run_id: SceneId, request: Adopt):
    with projects.project_errors():
        saved = store().adopt(project_id, run_id, request.revision, request.candidate_revision)
        milestone("adopt", draft_trace_id(project_id, run_id), status="applied", value=request.candidate_revision)
        return saved
