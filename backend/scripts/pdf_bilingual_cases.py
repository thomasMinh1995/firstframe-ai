"""P19. Authored page cells in reading order, with separate expected roles and speech spans."""
from scripts.pdf_import_corpus import Case, Line, Transcript, Turn


def _case(name, pages, turns=(), encoding="unicode"):
    lines = []
    points = []
    for page, cells in enumerate(pages, 1):
        for number, (x, y, role, text) in enumerate(cells, 1):
            lines.append(Line((page, number), text, role))
            points.append((x, y))
    headings = tuple(line.at for line in lines if line.role == "heading")
    expected = Transcript(tuple(range(1, len(pages) + 1)), tuple(lines), headings, turns)
    return Case(name, encoding, False, expected, tuple(points))


def examples():
    yield _case("VI-1", [[
        (32, 740, "source", "12"),
        (100, 740, "heading", "NỘI. XƯỞNG GỐM - NGÀY"),
        (540, 740, "source", "12"),
        (100, 708, "action", "Đồng hồ chỉ 12 giờ."),
        (32, 646, "source", "12A"),
        (100, 646, "heading", "NGOẠI/NỘI.XƯỞNG GỐM - TỐI"),
        (540, 646, "source", "12A"),
        (100, 614, "action", "Cửa khép."),
        (40, 24, "source", "1 of 1"),
    ]])
    yield _case("VI-2", [[
        (100, 740, "heading", "NỘI. HIÊN NHÀ - SÁNG"),
        (250, 700, "speaker", "MẸ"),
        (160, 680, "dialogue", "Ngoại. Đợi con với!"),
        (250, 80, "speaker", "HẠ (LỚN)"),
    ], [
        (160, 740, "dialogue", "Mình đi đâu?"),
    ]], (Turn((1, 3), (1, 3), "MẸ"), Turn((2, 1), (2, 1), "HẠ (LỚN)")), "mixed")
    yield _case("EN-1", [[
        (270, 820, "source", "Revision Blue 1"),
        (30, 740, "source", "A12B"),
        (100, 740, "heading", "INT./EXT. BUS - DAY"),
        (540, 740, "source", "A12B"),
        (100, 708, "action", "The doors shut."),
        (250, 80, "speaker", "DRIVER"),
    ], [
        (270, 820, "source", "Revision Blue 2"),
        (160, 740, "dialogue", "Last stop."),
        (100, 674, "heading", "I/E. DEPOT - NIGHT"),
        (100, 642, "action", "A bell rings."),
    ]], (Turn((2, 2), (2, 2), "DRIVER"),))
    yield _case("EN-2", [[
        (100, 740, "heading", "EXT. PIER - NIGHT"),
        (250, 144, "speaker", "O'NEIL (V.O.)"),
        (160, 124, "dialogue", "By the time"),
        (250, 104, "continuation", "(MORE)"),
    ], [
        (250, 740, "continuation", "O'NEIL (V.O.) (CONT'D)"),
        (160, 720, "dialogue", "the tide turned."),
        (100, 664, "heading", "INT. CABIN - DAY"),
        (250, 624, "speaker", "GUARD #1 (O.S.)"),
        (160, 604, "dialogue", "All clear!"),
    ]], (Turn((1, 3), (2, 2), "O'NEIL (V.O.)"), Turn((2, 5), (2, 5), "GUARD #1 (O.S.)")))
    yield _case("MIX-1", [[
        (100, 740, "heading", "INT. PLATFORM 7 - DAY"),
        (100, 708, "action", "Đèn chuyển xanh."),
        (250, 664, "speaker", "TÚ"),
        (160, 644, "dialogue", "Wait here."),
        (160, 624, "dialogue", "Đợi đúng 12 phút nhé."),
    ]], (Turn((1, 4), (1, 5), "TÚ"),))
    yield _case("MIX-2", [[
        (100, 740, "heading", "EXT. PARK - DAY"),
        (100, 708, "action", "MONTAGE"),
        (250, 668, "speaker", "LAN"),
        (205, 648, "aside", "(khẽ)"),
        (160, 628, "dialogue", "Keep going."),
        (100, 580, "action", "TRÁI"),
        (380, 580, "action", "RIGHT"),
        (400, 532, "transition", "CUT TO:"),
        (100, 480, "heading", "NỘI. SẢNH - ĐÊM"),
        (100, 448, "action", "Không một bóng người."),
    ]], (Turn((1, 5), (1, 5), "LAN"),))


