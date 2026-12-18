import json
from pathlib import Path
from collections import Counter

import pytest



def test_frozen_cases_routes_and_exact_diagnostics():
    assert (Path(__file__).parents[1] / "scripts/check_writing_language.py").is_file(), "Missing B0 report tool"
    from scripts import check_writing_language as bench

    cases = list(bench.cases())
    assert len(cases) == len({case["id"] for case in cases}) == 34
    first, second = cases[:2]
    assert first["idea"].startswith("Mẹ nhắc muốn ăn vải đầu mùa.")
    assert second["idea"].startswith("Huy’s mother mentions a craving")
    assert first["target"] == second["target"] == "en"
    assert Counter((c["source"], c["target"], c["route"]) for c in cases[2:]) == {
        (src, dst, route): 4 for src in ("vi", "en") for dst in ("vi", "en") for route in ("draft", "manual")
    }
    assert all("check" not in c for c in cases)


def test_mock_checkpoints_budgets_and_replay_are_not_live_results(tmp_path, monkeypatch):
    import httpx
    from scripts import check_writing_language as bench

    monkeypatch.setattr(httpx, "post", lambda *a, **k: pytest.fail("external call"))
    case = next(bench.cases())
    destination = tmp_path / "fake"
    report = bench.run(case, destination, "fake", 1)
    assert report["error"] and not report["complete"]
    assert report["mode"] == "fake" and report["real_calls"] == 0
    assert report["calls"] == 1 and report["budget"] == 1
    assert report["checkpoint"] is False and report["critic"] is None
    assert report["quality"] == "unscored"
    assert json.loads((destination / "report.json").read_text()) == report
    replay = bench.run(case, tmp_path / "replay", "replay", 1, destination)
    assert replay["mode"] == "replay" and replay["real_calls"] == 0
    assert replay["steps"][0]["stage"] == "reasoning"
    assert replay["error"] and not replay["complete"]
    with pytest.raises(FileExistsError):
        bench.run(case, destination, "fake", 1)
    with pytest.raises(ValueError):
        bench.run(case, tmp_path / "no", "live", 0)


def test_mock_draft_stops_on_simulated_planning_error(tmp_path):
    from scripts import check_writing_language as bench

    sample = next(c for c in bench.cases() if c["route"] == "draft")
    report = bench.run(sample, tmp_path / "mock", "fake", 32)
    assert report["run"] == "interrupted" and not report["complete"]
    assert report["steps"][-1]["error"] == "ProviderTimeoutError"
    assert [entry["stage"] for entry in report["steps"]] == ["reasoning", "planning"]
    assert report["steps"][0]["language_evidence"]["en"] > 0
    assert report["real_calls"] == 0
