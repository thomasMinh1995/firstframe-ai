"""Check a staging QA sample in a disposable SQLite restore. Only the source is persistent."""

import argparse
import hashlib
import json
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


def read_only(path):
    return closing(sqlite3.connect(path.resolve(strict=True).as_uri() + "?mode=ro", uri=True))


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            checksum.update(block)
    return checksum.digest()


def sample(db, title, revision):
    rows = db.execute(
        "SELECT id, owner_uid, revision, data FROM projects "
        "WHERE json_extract(data, '$.title') = ? LIMIT 2",
        (title,),
    ).fetchall()
    if len(rows) != 1 or not rows[0][1] or rows[0][2] != revision:
        raise ValueError("Expected one owned QA sample at the requested revision")
    return rows[0]


def rehearse(source, title, revision):
    if not title.startswith("QA-345"):
        raise ValueError("Use a dedicated QA-345 sample")
    with TemporaryDirectory() as directory:
        backup = Path(directory) / "backup.sqlite3"
        restored = Path(directory) / "restored.sqlite3"
        with read_only(source) as live, closing(sqlite3.connect(backup)) as target:
            expected = sample(live, title, revision)
            live.backup(target)
        shutil.copyfile(backup, restored)
        if digest(backup) != digest(restored):
            raise ValueError("Backup and restore differ")
        for path in (backup, restored):
            with read_only(path) as db:
                if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                    raise ValueError("SQLite integrity check failed")
                if sample(db, title, revision) != expected:
                    raise ValueError("Restored sample differs from source")
        record = json.loads(expected[3])
        plans = record.get("versions", [])
        scripts = record.get("screenplay_versions", [])
        selections = record.get("screenplay_selections", [])
        if not (plans and scripts and selections and record.get("screenplay")):
            raise ValueError("Missing QA checkpoints or selection")
        if (
            record["id"] != expected[0]
            or record["revision"] != revision
            or selections[-1]["screenplay"] != record["screenplay"]
        ):
            raise ValueError("Unexpected project or selected version")
        return {
            "integrity": "ok",
            "backup_sha_matches": True,
            "source_matches": True,
            "revision": revision,
            "plan_checkpoints": len(plans),
            "screenplay_checkpoints": len(scripts),
            "selections": len(selections),
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("title")
    parser.add_argument("revision", type=int)
    args = parser.parse_args()
    print(json.dumps(rehearse(args.source, args.title, args.revision)))