# Only the specific observed errors may remain. A fix can remove an entry.
# Keys are page.cell, counting nonempty cells from left to right on each baseline.
KNOWN = {
    "VI-1": "1.9/action",
    "VI-2": "1.2/action 1.3/heading 1.4/action 2.1/action 1.3/turn 2.1/turn",
    # Page one is no longer a cover. DRIVER still needs review across the revision (P24/P23).
    "EN-1": "1.6/action 2.1/speaker 2.2/speaker-name",
    "EN-2": "2.4/action 2.5/action 2.5/turn",
    "MIX-1": "",
    "MIX-2": "",
}


def _words(doc, page):
    return " ".join(" ".join(line.text for line in doc.lines if line.at[0] == page).split())


def score(case, actual):
    from scripts.pdf_import_corpus import measure

    gold = case.expected
    # Align by PDF coordinates so a merged margin cannot shift all subsequent matches.
    positions = {(line.at[0], *xy): line.at
                 for line, xy in zip(gold.lines, case.coordinates, strict=True)}
    lines = tuple(Line(positions[tuple(at)], text, role) for at, text, role, _ in actual["lines"])
    turns = tuple(Turn(positions[tuple(start)], positions[tuple(end)], speaker, flagged)
                  for start, end, speaker, flagged in actual["turns"])
    headings = tuple(line.at for line in lines if line.role == "heading")
    observed = Transcript(tuple(actual["pages"]), lines, headings, turns)
    metrics = measure(gold, observed)
    assert metrics["pages_match"] and not metrics["silent_errors"], (case.name, metrics)
    assert [line.at for line in lines] == sorted({line.at for line in lines}), case.name
    for page in gold.pages:
        assert _words(observed, page) == _words(gold, page), (case.name, page)

    failures = set()

    def report(at, kind):
        failures.add(f"{at[0]}.{at[1]}/{kind}")

    by_cell = {line.at: line for line in lines}
    for ref in gold.lines:
        cell = by_cell.get(ref.at)
        if not cell:
            report(ref.at, "missing")
        elif cell.role != ref.role:
            if case.name == "EN-1" and ref.at == (1, 6):
                assert any(positions[tuple(at)] == ref.at and flagged
                           for at, _, _, flagged in actual["lines"]), "Unflagged page-end cue"
            report(ref.at, cell.role)
        elif cell.text != ref.text:
            report(ref.at, "merged")
    if case.name == "MIX-2":
        flagged = {positions[tuple(at)] for at, _, _, review in actual["lines"] if review}
        for at in {(1, 6), (1, 7)} - flagged:
            report(at, "unflagged")

    assert [t.start for t in turns] == sorted({t.start for t in turns}), case.name
    expected = {(t.start, t.end, t.speaker) for t in gold.turns}
    detected = {(t.start, t.end, t.speaker) for t in turns}
    detected_spans = {(t.start, t.end) for t in turns}
    for start, end, _ in expected - detected:
        report(start, "speaker-name" if (start, end) in detected_spans else "turn")
    for start, end, speaker in detected - expected:
        assert (case.name, start, end, speaker) == ("EN-1", (2, 2), (2, 2), "Revision Blue 2")
    print(case.name, "scene_f1", metrics["scene_f1"], "turn_f1", metrics["turn_f1"],
          "speaker_accuracy", metrics["speaker_accuracy"], "check", sorted(failures), flush=True)
    return failures


if __name__ == "__main__":
    import json
    import os
    import sys

    results = json.load(sys.stdin)
    assert set(results) == set(KNOWN) == {case.name for case in examples()}
    regressions = {}
    for case in examples():
        errors = score(case, results[case.name])
        allowed = set() if os.getenv("PDF_STRICT") == "1" else set(KNOWN[case.name].split())
        if errors - allowed:
            regressions[case.name] = sorted(errors - allowed)
    if regressions:
        raise SystemExit(f"PDF mismatches: {regressions}")
