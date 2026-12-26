"""Short SQLite transactions for one project's streaming requests. Never run a provider inside one."""

import json
import os
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from hashlib import sha256
from sqlite3 import Connection
from time import time as now
from typing import Any
from uuid import uuid4

from app.application.project_store import ProjectConflict, ProjectNotFound, ProjectStore
from app.application.sqlite_storage import ensure_stream_operations

# Wall-clock leases survive restarts. Reviews have a 60 s budget, writing can take 180 s per call.
LEASE_SECONDS = {
    "screenplay-reviews": 90, "screenplay-proposals": 240,
    "analyze": 240, "clarify": 240, "plan": 600, "review": 240, "scene-suggestions": 240,
    "scene-sketches": 600, "screenplay-sketches": 600,
}
RETAIN_SECONDS = 7 * 86400
ITEM_OPERATIONS = {"screenplay-proposals", "screenplay-reviews", "scene-suggestions",
                   "scene-sketches", "screenplay-sketches"}


class CancellationRequested(ProjectConflict):
    """Only the current worker can turn a stop request into a cancellation."""


@dataclass(frozen=True)
class Operation:
    kind: str
    source_revision: int
    status: str
    progress: int
    result_id: str | None
    worker: str | None = field(default=None, repr=False)  # Only on the winning claim.
    supports_cancel: bool = False

    @property
    def capabilities(self) -> list[str]:
        return ["cancel"] if self.supports_cancel and self.status in ("running", "cancel_requested") else []


