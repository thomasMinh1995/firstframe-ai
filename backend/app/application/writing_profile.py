"""One immutable selection for a local Qwen writing command. V1 has no extra key."""

import hashlib
import json
import os
from dataclasses import dataclass

from app.runtime import profile, stage_models

# PR18 variants remain reproducible in the offline probe harness.
CANDIDATES = {"qwen2.5:3b": "full", "qwen2.5:7b": "full-guided-scene"}
GUIDE = ("Preserve each actor, object, quantity and action in order. Keep choices unresolved. "
         "Retain names, terms, literal quotations and silence. Do not add another ending.")
DIGESTS = {
    "qwen2.5:3b": "357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b",
    "qwen2.5:7b": "845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e",
}


@dataclass(frozen=True)
class WritingProfile:
    model: str
    digest: str
    variant: str | None
    schema_hash: str
    policy_hash: str
    version: str = "v2"
    contract_version: str = "v2"
    prompt_version: str = "v2"
    rules_version: int = 12
    candidate: str | None = None


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def for_command(provider, *, bilingual, draft_config=None):
    """Reuse a validated draft snapshot. Manual calls may already be traced or recorded."""
    if draft_config is not None:
        saved = draft_config.get("qwen_writing")
        return WritingProfile(**saved) if saved else None
    if not bilingual or os.getenv("FIRSTFRAME_QWEN_WRITING_V2") != "true":
        return None
    from app.application.dataset import RecordingProvider
    from app.application.workflow_tracing import TracedStoryProvider

    while isinstance(provider, (RecordingProvider, TracedStoryProvider)):
        provider = provider.provider
    return select([provider], bilingual=bilingual)


def select(providers, *, bilingual: bool) -> WritingProfile | None:
    if not bilingual or os.getenv("FIRSTFRAME_QWEN_WRITING_V2") != "true":
        return None
    # The digest-gated V2 recipe assumes one model for the entire project.
    if profile() != "local" or not providers or stage_models():
        return None
    model = providers[0].metadata.model
    if model not in DIGESTS or not all(
        p.metadata.provider == "ollama"
        and p.metadata.model == model
        and getattr(p, "local_ollama", False) is True
        for p in providers
    ):
        return None
    # All roles share the same fixed loopback endpoint. Never generate to probe it.
    digest = providers[0].local_model_digest()
    if digest != DIGESTS[model]:
        return None

    from app.application import (
        generated_language,
        intent_outline,
        moment_plan,
        revision_review,
        scene_suggestions,
        screenplay_composition,
        screenplay_review,
        screenplay_writing,
        single_dialogue,
        story_evidence_checks,
        workflow,
    )

    schemas = (
        workflow._ReasoningOutput,
        workflow._PlanningOutput,
        moment_plan.MomentPlan,
        workflow._EvaluationOutput,
        workflow._RevisionReviewOutput,
        workflow._CheckedRevisionReviewOutput,
        workflow._GroundedRevisionReviewOutput,
        workflow._TargetedRevisionReviewOutput,
        story_evidence_checks.Beat,
        scene_suggestions.SceneSuggestionResult,
        screenplay_composition.SceneComposition,
        screenplay_writing.SceneWritingResult,
        screenplay_writing.BlockRevisionResult,
        single_dialogue.SpokenText,
        screenplay_review.BlockCraftReview,
    )
    # The existing draft fingerprint already includes the on-disk prompt pack.
    candidate = CANDIDATES.get(model)
    policy = {
        "candidate": [candidate, GUIDE],
        "language": [[sorted(group) for group in generated_language.FUNCTIONS], generated_language.TERM.pattern],
        "moment": [moment_plan.GUIDE, moment_plan.EXCLUDE, moment_plan.PLACE, moment_plan.SINGLE],
        "empty_advice": revision_review.NO_EDIT,
        "beats": [story_evidence_checks.GUIDE, story_evidence_checks.LAST.pattern, story_evidence_checks.CUT_AFTER.pattern],
        "critic": [
            workflow.card_review_guidance(english=en, trial=True, gemini=False)
            for en in (False, True)
        ],
        "outline": [scene_suggestions.PROMPT_VERSION, intent_outline.COMPACT],
        "line": [single_dialogue.CONTRACT, single_dialogue.GUIDE, single_dialogue.SHORTER.pattern,
                 single_dialogue.NEGATED.pattern, single_dialogue.LOCK.pattern, single_dialogue.FIXED.pattern,
                 single_dialogue.LABEL.pattern, single_dialogue.DIRECTION.pattern],
        "write": [screenplay_writing.PROMPT_VERSION, screenplay_composition.SPEECH_HINTS,
                  screenplay_composition.NEED_DIALOGUE.pattern],
        "review": [screenplay_review.PROMPT_VERSION, screenplay_review.VERSION],
    }
    return WritingProfile(
        model=model,
        digest=digest,
        candidate=candidate,
        variant="ollama-qwen2.5-3b" if model == "qwen2.5:3b" else None,
        schema_hash=fingerprint([schema.model_json_schema() for schema in schemas]),
        policy_hash=fingerprint(policy),
    )
