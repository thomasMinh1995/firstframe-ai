import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException

from app.api.error_codes import http_error, validation_error
from app.api.routes.draft_runs import router as draft_runs_router, lifespan as draft_lifespan
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware import Middleware

from app.runtime import profile, release, validate_profile
from app.api.ai_usage import AIRequestQuota
from app.api.auth import AuthenticationMiddleware, allowed_origins, router as auth_router
from app.api.request_body import RequestBodyLimit, api_max_request_bytes
from app.api.routes.dataset_branches import router as dataset_branches_router
from app.api.routes.dataset_transfer import router as dataset_transfer_router
from app.api.routes.datasets import router as datasets_router
from app.api.routes.demo import router as demo_router
from app.api.routes.generate import router as generate_router
from app.api.routes.health import router as health_router
from app.api.routes.projects import router as projects_router
from app.api.routes.screenplay_reviews import router as screenplay_reviews_router
from app.api.routes.screenplay_imports import router as screenplay_imports_router
from app.api.routes.screenplays import router as screenplays_router
from app.api.routes.scene_sketches import router as scene_sketches_router
from app.api.routes.stream_control import router as stream_control_router
from app.application.workflow_tracing import TRACE_ID_HEADER, flush_workflow_traces


@asynccontextmanager
async def lifespan(app):
    if profile() != "local":
        logging.getLogger("uvicorn.error").info(
            "FirstFrame environment=%s release=%s", profile(), release()
        )
    try:
        async with draft_lifespan(app):
            yield
    finally:
        await asyncio.to_thread(flush_workflow_traces)


def create_app() -> FastAPI:
    validate_profile()
    app = FastAPI(
        lifespan=lifespan,
        middleware=[Middleware(RequestBodyLimit, max_bytes=api_max_request_bytes())],
        title="FirstFrame AI API",
        description="Backend foundation for the FirstFrame AI Creative Reasoning Harness.",
        version="0.1.0",
    )
    app.add_exception_handler(HTTPException, http_error)
    app.add_exception_handler(RequestValidationError, validation_error)
    app.state.ai_request_quota = AIRequestQuota()
    app.add_middleware(AuthenticationMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins(),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["Content-Disposition", "Retry-After", "X-FirstFrame-Error", TRACE_ID_HEADER],
    )
    app.include_router(auth_router)
    app.include_router(draft_runs_router)
    app.include_router(health_router)
    app.include_router(demo_router)
    app.include_router(datasets_router)
    app.include_router(dataset_transfer_router)
    app.include_router(dataset_branches_router)
    app.include_router(generate_router)
    app.include_router(screenplay_reviews_router)
    app.include_router(screenplays_router)
    app.include_router(screenplay_imports_router)
    app.include_router(scene_sketches_router)
    app.include_router(stream_control_router)
    app.include_router(projects_router)
    return app


app = create_app()
