"""Synthetic comparisons only. A failed attempt belongs to the denominator."""

import json
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

import pytest

from scripts.golden_run_evidence import IDENTITY


def compare(*runs, vary="model"):
    from scripts.benchmark_diff import compare_runs
    return compare_runs(list(runs), vary=vary)


def run(tag, model="first"):
    stage = {"snapshot": "writer.json", "input_sha256": "1" * 64, "schema_sha256": "2" * 64,
             "prompt_sha256": "3" * 64, "rules_sha256": "4" * 64, "attempts": 2, "latency_ms": 900,
             "input_tokens": 30, "output_tokens": 10, "total_tokens": 40, "cost_usd": 0}
    capture = {"qa_run_id": tag, "case_id": "A", "project_id": "project-" + tag, "model": model,
               "provider": "local", "brief_version": "b1", "dataset_version": "v1", "dataset_sha256": "a" * 64,
               "git_sha": "b" * 40, "metric_version": "v1", "workflow_trace_id": tag * 32,
               "parameters": {"temperature": 0.3, "timeout_seconds": 180}, "stages": {"writer": stage}}
    score = {k: capture[k] for k in (*IDENTITY, "workflow_trace_id")}
    score.update(technical="pass", continuity="pass", grader="reader-1", duration={"status": "within"},
                 stages={"writer": {"snapshot": "writer.json", "trace_status": "verified",
                                    "marks": {"1/entry": {"label": "pass"}, "1/stop": {"label": "pass"},
                                              "2/stop": {"label": "unlocked"}}}},
                 quality={"arc": {"level": "clear"}, "relationship": {"level": "emerging"}})
    return {"capture": capture, "score": score, "score_file": "score.json"}


def test_three_runs_compare_stops_quality_and_cost_without_dropping_failure():
    first, second, third = run("a"), run("b"), run("c", "second")
    second["score"]["stages"]["writer"]["marks"]["1/stop"]["label"] = "fail"
    second["score"]["quality"]["arc"]["level"] = "emerging"
    second["score"]["continuity"] = "fail"
    second["capture"]["stages"]["writer"].update(attempts=3, latency_ms=1050, cost_usd=0.0012, total_tokens=47)
    third.pop("score")
    third["capture"].update(failure="timeout", last_step="writer")
    third["capture"]["stages"]["writer"] = {**third["capture"]["stages"]["writer"], "snapshot": None,
                                             "cost_usd": None, "total_tokens": None, "latency_ms": 180000}
    result = compare(first, second, third)
    assert result["runs"] == 3 and result["failed_runs"] == 1
    group, = result["groups"]
    a, b, c = group["rows"]
    assert [r["comparison"] for r in group["rows"]] == ["baseline", "repeat", "variant"]
    assert b["stop_changes"] == {"1/stop": ["pass", "fail"]} and b["quality_changes"] == {"arc": ["clear", "emerging"]}
    assert b["delta"]["attempts"] == 1 and b["delta"]["latency_ms"] == 150
    assert b["delta"]["total_tokens"] == 7 and b["delta"]["cost_usd"] == 0.0012
    assert a["trace_id"] == "a" * 32 and a["snapshot"] == "writer.json" and a["score_file"] == "score.json"
    assert c["error"] == "timeout" and not c["stops"] and c["delta"]["cost_usd"] is None
    assert group["summary"]["runs"] == 3 and group["summary"]["failed"] == 1
    assert group["summary"]["missing"]["cost_usd"] == group["summary"]["missing"]["total_tokens"] == 1
    assert group["summary"]["stops"] == {"pass": 1, "fail": 1, "unlocked": 2}
    assert group["summary"]["missing"]["score"] == 1


@pytest.mark.parametrize("field", ["brief_version", "metric_version", "dataset_version", "dataset_sha256",
                                    "git_sha", "provider", "prompt_sha256", "schema_sha256", "input_sha256", "rules_sha256"])
def test_difference_outside_model_is_reported_not_compared(field):
    b = run("b", "other")
    capture = b["capture"]
    source = capture if field in capture else capture["stages"]["writer"]
    source[field] = "d" * len(source[field])
    if field in b["score"]:
        b["score"][field] = source[field]
    row = compare(run("a"), b)["groups"][0]["rows"][1]
    assert row["comparison"] == "incompatible" and field in row["unexpected"]
    assert row["delta"] is None and row["stop_changes"] is None


