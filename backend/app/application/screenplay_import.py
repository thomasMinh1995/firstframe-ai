"""Replay only the decisions the writer reviewed. Never trust client block text."""

import re
from dataclasses import dataclass, field

from pydantic import ValidationError

from app.api.schemas.pdf_import import PdfImport, PdfReviewed, PdfScene
from app.api.schemas.screenplay_import import (
    Decision,
    Reviewed,
    ReviewedBlock,
    ReviewedScene,
    ScreenplayImport,
    Segment,
)

# ECMAScript trim does not remove U+001C..U+001F like str.strip.
SPACE = " \t\v\f\r\n\u00a0\u1680\u2028\u2029\u202f\u205f\u3000\ufeff" + "".join(
    chr(i) for i in range(0x2000, 0x200B)
)


class ImportProblem(ValueError):
    def __init__(self, code="import_mapping", line=None):
        super().__init__(code)
        self.code = code
        self.line = line


def _require(ok, line=None):
    if not ok:
        raise ImportProblem(line=line)


def _decisions(items: list[Decision]):
    rows, scenes = {}, {}
    for item in items:
        mapping, key = (rows, item.first) if item.first is not None else (scenes, item.scene)
        _require(key is not None and key not in mapping, item.first)
        mapping[key] = item
    return rows, scenes


def _pdf_lines(request: PdfImport):
    lines = request.raw_text.split("\n")
    last = 0
    for end in request.page_ends:
        _require(last < end <= len(lines), end)
        last = end
    _require(last == len(lines), last)
    previous = 0
    size = len(request.raw_text)
    for edit in request.edits:
        number = edit.line
        _require(previous < number <= len(lines), number)
        previous = number
        size += len(edit.text) - len(lines[number - 1])
        lines[number - 1] = edit.text
    _require(size <= 600000)
    return lines


def _segments(request: ScreenplayImport | PdfImport):
    if isinstance(request, PdfImport):
        lines = _pdf_lines(request)
    else:
        lines = re.split(r"\r\n?|\n", request.raw_text.removeprefix("\ufeff"))
    expected = 1
    markers = {"heading": ".", "speaker": "@", "action": "!"}
    for segment in request.segments:
        start, end = segment.first, segment.to
        _require(expected == start and start <= end <= len(lines), start)
        expected = end + 1
        source = lines[start - 1 : end]
        blank = segment.role == "blank"
        _require(all(bool(row.strip(SPACE)) != blank for row in source), start)
        text = "\n".join(source)
        if segment.strip_marker:
            marker = segment.strip_marker
            _require(request.format == "fountain" and markers.get(segment.role) == marker, start)
            text = text.lstrip(SPACE)
            _require(text.startswith(marker) and text[1:].strip(SPACE), start)
            if marker == ".":
                _require(text[1].isalnum(), start)
            text = text[1:]
        yield segment, text
    _require(expected == len(lines) + 1, expected)


@dataclass
class _Scene:
    index: int
    start: int
    heading: str
    choices: Decision
    pdf: bool
    blocks: list[ReviewedBlock] = field(default_factory=list)
    pending: str = ""

    def add(self, row: Segment, text: str, choice: Decision | None):
        line = row.first
        _require(row.block == len(self.blocks) < (500 if self.pdf else 200), line)
        if choice:
            _require(choice.speaker and row.role in ("dialogue", "inline_dialogue"), line)
        _require(not self.pending or row.role == "dialogue", line)
        if row.role == "speaker":
            _require(len(text) <= 200, line)
            self.pending = text
            return
        speaker = self.pending
        if row.role == "inline_dialogue":
            _require(row.first == row.to, line)
            prefix, sep, rest = text.partition(":")
            speaker, text = prefix.strip(SPACE), rest.lstrip(SPACE)
            _require(sep and speaker and text, line)
        if choice:
            speaker = choice.speaker
        kind = "action" if row.role == "action" else "dialogue"
        _require(kind == "action" or speaker.strip(SPACE), line)
        self.blocks.append(ReviewedBlock(kind=kind, text=text, speaker=speaker))
        self.pending = ""

    def finish(self):
        _require(self.blocks and not self.pending, self.start)
        choice = self.choices
        first = next((b.text for b in self.blocks if b.kind == "action"), None)
        if choice.action_from_dialogue is not None:
            _require(first is None and choice.action_from_dialogue == 0, self.start)
            first = self.blocks[0].text
        _require(choice.action or first, self.start)
        names = dict.fromkeys(b.speaker for b in self.blocks if b.speaker)
        scene_type = PdfScene if self.pdf else ReviewedScene
        size = len(self.heading) + sum(len(b.text) + len(b.speaker) for b in self.blocks)
        _require(size <= 200000, self.start)
        return scene_type(
            heading=self.heading,
            outline_title=choice.outline_title or self.heading,
            action=choice.action or first,
            characters=choice.characters if choice.characters is not None else ", ".join(names),
            blocks=self.blocks,
        )


def validate_import(request: ScreenplayImport | PdfImport) -> Reviewed:
    pdf = isinstance(request, PdfImport)
    rows, choices = _decisions(request.decisions)
    current = None
    scenes = []
    line = 1
    count = 0
    try:
        for row, text in _segments(request):
            line = row.first
            choice = rows.pop(line, None)
            if current and current.pending:
                _require(row.role == "dialogue" and row.scene == current.index, line)
            if row.role in ("source", "blank"):
                _require(row.scene is None and row.block is None, line)
                if row.role == "source":
                    _require(choice and choice.keep_source_only, line)
                else:
                    _require(choice is None, line)
                continue
            if not current or row.scene != current.index:
                if current:
                    scenes.append(current.finish())
                _require(row.scene == len(scenes), line)
                decision = choices.pop(row.scene, None) or Decision.model_construct()
                if row.role == "heading":
                    _require(not decision.heading and row.block is None and choice is None, line)
                    current = _Scene(row.scene, line, text, decision, pdf)
                    continue
                _require(decision.heading, line)
                current = _Scene(row.scene, line, decision.heading, decision, pdf)
            _require(row.role != "heading", line)
            current.add(row, text, choice)
            if row.role != "speaker":
                count += 1
                _require(count <= (10000 if pdf else 1000), line)
        _require(current and not rows and not choices, line)
        scenes.append(current.finish())
        total = sum(
            len(s.heading) + sum(len(b.speaker) + len(b.text) for b in s.blocks) for s in scenes
        )
        _require(total <= (600000 if pdf else 200000))
        reviewed_type = PdfReviewed if pdf else Reviewed
        result = reviewed_type(title=request.title, language=request.language, scenes=scenes)
    except ValidationError:
        raise ImportProblem("import_limits", line) from None
    if request.reviewed != result:
        raise ImportProblem("import_preview_changed")
    return result
