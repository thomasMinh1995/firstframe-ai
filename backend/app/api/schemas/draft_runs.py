"""Server-owned progress for checkpointed draft runs."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.application.intent_validation import EvidenceWarning, IntentLocation
from app.application.language import WritingLanguage
from app.core.artifacts import PendingTurnReason

ItemStatus = Literal[
    "pending", "running", "needs_input", "completed", "warning", "failed",
    "interrupted", "cancelled", "skipped", "unknown",
]
ItemKind = Literal[
    "analysis", "intent", "plan", "plan_review", "outline", "write",
    "review", "review_scene", "draft",
]


class ArtifactRef(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: ItemKind
    id: str | None = None
    candidate_revision: int = Field(ge=0)


class WorkflowItem(BaseModel):
    evidence_warning: EvidenceWarning = None
    model_config = ConfigDict(extra="forbid")
    id: str
    kind: ItemKind
    scene_id: str | None = None
    status: ItemStatus = "pending"
    started_at: str | None = None
    finished_at: str | None = None
    result: ArtifactRef | None = None
    error_code: Literal[
        "generated_language_mismatch", "provider_error", "unknown_result", "restart", "review_unavailable",
        "cancelled", "candidate_incomplete", "not_run", "outline_rejected", "unsafe_suggestion", "author_intent_conflict",
    ] | None = None
    children: list["WorkflowItem"] = Field(default_factory=list, max_length=6)


class PendingSceneResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    project_id: str
    run_id: str
    candidate_revision: int = Field(ge=0)
    step: Literal["outline", "write"]
    number: int = Field(ge=1)
    block: int | None
    action_numbers: list[int]
    reason: str
    requirement: str
    verdict: Literal["UNCERTAIN", "FAIL", "PASS"]
    actions: list[str]
    stale: bool
    enabled: bool


class OutlineSpeakerIssue(BaseModel):
    scene: int = Field(ge=1, le=6, strict=True)
    code: Literal["speaker_cast", "speaker_cue", "speaker_length"]
    reason: Literal["empty_cast", "empty_speaker", "cast_format", "not_listed"] | None = Field(
        default=None, exclude_if=lambda value: value is None)


class DraftRunResponse(BaseModel):
    auto_continue_at: str | None = Field(default=None, exclude_if=lambda v: v is None)
    # Whitelist public fields so future private run metadata cannot leak through GET.
    model_config = ConfigDict(extra="ignore")
    id: str
    project_id: str
    target_language: WritingLanguage | None = Field(default=None, exclude_if=lambda v: v is None)
    source_revision: int = Field(ge=0)
    created_at: str | None = None
    updated_at: str | None = None
    revision_instructions: str = ""
    affected_scene_ids: list[str] = Field(default_factory=list)
    status: Literal["running", "needs_input", "ready", "partial", "failed", "interrupted", "cancelled"]
    step: str
    sending: bool
    cancel_requested: bool
    candidate_revision: int = Field(ge=0)
    completed_scenes: int = Field(ge=0)
    total_scenes: int = Field(ge=0)
    error: str | None
    review_error: str | None
    review_error_code: Literal["invalid_anchor", "incomplete", "generated_language_mismatch"] | None = None
    error_code: Literal[
        "rate_limited", "unavailable", "outline_rejected", "source_conflict", "generation_failed",
        "generated_language_mismatch", "author_intent_conflict",
    ] | None = None
    pending_turn_reason: PendingTurnReason | None = Field(default=None, exclude_if=lambda v: v is None)
    outline_speaker_issue: OutlineSpeakerIssue | None = Field(default=None, exclude_if=lambda v: v is None)
    error_params: IntentLocation | None = Field(default=None, exclude_if=lambda v: v is None)
    adopted_revision: int | None
    progress_version: Literal[0, 1]
    progress_revision: int = Field(ge=0)
    workflow_items: list[WorkflowItem]
    can_continue: bool
    provider_rejection: Literal["unavailable", "rate_limited"] | None = None
    continue_block_reason: Literal[
        "outline_uncertain", "outline_review_invalid",
        "adopted", "cancelled", "not_resumable", "provider_unavailable", "generated_language_mismatch",
        "configuration_changed", "unknown_result", "candidate_edited", "call_limit", "outline_rejected", "pending_turn",
        "author_intent_conflict", "repair_unchanged", "repair_rejected", "repair_refused", "pending_scene", "pending_discarded",
    ] | None
    continue_block_message: str | None
