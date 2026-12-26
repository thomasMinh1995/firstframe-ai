"""Open FirstFrame's local databases with owner-only file access on POSIX."""

import errno
import os
import sqlite3
import stat
from contextlib import suppress
from pathlib import Path
from threading import Lock

_creation_lock = Lock()


def _restrict_file(path: Path) -> None:
    mode = path.lstat().st_mode
    if not stat.S_ISREG(mode):
        raise OSError(errno.EINVAL, "SQLite storage requires regular files", path)
    if mode & 0o077:
        path.chmod(stat.S_IMODE(mode) & ~0o077)


def connect_private_sqlite(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.name == "posix":
        # Only the creator opens a non-SQLite descriptor. Close it before
        # other threads connect, since closing it could release SQLite locks.
        with _creation_lock, suppress(FileExistsError):
            descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            os.close(descriptor)
        _restrict_file(path)
        for suffix in ("-wal", "-shm", "-journal"):
            with suppress(FileNotFoundError):
                _restrict_file(path.with_name(path.name + suffix))
    return sqlite3.connect(path, timeout=10)


def ensure_stream_operations(db: sqlite3.Connection) -> None:
    """Run inside the project write transaction, including on existing databases."""
    db.execute("""CREATE TABLE IF NOT EXISTS stream_operations (
        project_id TEXT NOT NULL, request_id TEXT NOT NULL,
        kind TEXT NOT NULL, source_revision INTEGER NOT NULL, fingerprint TEXT NOT NULL,
        status TEXT NOT NULL, worker TEXT, expires REAL,
        progress INTEGER NOT NULL DEFAULT 0, result_id TEXT, finished REAL,
        supports_cancel INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY (project_id, request_id)
    )""")
    if not any(row[1] == "supports_cancel" for row in db.execute("PRAGMA table_info(stream_operations)")):
        db.execute("ALTER TABLE stream_operations ADD COLUMN supports_cancel INTEGER NOT NULL DEFAULT 0")
    columns = {row[1] for row in db.execute("PRAGMA table_info(stream_operations)")}
    if "source_keys" not in columns:
        db.execute("ALTER TABLE stream_operations ADD COLUMN source_keys TEXT")
    if "saved_revision" not in columns:
        db.execute("ALTER TABLE stream_operations ADD COLUMN saved_revision INTEGER")
    db.execute("""CREATE INDEX IF NOT EXISTS stream_expiry ON stream_operations(project_id, expires)
                  WHERE expires IS NOT NULL""")
    db.execute("""CREATE INDEX IF NOT EXISTS stream_retention ON stream_operations(project_id, finished)
                  WHERE finished IS NOT NULL""")
    # Legacy connections do not necessarily enable SQLite foreign key enforcement.
    db.execute("""CREATE TRIGGER IF NOT EXISTS delete_stream_operations AFTER DELETE ON projects
                  BEGIN DELETE FROM stream_operations WHERE project_id=OLD.id; END""")
