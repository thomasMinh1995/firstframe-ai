import hashlib
import json
import sys

import pytest

from scripts import check_writing_language as bench


def inputs(tmp_path, change=lambda d: None):
    data = {
        f"K{i}": {
            "vi": f"Người thứ {i} đang chờ.",
            "en": f"Other language {i}.",
            "route": "manual" if i < 3 else "draft",
            "revise_dialogue": i != 1,
        }
        for i in range(1, 5)
    }
    change(data)
    text = json.dumps(data)
    file = tmp_path / "holdout.json"
    file.write_text(text)
    return file, hashlib.sha256(file.read_bytes()).hexdigest()


def test_frozen_union_and_metadata(tmp_path):
    holdout = inputs(tmp_path)
    rows = list(bench.cases(holdout))[2:]
    assert rows[:32] == list(bench.cases())[2:]
    assert len(rows) == len({r["id"] for r in rows}) == 48
    old, new = [{r["id"] for r in rows if r["id"][0] in letters} for letters in ("LH", "LK")]
    assert len(old) == len(new) == 32 and len(old & new) == 16
    assert {r["id"][:2] for r in rows if not r["revise_dialogue"]} == {"H1", "K1"}
    with pytest.raises(ValueError):
        list(bench.cases((holdout[0], "f" * 64)))
    with pytest.raises(ValueError):
        bench.run({**rows[-1], "idea": "changed"}, tmp_path / "changed", "fake", 1, holdout=holdout)


@pytest.mark.parametrize(
    "change",
    [
        lambda d: d["K1"].update(check="ANSWER_MARKER"),
        lambda d: d["K1"].update(revise_dialogue=True),
        lambda d: d["K3"].update(route="manual"),
        lambda d: d.pop("K2"),
        lambda d: d.update(L1=d["K2"]),
        lambda d: d["K4"].update(vi="  "),
    ],
)
def test_malformed_private_files_are_refused(tmp_path, change):
    with pytest.raises(ValueError):
        list(bench.cases(inputs(tmp_path, change)))


def test_no_other_source_or_identifiers_sent(tmp_path, monkeypatch):
    path, digest = inputs(tmp_path)
    out = tmp_path / "out"
    case = "K1-vi-en"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "bench",
            "--mode",
            "fake",
            "--case",
            case,
            "--out",
            str(out),
            "--holdout",
            str(path),
            "--holdout-sha256",
            digest,
            "--max-calls",
            "2",
            "--bilingual",
        ],
    )
    bench.main()
    report = json.loads((out / case / "report.json").read_text())
    assert not report["revise_dialogue"] and report["holdout_sha256"] == digest
    sent = [(json.loads(f.read_text())) for f in (out / case).glob("step-*.json")]
    prompt = " ".join(s["input"] + s["instructions_text"] for s in sent)
    assert "Người thứ 1" in prompt and "Other language" not in prompt
    assert "K1" not in prompt and "revise_dialogue" not in prompt and digest not in prompt
    for name, sha in report["artifacts"].items():
        assert hashlib.sha256((out / case / name).read_bytes()).hexdigest() == sha


def test_duplicate_json_key(tmp_path):
    p, _ = inputs(tmp_path)
    p.write_text('{"K2": {}, ' + p.read_text()[1:])
    with pytest.raises(ValueError):
        list(bench.cases((p, hashlib.sha256(p.read_bytes()).hexdigest())))


@pytest.mark.parametrize(
    "bad", ["empty", "stale", "duplicate", "write", "failed", "warning", "revision", "missing"]
)
def test_draft_requires_matching_scene_artifacts(bad):
    def item(kind, scene=None, result=None):
        return {"kind": kind, "status": "completed", "scene_id": scene, "result": {"id": result}}

    children = [item("review_scene", "s", "r")]
    review = {**item("review"), "children": children}
    write = item("write", "s", "s")
    items = [item(k) for k in ("analysis", "intent", "plan", "plan_review", "outline", "draft")]
    items.extend([write, review])
    record = {"id": "r", "status": "ready", "target_scene_id": "s"}
    project = {
        "screenplay": {"scenes": [{"id": "s"}]},
        "screenplay_reviews": [record],
        "current_screenplay_review_ids": ["r"],
        "draft": {"title": "title"},
    }
    run = {
        "workflow_items": items,
        "candidate_revision": 2,
        "completed_scenes": 1,
        "total_scenes": 1,
        "status": "ready",
        "review_error": None,
    }
    candidate = {"revision": 2, "project": project}
    assert bench.journeys.draft_ok(run, candidate)
    {
        "empty": children.clear,
        "stale": lambda: record.update(id="other"),
        "duplicate": lambda: children.append(children[0]),
        "write": lambda: write.update(scene_id="other"),
        "failed": lambda: record.update(status="failed"),
        "warning": lambda: items[3].update(status="warning"),
        "revision": lambda: run.update(candidate_revision=1),
        "missing": lambda: items.pop(2),
    }[bad]()
    assert not bench.journeys.draft_ok(run, candidate)


def test_only_selected_dialogue_may_change():
    line = {"kind": "dialogue", "id": "x", "text": "We have time.", "speaker": "Lan"}
    action = {"kind": "action", "id": "y", "text": "She waits."}
    before = {"id": "s", "blocks": [action, line]}
    after = {"id": "s", "blocks": [action, dict(line, text="Time.")]}
    report = {}
    assert bench.journeys.dialogue_ok(report, before, after, "x")
    assert report["dialogue_lengths"] == [13, 5]
    after["blocks"][1]["speaker"] = "Someone"
    assert not bench.journeys.dialogue_ok(report, before, after, "x")
    after["blocks"] = [dict(action, text="She runs."), line]
    assert not bench.journeys.dialogue_ok(report, before, after, "x")


def test_stale_or_missing_final_review_never_counts():
    actions = [["s", "p1", [], "r1", True], ["s", "p2", ["b"], "r2", True]]
    r = {
        "route": "manual",
        "target": "en",
        "target_saved": "en",
        "critic": "reviewed",
        "checkpoint": True,
        "dialogue": "revised",
        "dialogue_lengths": [12, 9],
        "steps": [],
        "scene_ids": ["s"],
        "checks": {"saved": True, "outline": True},
        "actions": actions,
        "revise_dialogue": True,
    }
    assert bench.journeys.complete(r)
    actions[1][3] = "r1"
    assert not bench.journeys.complete(r)
    actions.pop()
    assert not bench.journeys.complete(r)
    r["revise_dialogue"] = False
    assert bench.journeys.complete(r)
