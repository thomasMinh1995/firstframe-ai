import json
from pathlib import Path

import pytest
from pydantic import ValidationError

SAMPLES = json.loads((Path(__file__).parents[2] / "tests/import-samples.json").read_text("utf-8"))


@pytest.mark.parametrize("sample", SAMPLES)
def test_shared_wire_contract(sample):
    from app.api.schemas.screenplay_import import ScreenplayImport

    request = ScreenplayImport.model_validate(sample)
    assert request.model_dump(by_alias=True, exclude_none=True) == sample


@pytest.mark.parametrize("key,value", [
    ("confirmed", False), ("confirmed", 1), ("schema_version", True),
    ("parser_version", "2"), ("owner_uid", "other"), ("project_id", "overwrite"),
    ("raw_text", " "), ("raw_text", "a\0b"), ("raw_text", "x" * 200001),
    ("raw_text", "x\r\n" * 20000), ("format", "docx"), ("language", "auto"),
    ("segments", []), ("decisions", [{"from": -1}]),
    ("segments", [{"from": 1, "to": 1, "role": "action", "text": "forged"}]),
    ("segments", [{"from": 1, "to": 1, "role": "other"}]),
    ("reviewed", {"scenes": []}), ("title", "   "),
])
def test_malformed_contract(key, value):
    from app.api.schemas.screenplay_import import ScreenplayImport

    with pytest.raises(ValidationError):
        ScreenplayImport.model_validate({**SAMPLES[0], key: value})


def test_empty_review_and_extra_metadata():
    from app.api.schemas.screenplay_import import ScreenplayImport

    sample = SAMPLES[0]
    for override in ({"scenes": []}, {"author_confirmed": True}):
        with pytest.raises(ValidationError):
            ScreenplayImport.model_validate({**sample, "reviewed": {**sample["reviewed"], **override}})


@pytest.mark.parametrize("decision", [
    {}, {"from": 1}, {"from": 2, "scene": 0, "speaker": "MẸ"},
    {"scene": 0, "speaker": "MẸ"}, {"from": 2, "keep_source_only": 1},
    {"from": 2, "keep_source_only": True, "speaker": "MẸ"},
    {"scene": 0, "action": "A", "action_from_dialogue": 1},
])
def test_invalid_decision(decision):
    from app.api.schemas.screenplay_import import ScreenplayImport

    with pytest.raises(ValidationError):
        ScreenplayImport.model_validate({**SAMPLES[0], "decisions": [decision]})
