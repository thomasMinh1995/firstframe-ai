from dataclasses import replace
from io import BytesIO

import pytest
from pypdf import PdfReader

from scripts.pdf_import_corpus import corpus, measure, render


def test_24_independent_inputs_share_the_same_ground_truth():
    cases = list(corpus())
    assert len(cases) == len({case.name for case in cases}) == 24
    assert len({render(case) for case in cases}) == 24
    assert len({case.expected for case in cases}) == 4


@pytest.mark.parametrize("case", list(corpus()), ids=lambda case: case.name)
def test_text_layer_matches_profile(case):
    pages = PdfReader(BytesIO(render(case))).pages
    assert len(pages) == len(case.expected.pages)
    raw = "\n".join(page.extract_text() for page in pages)
    assert ("MEÏ" in raw) == (case.encoding != "unicode")
    assert ("MẸ" in raw) == (case.encoding == "unicode")
    assert ("ĐÈN" in raw) == (case.encoding != "vni")
    assert ("ÑEØN" in raw) == (case.encoding == "vni")
    assert measure(case.expected, case.expected)["speaker_accuracy"] == 1


def test_score_detects_loss_repetition_and_reordering():
    gold = next(corpus()).expected
    first, second = gold.turns
    def score(**changes):
        return measure(gold, replace(gold, **changes))

    assert score(pages=())["missing_pages"] == [1]
    assert score(lines=gold.lines[:-1])["missing_lines"] == 1
    assert score(lines=gold.lines + gold.lines[-1:])["extra_lines"] == 1
    assert score(lines=gold.lines[::-1])["order_changed"]
    assert score(headings=())["scene_f1"] == 0
    assert score(headings=gold.headings * 2)["scene_f1"] < 1
    assert score(turns=(first, first, second))["turn_f1"] == pytest.approx(0.8)
    assert score(turns=(second, first))["turn_order_changed"]
    merged = replace(first, end=second.end)
    assert score(turns=(merged,))["turn_f1"] == 0
    split = (replace(first, end=first.start), replace(first, start=first.end), second)
    assert score(turns=split)["turn_f1"] == pytest.approx(0.4)
    swapped = (replace(first, speaker=second.speaker), replace(second, speaker=first.speaker))
    assert score(turns=swapped)["speaker_accuracy"] == 0
    assert score(turns=swapped)["silent_errors"] == 2
    assert score(turns=(replace(swapped[0], flagged=True), second))["silent_errors"] == 0
    assert score(turns=())["speaker_accuracy"] == 0
    assert score(lines=tuple(replace(line, text=line.text.replace("Ẹ", "E"))
                             for line in gold.lines))["character_errors"] == 1


def test_cross_page_turn_and_empty_denominators():
    gold = next(case.expected for case in corpus() if len(case.expected.pages) == 2)
    assert gold.turns[0].start[0] == 1 and gold.turns[0].end[0] == 2
    empty = replace(gold, turns=())
    assert measure(empty, empty)["turn_f1"] is None
    assert measure(empty, gold)["turn_f1"] == 0


def test_export_for_browser_and_role_error(tmp_path):
    import json

    from scripts.pdf_import_corpus import export_cases

    target = tmp_path / "samples"
    export_cases(target)
    assert len(list(target.glob("*.pdf"))) == len(list(target.glob("*.json"))) == 24
    case = next(corpus())
    gold = case.expected
    data = json.loads((target / f"{case.name}.json").read_text(encoding="utf-8"))
    assert data["turns"][0]["speaker"] == "MẸ"
    changed = (replace(gold.lines[0], role="action"), *gold.lines[1:])
    assert measure(gold, replace(gold, lines=changed))["role_errors"] == 1
    with pytest.raises(FileExistsError):
        export_cases(target)


def test_bilingual_inputs_separate_from_the_original_24(tmp_path):
    from scripts.pdf_import_corpus import export_cases

    export_cases(tmp_path / "cases")
    folder = tmp_path / "cases" / "bilingual"
    assert {p.stem for p in folder.glob("*.pdf")} == {
        "VI-1", "VI-2", "EN-1", "EN-2", "MIX-1", "MIX-2",
    }
    from scripts.pdf_bilingual_cases import examples

    for case in examples():
        gold = case.expected
        pages = PdfReader(folder / f"{case.name}.pdf").pages
        assert len(pages) == len(gold.pages)
        text = "".join(page.extract_text() for page in pages)
        assert ("MEÏ" in text) == (case.name == "VI-2")
        assert measure(gold, gold)["role_errors"] == 0
        assert [line.at for line in gold.lines if line.role == "heading"] == list(gold.headings)
        spoken = {line.at for line in gold.lines if line.role == "dialogue"}
        for turn in gold.turns:
            assert turn.start in spoken and turn.end in spoken


def test_bilingual_positions_catch_equal_counts_and_cross_page_errors():
    from scripts.pdf_bilingual_cases import examples

    refs = {case.name: case.expected for case in examples()}
    gold = refs["VI-1"]
    assert len(gold.headings) == 2
    fake = next(line.at for line in gold.lines if line.role == "action")
    assert measure(gold, replace(gold, headings=(gold.headings[0], fake)))["scene_f1"] == 0.5
    gold = refs["EN-2"]
    assert measure(gold, replace(gold, pages=gold.pages[:-1]))["missing_pages"] == [2]
    assert measure(gold, replace(gold, lines=gold.lines[::-1]))["order_changed"]
    first, second = gold.turns
    assert first.start[0] != first.end[0]
    wrong = (replace(first, speaker=second.speaker), second)
    assert measure(gold, replace(gold, turns=wrong))["silent_errors"] == 1


def test_pdf_coordinates_isolate_a_merged_margin_and_reject_lost_words():
    from scripts.pdf_bilingual_cases import examples, score

    case = next(example for example in examples() if example.name == "VI-1")
    rows = [[(line.at[0], *xy), line.text, line.role, False]
            for line, xy in zip(case.expected.lines, case.coordinates, strict=True)]
    actual = {"lines": rows, "pages": [1], "turns": []}
    assert not score(case, actual)
    rows[0][1] += " " + rows.pop(1)[1]
    assert score(case, actual) == {"1.1/merged", "1.2/missing"}
    rows.pop()
    with pytest.raises(AssertionError):
        score(case, actual)


def test_revision_cannot_replace_the_speaker_even_when_flagged():
    from scripts.pdf_bilingual_cases import KNOWN, examples, score

    assert not KNOWN["VI-1"] and not KNOWN["EN-1"]
    case = next(example for example in examples() if example.name == "EN-1")
    rows = [[(line.at[0], *xy), line.text, line.role, False]
            for line, xy in zip(case.expected.lines, case.coordinates, strict=True)]
    reply = next(at for at, _, role, _ in rows if role == "dialogue")
    actual = {"lines": rows, "pages": [1, 2], "turns": [(reply, reply, "DRIVER", True)]}
    assert not score(case, actual)
    actual["turns"] = [(reply, reply, "Revision Blue 2", True)]
    with pytest.raises(AssertionError):
        score(case, actual)
