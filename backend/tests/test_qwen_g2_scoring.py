import importlib.util
import json
from copy import deepcopy
from pathlib import Path

import pytest


def load_scorer():
    assert importlib.util.find_spec("scripts.score_qwen_g2"), "Missing campaign scorer"
    from scripts import score_qwen_g2

    return score_qwen_g2


def rows(scorer, failures=()):
    return {k: {"technical": k not in failures, "language": "pass", "meaning": "pass",
                "critical": "clear", "passed": k not in failures} for k in scorer.keys("K")}


@pytest.mark.parametrize("bad,ok", [
    ([], True), (["K1-vi-vi", "K2-vi-en", "K3-en-vi", "K4-en-en"], True),
    (["K1-en-vi", "L4-en-vi"], False), (["L1-vi-en"], False), (["L1-en-en"], False),
    (["L2-vi-en"], True),
])
def test_thresholds(bad, ok):
    scorer = load_scorer()
    table = scorer.table(rows(scorer, bad), "K")
    assert table["passed"] == 32 - len(bad) and table["meets_thresholds"] is ok
    assert all(row["n"] == 8 for row in table["directions"].values())


def test_critical_even_after_timeout_and_incomplete_evidence():
    scorer = load_scorer()
    r = rows(scorer, ["K3-en-en"])
    r["K3-en-en"]["critical"] = "leak"
    assert not scorer.table(r, "K")["meets_thresholds"]
    r["K3-en-en"]["critical"] = "unknown"
    assert not scorer.table(r, "K")["meets_thresholds"]
    del r["K3-en-en"]
    with pytest.raises(ValueError):
        scorer.table(r, "K")


def test_readers_and_adjudication():
    scorer = load_scorer()
    a = {"reader": "a", "language": "pass", "meaning": "pass", "critical": "clear", "evidence": "Scene 1, A"}
    b = dict(a, reader="b", meaning="unknown")
    item = {"ratings": [a, b]}
    with pytest.raises(ValueError):
        scorer.verdict(item, True)
    item["decision"] = dict(b, reader="c", evidence="Missing ending")
    row = scorer.verdict(item, True)
    assert not row["passed"] and row["disputed"] == ["meaning"]
    item["ratings"] = [a, a]
    with pytest.raises(ValueError):
        scorer.verdict(item, True)


def test_cost_and_pairing():
    scorer = load_scorer()
    keys = scorer.keys("HK")
    assert len(keys) == 48 and len(keys & scorer.keys("H") & scorer.keys("K")) == 16
    logs = [{"seconds": i, "steps": [], "real_calls": 1} for i in range(1, 33)]
    assert scorer.cost(logs, 0)["calls_per_pass"] is None
    assert scorer.cost(logs, 1)["seconds"] == {"n": 32, "p50": 16, "p95": 31}
    a, b = rows(scorer, ["K3-en-en"]), rows(scorer, ["K3-vi-en"])
    assert scorer.paired(a, b) == {"both": 30, "a": 1, "b": 1, "neither": 0, "unknown": 0}
    with pytest.raises(ValueError):
        scorer.paired(a, {})


def fixture_report(scorer):
    model = "qwen2.5:3b"
    config = {"providers": [{"provider": "ollama", "model": model}] * 4, "bilingual_ai": True}
    files = {"runner.py": "f" * 64}
    m = {"sha": "a" * 40, "model": model, "runner": scorer.fingerprint(files), "profile": "v1",
             "config": scorer.fingerprint(config), "provider_version": "0.40.19"}
    step = {"stage": "planning", "seconds": 3, "schema_sha256": "e" * 64, "wire": {
        "timeout": 180, "options": {"temperature": 0.3, "num_ctx": 16384}, "request_sha256": "a" * 64,
        "model": model, "status": 200, "response_model": model, "schema_sha256": "e" * 64,
        "response_sha256": "c" * 64, "system_sha256": "d" * 64}}
    r = {**m, "id": "K1-vi-vi", "source": "vi", "target": "vi", "route": "manual", "mode": "live",
         "config": config, "runner_files": files, "samples_sha256": scorer.PUBLIC,
         "profile_model": model, "digest": scorer.MODELS[model], "holdout_sha256": scorer.HOLDOUT,
         "seed": None, "quantization": "Q4_K_M", "seconds": 4, "revise_dialogue": False,
         "steps": [step], "calls": 1, "real_calls": 1, "budget": 32, "complete": False, "error": "stopped"}
    return m, r


