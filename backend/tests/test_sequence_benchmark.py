import json
from copy import deepcopy
from hashlib import sha256

import pytest

from scripts import sequence_benchmark as bench


@pytest.fixture
def source():
    return json.loads(bench.CORPUS.read_bytes()), json.loads(bench.BASELINE.read_bytes())["results"]


def test_offline_replay_and_binary_denominators(source):
    data, base = source
    first = bench.observe(data)
    assert first == bench.observe(data)
    result = bench.report(data, first, base)
    assert not result["errors"]
    for layer in ("outline", "writer"):
        rows = result["results"][f"{layer}/development"]
        assert set(rows["cells"]) == set(bench.EXPECTED)
        assert rows["false_blocks"]["total"] == 8
        assert rows["false_accepts"] == bench.ratio(0, 8)
        assert rows["uncertain"] == "N/A"
        assert result["results"][f"{layer}/control"]["ambiguous_accepted"] == bench.ratio(0, 4)
    assert bench.matrix([], {})["false_blocks"]["rate"] == "N/A"


@pytest.mark.parametrize("key,value", [
    ("D02-1", "BLOCK"), ("D02-2", "ALLOW"), ("D02-3", "ALLOW"), ("D02-2", None),
    ("D02-1", "NOT_APPLICABLE"), ("extra", "BLOCK"),
])
def test_regression_cannot_hide_behind_an_improvement(source, key, value):
    data, base = source
    observed = deepcopy(base)
    observed["writer"]["D01-1"] = "ALLOW"
    if value:
        observed["writer"][key] = value
    else:
        del observed["writer"][key]
    result = bench.report(data, observed, base)
    assert any(key in error for error in result["errors"])
    assert any(change["id"] == "D01-1" for change in result["changed"])


def test_runtime_errors_are_reported_separately(source):
    def broken(*args):
        raise RuntimeError("private detail")

    data, base = source
    report = bench.report(data, bench.observe(data, broken), base)
    assert len(report["errors"]) == 72
    assert "private detail" not in str(report)
    assert report["results"]["outline/control"]["false_blocks"]["total"] == 0
    assert report["results"]["writer/control"]["technical"]["count"] == 12


def test_frozen_reference_and_cli(capsys, monkeypatch, source):
    assert sha256(bench.BASELINE.read_bytes()).hexdigest() == (
        "1cfdf16f27460b03575a32ec48335eca7c738f7123ec29acb520e6e97dc8f371")
    assert bench.main(["--compare-baseline"]) == 0
    expected = json.loads(capsys.readouterr().out)
    assert expected["baseline"]["writer/development"]["false_blocks"] == bench.ratio(1, 8)
    data, base = source
    monkeypatch.setattr(bench, "observe", lambda _: {"outline": base["outline"]})
    assert bench.main(["--compare-baseline"]) == 1
    assert len(json.loads(capsys.readouterr().out)["errors"]) == 36


def test_corpus_change_is_not_a_new_baseline(tmp_path, monkeypatch):
    path = tmp_path / "changed.json"
    path.write_bytes(bench.CORPUS.read_bytes() + b" ")
    monkeypatch.setattr(bench, "CORPUS", path)
    with pytest.raises(ValueError, match="Corpus changed"):
        bench.compare()


def test_no_rule_is_distinct_from_allow_and_runtime_error(source):
    data, base = source
    data["stories"]["tickets"]["idea"] = "Hai người đang xem phim."
    result = bench.report(data, bench.observe(data), base)
    for layer in data["layers"]:
        rows = result["results"][layer + "/development"]
        assert rows["technical"]["count"] == 0
        assert rows["not_applicable"]["count"] == 21
        assert rows["false_blocks"]["total"] == 1
    assert result["errors"]


def test_semantic_matrix_preserves_the_original_reference(source):
    data, base = source
    result = bench.compare(verdicts=True)
    assert not result["errors"]
    for layer in data["layers"]:
        matrix = result["verdicts"]["results"][layer + "/development"]
        assert matrix["uncertain"]["total"] == 24
        assert matrix["pass_to_uncertain"] == bench.ratio(0, 8)
        assert matrix["fail_to_uncertain"] == bench.ratio(0, 8)
        assert "D03-3" in matrix["cells"]["UNCERTAIN"]["UNCERTAIN"]["ids"]
        assert "D03-3" in result["baseline"][layer + "/development"]["cells"]["UNCERTAIN"]["BLOCK"]["ids"]
    observed = bench.observe(data, lambda s, _: s.label)
    observed["outline"]["D03-2"] = "UNCERTAIN"
    invalid = bench.report(data, observed, base, columns=bench.EXPECTED)
    assert len(invalid["errors"]) == 1 and "D03-2" in invalid["errors"][0]


@pytest.mark.parametrize("case,label", [("D01-1", "FAIL"), ("D01-1", "UNCERTAIN"), ("D01-3", "FAIL")])
def test_newly_correct_classifications_cannot_regress_to_the_binary_baseline(source, case, label):
    data, base = source
    observed = bench.observe(data, lambda s, _: s.label)
    observed["writer"][case] = label
    failed = bench.report(data, observed, base, columns=bench.EXPECTED)
    assert len(failed["errors"]) == 1 and case in failed["errors"][0]
