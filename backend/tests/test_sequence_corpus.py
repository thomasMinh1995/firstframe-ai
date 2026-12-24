"""Freeze paired, synthetic action-track examples before changing either validator."""
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

import pytest

CORPUS = Path(__file__).parent / "fixtures" / "sequence-v1.json"
DIGEST = "447d2510a89bdb60395f33e13e32073988e3d9ae99d0114cab27b0dba2899718"
LABELS = {"PASS", "FAIL", "UNCERTAIN"}


def validate(data):
    assert (data["version"], data["scene"], data["layers"]) == (1, 2, ["outline", "writer"])
    ids, pairs, tracks = set(), set(), set()
    totals = Counter()
    assert {g["story"] for g in data["groups"]} == {"tickets", "box"}
    for group in data["groups"]:
        story = data["stories"][group["story"]]
        assert all(story[k].strip() for k in ("idea", "limit", "cast", "opening", "start"))
        assert len(story["places"]) == 2 and all(story["places"])
        key, blocks = group["group"], group["blocks"]
        assert key and key not in pairs
        pairs.add(key)
        assert blocks.count("{}") == 1 and all(block.strip() for block in blocks)
        assert {row.get("label") for row in group["variants"]} == LABELS
        assert len(group["variants"]) == 3
        for row in group["variants"]:
            assert set(row) == {"id", "label", "text", "reason", "evidence"}
            assert all(isinstance(v, str) and v.strip() for v in row.values())
            assert row["id"].startswith(key + "-") and row["id"] not in ids
            ids.add(row["id"])
            assert row["evidence"] in row["text"]
            track = (group["story"], tuple(row["text"] if b == "{}" else b for b in blocks))
            assert track not in tracks
            tracks.add(track)
            totals[group["split"], row["label"]] += 1
    assert totals == {(split, label): n for label in LABELS for split, n in (
        ("development", 8), ("control", 4),
    )}


def test_corpus_is_paired_balanced_and_frozen():
    raw = CORPUS.read_bytes()
    validate(json.loads(raw))
    assert sha256(raw).hexdigest() == DIGEST


@pytest.mark.parametrize("defect", [
    {"id": "D01-2"}, {"label": ""}, {"reason": " "}, {"evidence": "ngoài nguồn"},
    {"cast": "An"}, {"text": ["a", "b"]},
])
def test_reject_invalid_or_unpaired_variant(defect):
    data = json.loads(CORPUS.read_bytes())
    data["groups"][0]["variants"][0].update(defect)
    with pytest.raises(AssertionError):
        validate(data)


def test_reject_two_changes_and_missing_control():
    data = json.loads(CORPUS.read_bytes())
    data["groups"][0]["blocks"].append("{}")
    with pytest.raises(AssertionError):
        validate(data)
    data = json.loads(CORPUS.read_bytes())
    data["groups"].pop()
    with pytest.raises(AssertionError):
        validate(data)
