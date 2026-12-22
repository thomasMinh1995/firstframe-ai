"""Read or stop a registered operation without starting or charging for AI work."""

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel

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


@router.get("/{request_id}")
def operation_status(project_id: str, request_id: str, request: Request, response: Response) -> OperationStatus:
    return _status(project_id, request_id, request, response, cancel=False)


@router.post("/{request_id}/cancel")
def cancel_operation(project_id: str, request_id: str, request: Request, response: Response) -> OperationStatus:
    return _status(project_id, request_id, request, response, cancel=True)
