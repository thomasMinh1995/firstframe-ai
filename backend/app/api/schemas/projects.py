import json
from collections.abc import Iterable
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    computed_field,
    field_validator,
    model_validator,
    model_serializer,
)

from app.api.schemas.story import AnalysisResponse, EvaluationResponse
from app.api.schemas.scenes import Scene, SceneId, SceneOutlineEdit, SceneText, StagingIdea, StagingSource, StagingUse
from app.application.intent_validation import EvidenceWarning, IntentLocation
from app.application.language import (
    LanguageSelectionRequired, ResponseLanguage, WritingLanguage, resolve_writing_target,
)
from app.application.film_duration import EXPLICIT, film_duration, target_for
from app.application.clarification import MAX_CHOICES
from app.application.review_failure import CriticCode
from app.api.schemas.provenance import TextProvenance

from app.api.schemas.screenplays import FeatureScriptScene, ScreenplayEdit, ScriptScene, ReviewSource, SavedReviewNote

ShortText = Annotated[str, Field(max_length=2000)]


class DraftSection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=200)
    purpose: str = Field(max_length=2000)
    content: str = Field(max_length=10000)


class StoryDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(max_length=200)
    logline: str = Field(max_length=2000)
    sections: list[DraftSection] = Field(min_length=1, max_length=20)


class RevisionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    revision: int = Field(ge=0)


class FeatureOutlineEdit(SceneOutlineEdit):
    scenes: list[Scene] = Field(max_length=300)


class FeatureScreenplayEdit(ScreenplayEdit):
    scenes: list[ScriptScene | FeatureScriptScene] = Field(min_length=1, max_length=300)

    def feature_limits(self) -> bool:
        return True


class ProjectUpdate(RevisionRequest):
    save_mode: Literal["checkpoint", "autosave"] = "checkpoint"
    edit_session_id: SceneId | None = None
    save_id: SceneId | None = None
    restore_draft_id: str | None = Field(default=None, max_length=100)
    response_language: ResponseLanguage = "auto"
    title: str = Field(min_length=1, max_length=200)
    idea: str = Field(max_length=5000)
    constraints: list[ShortText] = Field(max_length=20)
    answers: list[ShortText] = Field(max_length=MAX_CHOICES)
    draft: StoryDraft | None
    screenplay: ScreenplayEdit | FeatureScreenplayEdit | None = Field(default=None, union_mode="left_to_right")
    screenplay_proposal_id: SceneId | None = None
    screenplay_proposal_previews: dict[SceneId, ScriptScene] = Field(default_factory=dict, max_length=100)
    scene_outline: SceneOutlineEdit | FeatureOutlineEdit | None = Field(default=None, union_mode="left_to_right")
    scene_proposal_id: SceneId | None = None
    staging_use: StagingUse | None = None
    staging_idea_edits: dict[SceneId, SceneText] = Field(default_factory=dict, max_length=100)
    scene_proposal_previews: dict[SceneId, Annotated[list[Scene], Field(max_length=60)]] = Field(default_factory=dict, max_length=100)

    @field_validator("constraints")
    @classmethod
    def validate_duration(cls, values):
        if any(EXPLICIT.match(line) for line in values) and not film_duration("", values):
            raise ValueError("Thời lượng mục tiêu cần thống nhất trong khoảng 120–420 giây.")
        return values


class AuthorAnswer(BaseModel):
    question: str
    answer: str
    input_index: int | None = None


class PendingQuestion(BaseModel):
    question: str
    input_index: int


class AuthorContext(BaseModel):
    idea: str
    constraints: list[str]
    clarifications: list[AuthorAnswer]
    pending_questions: list[PendingQuestion]

    def ai_context(self) -> dict[str, object]:
        return {
            "idea": self.idea,
            "constraints": self.constraints,
            "clarifications": [item.model_dump(exclude={"input_index"}) for item in self.clarifications],
        }

    def unanswered_questions(self) -> list[str]:
        answered = {item.question for item in self.clarifications if item.answer.strip()}
        return [item.question for item in self.pending_questions if item.question not in answered]


