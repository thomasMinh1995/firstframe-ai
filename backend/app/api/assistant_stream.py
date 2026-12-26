"""Opt-in, source-bound NDJSON for operations that checkpoint an item before generation."""

import asyncio
import os
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import partial
from typing import Any

from fastapi import HTTPException, Request
from fastapi.responses import StreamingResponse

from app.api.routes import projects
from app.api.schemas.projects import (
    ProjectResponse,
    SceneProposal,
    SceneSketch,
    ScreenplayProposal,
    ScreenplayReview,
    ScreenplaySketch,
)
from app.api.schemas.scenes import SceneSuggestionRequest, SketchRequest
from app.api.schemas.screenplays import SceneWritingRequest
from app.api.stream_preview import WriterPreview
from app.application.project_store import ProjectConflict
from app.application.stream_blocks import Offer
from app.application.stream_control import run_cancellable
from app.application.stream_operations import CancellationRequested, StreamOperations

Item = ScreenplayProposal | ScreenplayReview | SceneProposal | SceneSketch | ScreenplaySketch
Input = SceneWritingRequest | SceneSuggestionRequest | SketchRequest


@dataclass(repr=False)
class AssistantCall:
    store: StreamOperations
    kind: str
    request: Input
    meta: dict[str, Any] = field(default_factory=dict)
    worker: str | None = None
    supports_cancel: bool = False
    offer_preview: Offer | None = None

    def register(self, item: Item, *, replay: bool = False, pending: ProjectResponse | None = None) -> None:
        request = self.request
        source = item.source if isinstance(item, ScreenplaySketch) else item
        scene_id = source.scene_id if isinstance(source, SceneSketch) else source.target_scene_id
        requested = request.scene_id if isinstance(request, SketchRequest) else request.target_scene_id
        if source.source_revision != request.revision or scene_id != requested or item.id != request.request_id:
            raise ProjectConflict
        target = {"scene_id": scene_id}
        if hasattr(source, "source_screenplay"):
            target["script_id"] = source.source_screenplay.id
        if isinstance(item, ScreenplayProposal):
            target["scope"] = request.scope
        data = None
        if pending is not None:
            if replay or not isinstance(item, ScreenplayProposal) or item.status != "pending" or (
                    not pending.screenplay_proposals or pending.screenplay_proposals[-1] is not item):
                raise ProjectConflict
            pending.edit_sessions = {}
            data = pending.model_dump(exclude_computed_fields=True)
            ProjectResponse.model_validate(data)
        op = self.store.claim(request.request_id, kind=self.kind, revision=request.revision,
                              target=target, inputs=request.model_dump(mode="json"),
                              supports_cancel=self.supports_cancel, pending=data)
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


def save_item(project_id: str, item: Item, call: AssistantCall | None, status: str | None = None,
              *, collection: str | None = None, publish: Callable[[], None] | None = None) -> dict[str, Any]:
    """Merge only the pending item, never the stale screenplay held by the worker."""
    field_name = collection or ("screenplay_proposals" if isinstance(item, ScreenplayProposal) else "screenplay_reviews")
    source = item.source if isinstance(item, ScreenplaySketch) else item

    def change(raw: dict[str, Any]) -> None:
        for i, old in enumerate(raw.get(field_name, [])):
            if old["id"] == item.id and old["status"] in {"pending", "discarded"}:
                if old.get("source", old)["source_revision"] != source.source_revision:
                    raise ProjectConflict
                saved = item.model_dump(mode="json")
                if old["status"] == "discarded":
                    saved["status"] = "discarded"
                    if publish:
                        saved["asset_id"] = None
                elif publish:
                    # The operation and pending item are locked together. Cancel can no longer win.
                    publish()
                raw[field_name][i] = saved
                return
        if call:
            raise ProjectConflict

    if not call:
        return projects.get_project_store().update(project_id, change)
    if not call.worker or item.id != call.request.request_id or project_id != call.store.project_id:
        raise ProjectConflict
    return call.store.save_assistant(item.id, call.worker, change, status)


async def assistant_stream(http: Request, project_id: str, request: Input, kind: str,
                           prepare: Callable[..., Callable[[], ProjectResponse]], *,
                           supports_cancel: bool = False) -> StreamingResponse:
    query = http.query_params
    version = query.get("stream_version", "1")
    if len(query.getlist("stream_version")) > 1 or (version != "1" and (
            version != "2" or query.getlist("request_id") != [request.request_id])):
        raise HTTPException(422, "Phiên bản luồng hoặc mã lượt không hợp lệ.")
    flag = ("FIRSTFRAME_OUTLINE_STREAM_V2" if isinstance(request, (SceneSuggestionRequest, SketchRequest))
            else "FIRSTFRAME_ASSISTANT_STREAM_V2")
    if version == "1" or os.getenv(flag, "true").lower() != "true":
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
        preview = None
        if (call.worker and kind == "screenplay-proposals" and query.getlist("preview") == ["true"]
                and os.getenv("FIRSTFRAME_SCREENPLAY_PREVIEW") == "true"
                and os.getenv("FIRSTFRAME_STREAM_BLOCKS") == "true"):
            preview = WriterPreview(call.meta, partial(store.preview_state, request.request_id, call.worker))
        return projects.project_stream(work, protocol=call, preview=preview)

    # Once admitted, even a disconnect during checkpoint creation must start the worker.
    return await asyncio.shield(start())
