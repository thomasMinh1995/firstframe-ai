"""Synthetic PDF inputs and independent reference annotations for screenplay import."""
from collections import Counter
from dataclasses import dataclass
from io import BytesIO
from itertools import product
from unicodedata import normalize

from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject
from reportlab.pdfgen.canvas import Canvas

from app.application.screenplay_pdf import fonts

Position = tuple[int, int]  # one-based (page, visual line)


@dataclass(frozen=True)
class Line:
    at: Position
    text: str
    role: str


@dataclass(frozen=True)
class Turn:
    start: Position
    end: Position
    speaker: str
    flagged: bool = False


@dataclass(frozen=True)
class Transcript:
    pages: tuple[int, ...]
    lines: tuple[Line, ...]
    headings: tuple[Position, ...]
    turns: tuple[Turn, ...]


@dataclass(frozen=True)
class Case:
    name: str
    encoding: str
    gap: bool
    expected: Transcript
    coordinates: tuple[tuple[int, int], ...] = ()


def corpus():
    """Four layouts, each with paired speaker spacing and three extraction profiles."""
    for split, aside, gap, encoding in product(
        (False, True), (False, True), (False, True), ("unicode", "vni", "mixed")
    ):
        rows = [
            ("heading", "INT. KHO - DAY"), ("action", "An xem ĐÈN."),
            ("speaker", "MẸ"), ("dialogue", "An ơi,"),
            ("dialogue", "con xem đi."), ("speaker", "AN"),
            ("dialogue", "Con xem ngay."),
        ]
        if aside:
            rows.insert(3, ("aside", "(nhỏ)"))
        last = len(rows)
        # Break before the last line of the first speech, never at a speaker change.
        def pos(n, split=split, last=last):
            return (2, n - last + 3) if split and n > last - 3 else (1, n)

        lines = tuple(Line(pos(i), text, role) for i, (role, text) in enumerate(rows, 1))
        turns = (Turn(pos(last - 3), pos(last - 2), "MẸ"), Turn(pos(last), pos(last), "AN"))
        expected = Transcript((1, 2) if split else (1,), lines, ((1, 1),), turns)
        yield Case(f"{encoding}-split{int(split)}-aside{int(aside)}-gap{int(gap)}",
                   encoding, gap, expected)


def render(case: Case) -> bytes:
    """Change only extraction mappings. Embedded glyphs still paint correct Vietnamese."""
    fonts()
    stream = BytesIO()
    canvas = Canvas(stream, invariant=True)
    left = {"heading": 70, "action": 70, "speaker": 250, "dialogue": 165, "aside": 205}
    page, y = 1, 750
    for index, line in enumerate(case.expected.lines):
        if line.at[0] != page:
            canvas.showPage()
            page, y = line.at[0], 750
        if case.gap and line.role == "speaker":
            y -= 18
        canvas.setFont("Screenplay", 12)
        x, baseline = case.coordinates[index] if case.coordinates else (left[line.role], y)
        canvas.drawString(x, baseline, line.text)
        y -= 16
    canvas.save()
    if case.encoding == "unicode":
        return stream.getvalue()

    # Simulate legacy extraction, not a licensed VNI font or a production decoder.
    mapping = {"Ẹ": "EÏ"}
    if case.encoding == "vni":
        mapping.update({"ồ": "oà", "ố": "oá", "ỗ": "oã"})
        mapping.update({"Đ": "Ñ", "È": "EØ", "ơ": "ô", "đ": "ñ", "ỏ": "oû"})
    writer = PdfWriter(clone_from=PdfReader(stream))
    for ref in writer.pages[0]["/Resources"]["/Font"].get_object().values():
        font = ref.get_object()
        if "/ToUnicode" not in font:
            continue
        data = font["/ToUnicode"].get_data()
        for char, raw in mapping.items():
            old = f"<{ord(char):04X}>"
            new = "<" + raw.encode("utf-16-be").hex().upper() + ">"
            data = data.replace(old.encode(), new.encode())
        cmap = DecodedStreamObject()
        cmap.set_data(data)
        font[NameObject("/ToUnicode")] = writer._add_object(cmap)
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def _f1(reference, prediction):
    size = len(reference) + len(prediction)
    matches = (Counter(reference) & Counter(prediction)).total()
    return 2 * matches / size if size else None


def _distance(a, b):
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(previous[j] + 1, row[-1] + 1, previous[j - 1] + (x != y)))
        previous = row
    return previous[-1]


def _text(value):
    return " ".join(normalize("NFC", value).split())


