"""Opt-in, source-bound NDJSON for the two screenplay assistant routes."""

import asyncio
import os
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import partial
from typing import Any

from fastapi import HTTPException, Request
from fastapi.responses import StreamingResponse

from app.api.routes import projects
from app.api.schemas.projects import ProjectResponse, ScreenplayProposal, ScreenplayReview
from app.api.schemas.screenplays import SceneWritingRequest
from app.application.project_store import ProjectConflict
from app.application.stream_control import run_cancellable
from app.application.stream_operations import CancellationRequested, StreamOperations


@dataclass(repr=False)
class AssistantCall:
    store: StreamOperations
    kind: str
    request: SceneWritingRequest
    meta: dict[str, Any] = field(default_factory=dict)
    worker: str | None = None
    supports_cancel: bool = False

    def register(self, item: ScreenplayProposal | ScreenplayReview, *, replay: bool = False) -> None:
        request = self.request
        if item.source_revision != request.revision or item.target_scene_id != request.target_scene_id:
            raise ProjectConflict
        target = {"script_id": item.source_screenplay.id, "scene_id": item.target_scene_id}
        if isinstance(item, ScreenplayProposal):
            target["scope"] = request.scope
        op = self.store.claim(request.request_id, kind=self.kind, revision=request.revision,
                              target=target, inputs=request.model_dump(mode="json"),
                              supports_cancel=self.supports_cancel)
        self.worker = op.worker
        if replay:
            if op.status != "completed" or item.status in ("pending", "failed"):
                raise ProjectConflict
        elif not op.worker:
            raise ProjectConflict
        self.meta = dict(type="meta", version=2, sequence=0, capabilities=op.capabilities, operation=self.kind,
                         request_id=request.request_id, project_id=self.store.project_id,
                         source_revision=request.revision, **target)

    def progress(self, event: dict[str, Any]) -> None:
        if self.worker and "completed_excerpts" in event:
            self.store.progress(self.request.request_id, self.worker, event["completed_excerpts"])


def save_item(project_id: str, item: ScreenplayProposal | ScreenplayReview, call: AssistantCall | None,
              status: str | None = None) -> dict[str, Any]:
    """Merge only the pending item, never the stale screenplay held by the worker."""
    field_name = "screenplay_proposals" if isinstance(item, ScreenplayProposal) else "screenplay_reviews"

    def change(raw: dict[str, Any]) -> None:
        for i, old in enumerate(raw.get(field_name, [])):
            if old["id"] == item.id and old["status"] in {"pending", "discarded"}:
                if old["source_revision"] != item.source_revision:
                    raise ProjectConflict
                saved = item.model_dump(mode="json")
                if old["status"] == "discarded":
                    saved["status"] = "discarded"
                raw[field_name][i] = saved
                return
        if call:
            raise ProjectConflict

    if not call:
        return projects.get_project_store().update(project_id, change)
    if not call.worker or item.id != call.request.request_id or project_id != call.store.project_id:
        raise ProjectConflict
    return call.store.save_assistant(item.id, call.worker, change, status)


async def assistant_stream(http: Request, project_id: str, request: SceneWritingRequest, kind: str,
                           prepare: Callable[..., Callable[[], ProjectResponse]], *,
                           supports_cancel: bool = False) -> StreamingResponse:
    query = http.query_params
    version = query.get("stream_version", "1")
    if len(query.getlist("stream_version")) > 1 or (version != "1" and (
            version != "2" or query.getlist("request_id") != [request.request_id])):
        raise HTTPException(422, "Phiên bản luồng hoặc mã lượt không hợp lệ.")
    if version == "1" or os.getenv("FIRSTFRAME_ASSISTANT_STREAM_V2", "true").lower() != "true":
        return projects.project_stream(lambda: prepare(project_id, request)())

    async def start() -> StreamingResponse:
        store = projects.get_project_store().stream_operations(project_id, owner_uid=http.state.owner_uid)
        call = AssistantCall(store, kind, request, supports_cancel=supports_cancel)
        try:
            work = await asyncio.to_thread(prepare, project_id, request, call)
        except Exception:
            if call.worker:
                try:
                    await asyncio.to_thread(store.finish, request.request_id, call.worker, "failed")
                except CancellationRequested:
                    # Preparation already unwound. No worker can start or write after this point.
                    await asyncio.to_thread(store.finish, request.request_id, call.worker, "cancelled")
            raise
        if call.worker and "cancel" in call.meta["capabilities"]:
            work = partial(run_cancellable, store, request.request_id, call.worker, work)
        return projects.project_stream(work, protocol=call)

    # Once admitted, even a disconnect during checkpoint creation must start the worker.
    return await asyncio.shield(start())
