from copy import deepcopy

import pytest
from pydantic import ValidationError
from test_pdf_contract import sample

from app.api.schemas.pdf_import import PdfImport
from app.application.screenplay_import import SPACE, ImportProblem, validate_import


def check(data):
    return validate_import(PdfImport.model_validate(data))


def test_replay_without_mutating_original():
    request = PdfImport.model_validate(sample())
    before = request.model_dump()
    assert validate_import(request) == request.reviewed
    assert request.model_dump() == before


def test_ecmascript_trim():
    assert "\t \u00a0\ufefftrue0123\n".strip(SPACE) == "true0123"
    assert "\x1c".strip(SPACE) == "\x1c"


@pytest.mark.parametrize("ends", [[2, 2, 3], [2], [4], [2, 1, 3]])
def test_bad_physical_pages(ends):
    with pytest.raises(ImportProblem):
        check(sample() | {"page_ends": ends})


@pytest.mark.parametrize("edits", [
    [{"line": 3, "text": "Lên rồi!"}] * 2,
    [{"line": 3, "text": "Lên rồi!"}, {"line": 4, "text": "thừa"}],
    [{"line": 3, "text": "Lên rồi!"}, {"line": 1, "text": "NỘI. NHÀ"}],
])
def test_bad_edits(edits):
    with pytest.raises(ImportProblem):
        check(sample() | {"edits": edits})


def test_manual_line_on_image_page():
    data = sample()
    data["raw_text"] = "NỘI. NHÀ\nMẸ\n"
    assert check(data).scenes[0].blocks[0].text == "Lên rồi!"


def test_preview_mismatch():
    data = sample()
    data["reviewed"]["scenes"][0]["blocks"][0]["speaker"] = "BA"
    with pytest.raises(ImportProblem) as err:
        check(data)
    assert err.value.code == "import_preview_changed"


def test_missing_duplicate_or_unapproved():
    data = sample()
    for change in [
        lambda d: d["segments"].pop(1),
        lambda d: d["segments"].insert(0, d["segments"][0]),
        lambda d: d["segments"][1].update(role="source", scene=None, block=None),
        lambda d: d["segments"][2].update(block=1),
        lambda d: d["decisions"].append({"scene": 2, "heading": "NO"}),
        lambda d: d["decisions"].append({"scene": 0, "action_from_dialogue": 0}),
    ]:
        invalid = deepcopy(data)
        change(invalid)
        with pytest.raises(ImportProblem):
            check(invalid)


def film(scenes, blocks, text="a", *, last_blocks=None):
    data = sample()
    data.update(edits=[], segments=[], decisions=[])
    data["reviewed"]["scenes"] = []
    lines = []
    for i in range(scenes):
        if i == scenes - 1 and last_blocks is not None:
            blocks = last_blocks
        heading = f"INT. ROOM {i}"
        lines.append(heading)
        data["segments"].append({"from": len(lines), "to": len(lines), "scene": i, "role": "heading"})
        for j in range(blocks):
            lines.append(text)
            data["segments"].append({
                "from": len(lines), "to": len(lines), "scene": i, "role": "action", "block": j,
            })
        data["reviewed"]["scenes"].append({
            "heading": heading, "outline_title": heading, "characters": "", "action": text,
            "blocks": [{"kind": "action", "speaker": "", "text": text}] * blocks,
        })
    return data | {"raw_text": "\n".join(lines), "page_ends": [len(lines)]}


def test_feature_boundaries():
    for n in (59, 60, 61, 299):
        assert len(check(film(n, 1)).scenes) == n
    for n in (249, 250):
        assert len(check(film(1, n - 1) | {"page_ends": list(range(1, n + 1))}).scenes) == 1
    for scenes, blocks in ((301, 1), (1, 501)):
        with pytest.raises(ValidationError):
            check(film(scenes, blocks))
    assert len(check(film(300, 1)).scenes) == 300
    assert len(check(film(20, 500)).scenes[-1].blocks) == 500
    with pytest.raises(ImportProblem):
        check(film(21, 500))
    with pytest.raises(ImportProblem):
        check(film(1, 20, "x" * 10000))


@pytest.mark.parametrize("count", [999, 1000, 1001, 9999, 10000, 10001])
def test_total_blocks(count):
    full, tail = divmod(count, 500)
    data = film(full + bool(tail), 500, last_blocks=tail or 500)
    if count > 10000:
        with pytest.raises(ImportProblem):
            check(data)
    else:
        assert sum(len(scene.blocks) for scene in check(data).scenes) == count