def author_context(
    idea: str, constraints: list[str], choices: Iterable[tuple[str, str]],
    questions: list[str], answers: list[str],
) -> AuthorContext:
    indices = {question: i for i, question in enumerate(questions)}
    return AuthorContext(
        idea=idea, constraints=constraints,
        clarifications=[AuthorAnswer(question=q, answer=a, input_index=indices.get(q)) for q, a in choices],
        pending_questions=[PendingQuestion(question=q, input_index=i)
                           for i, q in enumerate(questions) if i >= len(answers) or not answers[i].strip()],
    )


class ReviewedContent(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    response_language: ResponseLanguage = "auto"
    idea: str
    constraints: list[str]
    questions: list[str]
    answers: list[str]
    clarifications: dict[str, str]
    draft: StoryDraft


class FeedbackSource(BaseModel):
    project_id: str
    artifact_id: str
    revision: int = Field(ge=0)
    content_key: str
    context: AuthorContext
    draft: StoryDraft

    def matches(self, feedback: EvaluationResponse | None) -> bool:
        if feedback is None or self.artifact_id != feedback.artifact_id:
            return False
        if feedback.revision_notes is not None:
            from app.application.revision_review import review_context

            context = review_context(self.draft.model_dump(), None, self.context.model_dump(), False)
            cards = {item["id"]: item["text"] for item in context["cards"]}
            decisions = {item["id"]: item for item in context["decisions"]}
            for note in feedback.revision_notes:
                decision = decisions.get(note.decision_id)
                if (note.artifact_id != self.artifact_id or decision is None
                        or note.decision_quote != decision["text"]
                        or note.decision_question != decision.get("question")
                        or len({target.target_id for target in note.targets}) != len(note.targets)
                        or any(cards.get(target.target_id) != target.quote for target in note.targets)):
                    return False
        try:
            snapshot = ReviewedContent.model_validate_json(self.content_key)
        except ValidationError:
            return False
        expected = author_context(snapshot.idea, snapshot.constraints,
                                  snapshot.clarifications.items(), snapshot.questions, snapshot.answers)
        return (self.draft == snapshot.draft
                and len({item.question for item in self.context.clarifications}) == len(self.context.clarifications)
                and self.context.idea == expected.idea
                and self.context.constraints == expected.constraints
                and self.context.pending_questions == expected.pending_questions
                and {item.question: item for item in self.context.clarifications}
                == {item.question: item for item in expected.clarifications})


def parse_feedback_source(value: object) -> FeedbackSource | None:
    try:
        return FeedbackSource.model_validate(value) if value is not None else None
    except ValidationError:
        return None


class ClarificationVersion(BaseModel):
    response_language: ResponseLanguage = "auto"
    id: str
    created_at: str
    idea: str
    constraints: list[str]
    questions: list[str] = Field(default_factory=list)
    answers: list[str]
    clarifications: dict[str, str] = Field(default_factory=dict)


class DraftVersion(ClarificationVersion):
    workflow_trace_id: str | None = Field(default=None, pattern="^[0-9a-f]{32}$", exclude_if=lambda v: v is None)
    draft: StoryDraft
    draft_provenance: dict[str, TextProvenance] = Field(default_factory=dict)
    feedback: EvaluationResponse | None = None
    feedback_source: FeedbackSource | None = None

    _parse_source = field_validator("feedback_source", mode="before")(parse_feedback_source)

    @model_validator(mode="after")
    def check_source(self) -> "DraftVersion":
        source = self.feedback_source
        if source and (not source.matches(self.feedback) or source.draft != self.draft
                       or source.context.idea != self.idea or source.context.constraints != self.constraints
                       or {item.question: item.answer for item in source.context.clarifications}
                       != self.clarifications):
            self.feedback_source = None
        return self


class PlanGeneration(BaseModel):
    evidence_warning: EvidenceWarning = None
    target_language: WritingLanguage | None = Field(default=None, exclude_if=lambda v: v is None)
    id: str
    created_at: str
    source_revision: int = Field(ge=0)
    source_content: str
    context: AuthorContext
    draft: StoryDraft
    critic_status: Literal["pending", "failed", "reviewed"] = "pending"
    critic_error_code: CriticCode | None = Field(default=None, exclude_if=lambda v: v is None)
    applied_revision: int | None = Field(default=None, ge=0)
    feedback: EvaluationResponse | None = None
    feedback_source: FeedbackSource | None = None

    _parse_source = field_validator("feedback_source", mode="before")(parse_feedback_source)

    @model_validator(mode="after")
    def check_source(self) -> "PlanGeneration":
        if self.critic_error_code is not None and self.critic_status != "failed":
            raise ValueError("Only a failed critic can have a diagnostic code.")
        source = self.feedback_source
        if source and (not source.matches(self.feedback) or source.draft != self.draft
                       or source.context != self.context):
            self.feedback_source = None
        return self


class ScenePlanSource(BaseModel):
    # Server-owned. Older imports do not acquire long-form limits on reload.
    import_schema_version: Literal[2] | None = Field(default=None, exclude_if=lambda v: v is None)

    import_version_id: SceneId | None = Field(default=None, exclude_if=lambda v: v is None)
    workflow_trace_id: str | None = Field(default=None, pattern="^[0-9a-f]{32}$", exclude_if=lambda v: v is None)
    id: str
    project_revision: int
    version_id: str
    draft: StoryDraft
    context: AuthorContext
    response_language: ResponseLanguage
    draft_provenance: dict[str, TextProvenance] = Field(default_factory=dict)

    @model_serializer(mode="wrap")
    def serialize(self, handler):
        data = handler(self)
        if not self.draft_provenance:
            data.pop("draft_provenance", None)
        return data


class SceneOutline(SceneOutlineEdit):
    scenes: list[Scene] = Field(max_length=300)

    @model_validator(mode="after")
    def check_snapshot_capacity(self):
        if self.source.import_schema_version == 2:
            if not self.source.import_version_id:
                raise ValueError("Missing feature import version.")
        elif len(self.scenes) > 60:
            raise ValueError("Long outlines require a feature import.")
        return self

    scene_budgets: dict[SceneId, Annotated[int, Field(strict=True, gt=0, le=420)]] = Field(
        default_factory=dict, exclude_if=lambda budgets: not budgets)
    source: ScenePlanSource
    provenance: dict[str, TextProvenance] = Field(default_factory=dict)

    @model_serializer(mode="wrap")
    def serialize(self, handler):
        data = handler(self)
        if not self.provenance:
            data.pop("provenance", None)
        return data


class Screenplay(ScreenplayEdit):
    # Keep ordinary scenes first to preserve equality with existing ScriptScene snapshots.
    scenes: list[ScriptScene | FeatureScriptScene] = Field(min_length=1, max_length=300)

    def feature_limits(self) -> bool:
        return self.source_outline.source.import_schema_version == 2

    writing_language: WritingLanguage | None = Field(default=None, exclude_if=lambda v: v is None)
    source_revision: int
    source_outline: SceneOutline
    provenance: dict[str, TextProvenance] = Field(default_factory=dict)

    @model_serializer(mode="wrap")
    def serialize(self, handler):
        data = handler(self)
        if not self.provenance:
            data.pop("provenance", None)
        return data


def screenplay_content(script: Screenplay) -> dict:
    data = script.model_dump(exclude={"version", "source_revision", "writing_language"})
    data["source_outline"].pop("version", None)
    return data


class ScreenplayImageSource(BaseModel):
    source_revision: int = Field(ge=0)
    source_screenplay: Screenplay
    target_scene_id: SceneId

    @model_validator(mode="after")
    def validate_target_scene(self) -> "ScreenplayImageSource":
        scene = next(
            (scene for scene in self.source_screenplay.scenes if scene.id == self.target_scene_id),
            None,
        )
        if scene is None:
            raise ValueError("Không tìm thấy cảnh trong kịch bản đã lưu.")
        outline = self.source_screenplay.source_outline
        if not any(original.id == scene.source_scene_id for original in outline.scenes):
            raise ValueError("Thiếu cảnh gốc trong dàn cảnh của kịch bản đã lưu.")
        if not any(block.kind == "action" and block.text.strip() for block in scene.blocks):
            raise ValueError("Cần lưu hành động của cảnh trước khi tạo ảnh.")
        return self


class ScreenplayProposal(BaseModel):
    evidence_warning: EvidenceWarning = None
    error_params: IntentLocation | None = Field(default=None, exclude_if=lambda v: v is None)
    target_language: WritingLanguage | None = Field(default=None, exclude_if=lambda v: v is None)
    scope: Literal["scene", "blocks"] = "scene"
    dialogue_only: bool = False
    block_ids: list[SceneId] = Field(default_factory=list)
    review_id: SceneId | None = None
    note_id: SceneId | None = None
    applied_scene: ScriptScene | None = None
    undone_revision: int | None = None
    id: SceneId
    created_at: str
    source_revision: int
    source_content: str
    source_screenplay: Screenplay
    source_outline: SceneOutline | None
    target_scene_id: SceneId
    instructions: str = ""
    status: Literal["pending", "ready", "failed", "applied", "discarded"] = "pending"
    scene: ScriptScene | None = None
    preview_scene: ScriptScene | None = None
    provider: str | None = None
    model: str | None = None
    parameters: dict[str, object] = Field(default_factory=dict)
    prompt_version: str
    error: str | None = None
    applied_revision: int | None = None


class ScreenplayReview(BaseModel):
    target_language: WritingLanguage | None = Field(default=None, exclude_if=lambda v: v is None)
    id: SceneId
    created_at: str
    source_revision: int
    source_content: str
    source_screenplay: Screenplay
    source_outline: SceneOutline | None
    target_scene_id: SceneId
    instructions: str = ""
    status: Literal["pending", "ready", "failed", "discarded"] = "pending"
    sources: list[ReviewSource] = Field(default_factory=list)
    notes: list[SavedReviewNote] = Field(default_factory=list)
    question: str = ""
    provider: str | None = None
    model: str | None = None
    parameters: dict[str, object] = Field(default_factory=dict)
    prompt_version: str
    error: str | None = None


class ScreenplayVersion(BaseModel):
    id: SceneId
    created_at: str
    screenplay: Screenplay


class ScreenplaySelection(BaseModel):
    document_language: WritingLanguage | None = Field(default=None, exclude_if=lambda v: v is None)
    id: SceneId
    created_at: str
    source_revision: int = Field(ge=0)
    source_version_id: Literal["current"] | SceneId
    screenplay: Screenplay
    screenplay_sketch_ids: dict[SceneId, SceneId] = Field(default_factory=dict)


class SceneOutlineVersion(BaseModel):
    id: str
    created_at: str
    outline: SceneOutline


class SceneProposal(BaseModel):
    evidence_warning: EvidenceWarning = None
    error_params: IntentLocation | None = Field(default=None, exclude_if=lambda v: v is None)
    target_language: WritingLanguage | None = Field(default=None, exclude_if=lambda v: v is None)
    id: str
    created_at: str
    source_revision: int
    source_content: str
    source_outline: SceneOutline
    mode: Literal["list", "append", "develop", "staging"]
    target_scene_id: str | None = None
    instructions: str = ""
    status: Literal["pending", "ready", "failed", "applied", "discarded"] = "pending"
    scenes: list[Scene] = Field(default_factory=list)
    transitions: dict[str, str] = Field(default_factory=dict)
    staging_ideas: list[StagingIdea] = Field(default_factory=list)
    staging_sources: list[StagingSource] = Field(default_factory=list)
    staging_question: str = ""
    preview_scenes: list[Scene] | None = None
    provider: str | None = None
    model: str | None = None
    parameters: dict[str, object] = Field(default_factory=dict)
    prompt_version: str = "scene-suggestions-v1"
    error: str | None = None
    applied_revision: int | None = None


SketchDiagnostic = Literal["runtime_unavailable", "timeout", "generation_failed"]


class SketchAttempt(BaseModel):
    id: SceneId
    created_at: str
    instructions: str = ""
    prompt: str
    prompt_version: str = "scene-sketch-v1"
    provider: str = "mflux"
    model: str = "filipstrand/Z-Image-Turbo-mflux-4bit"
    parameters: dict[str, object] = Field(default_factory=dict)
    status: Literal["pending", "ready", "failed", "discarded"] = "pending"
    asset_id: SceneId | None = None
    error: str | None = None
    diagnostic: SketchDiagnostic | None = None
    duration_seconds: float | None = None

    @field_validator("diagnostic", mode="before")
    @classmethod
    def normalize_legacy_diagnostic(cls, value: object) -> object:
        if value is None or value in ("runtime_unavailable", "timeout", "generation_failed"):
            return value
        return "generation_failed"


class SceneSketch(SketchAttempt):
    scene_id: SceneId
    source_revision: int
    source_content: str
    source_outline: SceneOutline


class ScreenplaySketch(SketchAttempt):
    source: ScreenplayImageSource


class WritingTargets(BaseModel):
    project: WritingLanguage | None
    outline: WritingLanguage | None
    screenplay: WritingLanguage | None


class ProjectResponse(BaseModel):
    import_version_id: SceneId | None = Field(default=None, exclude_if=lambda v: v is None)
    workflow_trace_id: str | None = Field(default=None, pattern="^[0-9a-f]{32}$", exclude_if=lambda v: v is None)
    last_save_id: SceneId | None = None
    last_save_revision: int | None = None
    last_save_fingerprint: str | None = None
    edit_sessions: dict[str, str] = Field(default_factory=dict)
    draft_provenance: dict[str, TextProvenance] = Field(default_factory=dict)
    response_language: ResponseLanguage = "auto"
    id: str
    revision: int = 0
    updated_at: str
    title: str = "Dự án chưa đặt tên"
    idea: str = ""
    constraints: list[str] = Field(default_factory=list)
    analysis: AnalysisResponse | None = None
    answers: list[str] = Field(default_factory=list)
    clarifications: dict[str, str] = Field(default_factory=dict)
    draft: StoryDraft | None = None
    feedback: EvaluationResponse | None = None
    feedback_source: FeedbackSource | None = None
    reviewed_content: str | None = None
    versions: list[DraftVersion] = Field(default_factory=list)
    clarification_history: list[ClarificationVersion] = Field(default_factory=list)
    plan_generations: list[PlanGeneration] = Field(default_factory=list)
    scene_outline: SceneOutline | None = None
    screenplay: Screenplay | None = None
    # Screenplay IDs survive edits and restore. Keep old projects and frozen snapshots unchanged.
    manual_warning_screenplay_ids: list[SceneId] = Field(default_factory=list, exclude_if=lambda ids: not ids)
    screenplay_versions: list[ScreenplayVersion] = Field(default_factory=list)
    screenplay_selections: list[ScreenplaySelection] = Field(default_factory=list)
    screenplay_proposals: list[ScreenplayProposal] = Field(default_factory=list)
    screenplay_reviews: list[ScreenplayReview] = Field(default_factory=list)
    scene_versions: list[SceneOutlineVersion] = Field(default_factory=list)
    scene_proposals: list[SceneProposal] = Field(default_factory=list)
    staging_proposals: list[SceneProposal] = Field(default_factory=list)
    scene_sketches: list[SceneSketch] = Field(default_factory=list)
    selected_scene_sketches: dict[SceneId, SceneId] = Field(default_factory=dict)
    screenplay_sketches: list[ScreenplaySketch] = Field(default_factory=list)
    selected_screenplay_sketches: dict[SceneId, SceneId] = Field(default_factory=dict)

    @model_validator(mode="after")
    def feature_source_ids(self):
        snapshots = [
            self.scene_outline,
            self.screenplay.source_outline if self.screenplay else None,
            *(v.outline for v in self.scene_versions),
            *(v.screenplay.source_outline for v in self.screenplay_versions),
            *(v.screenplay.source_outline for v in self.screenplay_selections),
        ]
        for outline in snapshots:
            if outline and outline.source.import_schema_version == 2:
                if outline.source.import_version_id != self.import_version_id:
                    raise ValueError("Invalid feature import reference.")
        return self

    @computed_field
    @property
    def writing_targets(self) -> WritingTargets:
        """Preview the next command without mutating historical language choices."""
        def preview(idea: str) -> WritingLanguage | None:
            if not idea.strip():
                return None
            try:
                return resolve_writing_target(idea, self.response_language)
            except LanguageSelectionRequired:
                return None

        return WritingTargets(
            project=preview(self.idea),
            outline=preview(self.scene_outline.source.context.idea) if self.scene_outline else None,
            screenplay=preview(self.screenplay.source_outline.source.context.idea) if self.screenplay else None,
        )

    @computed_field
    @property
    def screenplay_handoff(self) -> ScreenplaySelection | None:
        return self.screenplay_selections[-1] if self.screenplay_selections else None

    @computed_field
    @property
    def current_screenplay_review_ids(self) -> list[str]:
        if not self.screenplay:
            return []
        target = self.writing_targets.screenplay
        return [r.id for r in self.screenplay_reviews if r.status == "ready"
                and r.target_language in (None, target)
                and screenplay_content(r.source_screenplay) == screenplay_content(self.screenplay)
                and (r.source_outline.model_dump(exclude={"version"}) if r.source_outline else None)
                == (self.scene_outline.model_dump(exclude={"version"}) if self.scene_outline else None)
                and r.source_content == self.content_key()]

    @computed_field
    @property
    def applicable_screenplay_proposal_ids(self) -> list[str]:
        if not self.screenplay:
            return []
        target = self.writing_targets.screenplay
        return [p.id for p in self.screenplay_proposals if p.status == "ready"
                and (not p.parameters.get("qwen_writing_rules") or (
                    p.source_screenplay == self.screenplay and p.source_outline == self.scene_outline))
                and p.target_language in (None, target)
                and screenplay_content(p.source_screenplay) == screenplay_content(self.screenplay)
                and (p.source_outline.model_dump(exclude={"version"}) if p.source_outline else None)
                == (self.scene_outline.model_dump(exclude={"version"}) if self.scene_outline else None)
                and p.source_content == self.content_key()]

    @computed_field
    @property
    def screenplay_source_is_current(self) -> bool:
        if not self.screenplay or not self.scene_outline:
            return False
        source, current = self.screenplay.source_outline, self.scene_outline
        # Version/revision metadata can change without changing source content.
        return (source.id == current.id and source.scenes == current.scenes and source.provenance == current.provenance
                and source.scene_budgets == current.scene_budgets
                and source.source == current.source and self.scene_source_is_current)

    @computed_field
    @property
    def applicable_sketch_ids(self) -> list[str]:
        return [s.id for s in self.scene_sketches if s.status == "ready"
                and s.source_outline == self.scene_outline and s.source_content == self.content_key()]

    @computed_field
    @property
    def applicable_screenplay_sketch_ids(self) -> list[str]:
        from app.application.screenplay_image_source import screenplay_image_source_matches

        return [s.id for s in self.screenplay_sketches if s.status == "ready" and s.asset_id
                and screenplay_image_source_matches(s.source, self.screenplay)]

    @computed_field
    @property
    def applicable_scene_proposal_ids(self) -> list[str]:
        target = self.writing_targets.outline
        return [p.id for p in [*self.scene_proposals, *self.staging_proposals] if p.status == "ready"
                and p.target_language in (None, target)
                and p.source_outline == self.scene_outline and p.source_content == self.content_key()]

    @computed_field
    @property
    def scene_target_changed(self) -> bool:
        return bool(self.scene_outline and target_for(self) != target_for(self.scene_outline.source.context))

    @computed_field
    @property
    def scene_source_is_current(self) -> bool:
        source = self.scene_outline.source if self.scene_outline else None
        return bool(source and source.draft == self.draft
                    and source.context == self.author_context
                    and source.response_language == self.response_language)

    @computed_field
    @property
    def scene_handoff(self) -> dict[str, object] | None:
        outline = self.scene_outline
        if not outline or not outline.scenes or any(
            not scene.title.strip() or not scene.action.strip() for scene in outline.scenes
        ):
            return None
        return {"outline_id": outline.id, "version": outline.version,
                "project_revision": self.revision, "source_id": outline.source.id,
                "scenes": [scene.model_dump() for scene in outline.scenes]}

    _parse_source = field_validator("feedback_source", mode="before")(parse_feedback_source)

    @model_validator(mode="after")
    def check_sources(self) -> "ProjectResponse":
        source = self.feedback_source
        if source and (not source.matches(self.feedback) or source.project_id != self.id
                       or source.content_key != self.reviewed_content or source.revision > self.revision):
            self.feedback_source = None
        for version in self.versions:
            if version.feedback_source and (version.feedback_source.project_id != self.id
                                            or version.feedback_source.revision > self.revision):
                version.feedback_source = None
        for generation in self.plan_generations:
            source = generation.feedback_source
            if source and (source.project_id != self.id or source.revision > self.revision):
                generation.feedback_source = None
        return self

    @computed_field
    @property
    def applicable_plan_ids(self) -> list[str]:
        target = self.writing_targets.project
        return [item.id for item in self.plan_generations
                if item.applied_revision is None and item.source_revision <= self.revision
                and item.target_language in (None, target)
                and (item.feedback is None or item.feedback.target_language in (None, target))
                and item.source_content == self.content_key() and item.context == self.author_context]

    def creator_answers(self, answers: list[str] | None = None) -> tuple[tuple[str, str], ...]:
        questions = self.analysis.missing_information if self.analysis else []
        current = dict(zip(questions, self.answers if answers is None else answers))
        combined = {**self.clarifications, **current}
        return tuple((question, answer) for question, answer in combined.items() if answer.strip())

    @computed_field
    @property
    def author_context(self) -> AuthorContext:
        questions = self.analysis.missing_information if self.analysis else []
        return author_context(self.idea, self.constraints, self.creator_answers(), questions, self.answers)

    def content_key(self) -> str:
        return json.dumps(
            {
                "idea": self.idea,
                # Auto was implicit in older saved projects and frozen demo recordings.
                **({"response_language": self.response_language}
                   if self.response_language != "auto" else {}),
                "constraints": self.constraints,
                "answers": self.answers,
                "questions": self.analysis.missing_information if self.analysis else [],
                "clarifications": dict(self.creator_answers()),
                "draft": self.draft.model_dump() if self.draft else None,
            },
            ensure_ascii=False,
            sort_keys=True,
        )

    @computed_field
    @property
    def feedback_is_current(self) -> bool:
        return (self.feedback is not None and self.reviewed_content == self.content_key()
                and self.feedback.target_language in (None, self.writing_targets.project))


class ProjectSummary(BaseModel):
    id: str
    title: str
    updated_at: str
