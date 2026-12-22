"""Public diagnostics contain bounded locations only, never rejected text or prompt data."""
import json
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.application.ai_provider import MalformedProviderResponseError

CONFLICT = "author_intent_conflict"
WARNING = "writing_evidence_uncertain"
EvidenceWarning = Annotated[Literal["writing_evidence_uncertain"] | None, Field(exclude_if=lambda v: v is None)]


class IntentLocation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    stage: Literal["reasoning", "planning", "scene_generation", "screenplay_generation"]
    field: Literal["summary", "notes", "ai_suggestions", "missing_information", "logline", "sections",
                   "action", "dialogue", "transition", "goal", "purpose"]
    scene: int | None = Field(default=None, ge=1, le=60, exclude_if=lambda v: v is None)


class IntentConflict(MalformedProviderResponseError):
    def __init__(self, stage, field, scene=None, *, reason=None):
        self.params = IntentLocation(stage=stage, field=field, scene=scene).model_dump()
        super().__init__(reason or f"Generated {field} conflicts with an author choice.")


def _sources(creator):
    from app.api.schemas.projects import AuthorContext
    from app.application.author_evidence import from_context

    return from_context(AuthorContext(**json.loads(creator), pending_questions=[]))


def check_rows(sources, rows, stage, field, *, changed=None):
    """Check only explicit speech cues. A paraphrase need not contain every locked word."""
    from app.application.bilingual_continuity import silent, spoken_lines
    from app.application.intent_events import evaluate

    sources, rows = tuple(sources), tuple(rows)
    result = evaluate(sources, rows, changed=changed)
    if issue := result.conflict:
        if stage == "scene_generation" and issue.target.source_ref.endswith(":transition"):
            field = "transition"
        raise IntentConflict(stage, field, issue.target.scene if stage in ("scene_generation", "screenplay_generation") else None)
    locks = tuple(spoken_lines(sources, None))
    for row in rows:
        if changed is not None and row.source_ref not in changed:
            continue
        for spoken in spoken_lines([row], None):
            active = (s for s in sources if s.scene in (None, row.scene))
            assigned = {r.speaker for r in locks if r.scene in (None, row.scene) and r.line == spoken.line}
            if silent(active) or (assigned and spoken.speaker not in assigned):
                if stage == "scene_generation" and row.source_ref.endswith(":transition"):
                    field = "transition"
                raise IntentConflict(stage, field, row.scene if stage in ("scene_generation", "screenplay_generation") else None)
    return result.uncertain


def analysis_warning(creator, output):
    from app.application.author_evidence import passages

    sources = _sources(creator)
    unclear = check_rows(sources, passages("summary", output.summary), "reasoning", "summary")
    for note in output.notes:
        for text in (note.label, note.content):
            unclear |= check_rows(sources, passages("notes", text), "reasoning", "notes")
    for field in ("missing_information", "ai_suggestions"):
        for text in getattr(output, field):
            unclear |= check_rows(sources, passages(field, text), "reasoning", field)
    return WARNING if unclear else None


def check_plan(sources, logline, sections, *, changed=None):
    from app.application.author_evidence import passages

    unclear = check_rows(sources, passages("logline", logline), "planning", "logline", changed=changed)
    timeline = []
    for index, section in enumerate(sections):
        rows = passages(f"section:{index}:content", section.content)
        if section.title in ("Beginning", "Middle", "Ending"):
            timeline.extend(rows)
        else:
            unclear |= check_rows(sources, rows, "planning", "sections", changed=changed)
    if timeline:
        unclear |= check_rows(sources, timeline, "planning", "sections", changed=changed)
    return WARNING if unclear else None


def moment_warning(creator, logline, sections):
    return check_plan(_sources(creator), logline, sections)


def plan_warning(creator, raw, sections):
    from app.application.author_evidence import passages

    sources = _sources(creator)
    # A join without a full stop or a later cut repair can hide a contradictory field.
    timeline = []
    for key, group in raw.model_dump().items():
        if key in ("working_title", "logline"):
            continue
        for value in group.values():
            for item in value if isinstance(value, list) else [value]:
                if isinstance(item, str) and item:
                    rows = passages(key, item)
                    if key in ("beginning", "middle", "ending"):
                        timeline.extend(rows)
                    else:
                        check_rows(sources, rows, "planning", "sections")
    check_rows(sources, timeline, "planning", "sections")
    return check_plan(sources, raw.logline.text, sections)
