"""Use synthetic films. Keep private audit cases and reader decisions outside the repo."""
import json

import pytest

from scripts import metric_v1 as v1
from test_metric_v1 import export, sample


def setup_review(root, monkeypatch, silent=False):
    from scripts import metric_v1_1 as rubric
    cap, case, sheet = sample(root)
    cap.update(dataset_version="v1", dataset_sha256="qa")
    if silent:
        script = json.loads((root / "writer.json").read_text())
        script["scenes"][0]["blocks"][-1].update(kind="action", speaker=None)
        case["scenes"][0]["stop"]["kind"] = "action"
        export(root, script)
    case["scenes"][0]["ordered_actions"][0] += " Holds hat."
    audit = {"dataset_sha256": "qa", "cases": {"case-1": {
        "case_sha256": rubric.digest(case), "1/entry": ["idea", "Le vao."],
        "1/action-1": ["R1", "Le chao."], "1/variation": ["idea", "Cu chi"],
        "1/exclusion": ["R1", "No reply"]}}}
    monkeypatch.setattr(rubric, "AUDITS", {rubric.digest(audit)})
    args = [root, cap, case, sheet, audit]
    form = rubric.blank_review(*args)
    form["grader"] = "second reader"
    for key in form["changes"]:
        form["changes"][key] = sheet["ratings"][key]
    for key in form["scope"]:
        form["scope"][key] = {"label": "pass", "anchor": "entry", "note": "No reply."}
    form["choice"] = {"level": "clear", "note": "Le enters and greets.",
                      "evidence": [dict(scene=1, **sheet["ratings"]["writer/1/"+k]["evidence"][0])
                                   for k in ("entry", "action-1")]}
    return rubric, args, form


@pytest.mark.parametrize("silent", [False, True])
def test_same_capture_independent_scores(tmp_path, monkeypatch, silent):
    mod, args, form = setup_review(tmp_path, monkeypatch, silent)
    base = v1.score_run(*args[:4])
    result = mod.score_run(*args, form)
    assert result["metric_version"] == "v1.1" and result["cuts"] == result["continuity"] == "pass"
    assert result["quality"] == base["quality"] and bool(result["quality"]["silent_scenes"]) == silent
    assert result["choice"]["level"] == "clear" and result["duration"]["status"] == "unverified"
    assert v1.score_run(*args[:4]) == base
    form["choice"]["evidence"].reverse()
    assert mod.score_run(*args, form)["choice"]["level"] == "unverified"


@pytest.mark.parametrize("change", ["audit", "sheet", "version", "stop", "trace", "artifact", "source"])
def test_no_switch_or_stop_waiver(tmp_path, monkeypatch, change):
    mod, args, form = setup_review(tmp_path, monkeypatch)
    if change == "audit":
        args[-1]["cases"]["case-1"]["1/action-1"][1] = "Anything"
    elif change == "sheet":
        args[3]["grader"] = "Other"
    elif change == "trace":
        args[1]["workflow_trace_id"] = "other"
    elif change == "artifact":
        (tmp_path / "raw.json").write_text("[]")
    elif change == "stop":
        form["changes"]["pdf/1/stop"] = {}
    elif change == "source":
        args[2]["scenes"][0]["stop"]["event"] = "Other"
    else:
        form["metric_version"] = "v1"
    with pytest.raises(ValueError):
        mod.score_run(*args, form)


def test_review_gaps_order_and_bans(tmp_path, monkeypatch):
    mod, args, form = setup_review(tmp_path, monkeypatch)
    grade = form["changes"]["writer/1/action-1"]
    form["changes"]["writer/1/action-1"] = {**grade, "evidence": []}
    assert mod.score_run(*args, form)["continuity"] == "unverified"
    form["changes"]["writer/1/action-1"] = {**grade, "label": "fail"}
    assert mod.score_run(*args, form)["continuity"] == "fail"
    form["changes"]["writer/1/action-1"] = grade
    form["scope"]["writer/1"]["label"] = "fail"
    assert mod.score_run(*args, form)["first_drift"]["mark"] == "1/scope"
    args[3]["ratings"]["outline_proposed/1/stop"]["label"] = "fail"
    form.update(input_sha256=mod.blank_review(*args)["input_sha256"])
    result = mod.score_run(*args, form)
    assert result["cuts"] == result["continuity"] == "fail"
    assert result["first_drift"]["stage"] == "outline_proposed"


@pytest.mark.parametrize("kind,seconds,status", [
    ("estimate", [108, 120], "overlap"), ("estimate", [122, 174], "within"),
    ("read", [121, 121], "within"), ("read", [120, 155], "unverified"),
    ("estimate", [91, 45], "unverified"), ("estimate", [42, 65], "short")])
def test_elapsed_scene_time(tmp_path, monkeypatch, kind, seconds, status):
    mod, args, form = setup_review(tmp_path, monkeypatch)
    form["timing"]["1"] = {"kind": kind, "seconds": seconds, "basis": "Entire scene."}
    assert mod.score_run(*args, form)["duration"]["status"] == status


def test_changed_action_before_entry_and_unverified_scenes(tmp_path, monkeypatch):
    mod, args, form = setup_review(tmp_path, monkeypatch)
    args[3]["ratings"]["writer/1/entry"]["evidence"] = [{"block": "b3", "quote": "Con ve."}]
    form["input_sha256"] = mod.blank_review(*args)["input_sha256"]
    result = mod.score_run(*args, form)
    assert result["continuity"] == "fail" and result["cuts"] == "pass"
    assert result["stages"]["writer"]["marks"]["1/action-1"]["reason"] == "wrong_order"
    (tmp_path / "writer.json").unlink()
    form["timing"]["1"] = {"kind": "read", "seconds": [133, 133], "basis": "Run."}
    form["input_sha256"] = mod.blank_review(*args)["input_sha256"]
    result = mod.score_run(*args, form)
    assert result["duration"]["status"] == result["cuts"] == result["continuity"] == "unverified"


def test_require_explicit_second_reader(tmp_path, monkeypatch):
    mod, args, form = setup_review(tmp_path, monkeypatch)
    form["grader"] = " "
    with pytest.raises(ValueError):
        mod.score_run(*args, form)


def test_public_reference_uses_original_briefs_and_immutable_cuts():
    from pathlib import Path
    from scripts import metric_v1_1 as mod
    root = Path(__file__).resolve().parents[2]
    audit = json.loads((root / "docs/evaluations/screenplay-quality-rubric-v1-1/working_set.json").read_text())
    data = root / "demo/evaluations/family-short-film-golden-v1/cases.json"
    assert mod.digest(audit) in mod.AUDITS
    for case in json.loads(data.read_text()):
        source = audit["cases"][case["id"]]
        updated, keys = mod.revised(case, source)
        assert mod.digest(case) == source["case_sha256"]
        assert all(a["stop"] == b["stop"] for a, b in zip(case["scenes"], updated["scenes"], strict=True))
        if case["id"] == "chiec-cuc-ao":
            assert "2/action-2" in keys
            assert updated["scenes"][1]["ordered_actions"][1] == "Bà Lan khâu lại cúc áo."