def measure(reference: Transcript, prediction: Transcript):
    """Match by annotated source span, never by repeated dialogue text."""
    def spans(doc):
        return [(t.start, t.end) for t in doc.turns]

    def keys(doc):
        return Counter((t.start, t.end, _text(t.speaker)) for t in doc.turns)

    gold, actual = spans(reference), spans(prediction)
    correct = (keys(reference) & keys(prediction)).total()
    remaining = keys(reference)
    silent = 0
    for turn in sorted(prediction.turns, key=lambda t: t.flagged):
        key = turn.start, turn.end, _text(turn.speaker)
        if remaining[key]:
            remaining[key] -= 1
        elif not turn.flagged:
            silent += 1

    roles = {line.at: line.role for line in reference.lines}
    expected = [line.at for line in reference.lines]
    seen = [line.at for line in prediction.lines]
    pending = {line.at: _text(line.text) for line in reference.lines}
    chars = sum(map(len, pending.values()))
    errors = sum(_distance(pending.pop(line.at, ""), _text(line.text))
                 for line in prediction.lines) + sum(map(len, pending.values()))
    return {
        "missing_pages": sorted((Counter(reference.pages) - Counter(prediction.pages)).elements()),
        "pages_match": reference.pages == prediction.pages,
        "missing_lines": (Counter(expected) - Counter(seen)).total(),
        "extra_lines": (Counter(seen) - Counter(expected)).total(),
        "order_changed": seen != expected,
        "role_errors": sum(roles.get(line.at) != line.role for line in prediction.lines),
        "character_errors": errors,
        "character_error_rate": errors / chars if chars else None,
        "scene_f1": _f1(reference.headings, prediction.headings),
        "turn_f1": _f1(gold, actual),
        "turn_order_changed": gold != actual,
        "speaker_accuracy": correct / len(gold) if gold else None,
        "silent_errors": silent,
    }


def _layers(directory):
    """The second page must not silently become blank or add invisible dialogue."""
    from PIL import Image
    from reportlab.lib.utils import ImageReader

    directory.mkdir()
    for mode in ("image", "mixed", "hidden", "clip", "alpha", "visible", "large"):
        canvas = Canvas(str(directory / f"{mode}.pdf"), invariant=True)
        canvas.drawString(70, 740, "EXT. PIER - DAY")
        canvas.drawString(70, 710, "A bell rings.")
        canvas.showPage()
        if mode == "image":
            canvas.drawInlineImage(Image.new("RGB", (32, 32), "red"), 70, 600)
        elif mode in ("mixed", "large"):
            side = 4097 if mode == "large" else 32
            canvas.drawImage(ImageReader(Image.new("L", (side, side), 77)), 70, 600, 80, 80)
            canvas.drawString(70, 710, "The ferry docks.")
        elif mode == "alpha":
            canvas.drawString(70, 740, "The ferry docks.")
            canvas.setFillAlpha(0)
            canvas.drawString(70, 710, "INT. INVISIBLE - NIGHT")
        elif mode == "visible":
            canvas.saveState()
            canvas.setFillAlpha(0)
            text = canvas.beginText(70, 740)
            text.setTextRenderMode(3)
            text.textLine("   ")  # Invisible spacing adds no text to the script.
            text.setTextRenderMode(1)  # Only the stroke paints these letters.
            text.textLine("A boat leaves.")
            canvas.drawText(text)
            canvas.restoreState()
            canvas.drawString(70, 710, "The ferry docks.")
        else:
            text = canvas.beginText(70, 710)
            text.setTextRenderMode(3 if mode == "hidden" else 7)
            text.textLine("INT. INVISIBLE - NIGHT")
            canvas.drawText(text)
        canvas.save()


def export_cases(directory):
    """Use a fresh directory so a benchmark never overwrites prior artifacts."""
    import json
    from dataclasses import asdict

    from scripts.pdf_bilingual_cases import examples, features

    directory.mkdir()
    _layers(directory / "layers")
    extra = directory / "bilingual"
    extra.mkdir()
    for case in examples():
        (extra / f"{case.name}.pdf").write_bytes(render(case))
    long = directory / "long"
    long.mkdir()
    for folder, cases in ((directory, corpus()), (long, features())):
        for case in cases:
            (folder / f"{case.name}.pdf").write_bytes(render(case))
            (folder / f"{case.name}.json").write_text(
                json.dumps(asdict(case.expected), ensure_ascii=False), encoding="utf-8"
            )


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    export_cases(parser.parse_args().directory)