class StreamOperations:
    def __init__(self, store: ProjectStore, project_id: str, owner_uid: str | None):
        self.store = store
        self.project_id = project_id
        self.owner_uid = owner_uid

    @contextmanager
    def _transaction(self) -> Iterator[tuple[Connection, float, int]]:
        with self.store._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            project = db.execute("SELECT revision FROM projects WHERE id=? AND owner_uid IS ?",
                                 (self.project_id, self.owner_uid)).fetchone()
            if not project:
                raise ProjectNotFound
            ensure_stream_operations(db)
            timestamp = now()
            # Expiry revokes the worker. Only reconciliation can close an ambiguous request.
            expired = db.execute("""SELECT request_id FROM stream_operations WHERE project_id=? AND expires<=?
                                    AND kind='plan' AND result_id IS NOT NULL""", (self.project_id, timestamp)).fetchall()
            db.execute("""UPDATE stream_operations SET status='interrupted', worker=NULL, expires=NULL
                          WHERE project_id=? AND expires<=?""", (self.project_id, timestamp))
            if expired:
                # Revoke the worker before releasing the pending critic. Never infer a confirmed stop.
                for (request_id,) in expired:
                    self._stop_critic(db, request_id, self._read(db, request_id))
                project = db.execute("SELECT revision FROM projects WHERE id=?", (self.project_id,)).fetchone()
            # Keep the request fingerprint and outcome as a replay barrier until project deletion.
            db.execute("""UPDATE stream_operations SET result_id=NULL, progress=0, finished=NULL,
                          saved_revision=NULL, source_keys=NULL
                          WHERE project_id=? AND finished<=?""", (self.project_id, timestamp - RETAIN_SECONDS))
            yield db, timestamp, project[0]

    def _read(self, db: Connection, request_id: str, *, worker: str | None = None) -> Operation:
        row = db.execute("""SELECT kind, source_revision, status, progress, result_id, supports_cancel
                            FROM stream_operations
                            WHERE project_id=? AND request_id=?""", (self.project_id, request_id)).fetchone()
        if not row:
            raise ProjectNotFound
        return Operation(row[0], row[1], row[2], row[3], row[4], worker, row[5] == 1)

    def claim(self, request_id: str, *, kind: str, revision: int,
              target: dict[str, Any], inputs: dict[str, Any], supports_cancel: bool = False,
              pending: dict[str, Any] | None = None) -> Operation:
        if kind not in LEASE_SECONDS or not request_id.strip() or type(revision) is not int:
            raise ValueError("Invalid operation")
        encoded = json.dumps([kind, revision, target, inputs], sort_keys=True, separators=(",", ":"), allow_nan=False)
        fingerprint = sha256(encoded.encode()).hexdigest()
        with self._transaction() as (db, timestamp, current):
            key = self.project_id, request_id
            existing = db.execute("SELECT fingerprint FROM stream_operations WHERE project_id=? AND request_id=?",
                                  key).fetchone()
            if existing:
                if existing[0] != fingerprint:
                    raise ProjectConflict
                return self._read(db, request_id)
            if current != revision:
                raise ProjectConflict
            worker = str(uuid4())
            # Freeze handler support on the winning claim, even across restarts and flag changes.
            enabled = supports_cancel is True and os.getenv("FIRSTFRAME_STREAM_CANCEL", "true").lower() == "true"
            keys = {k: target[k] for k in ("scene_id", "script_id", "scope") if k in target}
            db.execute("""INSERT INTO stream_operations
                          (project_id, request_id, kind, source_revision, fingerprint, status, worker, expires,
                           supports_cancel, source_keys) VALUES (?,?,?,?,?,'running',?,?,?,?)""",
                       (*key, kind, revision, fingerprint, worker, timestamp + LEASE_SECONDS[kind], enabled, json.dumps(keys)))
            # Only the winning claim can commit a new pending item. A failed save rolls back both.
            if pending is not None:
                if kind != "screenplay-proposals" or pending["id"] != self.project_id or pending["revision"] != current:
                    raise ProjectConflict
                self._replace_pending(db, request_id, pending)
            return self._read(db, request_id, worker=worker)

    def get(self, request_id: str) -> Operation:
        with self._transaction() as (db, _, _):
            return self._read(db, request_id)

    def snapshot(self, request_id: str) -> dict[str, Any]:
        """A consistent read, including before the next claim migrates an older database."""
        with self.store._connect() as db:
            db.execute("BEGIN")
            if not db.execute("PRAGMA table_info(stream_operations)").fetchone():
                raise ProjectNotFound
            cursor = db.execute("""SELECT o.*, p.revision AS project_revision
                FROM projects p JOIN stream_operations o ON o.project_id=p.id
                WHERE p.id=? AND p.owner_uid IS ? AND o.request_id=?""",
                (self.project_id, self.owner_uid, request_id))
            row = cursor.fetchone()
            if not row:
                raise ProjectNotFound
            record = dict(zip((c[0] for c in cursor.description), row))

        status = record["status"]
        timestamp = now()
        if record["expires"] is not None and record["expires"] <= timestamp:
            status = "interrupted"
        active = status in ("running", "cancel_requested")
        retired = not active and status != "interrupted" and (
            record["finished"] is None or record["finished"] <= timestamp - RETAIN_SECONDS)
        reason = None if active else ("lease_expired" if status == "interrupted" else status)
        keys = {} if retired else json.loads(record.get("source_keys") or "{}")
        return {
            "project_id": self.project_id, "request_id": request_id, "operation": record["kind"],
            "source_revision": record["source_revision"], "project_revision": record["project_revision"],
            "saved_revision": None if retired else record.get("saved_revision"),
            "status": status, "reason": "expired" if retired else reason,
            "result_id": None if retired else record["result_id"], "progress": 0 if retired else record["progress"],
            "capabilities": ["cancel"] if active and record.get("supports_cancel") else [],
            "scene_id": keys.get("scene_id"), "script_id": keys.get("script_id"), "scope": keys.get("scope"),
        }

    def _save(self, db: Connection, request_id: str, change: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
        saved = self.store._update_locked(db, self.project_id, change)
        db.execute("""UPDATE stream_operations SET saved_revision=? WHERE project_id=? AND request_id=?""",
                   (saved["revision"], self.project_id, request_id))
        return saved

    def _write_conflict(self, db: Connection, request_id: str, worker: str | None) -> ProjectConflict:
        # An unrelated save or cleanup conflict is never evidence of a cooperative stop.
        if worker and db.execute("""SELECT 1 FROM stream_operations
                                    WHERE project_id=? AND request_id=? AND worker=?
                                    AND status='cancel_requested'""", (self.project_id, request_id, worker)).fetchone():
            return CancellationRequested()
        return ProjectConflict()

    def progress(self, request_id: str, worker: str, completed: int) -> Operation:
        if type(completed) is not int or completed < 0:
            raise ValueError("Invalid progress")
        with self._transaction() as (db, timestamp, _):
            op = self._read(db, request_id)
            updated = db.execute("""UPDATE stream_operations SET progress=?, expires=?
                                    WHERE project_id=? AND request_id=? AND worker=?
                                    AND status='running' AND progress<=?""",
                                 (completed, timestamp + LEASE_SECONDS[op.kind], self.project_id, request_id,
                                  worker, completed))
            if updated.rowcount != 1:
                raise self._write_conflict(db, request_id, worker)
            return self._read(db, request_id)

    def preview_state(self, request_id: str, worker: str) -> tuple[int, bool]:
        """One read-only snapshot. Only Writer's pending, metadata and final saves may advance revision."""
        with self.store._connect() as db:
            row = db.execute("""SELECT p.revision, o.source_revision, o.status, o.worker, o.expires
                                FROM projects p JOIN stream_operations o ON o.project_id=p.id
                                WHERE p.id=? AND p.owner_uid IS ? AND o.request_id=?""",
                             (self.project_id, self.owner_uid, request_id)).fetchone()
        if not row:
            raise ProjectNotFound
        revision, source, status, owner, expires = row
        current = (status == "running" and owner == worker and expires > now() and revision == source + 2)
        return revision, current or (status == "completed" and revision == source + 3)

    def request_cancel(self, request_id: str) -> Operation:
        with self._transaction() as (db, _, _):
            db.execute("""UPDATE stream_operations SET status='cancel_requested'
                          WHERE project_id=? AND request_id=? AND status='running' AND supports_cancel=1""",
                       (self.project_id, request_id))
            return self._read(db, request_id)

    def _close(self, db: Connection, timestamp: float, request_id: str, status: str,
               result_id: str | None, *, expected: str, worker: str | None = None) -> Operation:
        if status not in ("completed", "failed", "cancelled"):
            raise ValueError("Invalid terminal state")
        updated = db.execute("""UPDATE stream_operations
                                SET status=?, result_id=?, finished=?, worker=NULL, expires=NULL
                                WHERE project_id=? AND request_id=? AND status=? AND worker IS ?""",
                             (status, result_id, timestamp, self.project_id, request_id, expected, worker))
        if updated.rowcount != 1:
            raise self._write_conflict(db, request_id, worker)
        return self._read(db, request_id)

    def _discard_pending(self, db: Connection, request_id: str, op: Operation) -> None:
        if op.kind not in ITEM_OPERATIONS:
            return
        field_name = op.kind.replace("-", "_")
        data = db.execute("SELECT data FROM projects WHERE id=?", (self.project_id,)).fetchone()[0]
        # Preparation can stop before the checkpoint exists. A manual discard is already final.
        project = json.loads(data)
        if op.kind == "scene-suggestions":
            staging = any(p["id"] == request_id for p in project.get("staging_proposals", []))
            field_name = "staging_proposals" if staging else "scene_proposals"
        for index, item in enumerate(project.get(field_name, [])):
            if item["id"] != request_id:
                continue
            if item.get("source", item)["source_revision"] != op.source_revision or item["status"] not in ("pending", "discarded"):
                raise ProjectConflict
            if item["status"] == "pending":
                def discard(raw: dict[str, Any], position: int = index) -> None:
                    raw[field_name][position]["status"] = "discarded"

                self._save(db, request_id, discard)
            return

    def finish(self, request_id: str, worker: str, status: str, *, result_id: str | None = None,
               change: Callable[[dict[str, Any]], None] | None = None) -> Operation:
        """Commit a verified result and the terminal marker together, or roll back both."""
        with self._transaction() as (db, timestamp, revision):
            required = "cancel_requested" if status == "cancelled" else "running"
            if status in ("cancelled", "failed"):
                prior = self._read(db, request_id)
                if prior.kind == "plan" and prior.result_id:
                    result_id = prior.result_id
                    self._stop_critic(db, request_id, prior)
            closed = self._close(db, timestamp, request_id, status, result_id, expected=required, worker=worker)
            if status == "cancelled":
                self._discard_pending(db, request_id, closed)
            if change is not None:
                if status != "completed" or revision != closed.source_revision:
                    raise ProjectConflict
                self._save(db, request_id, change)
            return closed

    def save_story(self, request_id: str, worker: str, data: dict[str, Any], *, checkpoint: bool) -> dict[str, Any]:
        """Only this worker can publish a checkpoint or commit a final story snapshot."""
        with self._transaction() as (db, timestamp, revision):
            op = self._read(db, request_id)
            if data["id"] != self.project_id or revision != data["revision"]:
                raise self._write_conflict(db, request_id, worker)
            if op.kind == "plan":
                generation = data["plan_generations"][-1]
                result_id = generation["id"]
                if generation["source_revision"] != op.source_revision:
                    raise ProjectConflict
                if not checkpoint and op.result_id != result_id:
                    raise ProjectConflict
            elif op.kind in ("analyze", "clarify", "review") and not checkpoint:
                result_id = data["feedback" if op.kind == "review" else "analysis"]["artifact_id"]
            else:
                raise ProjectConflict
            if checkpoint:
                updated = db.execute("""UPDATE stream_operations SET result_id=?, expires=?
                    WHERE project_id=? AND request_id=? AND worker=? AND status='running' AND result_id IS NULL""",
                    (result_id, timestamp + LEASE_SECONDS["plan"], self.project_id, request_id, worker))
                if updated.rowcount != 1:
                    raise self._write_conflict(db, request_id, worker)
            else:
                self._close(db, timestamp, request_id, "completed", result_id, expected="running", worker=worker)

            def replace(raw):
                raw.clear()
                raw.update(data)

            return self._save(db, request_id, replace)

    def _stop_critic(self, db: Connection, request_id: str, op: Operation) -> None:
        data = db.execute("SELECT data FROM projects WHERE id=?", (self.project_id,)).fetchone()[0]
        for index, item in enumerate(json.loads(data).get("plan_generations", [])):
            if (item["id"] == op.result_id and item["source_revision"] == op.source_revision
                    and item["critic_status"] == "pending"):
                def stop(raw, position=index):
                    generation = raw["plan_generations"][position]
                    generation["critic_status"] = "failed"
                    generation.pop("critic_error_code", None)

                self._save(db, request_id, stop)
                return

    def save_pending(self, request_id: str, worker: str, data: dict[str, Any]) -> dict[str, Any]:
        with self._transaction() as (db, _, revision):
            if data["id"] != self.project_id or data["revision"] != revision:
                raise ProjectConflict
            if not db.execute("""SELECT 1 FROM stream_operations WHERE project_id=? AND request_id=?
                AND source_revision=? AND worker=? AND status IN ('running', 'cancel_requested')""",
                (self.project_id, request_id, revision, worker)).fetchone():
                raise ProjectConflict

            return self._replace_pending(db, request_id, data)

    def _replace_pending(self, db: Connection, request_id: str, data: dict[str, Any]) -> dict[str, Any]:
        def replace(raw):
            raw.clear()
            raw.update(data)

        return self._save(db, request_id, replace)

    def save_assistant(self, request_id: str, worker: str, change: Callable[[dict[str, Any]], None],
                       status: str | None) -> dict[str, Any]:
        """Fence metadata and final item writes after the assistant's own checkpoint advanced revision."""
        if status not in (None, "completed", "failed"):
            raise ValueError("Invalid assistant outcome")
        with self._transaction() as (db, timestamp, _):
            current = db.execute("""SELECT kind FROM stream_operations WHERE project_id=? AND request_id=?
                                    AND status='running' AND worker=?""",
                                 (self.project_id, request_id, worker)).fetchone()
            if not current or current[0] not in ITEM_OPERATIONS:
                raise self._write_conflict(db, request_id, worker)
            if status is not None:
                self._close(db, timestamp, request_id, status, request_id if status == "completed" else None,
                            expected="running", worker=worker)
            return self._save(db, request_id, change)

    def reconcile(self, request_id: str, lookup: Callable[[dict[str, Any]], tuple[str, str | None] | None]) -> Operation:
        """Look for durable evidence in this project's snapshot. None means still unknown."""
        with self._transaction() as (db, timestamp, _):
            op = self._read(db, request_id)
            if op.status != "interrupted":
                return op
            data = db.execute("SELECT data FROM projects WHERE id=?", (self.project_id,)).fetchone()[0]
            verdict = lookup(json.loads(data))
            if verdict is None:
                return op
            return self._close(db, timestamp, request_id, *verdict, expected="interrupted")
