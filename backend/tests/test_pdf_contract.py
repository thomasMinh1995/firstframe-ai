import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.api.schemas.pdf_import import PdfImport
from app.api.schemas.screenplay_import import ScreenplayImport


def sample():
    return json.loads((Path(__file__).parents[2] / "tests/pdf-contract.json").read_text())


def test_shared_pdf_sample():
    data = sample()
    payload = PdfImport.model_validate_json(json.dumps(data))
    assert payload.model_dump(by_alias=True, exclude_unset=True) == data
    with pytest.raises(ValidationError):
        ScreenplayImport.model_validate(data)


@pytest.mark.parametrize("changes", [
    {"format": "text"}, {"schema_version": True}, {"schema_version": 1},
    {"parser_version": "future"}, {"decoder_version": "unknown"},
    {"confirmed": False}, {"confirmed": 1}, {"project_id": "fake"}, {"pdf": "bytes"},
    {"page_ends": []}, {"page_ends": [1] * 251}, {"page_ends": [40001]},
    {"raw_text": "a" * 600001}, {"raw_text": "a\n" * 40000},
    {"raw_text": "Câu\rkhác"}, {"raw_text": "Câu\x00khác"},
    {"edits": [{"line": 1, "text": "Hai\ndòng"}]},
    {"decisions": [{"scene": 300, "heading": "a"}]},
    {"segments": [{"from": 1, "to": 1, "role": "action", "block": 500}]},
    {"segments": [{"from": 1, "to": 1, "role": "heading", "strip_marker": "."}]},
])
def test_bad_contract(changes):
    with pytest.raises(ValidationError):
        PdfImport.model_validate(sample() | changes)


def test_long_limits():
    data = sample()
    data["reviewed"]["scenes"] *= 300
    data["segments"][-1].update(scene=299, block=499, to=40000)
    data["decisions"] = [{"from": 40000, "speaker": "Trăng"}]
    PdfImport.model_validate(data)
    data["reviewed"]["scenes"].append(data["reviewed"]["scenes"][0])
    with pytest.raises(ValidationError):
        PdfImport.model_validate(data)


@pytest.mark.parametrize("delta", [-1, 0, 1])
def test_pdf_envelope_edges(delta):
    data = sample()
    for change in (
        {"raw_text": "🎬" * (600000 + delta)}, {"raw_text": "\n" * (39999 + delta)},
        {"page_ends": [1] * (250 + delta)},
        {"edits": data["edits"] * (40000 + delta)},
        {"segments": data["segments"][:1] * (40000 + delta)},
        {"decisions": data["decisions"] * (40300 + delta)},
    ):
        if delta > 0:
            with pytest.raises(ValidationError):
                PdfImport.model_validate(data | change)
        else:
            PdfImport.model_validate(data | change)
