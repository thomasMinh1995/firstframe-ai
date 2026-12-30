"""PDF v2 carries extracted Unicode only. No file uploads or project IDs."""
import re
from typing import Annotated, Literal

from pydantic import Field, field_validator

from app.api.schemas.scenes import SceneId
from app.api.schemas.screenplay_import import (
    Decision, ImportData, Label, Reviewed, ReviewedBlock, ReviewedScene, Segment,
)
from app.application.language import WritingLanguage

Line = Annotated[int, Field(ge=1, le=40000)]
Scene = Annotated[int, Field(ge=0, lt=300)]
Block = Annotated[int, Field(ge=0, lt=500)]
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]")


class PdfSegment(Segment):
    first: Line = Field(alias="from")
    to: Line
    scene: Scene | None = None
    block: Block | None = None
    strip_marker: None = None


class PdfDecision(Decision):
    first: Line | None = Field(None, alias="from")
    scene: Scene | None = None
    action_from_dialogue: Block | None = None


class PdfScene(ReviewedScene):
    blocks: list[ReviewedBlock] = Field(min_length=1, max_length=500)


class PdfReviewed(Reviewed):
    scenes: list[PdfScene] = Field(min_length=1, max_length=300)


class LineEdit(ImportData):
    line: Line
    text: str = Field(max_length=10000, pattern=r"\S")

    @field_validator("text")
    @classmethod
    def one_line(cls, value):
        if "\n" in value or CONTROL.search(value):
            raise ValueError("import_invalid_edit")
        return value


class PdfImport(ImportData):
    request_id: SceneId
    schema_version: int = Field(ge=2, le=2)
    parser_version: Literal["2.0"]
    decoder_version: Literal["vni-win-1"]
    format: Literal["pdf"]
    raw_text: str = Field(max_length=600000)
    # Inclusive last line for each physical page. Reserve an empty row for
    # blank/image pages so manual transcription can never shift source indices.
    page_ends: list[Line] = Field(min_length=1, max_length=250)
    edits: list[LineEdit] = Field(max_length=40000)
    title: Label
    language: WritingLanguage
    segments: list[PdfSegment] = Field(min_length=1, max_length=40000)
    decisions: list[PdfDecision] = Field(max_length=40300)
    reviewed: PdfReviewed
    confirmed: bool

    @field_validator("confirmed")
    @classmethod
    def check_confirmation(cls, value):
        if not value:
            raise ValueError("import_confirmation_required")
        return value

    @field_validator("raw_text")
    @classmethod
    def check_source(cls, value):
        if CONTROL.search(value) or value.count("\n") >= 40000:
            raise ValueError("import_invalid_text")
        return value
