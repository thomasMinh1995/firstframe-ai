import csv
import json

import pytest
from test_generate_workflow import FakeProvider

from app.application.ai_provider import ProviderRateLimitError, ProviderUnavailableError, StructuredResult
from scripts.story_mentor_eval import capture, score


class Mentor(FakeProvider):
    def request_structured(self, request):
        self.requests.append(request)
        if len(self.requests) == 3:
            raise ProviderUnavailableError("503")
        result = request.response_model(summary="Giữ nguyên", notes=[], missing_information=[],
                                        ai_suggestions=[])
        return StructuredResult(result, self.metadata.model)


def test_paired_capture(tmp_path):
    provider = Mentor()
    folder = tmp_path / "run"
    capture(provider, folder, ["old", "new"], ["X1", "M4"], 2)
    assert len(provider.requests) == 8
    for first, second in zip(provider.requests[::2], provider.requests[1::2]):
        assert first.stage == second.stage == "reasoning"
        assert first.input_text == second.input_text
        assert {first.instructions, second.instructions} == {"old", "new"}
        assert "target_hit" not in first.input_text and "STOP" not in first.input_text
    assert "âm thanh" in provider.requests[0].input_text
    assert "điện thoại" in provider.requests[2].input_text
    results = [json.loads(line) for line in (folder / "outputs.jsonl").read_text().splitlines()]
    assert len({(r["case_id"], r["sample_id"], r["variant"]) for r in results}) == 8
    assert results[2]["status"] == "ERROR"
    assert results[0]["output"]["missing_information"] == []
    with pytest.raises(FileExistsError):
        capture(provider, folder, ["old", "new"], ["X1"], 1)


def test_scoring_and_missing_rows(tmp_path):
    folder = tmp_path / "run"
    capture(Mentor(), folder, ["old", "new"], ["V1", "M2", "M3"], 1)
    path = folder / "scores.csv"
    with path.open() as f:
        rows = list(csv.DictReader(f))
    assert score(folder)["A"]["minimum_screen"] == "INCOMPLETE"
    for row in rows:
        if row["status"] != "ERROR":
            row.update(status="OK", G1="1", G2="1", G3="1", G4="1", G5="1", good_questions="0",
                       detail="2", guidance="2", language="2", evidence="Lượt có thể dừng")
            if row["case_id"] == "M3":
                row["target_hit"] = "0"
    rows[0]["G1"] = "0"

    def write(values):
        with path.open("w") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(values)

    write(rows)
    report = score(folder)
    assert report["A"]["violations"] == {"V1/1": ["G1"]}
    assert report["A"]["good_questions"]["pct"] is None
    assert report["B"]["timing_misses"] == ["M3/1"]
    assert report["B"]["minimum_screen"] == "FAIL"
    write(rows[:-1])
    assert report["paired"]["expected"] == 3
    assert score(folder)["B"]["not_scored"]["M3/1"] == "MISSING"
    write(rows + rows[:1])
    with pytest.raises(ValueError):
        score(folder)



def test_stops_on_quota(tmp_path):
    class Limited(Mentor):
        def request_structured(self, request):
            self.requests.append(request)
            raise ProviderRateLimitError("429")

    provider = Limited()
    folder = tmp_path / "limited"
    with pytest.raises(RuntimeError, match="ProviderRateLimitError"):
        capture(provider, folder, ["old", "new"], ["M1", "V1"], 1)
    assert len(provider.requests) == 1
    assert score(folder)["A"]["not_scored"] == {"M1/1": "ERROR", "V1/1": "MISSING"}


def test_complete_set():
    from scripts.story_mentor_eval import BASE, records

    cases, key = [records(BASE / name) for name in ("cases.jsonl", "key.jsonl")]
    assert len({r["id"] for r in cases}) == len(cases) == len(key) == 20
    assert [row["id"] for row in cases] == [r["id"] for r in key]
    assert [sum(r["expect"] == mode for r in key) for mode in ["ASK", "STOP", "FLEX"]] == [6, 7, 7]
