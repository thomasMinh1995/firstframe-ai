"""Read or stop a registered operation without starting or charging for AI work."""

import asyncio
import json
import os

from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.api import auth
from app.api.error_codes import CodedError
from app.api.routes import projects
from app.application.project_store import ProjectNotFound

router = APIRouter(prefix="/api/projects/{project_id}/operations", tags=["projects"])


class OperationStatus(BaseModel):
    project_id: str
    request_id: str
    operation: str
    source_revision: int
    status: str
    progress: int
    result_id: str | None
    capabilities: list[str]


def _status(project_id: str, request_id: str, request: Request, response: Response,
            *, cancel: bool) -> OperationStatus:
    ops = projects.get_project_store().stream_operations(project_id, owner_uid=request.state.owner_uid)
    try:
        op = ops.request_cancel(request_id) if cancel else ops.get(request_id)
    except ProjectNotFound:
        raise HTTPException(404, "Không tìm thấy dự án.", headers={"Cache-Control": "no-store"}) from None
    if cancel and op.status == "running":
        raise CodedError(409, "stream_cancel_unsupported", "Lượt này chưa hỗ trợ dừng.")
    response.headers["Cache-Control"] = "no-store"
    return OperationStatus(
        project_id=project_id, request_id=request_id, operation=op.kind, source_revision=op.source_revision,
        status=op.status, progress=op.progress, result_id=op.result_id, capabilities=op.capabilities,
    )


class Snapshot(OperationStatus):
    project_revision: int
    saved_revision: int | None
    reason: str | None
    scene_id: str | None
    script_id: str | None
    scope: str | None


def _snapshot(project_id: str, request_id: str, request: Request) -> Snapshot:
    ops = projects.get_project_store().stream_operations(project_id, owner_uid=request.state.owner_uid)
    try:
        return Snapshot(**ops.snapshot(request_id))
    except ProjectNotFound:
        raise HTTPException(404, headers={"Cache-Control": "no-store"}) from None


@router.get("/{request_id}")
def operation_status(project_id: str, request_id: str, request: Request, response: Response,
                     snapshot: bool = False) -> Snapshot | OperationStatus:
    if snapshot:
        response.headers["Cache-Control"] = "no-store"
        return _snapshot(project_id, request_id, request)
    return _status(project_id, request_id, request, response, cancel=False)


@router.post("/{request_id}/cancel")
def cancel_operation(project_id: str, request_id: str, request: Request, response: Response) -> OperationStatus:
    return _status(project_id, request_id, request, response, cancel=True)


POLL_SECONDS = 1.0


@router.get("/{request_id}/events")
async def operation_events(project_id: str, request_id: str, request: Request):
    if os.getenv("FIRSTFRAME_STREAM_RECOVERY") != "true":
        raise HTTPException(404)

    async def read():
        return await asyncio.to_thread(_snapshot, project_id, request_id, request)

    initial = await read()
    source = initial.model_dump(include={"project_id", "request_id", "operation", "source_revision",
                                         "scene_id", "script_id", "scope"})

    async def stream():
        sent_meta = False
        previous = None
        loop = asyncio.get_running_loop()
        heartbeat = loop.time() + 15
        seq = 0
        # Re-read after headers and on every tick, even when a different process owns the worker.
        while True:
            due = loop.time() >= heartbeat
            try:
                state = await read()
                if state.model_dump(include=set(source)) != source:
                    return
                uid = request.state.owner_uid
                if uid is not None and (state != previous or due):
                    token = request.headers.get("authorization", "").partition(" ")[2].strip()
                    if (await asyncio.to_thread(auth.verify_google_token, token)).uid != uid:
                        return
            except HTTPException:
                return
            if not sent_meta:
                yield json.dumps(dict(source, type="meta", sequence=0, version=2,
                                      capabilities=["operation_state"])) + "\n"
                sent_meta = True
                # The sender may have blocked on meta while access or the result changed.
                continue
            if state != previous:
                seq += 1
                yield json.dumps(dict(state.model_dump(), type="operation_state", sequence=seq)) + "\n"
                if state.status not in ("running", "cancel_requested"):
                    return
                previous = state
            elif due:
                yield "\n"
            if due:
                heartbeat = loop.time() + 15
            await asyncio.sleep(POLL_SECONDS)

    return StreamingResponse(stream(), media_type="application/x-ndjson",
                             headers={"Cache-Control": "no-store, no-transform", "X-Accel-Buffering": "no"})
