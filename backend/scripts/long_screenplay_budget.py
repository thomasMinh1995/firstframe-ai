"""Offline estimates for long-form import, not a benchmark of production endpoints."""

import json
import sqlite3
import tempfile
import tracemalloc
from contextlib import closing
from pathlib import Path
from uuid import uuid4

from app.api.request_body import DEFAULT_API_MAX_REQUEST_BYTES


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def size(value):
    return len(encode(value))


def build(scenes, blocks, characters, lines, glyph):
    """V1-shaped reference. Spare lines are separately mapped blanks to stress metadata."""
    if not 0 < scenes <= blocks <= lines - scenes or len(glyph) != 1:
        raise ValueError("invalid dimensions")
    raw, segments, reviewed = [], [], []
    headings = [f"INT. ROOM {i + 1}" for i in range(scenes)]
    counts = [blocks // scenes + int(i < blocks % scenes) for i in range(scenes)]
    prefix = "AN: "
    free = characters - sum(map(len, headings)) - (lines - 1)
    free -= len(prefix) * sum(count // 2 for count in counts)
    if free < blocks:
        raise ValueError("insufficient characters")

    def add(value, role, **links):
        raw.append(value)
        segments.append({"from": len(raw), "to": len(raw), "role": role, **links})

    seq = 0
    for i, heading in enumerate(headings):
        add(heading, "heading", scene=i)
        items = []
        for j in range(counts[i]):
            text = glyph * (free // blocks + int(seq < free % blocks))
            seq += 1
            if j % 2:
                add(prefix + text, "inline_dialogue", scene=i, block=j)
                items.append({"kind": "dialogue", "speaker": "AN", "text": text})
            else:
                add(text, "action", scene=i, block=j)
                items.append({"kind": "action", "speaker": "", "text": text})
        reviewed.append(
            {
                "heading": heading,
                "outline_title": heading,
                "blocks": items,
                "action": items[0]["text"],
                "characters": "AN" if len(items) > 1 else "",
            }
        )
    while len(raw) < lines:
        add("", "blank")
    meta = {"title": "Offline", "language": "vi"}
    return dict(
        schema_version=1,
        parser_version="1.0",
        format="text",
        request_id=str(uuid4()),
        raw_text="\n".join(raw),
        segments=segments,
        decisions=[],
        confirmed=True,
        reviewed=dict(scenes=reviewed, **meta),
        **meta,
    )


def snapshot(sample):
    """Include text, stable IDs and provenance. Exclude surrounding project metadata."""
    scenes, outline, provenance = [], [], {}
    for item in sample["reviewed"]["scenes"]:
        source_id = str(uuid4())
        outline.append(
            {
                "id": source_id,
                "title": item["outline_title"],
                "action": item["action"],
                "characters": item["characters"],
            }
        )
        blocks = []
        for block in item["blocks"]:
            key = str(uuid4())
            blocks.append(dict(block, id=key))
            for prop in ("text", "speaker"):
                if block[prop]:
                    provenance[f"block:{key}:{prop}"] = {
                        "origin": "legacy_unknown",
                        "author_confirmed": False,
                    }
        scenes.append(
            {
                "id": str(uuid4()),
                "source_scene_id": source_id,
                "heading": item["heading"],
                "blocks": blocks,
            }
        )
    return {
        "id": str(uuid4()),
        "version": 1,
        "scenes": scenes,
        "source_outline": {"scenes": outline},
        "provenance": provenance,
    }


def measure(scenes, blocks, characters, lines, glyph, versions):
    tracing = tracemalloc.is_tracing()
    if not tracing:
        tracemalloc.start()
    try:
        sample = build(scenes, blocks, characters - (lines - scenes - blocks), lines, glyph)
        # Simulate a page-start table and one explicit choice per excluded line.
        sample.update(
            schema_version=2,
            format="pdf",
            parser_version="2.0",
            page_starts=list(range(1, lines + 1, max(1, (lines + 249) // 250))),
        )
        source_lines = sample["raw_text"].split("\n")
        for segment in sample["segments"]:
            if segment["role"] == "blank":
                segment["role"] = "source"
                source_lines[segment["from"] - 1] = "."
                sample["decisions"].append({"from": segment["from"], "keep_source_only": True})
        sample["raw_text"] = "\n".join(source_lines)
        import_bytes = size(sample)
        script = snapshot(sample)
        edit = {k: script[k] for k in ("id", "version", "scenes")}
        edit_bytes = size({"screenplay": edit, "revision": 1, "title": "Offline"})
        frozen = encode(script)
        history = len(frozen) * (versions + 1)
        # Count the repeated snapshots without staging a giant response in memory.
        if len(sample["raw_text"]) != characters:
            raise ValueError("source size mismatch")
        with tempfile.TemporaryDirectory(prefix="firstframe-budget-") as folder:
            db_path = Path(folder) / "budget.sqlite3"
            with closing(sqlite3.connect(db_path)) as db, db:
                db.execute("CREATE TABLE snapshots (version INTEGER PRIMARY KEY, data BLOB)")
                for version in range(versions + 1):
                    db.execute("INSERT INTO snapshots VALUES (?,?)", (version, frozen))
                readback = db.execute(
                    "SELECT data FROM snapshots WHERE version=?", (versions,)
                ).fetchone()
            db_bytes = db_path.stat().st_size
        return {
            "scenes": scenes,
            "blocks": blocks,
            "chars": characters,
            "lines": lines,
            "import_bytes": import_bytes,
            "edit_bytes": edit_bytes,
            "snapshot_bytes": len(frozen),
            "history_bytes": history,
            "snapshots": versions + 1,
            "db_bytes": db_bytes,
            "readback_ok": readback[0] == frozen,
            "peak_bytes": tracemalloc.get_traced_memory()[1],
            "fits_default": max(import_bytes, edit_bytes) <= DEFAULT_API_MAX_REQUEST_BYTES,
        }
    finally:
        if not tracing:
            tracemalloc.stop()


if __name__ == "__main__":
    for profile in [
        (60, 1000, 100000, 3000, "A", 1),
        (94, 2200, 144154, 4711, "ắ", 1),
        (100, 2000, 150000, 4200, "ắ", 20),
        (300, 10000, 600000, 40000, "🎬", 20),
        (300, 10000, 600000, 40000, "\x01", 1),
    ]:
        print(json.dumps(measure(*profile)))
