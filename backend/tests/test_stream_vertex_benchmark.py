"""Offline regression tests. All identifiers and usage here are synthetic."""

import json
import subprocess
import sys
from copy import deepcopy

import pytest


def benchmark():
    from scripts import stream_vertex_benchmark
    return stream_vertex_benchmark


def test_separate_generation_rendering_and_source():
    b = benchmark()
    run = b.fixture()
    result = b.report(run)
    first, second = result["cases"]
    assert first["generation"] == ["dialogue"] and first["render"] == []
    assert second["generation"] == [] and second["render"] == ["speaker"]
    assert result["counts"] == dict(passed=0, failed=2, blocked=0, missing=0)

    row = run["runs"][0]
    row["generated"] = deepcopy(b.CASES[row["case"]])
    row["displayed"] = deepcopy(row["generated"])
    assert b.report(run)["counts"]["passed"] == 1
    row["generated"]["actions"].reverse()
    row["generated"].update(source="other", intent="other", speaker="Huy")
    row["displayed"] = deepcopy(row["generated"])
    assert set(b.report(run)["cases"][0]["generation"]) == {"source", "actions", "intent", "speaker"}


def test_cancelled_send_and_retry_are_counted_even_if_usage_is_absent():
    b = benchmark()
    run = b.fixture()
    run["runs"][1]["attempts"][-1]["status"] = "cancelled"
    run["observations"][-1]["status"] = "cancelled"
    run["observations"][-1].pop("cost_usd")
    run["observations"][-1].pop("output_tokens")
    result = b.report(run)
    assert result["counts"]["blocked"] == 1
    assert result["cases"][1]["generation"] is None
    usage = result["usage"]
    assert (usage["requests"], usage["retries"], usage["traced"]) == (3, 1, 3)
    assert usage["input_tokens"] == 60 and usage["output_tokens"] is None
    assert usage["latency_ms"] == 600 and usage["cost_usd"] is None
    assert usage["priced"] == 2 and usage["currency"] == "USD"
    assert result["cases"][0]["attempts"][0]["status"] == "503"


def test_unobserved_attempts_and_unrun_cases_are_not_zero_cost():
    b = benchmark()
    run = b.fixture()
    run["observations"] = []
    run["runs"].pop()
    result = b.report(run)
    assert result["counts"]["missing"] == 1
    assert result["usage"]["traced"] == 0
    assert result["usage"]["cost_usd"] is None
    assert result["cases"][0]["attempts"][1]["input_tokens"] is None
    run["runs"].clear()
    assert b.report(run)["usage"]["cost_usd"] is None


@pytest.mark.parametrize("field", ["provider", "model", "prompt", "dataset", "rubric", "parameters"])
def test_lock_before_grading(field):
    b = benchmark()
    run = b.fixture()
    run["protocol"][field] = "changed"
    with pytest.raises(ValueError):
        b.report(run)


def test_reject_ambiguous_or_unrelated_evidence():
    b = benchmark()
    for field in ("runs", "observations"):
        run = b.fixture()
        run[field].append(run[field][0])
        with pytest.raises(ValueError):
            b.report(run)
    for key, value in (("trace", "other"), ("status", "429"), ("currency", "EUR")):
        run = b.fixture()
        run["observations"][0][key] = value
        with pytest.raises(ValueError):
            b.report(run)


def test_cli_fixture_matches_file_without_payload_disclosure(tmp_path):
    b = benchmark()
    run = b.fixture()
    file = tmp_path / "capture.json"
    file.write_text(json.dumps(run))
    cli = [sys.executable, "-m", "scripts.stream_vertex_benchmark"]
    output = subprocess.check_output([*cli, str(file)], text=True)
    assert json.loads(output) == json.loads(subprocess.check_output([*cli, "--fixture"]))
    assert "mẹ" not in output and "Huy" not in output
    report = json.loads(output)
    assert report["usage"]["cost_usd"] == "0.000006"
    assert report["usage"]["priced"] == 3

def test_compare_keeps_missing_and_prohibits_cross_environment():
    b = benchmark()
    base = b.fixture()
    run = deepcopy(base)
    run["git_sha"] = "a" * 40
    run["observations"].pop()
    run["runs"][0]["generated"] = deepcopy(b.CASES["invite"])
    run["runs"][0]["displayed"] = deepcopy(b.CASES["invite"])
    delta = b.compare(base, run)["delta"]
    assert delta["passed"] == 1 and delta["cost_usd"] is None
    assert delta["requests"] == 0
    run["environment"] = "staging"
    with pytest.raises(ValueError):
        b.compare(base, run)


def test_unverified_fields_do_not_silently_pass():
    b = benchmark()
    run = b.fixture()
    run["runs"][0].pop("displayed")
    run["observations"][0]["input_tokens"] = False
    result = b.report(run)
    assert result["counts"]["blocked"] == 1
    assert result["usage"]["input_tokens"] is None
    assert result["cases"][0]["generation"] == ["dialogue"]
    run["runs"][0]["attempts"][0]["status"] = "cancelled"
    run["observations"][0]["status"] = "cancelled"
    with pytest.raises(ValueError):
        b.report(run)

def test_missing_case_or_currency_cannot_look_like_savings():
    b = benchmark()
    run = b.fixture()
    run["observations"][0].pop("currency")
    assert b.report(run)["usage"]["cost_usd"] is None
    run["runs"].pop()
    run["observations"].pop()
    with pytest.raises(ValueError):
        b.compare(b.fixture(), run)


def test_unchanged_speaker_with_one_extra_word_and_punctuation():
    b = benchmark()
    run = b.fixture()
    first = run["runs"][0]
    first["generated"]["dialogue"] = b.CASES["invite"]["dialogue"].rstrip(".")
    first["displayed"] = deepcopy(first["generated"])
    assert b.report(run)["cases"][0]["generation"] == ["dialogue"]