def test_ineligible_logs():
    scorer = load_scorer()
    m, r = fixture_report(scorer)
    scorer.validate(m, r)
    stopped = dict(r, steps=[], calls=0, real_calls=0, error="JourneyStopped",
                   http=[["POST", "/analyze", 422]])
    scorer.validate(m, stopped)
    with pytest.raises(ValueError):
        scorer.validate(m, dict(stopped, error=None))
    with pytest.raises(ValueError):
        scorer.validate(m, dict(r, complete=True))
    for change in [{"mode": "fake"}, {"mode": "replay"}, {"sha": "e" * 40}, {"route": "draft"},
                   {"real_calls": 33}, {"model": "unknown"}, {"digest": "z"}, {"holdout_sha256": None}]:
        with pytest.raises(ValueError):
            scorer.validate(m, {**r, **change})


def test_no_mixing_or_reuse_across_confirmation():
    scorer = load_scorer()
    g2 = {"round": "G2", "lock": "a", "eligible": True, "proofs": ["x"], "order": [1, 2]}
    confirm = dict(g2, round="confirmation", proofs=["y"], order=[2, 1])
    assert scorer.confirmed(g2, confirm)
    assert not scorer.confirmed(g2, dict(confirm, order=[1, 2]))
    for changes in [{"eligible": False}, {"lock": "b"}, {"round": "G2"}, {"proofs": ["x"]}]:
        other = deepcopy(confirm)
        other.update(changes)
        assert not scorer.confirmed(g2, other)
    assert not scorer.confirmed(dict(g2, round="B0"), confirm)


def test_locked_round_duplicate_blind_ids_and_tamper(tmp_path, monkeypatch):
    scorer = load_scorer()
    m, r = fixture_report(scorer)
    monkeypatch.setattr(scorer, "runner_hash", lambda: m["runner"])
    m.update(campaign="fixture", group="HK", round="B0", hardware="mock", readers="ai",
             scorer=scorer.digest(Path(scorer.__file__)), order=scorer.fingerprint(sorted(scorer.keys("HK"))),
             samples=scorer.PUBLIC,
             holdout=scorer.HOLDOUT, rubric=scorer.RUBRIC, g1=False)
    entries = []
    bundle = {"manifest": m, "entries": entries}
    for index, key in enumerate(sorted(scorer.keys("HK"))):
        folder = tmp_path / key
        folder.mkdir()
        (folder / "project.json").write_text(json.dumps({"id": key}))
        (folder / "step-0.json").write_text(json.dumps(r["steps"][0]))
        k, src, dst = key.split("-")
        r.update(id=key, source=src, target=dst, revise_dialogue=k not in {"H1", "K1"},
                 route="manual" if k[1] in "12" else "draft",
                 artifacts=scorer.runner_files(*folder.glob("*.json")))
        path = folder / "report.json"
        path.write_text(json.dumps(r))
        ratings = [{"reader": a, "blind_id": str(index), "language": "unknown", "meaning": "unknown",
                        "critical": "clear", "evidence": "Only the planning step"} for a in ("a", "b")]
        entries.append({"id": key, "report": str(path), "sha256": scorer.digest(path),
                            "ratings": ratings, "blind_id": str(index)})
    result = scorer.score(bundle)
    assert not result["eligible"] and result["unique_cost"]["calls"] == 48
    assert [r["cost"]["calls"] for r in result["tables"].values()] == [32, 32]
    with pytest.raises(ValueError):
        scorer.score(dict(bundle, entries=entries[:-1]))
    with pytest.raises(ValueError):
        scorer.score(dict(bundle, entries=entries[::-1]))
    with pytest.raises(ValueError):
        scorer.score(dict(bundle, entries=[*entries[:-1], entries[0]]))
    with pytest.raises(ValueError):
        scorer.score(dict(bundle, manifest=dict(m, model="qwen2.5:7b")))
    (folder / "step-0.json").write_text("{}")
    with pytest.raises(ValueError):
        scorer.score(bundle)