def test_a_single_parameter_is_comparable_but_two_are_not():
    b = run("b")
    b["capture"]["parameters"]["temperature"] = 0
    assert compare(run("a"), b, vary="parameters.temperature")["groups"][0]["rows"][1]["comparison"] == "variant"
    b["capture"]["parameters"]["think"] = False
    row = compare(run("a"), b, vary="parameters.temperature")["groups"][0]["rows"][1]
    assert row["unexpected"] == ["parameters.think"] and row["comparison"] == "incompatible"


def test_two_captures_of_one_case_can_have_different_samples_or_stages():
    a, b, c, d = run("a"), run("b"), run("c"), run("d")
    c["capture"]["sample_id"] = "retry"
    d["capture"]["case_id"] = d["score"]["case_id"] = "B"
    a["capture"]["stages"]["outline_proposed"] = deepcopy(a["capture"]["stages"]["writer"])
    a["capture"]["stages"]["outline_proposed"].update(model="outline-model", snapshot="outline.json")
    report = compare(a, b, c, d)
    assert len(report["groups"]) == 4
    outline, = (g for g in report["groups"] if g["stage"] == "outline_proposed")
    assert outline["rows"][0]["config"]["model"] == "outline-model"
    assert outline["rows"][1]["comparison"] == "unverified" and outline["summary"]["missing"]["stage"] == 1
    assert not outline["rows"][0]["quality"]
    assert sum(len(g["rows"]) == 1 for g in report["groups"]) == 2


@pytest.mark.parametrize("key", [*IDENTITY, "workflow_trace_id"])
def test_mixed_sheet_rejected(key):
    record = run("a")
    record["score"][key] = "another"
    with pytest.raises(ValueError):
        compare(record, run("b"))


def test_wrong_version_of_same_run_rejected():
    record = run("a")
    record["score"]["stages"]["writer"]["snapshot"] = "another.json"
    with pytest.raises(ValueError):
        compare(record, run("b"))


def test_missing_configuration_and_invalid_numbers_are_never_equal_to_zero():
    b = run("b")
    b["capture"].pop("parameters")
    b["capture"]["stages"]["writer"].update(input_sha256="bad", attempts=True, cost_usd=-1, input_tokens=0)
    row = compare(run("a"), b)["groups"][0]["rows"][1]
    assert row["comparison"] == "unverified" and "input_sha256" in row["missing_config"]
    assert row["measurements"]["attempts"] is None and row["measurements"]["cost_usd"] is None
    assert row["measurements"]["input_tokens"] == 0


def test_run_stopped_before_any_snapshot_is_retained():
    b = run("b")
    b.pop("score")
    b["capture"].update(stages={}, last_step="writer", failure="quota")
    result = compare(run("a"), b)
    group, = result["groups"]
    assert group["summary"]["failed"] == 1 and group["rows"][1]["error"] == "quota"
    assert group["rows"][1]["comparison"] == "unverified"


def test_reject_duplicate_or_ambiguous_series():
    with pytest.raises(ValueError):
        compare(run("a"), run("a"))
    with pytest.raises(ValueError):
        compare(run("a"), run("b"), vary="dataset_sha256")
    with pytest.raises(ValueError):
        compare(run("a"))


def test_cli_can_compare_outline_reviews_without_printing_the_requests(tmp_path):
    items = [run("a"), run("b")]
    for entry in items:
        entry.pop("score")
        stages = entry["capture"]["stages"]
        stages["outline_cut_review"] = stages.pop("writer")
        stages["outline_cut_review"]["review"] = {"missed": True, "grounded": False, "raw_output": "private"}
    records = tmp_path / "runs.json"
    records.write_text(json.dumps(items))
    cli = subprocess.run([sys.executable, "-m", "scripts.benchmark_diff", str(records)], capture_output=True,
                         cwd=Path(__file__).parents[1], text=True)
    assert cli.returncode == 0 and "private" not in cli.stdout
    assert json.loads(cli.stdout)["groups"][0]["rows"][1]["review"]["missed"] is True


