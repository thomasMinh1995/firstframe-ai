import json
import sqlite3
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from app.application.sqlite_storage import connect_private_sqlite

if TYPE_CHECKING:
    from app.application.stream_operations import StreamOperations


class ProjectNotFound(Exception):
    pass


class ProjectConflict(Exception):
    pass


class ProjectStore:
    """Local project storage with optimistic locking to protect concurrent edits."""

    def __init__(self, path: Path) -> None:
        self.path = path

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = connect_private_sqlite(self.path)
        try:
            with connection:
                connection.execute(
                    "CREATE TABLE IF NOT EXISTS projects "
                    "(id TEXT PRIMARY KEY, revision INTEGER NOT NULL, data TEXT NOT NULL, owner_uid TEXT)"
                )
                if not self._has_owner_column(connection):
                    # Another connection may have added the column while we waited for the lock.
                    connection.execute("BEGIN IMMEDIATE")
                    if not self._has_owner_column(connection):
                        connection.execute("ALTER TABLE projects ADD COLUMN owner_uid TEXT")
                    connection.commit()
                connection.execute(
                    "CREATE INDEX IF NOT EXISTS projects_owner_uid ON projects(owner_uid)"
                )
                yield connection
        finally:
            connection.close()

    @staticmethod
    def _has_owner_column(connection: sqlite3.Connection) -> bool:
        return any(column[1] == "owner_uid" for column in connection.execute("PRAGMA table_info(projects)"))

    def list(self, *, owner_uid: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as connection:
            if owner_uid is None:
                rows = connection.execute("SELECT data FROM projects").fetchall()
            else:
                rows = connection.execute(
                    "SELECT data FROM projects WHERE owner_uid = ?", (owner_uid,)
                ).fetchall()
        return sorted(
            (json.loads(row[0]) for row in rows), key=lambda item: item["updated_at"], reverse=True
        )

    def get(self, project_id: str) -> dict[str, Any]:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT data FROM projects WHERE id = ?", (project_id,)
            ).fetchone()
        if row is None:
            raise ProjectNotFound
        project: dict[str, Any] = json.loads(row[0])
        return project

    def is_owned_by(self, project_id: str, owner_uid: str) -> bool:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT 1 FROM projects WHERE id = ? AND owner_uid = ?", (project_id, owner_uid)
            ).fetchone()
        return row is not None

    def assign_legacy_owner(self, project_id: str, owner_uid: str) -> None:
        if not owner_uid.strip():
            raise ValueError("A Firebase UID is required.")
        with self._connect() as connection:
            result = connection.execute(
                "UPDATE projects SET owner_uid = ? WHERE id = ? AND owner_uid IS NULL",
                (owner_uid, project_id),
            )
            if result.rowcount != 1:
                raise ProjectConflict("Project is missing or already has an owner.")

    def create(self, project: dict[str, Any], *, owner_uid: str | None = None) -> dict[str, Any]:
        if owner_uid is not None and not owner_uid.strip():
            raise ValueError("A Firebase UID is required.")
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO projects (id, revision, data, owner_uid) VALUES (?, ?, ?, ?)",
                (project["id"], project["revision"], json.dumps(project, ensure_ascii=False), owner_uid),
            )
        return project

    def save(self, project: dict[str, Any], expected_revision: int) -> dict[str, Any]:
        saved = {
            **project,
            "revision": expected_revision + 1,
            "updated_at": datetime.now(UTC).isoformat(),
        }
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE projects SET revision = ?, data = ? WHERE id = ? AND revision = ?",
                (
                    saved["revision"],
                    json.dumps(saved, ensure_ascii=False),
                    saved["id"],
                    expected_revision,
                ),
            )
            if cursor.rowcount != 1:
                raise ProjectConflict
        return saved

    def update(self, project_id: str, change: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
        """Keep a late AI result without replacing edits saved while it was running."""
        with self._connect() as connection:
            connection.execute("BEGIN IMMEDIATE")
            return self._update_locked(connection, project_id, change)

    def _update_locked(self, connection: sqlite3.Connection, project_id: str,
                       change: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
        row = connection.execute("SELECT data FROM projects WHERE id = ?", (project_id,)).fetchone()
        if row is None:
            raise ProjectNotFound
        project: dict[str, Any] = json.loads(row[0])
        change(project)
        project["revision"] += 1
        project["updated_at"] = datetime.now(UTC).isoformat()
        connection.execute("UPDATE projects SET revision = ?, data = ? WHERE id = ?",
                           (project["revision"], json.dumps(project, ensure_ascii=False), project_id))
        return project

    def stream_operations(self, project_id: str, *, owner_uid: str | None) -> "StreamOperations":
        from app.application.stream_operations import StreamOperations

        return StreamOperations(self, project_id, owner_uid)
