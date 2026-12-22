"""Negotiation and admission for revision-only story requests."""

import os
from dataclasses import dataclass
from typing import Any

from fastapi import HTTPException
from pydantic import ValidationError

from app.api.schemas.projects import RevisionRequest
from app.api.schemas.scenes import SceneId
from app.application.project_store import ProjectConflict
from app.application.stream_control import cancellation_point, run_cancellable
from app.application.stream_operations import CancellationRequested, StreamOperations


class StoryInput(RevisionRequest):
    request_id: SceneId


@dataclass(repr=False)
class StoryStream:
    store: StreamOperations
    request: StoryInput
    worker: str
    meta: dict[str, Any]

    @classmethod
    def start(cls, http, projects, project_id, kind, body, checkpoints, proposal_only):
        query = http.query_params
        version = query.get("stream_version", "1")
        if len(query.getlist("stream_version")) > 1 or version not in ("1", "2"):
            raise HTTPException(422, "Phiên bản luồng không hợp lệ.")
        if version == "1" or os.getenv("FIRSTFRAME_STORY_STREAM_V2", "true").lower() != "true":
            return None
        try:
            request = StoryInput(revision=body.revision, request_id=query.get("request_id"))
        except ValidationError:
            raise HTTPException(422, "Mã lượt không hợp lệ.") from None
        if len(query.getlist("request_id")) != 1:
            raise HTTPException(422, "Chỉ dùng một mã lượt.")
        store = projects.stream_operations(project_id, owner_uid=http.state.owner_uid)
        op = store.claim(request.request_id, kind=kind, revision=body.revision, target={},
                         inputs={"proposal_only": proposal_only}, supports_cancel=True)
        if not op.worker:
            raise ProjectConflict
        capabilities = op.capabilities
        if checkpoints and kind == "plan":
            capabilities.append("checkpoint")
        meta = {"type": "meta", "version": 2, "sequence": 0, "operation": kind, "project_id": project_id,
                "request_id": request.request_id, "source_revision": body.revision, "capabilities": capabilities}
        return cls(store, request, op.worker, meta)

    def progress(self, event):
        if event["status"] == "active":
            cancellation_point()

    def run(self, action):
        def work():
            try:
                cancellation_point()
                return action()
            except CancellationRequested:
                raise
            except Exception:
                # If cancel won during error translation, finish raises CancellationRequested.
                self.store.finish(self.request.request_id, self.worker, "failed")
                raise

        return run_cancellable(self.store, self.request.request_id, self.worker, work)