def test_overrides_do_not_hide_timeout_or_add_a_missing_parameter_as_a_variant():
    a, b = run("a"), run("b")
    for r in (a, b):
        r["capture"]["stages"]["writer"]["parameters"] = {"temperature": 0.2}
    a["capture"]["parameters"]["timeout_seconds"] = 5
    assert compare(a, b)["groups"][0]["rows"][1]["unexpected"] == ["parameters.timeout_seconds"]
    b["capture"]["parameters"]["think"] = False
    b["capture"]["parameters"]["timeout_seconds"] = 5
    assert compare(a, b, vary="parameters.think")["groups"][0]["rows"][1]["comparison"] == "unverified"


def test_missing_scores_and_failed_stage_are_not_successes_or_zeroes():
    bad = run("b")
    bad.pop("score")
    bad["capture"]["stages"]["writer"].update(error="provider_error", output_tokens=float("nan"))
    report = compare(run("a"), bad)
    group, = report["groups"]
    assert report["failed_runs"] == 1 and group["by_model"]["first"]["failed"] == 1
    assert group["summary"]["errors"] == {"provider_error": 1}
    assert group["summary"]["missing"]["quality"] == group["summary"]["missing"]["output_tokens"] == 1
    assert group["rows"][1]["stop_changes"]["1/stop"] == ["pass", None]


def test_mismatched_stage_trace_or_config_cannot_transfer_a_score():
    a = run("a")
    stage = a["capture"]["stages"]["writer"]
    grade = a["score"]["stages"]["writer"]
    stage["trace_id"], grade["trace_id"] = "one", "another"
    with pytest.raises(ValueError):
        compare(a, run("b"))
    grade.update(trace_id="one", input_sha256="f" * 64)
    with pytest.raises(ValueError):
        compare(a, run("b"))


def test_technical_failure_keeps_the_affected_stage_distinct_from_the_run():
    b = run("b")
    b["score"].update(technical="fail", technical_steps=["pdf"])
    b["score"]["stages"]["pdf"] = {"status": "unverified", "snapshot": None}
    groups = compare(run("a"), b)["groups"]
    pdf, = (g for g in groups if g["stage"] == "pdf")
    assert pdf["rows"][1]["error"] == "technical" and pdf["summary"]["missing"]["stage"] == 2
    assert not next(g for g in groups if g["stage"] == "writer")["rows"][1]["error"]


def test_unverified_writer_and_review_are_counted_as_missing_evidence():
    a, b = run("a"), run("b")
    for r in (a, b):
        r["capture"]["stages"]["outline_cut_review"] = {"review": {"schema_valid": False}}
    b["score"]["quality"] = {"arc": {"level": "unverified"}}
    b["score"]["stages"]["writer"]["marks"] = {"1/stop": {"label": "unverified"}}
    writer, review = compare(a, b)["groups"]
    assert writer["summary"]["missing"]["quality"] == writer["summary"]["missing"]["score"] == 1
    assert review["summary"]["missing"]["detected"] == 2 and not review["summary"]["missing"]["schema_valid"]


def test_credentials_in_parameters_are_excluded_from_comparisons():
    a = run("a")
    a["capture"]["parameters"]["api_key"] = "sensitive"
    result = compare(a, run("b"))
    assert "sensitive" not in json.dumps(result)
    assert result["groups"][0]["rows"][1]["comparison"] == "unverified"

@pytest.mark.parametrize("key", ["sample", "hashes", "stage", "timeout_seconds"])
def test_replay_grade_stays_with_its_frozen_request(key):
    a = run("a")
    a.pop("score")
    a["capture"]["sample_id"] = "first"
    stages = a["capture"]["stages"]
    item = stages["outline_cut_review"] = stages.pop("writer")
    item["review"] = {"sample": "first", "stage": "outline_cut_review", "timeout_seconds": 180,
                      "hashes": {k: item[k] for k in ("input_sha256", "schema_sha256", "prompt_sha256")}}
    compare(a, run("b"))
    item["review"][key] = "other"
    with pytest.raises(ValueError):
        compare(a, run("b"))
