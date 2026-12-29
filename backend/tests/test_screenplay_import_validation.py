from copy import deepcopy

import pytest
from test_screenplay_import_contract import SAMPLES

from app.api.schemas.screenplay_import import ScreenplayImport


def verify(sample):
    from app.application.screenplay_import import validate_import

    return validate_import(ScreenplayImport.model_validate(sample))


@pytest.mark.parametrize("sample", SAMPLES)
def test_reconstruction(sample):
    assert verify(sample).model_dump() == sample["reviewed"]


@pytest.mark.parametrize(
    "mutate",
    [
        lambda x: x["segments"].pop(1),
        lambda x: x["segments"][0].update(to=2),
        lambda x: x["segments"][3].update(block=1),
        lambda x: x["segments"][1].update(scene=0),
        lambda x: x["segments"][2].update(role="blank", scene=None, block=None),
        lambda x: x["segments"][0].update(strip_marker="."),
        lambda x: x["segments"][0].update(scene=1),
        lambda x: x.update(raw_text=x["raw_text"] + "\n"),
        lambda x: x.update(raw_text=x["raw_text"].replace("MẸ", "CHA")),
        lambda x: x["decisions"].clear(),
        lambda x: x["decisions"].append(x["decisions"][0]),
        lambda x: x["decisions"].append({"from": 3, "keep_source_only": True}),
        lambda x: x["decisions"].append({"from": 4, "speaker": "Cha"}),
        lambda x: x["reviewed"]["scenes"][0]["blocks"][0].update(text="Different"),
        lambda x: x["reviewed"]["scenes"][0].update(action="Different"),
        lambda x: x.update(title="Different"),
        lambda x: x["reviewed"].update(language="en"),
    ],
)
def test_never_trust_client_snapshot(mutate):
    from app.application.screenplay_import import ImportProblem

    sample = deepcopy(SAMPLES[0])
    mutate(sample)
    with pytest.raises(ImportProblem):
        verify(sample)


def test_manual_heading_and_confirmed_note():
    from app.application.screenplay_import import ImportProblem

    sample = deepcopy(SAMPLES[1])
    scene = sample["reviewed"]["scenes"][0]
    sample.update(raw_text="\ufeff[[title]]\r\n\r\nIt rains.")
    sample["segments"][0] = {"from": 1, "to": 1, "role": "source"}
    sample["decisions"] = [{"scene": 0, "heading": scene["heading"]}]
    with pytest.raises(ImportProblem):
        verify(sample)
    sample["decisions"].append({"from": 1, "keep_source_only": True})
    assert verify(sample).scenes[0].heading == scene["heading"]


def test_forced_and_inline():
    sample = deepcopy(SAMPLES[0])
    sample["format"] = "fountain"
    sample["raw_text"] = "\ufeff.NỘI. BẾP – CHIỀU\r\r@MẸ\rNgồi xuống ăn với mẹ đi."
    sample["segments"][0]["strip_marker"] = "."
    sample["segments"][2]["strip_marker"] = "@"
    assert verify(sample).model_dump() == sample["reviewed"]
    sample["raw_text"] = sample["raw_text"].replace("@MẸ\r", "MẸ: ")
    sample["segments"][2:] = [
        {"from": 3, "to": 3, "role": "inline_dialogue", "scene": 0, "block": 0}
    ]
    assert verify(sample).model_dump() == sample["reviewed"]


def test_no_hiding_control_character_as_blank():
    from app.application.screenplay_import import ImportProblem

    sample = deepcopy(SAMPLES[1])
    sample["raw_text"] = "INT. HOME - DAY\n\x1c\nIt rains."
    with pytest.raises(ImportProblem):
        verify(sample)


def test_multiple_scenes_and_repeated_speakers():
    sample = deepcopy(SAMPLES[1])
    sample["raw_text"] += "\nEXT. PARK\nJo: Hi.\nJo: Anyone?"
    sample["segments"].extend(
        [
            {"from": 4, "to": 4, "role": "heading", "scene": 1},
            {"from": 5, "to": 5, "role": "inline_dialogue", "scene": 1, "block": 0},
            {"from": 6, "to": 6, "role": "inline_dialogue", "scene": 1, "block": 1},
        ]
    )
    sample["decisions"] = [{"scene": 1, "action_from_dialogue": 0}]
    sample["reviewed"]["scenes"].append(
        {
            "heading": "EXT. PARK",
            "outline_title": "EXT. PARK",
            "action": "Hi.",
            "characters": "Jo",
            "blocks": [
                {"kind": "dialogue", "speaker": "Jo", "text": s} for s in ("Hi.", "Anyone?")
            ],
        }
    )
    assert verify(sample).model_dump() == sample["reviewed"]
