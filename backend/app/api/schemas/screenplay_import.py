"""Untrusted structural decisions, never a client-supplied ProjectResponse."""
import re
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.api.schemas.scenes import SceneId, SceneText
from app.application.language import WritingLanguage

MAX_LINES = 20_000
Line = Annotated[int, Field(ge=1, le=MAX_LINES)]
SceneIndex = Annotated[int, Field(ge=0, lt=60)]
BlockIndex = Annotated[int, Field(ge=0, lt=200)]
Label = Annotated[str, Field(max_length=200, pattern=r"\S")]


class ImportData(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Segment(ImportData):
    first: Line = Field(alias="from")
    to: Line
    role: Literal["blank", "heading", "action", "speaker", "dialogue", "source", "inline_dialogue"]
    scene: SceneIndex | None = None
    block: BlockIndex | None = None
    strip_marker: Literal[".", "!", "@"] | None = None


class Decision(ImportData):
    """Line overrides or a scene description selected in the review."""

    first: Line | None = Field(None, alias="from")
    scene: SceneIndex | None = None
    action_from_dialogue: BlockIndex | None = None
    heading: str | None = Field(None, max_length=500, pattern=r"\S")
    speaker: Label | None = None
    outline_title: Label | None = None
    action: str | None = Field(None, max_length=10000, pattern=r"\S")
    characters: SceneText | None = None
    keep_source_only: bool | None = None

    @model_validator(mode="after")
    def check_target(self):
        if self.first is not None:
            if self.keep_source_only is True and self.model_fields_set == {"first", "keep_source_only"}:
                return self
            if self.speaker and self.model_fields_set == {"first", "speaker"}:
                return self
        elif self.scene is not None and self.model_fields_set <= {
            "scene", "heading", "outline_title", "action", "characters", "action_from_dialogue"
        }:
            if self.action and self.action_from_dialogue is not None:
                raise ValueError("import_duplicate_description")
            if any(v is not None for v in (
                self.heading, self.outline_title, self.action, self.characters, self.action_from_dialogue
            )):
                return self
        raise ValueError("import_invalid_decision")


class ReviewedBlock(ImportData):
    kind: Literal["action", "dialogue"]
    speaker: str = Field(max_length=200)
    text: str = Field(max_length=10000, pattern=r"\S")


class ReviewedScene(ImportData):
    heading: str = Field(max_length=500, pattern=r"\S")
    outline_title: Label
    characters: SceneText
    action: str = Field(max_length=10000, pattern=r"\S")
    blocks: list[ReviewedBlock] = Field(min_length=1, max_length=200)


class Reviewed(ImportData):
    title: Label
    language: WritingLanguage
    scenes: list[ReviewedScene] = Field(min_length=1, max_length=60)


class ScreenplayImport(ImportData):
    request_id: SceneId
    schema_version: int = Field(ge=1, le=1)
    parser_version: Literal["1.0"]
    format: Literal["text", "fountain"]
    raw_text: str = Field(max_length=200000)
    title: Label
    language: WritingLanguage
    segments: list[Segment] = Field(min_length=1, max_length=MAX_LINES)
    decisions: list[Decision] = Field(max_length=MAX_LINES)
    reviewed: Reviewed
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
        if not value.removeprefix("\ufeff").strip() or "\x00" in value:
            raise ValueError("import_invalid_text")
        if len(re.findall(r"\r\n?|\n", value)) >= MAX_LINES:
            raise ValueError("import_line_limit")
        return value
