"""Authenticated import. Reading a committed source stays available after rollback."""

import os
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import Field, TypeAdapter, ValidationError
from starlette.concurrency import run_in_threadpool

from app.api.error_codes import CodedError
from app.api.routes import projects
from app.api.schemas.projects import ProjectResponse
from app.api.schemas.scenes import SceneId
from app.api.schemas.pdf_import import PdfImport
from app.api.schemas.screenplay_import import ScreenplayImport
from app.application.import_store import ImportStore
from app.application.project_store import ProjectConflict, ProjectNotFound
from app.application.screenplay_import import ImportProblem

router = APIRouter(prefix="/api", tags=["screenplay imports"])
IMPORT = TypeAdapter(Annotated[ScreenplayImport | PdfImport, Field(discriminator="format")])
PRIVATE = {"Cache-Control": "no-store"}


def _error(status, code, line=None):
    return JSONResponse(
        {
            "code": code,
            "detail": "Không thể nhập kịch bản.",
            "params": {"line": line} if line else {},
        },
        status_code=status,
        headers=PRIVATE,
    )


def _create(body: bytes, owner: str | None):
    # Avoid the general validation handler returning private input values on malformed requests.
    try:
        payload = IMPORT.validate_json(body)
        if isinstance(payload, PdfImport) and os.getenv("FIRSTFRAME_SCREENPLAY_PDF_IMPORT") != "true":
            return _error(404, "import_disabled")
    except ValidationError:
        return _error(422, "import_invalid_request")
    try:
        project, created = ImportStore(projects.get_project_store()).create(payload, owner)
    except ImportProblem as exc:
        return _error(409 if exc.code == "import_preview_changed" else 422, exc.code, exc.line)
    except ProjectConflict:
        return _error(409, "import_conflict")
    except ValidationError:
        return _error(422, "import_limits")
    except sqlite3.Error:
        return _error(503, "import_unavailable")
    return JSONResponse(
        project.model_dump(mode="json"), status_code=201 if created else 200, headers=PRIVATE
    )


@router.post(
    "/screenplay-imports",
    response_model=ProjectResponse,
    status_code=201,
    responses={200: {"model": ProjectResponse}},
)
async def create_import(request: Request):
    if os.getenv("FIRSTFRAME_SCREENPLAY_IMPORT") != "true":
        return _error(404, "import_disabled")
    if (
        request.headers.get("content-type", "").partition(";")[0].strip().lower()
        != "application/json"
    ):
        return _error(415, "import_content_type")
    return await run_in_threadpool(_create, await request.body(), request.state.owner_uid)


def _read(request, *, request_id=None, project_id=None):
    store = ImportStore(projects.get_project_store())
    owner = request.state.owner_uid
    try:
        result = (
            {"project_id": store.lookup(request_id, owner)}
            if request_id is not None
            else store.source(project_id, owner)
        )
    except ProjectNotFound:
        raise CodedError(404, "not_found", "Không tìm thấy bản nhập.") from None
    except sqlite3.Error:
        return _error(503, "import_unavailable")
    return JSONResponse(result, headers=PRIVATE)


@router.get("/screenplay-imports/{request_id}")
def import_status(request: Request, request_id: SceneId):
    return _read(request, request_id=request_id)


@router.get("/projects/{project_id}/import-source")
def import_source(request: Request, project_id: SceneId):
    return _read(request, project_id=project_id)
