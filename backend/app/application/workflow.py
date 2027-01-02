from __future__ import annotations

import json
import re
import unicodedata
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Literal, TypeVar
from uuid import uuid4

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, create_model, model_validator
from pydantic.json_schema import SkipJsonSchema, WithJsonSchema

from app.application.stream_control import request_with_cancellation
from app.application.ai_provider import (
    MalformedProviderResponseError,
    StructuredProvider,
    StructuredRequest,
)
from app.application.bilingual_story import check_analysis, checked_title, has_vietnamese_source, source_texts
from app.application.bilingual_story import checked_plan_fields, explicit_title, target_code, writing_instructions
from app.application import intent_validation, moment_plan, story_evidence_checks, writing_profile
from app.application.generated_language import bilingual_ai_enabled, check_generated
from app.application.revision_review import INLINE_QUOTE
from app.application.dataset import recording_provider
from app.application.knowledge_loader import KnowledgeLoader
from app.application.language import ResponseLanguage, resolve_response_language
from app.application.ordered_story_review import (
    OrderedStoryReview,
    conflicting_cut_review,
    ordered_story_review_schema,
)
from app.application.progress import progress_step
from app.application.prompt_loader import PromptLoader
from app.application.revision_review import (
    CardReview,
    DecisionCheck,
    GroundedDecisionCheck,
    address_evidence_card_ids,
    checked_observation,
    compact_review_prompt,
    derive_empty_advice,
    feedback_messages,
    review_card_ids,
    review_context,
    revision_notes,
    validate_decision_checks,
    validate_feedback_for_publication,
    validate_scene_count_basis,
    render_gemini_references,
    resolve_secondary_quotes,
)
from app.application.workflow_tracing import TracedStoryProvider
from app.core.artifacts import (
    PendingTurnReason,
    ArtifactKind,
    ArtifactMetadata,
    Constraint,
    EvaluationArtifact,
    EvaluationFinding,
    IdeaArtifact,
    PlanningArtifact,
    PlanSection,
    ReasoningArtifact,
    ReasoningNote,
    StoryPlanArtifact,
)
from app.core.domains import (
    DomainMetadata,
    DomainPlugin,
    DomainRegistry,
    DomainResource,
    DomainResourceCatalog,
)
from app.core.harness import EvaluationLayer, PlanningLayer, ReasoningLayer
from app.infrastructure.provider_factory import planner_provider as create_provider

DEFAULT_DOMAIN_ID = "short-film"
OutputT = TypeVar("OutputT", bound=BaseModel)


class _ReasoningNoteOutput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    label: str
    content: str


class _ReasoningOutput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    summary: str
    notes: list[_ReasoningNoteOutput] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list, max_length=3)
    ai_suggestions: list[str] = Field(default_factory=list, max_length=3)


class _PlanningOutput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    story_plan: _StructuredStoryPlanOutput


class EvaluationRubricScores(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    story_clarity: int = Field(ge=1, le=5)
    character: int = Field(ge=1, le=5)
    conflict: int = Field(ge=1, le=5)
    emotional_impact: int = Field(ge=1, le=5)
    ending: int = Field(ge=1, le=5)
    production_feasibility: int = Field(ge=1, le=5)


class _EvaluationOutput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    passed: bool
    rubric_scores: EvaluationRubricScores
    strengths: list[str]
    weaknesses: list[str]
    suggestions: list[str]


class _RevisionReviewOutput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    reviews: list[CardReview] = Field(min_length=1, max_length=3)
    passed: bool
    rubric_scores: EvaluationRubricScores | None = None


class _CheckedRevisionReviewOutput(_RevisionReviewOutput):
    decision_checks: list[DecisionCheck]


class _GroundedRevisionReviewOutput(_CheckedRevisionReviewOutput):
    decision_checks: list[GroundedDecisionCheck]


class _TargetedRevisionReviewOutput(_GroundedRevisionReviewOutput):
    """Schema title records the stricter quote contract without changing response fields."""
    model_config = ConfigDict(title="_TargetedRevisionReviewOutput")


class _ReferencedRevisionReviewOutput(_TargetedRevisionReviewOutput):
    model_config = ConfigDict(title="_ReferencedRevisionReviewOutput")

    @model_validator(mode="before")
    @classmethod
    def bind_sources(cls, data):
        """Expand the single choice on the wire into the existing checked receipt."""
        if not isinstance(data, dict) or not isinstance(data.get("decision_checks"), list):
            return data
        rows = data["decision_checks"]
        notes = data.get("reviews")
        if not any(isinstance(row, dict) and "supporting_card_ids" in row for row in rows):
            if isinstance(notes, list) and any(isinstance(n, dict) and "related_source" in n for n in notes):
                raise ValueError("A related source requires supporting cards.")
            return data  # Existing receipts must pass the original independent checks.
        if (not isinstance(notes, list) or len(notes) != 1 or not isinstance(notes[0], dict)
                or "card_id" in notes[0]):
            raise ValueError("Expected one review anchored by its decision.")
        checks, selected = [], None
        for row in rows:
            if not isinstance(row, dict) or "card_ids" in row or not isinstance(row.get("supporting_card_ids"), list):
                raise ValueError("Mixed citation formats.")
            ref = row.get("draft_quote")
            if ref is not None and not isinstance(ref, dict):
                raise ValueError("Expected a visible card reference.")
            anchor = ref.get("card_id") if ref else None
            ids = row["supporting_card_ids"]
            if row.get("decision_id") == notes[0].get("decision_id"):
                if selected is not None or not anchor:
                    raise ValueError("The reviewed decision needs one explicit source.")
                selected = (anchor, ids)
            if anchor is not None:
                ids = [anchor, *(key for key in ids if key != anchor)]
            checks.append({**row, "supporting_card_ids": ids})
        if selected is None:
            raise ValueError("The reviewed decision needs one explicit source.")
        main, support = selected
        note = {**notes[0], "card_id": main}
        if "related_source" in note:
            mode = note.pop("related_source")
            if "related_card_id" in note or mode not in ("none", "first_support"):
                raise ValueError("Invalid or mixed related source.")
            # Do not silently skip a repeated first ID and cite a different card.
            if mode == "first_support" and (not support or not support[0] or support[0] == main):
                raise ValueError("Expected a distinct first supporting card.")
            note["related_card_id"] = support[0] if mode == "first_support" else None
        return {**data, "reviews": [note], "decision_checks": checks}


@dataclass(frozen=True)
class RevisionEvaluation:
    passed: bool | None
    strengths: list[str]
    weaknesses: list[str]
    suggestions: list[str]
    clarifications: list[str] = field(default_factory=list)
    rubric_scores: EvaluationRubricScores | None = None


def _card_review_schema(context: dict, *, with_beats=False, card_source=False) -> type[_RevisionReviewOutput]:
    neighbors = list(dict.fromkeys(pair["related_card_id"] for pair in context["neighbor_checks"]))
    cards = review_card_ids(context)
    decisions = [item["id"] for item in context["decisions"]]
    related = Literal[tuple(cards)] if neighbors else Literal[tuple(cards)] | None
    card = Literal[tuple(cards)]
    # Gemini selects the anchor once, through the reviewed decision's draft_quote.
    anchor = SkipJsonSchema[card] if card_source else card
    citations = Field(validation_alias=AliasChoices("supporting_card_ids", "card_ids")) if card_source else ...
    related_field = ...
    if card_source:
        # The provider selects a role. The expanded receipt still validates real IDs.
        modes = ["first_support"] if neighbors else ["none", "first_support"]
        related = Annotated[related, WithJsonSchema({"type": "string", "enum": modes}, mode="validation")]
        related_field = Field(validation_alias=AliasChoices("related_source", "related_card_id"))
    card_review = create_model("FocusedCardReview", __base__=CardReview,
                               card_id=(anchor, ...),
                               decision_id=(Literal[tuple(decisions)], ...),
                               related_card_id=(related, related_field))
    details = {"beats": (list[story_evidence_checks.Beat], ...)} if with_beats else {}
    if card_source:
        # Ask Gemini for an explicit reference. Still parse existing text responses
        # through the exact-quote checks, without offering free text in the schema.
        source = create_model("DraftSource", __config__=ConfigDict(extra="forbid"),
                              card_id=(Literal[tuple(cards)], ...))
        details["draft_quote"] = (source | None | SkipJsonSchema[str], Field(
            description="Choose one visible card. Required for the reviewed decision. "
                        "Null only for uncertain or not_applicable when evidence is absent."))
    decision_check = create_model("ScopedDecisionCheck", __base__=GroundedDecisionCheck,
                                  decision_id=(Literal[tuple(decisions)], ...),
                                  card_ids=(list[card], citations), **details)
    base = _ReferencedRevisionReviewOutput if card_source else _TargetedRevisionReviewOutput
    return create_model("_RevisionReviewOutput", __base__=base,
                        reviews=(list[card_review], Field(min_length=1, max_length=1)),
                        decision_checks=(list[decision_check], Field(min_length=len(decisions), max_length=len(decisions))),
                        rubric_scores=(type(None), ...))


class WorkingTitle(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str


class Logline(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    text: str


class Characters(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    protagonist: str
    supporting_characters: list[str]
    antagonist_or_obstacle: str | None


class Conflict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    external: str
    internal: str | None
    stakes: str | None


class Beginning(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    setup: str
    key_event: str | None


class Middle(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    escalation: str
    turning_point: str | None


class Ending(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    resolution: str
    final_image: str | None


class Theme(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    statement: str


class VisualStyle(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    description: str | None
    visual_motifs: list[str]


class Tone(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    description: str


class ProductionNotes(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    notes: str
    locations: list[str]
    cast_size: str | None


class _StructuredStoryPlanOutput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    working_title: WorkingTitle
    logline: Logline
    characters: Characters
    conflict: Conflict
    beginning: Beginning
    middle: Middle
    ending: Ending
    theme: Theme
    visual_style: VisualStyle
    tone: Tone
    production_notes: ProductionNotes


_PlanningOutput.model_rebuild()


@dataclass(frozen=True)
class _LLMPlanningArtifact(PlanningArtifact):
    pending_turn_reason: PendingTurnReason | None = None
    evidence_warning: str | None = None
    title: str | None = None
    logline: str | None = None
    target_response_language: str = "English"
    creator_context: str = ""
    review_context: dict | None = None


@dataclass(frozen=True)
class StaticDomainPlugin:
    metadata: DomainMetadata
    resources: DomainResourceCatalog = field(default_factory=DomainResourceCatalog)

    @property
    def knowledge(self) -> tuple[DomainResource, ...]:
        return self.resources.knowledge

    @property
    def glossary(self) -> tuple[DomainResource, ...]:
        return self.resources.glossary

    @property
    def prompts(self) -> tuple[DomainResource, ...]:
        return self.resources.prompts

    @property
    def rubrics(self) -> tuple[DomainResource, ...]:
        return self.resources.rubrics

    @property
    def examples(self) -> tuple[DomainResource, ...]:
        return self.resources.examples


@dataclass(frozen=True)
class HarnessRun:
    analysis: ReasoningArtifact
    story_plan: StoryPlanArtifact
    evaluation: EvaluationArtifact


@dataclass(frozen=True)
class _LLMReasoningArtifact(ReasoningArtifact):
    evidence_warning: str | None = None
    creator_context: str = ""
    review_initial: bool = False
    ai_suggestions: tuple[str, ...] = ()
    leave_questions_open: bool = False


class LLMReasoningLayer(ReasoningLayer):
    def __init__(self, provider: StructuredProvider, prompt_loader: PromptLoader, *, verify_author=False) -> None:
        self._verify_author = verify_author
        self._provider = provider
        self._prompt_loader = prompt_loader

    def reason(self, idea: IdeaArtifact, domain: DomainPlugin) -> ReasoningArtifact:
        with progress_step("reasoning_context"):
            target_language = _target_response_language(idea)
            request = StructuredRequest(
                instructions=self._prompt_loader.writing_prompt("story_mentor", domain, target_language),
                input_text=_idea_input(idea),
                response_model=_ReasoningOutput,
                stage="reasoning",
            )
        result = request_with_cancellation(self._provider, request)
        with progress_step("reasoning_validation"):
            output = _expect_output(result.output, _ReasoningOutput)
            creator = _creator_input(idea.text, idea.constraints, idea.clarifications)
            warning = None
            if bilingual_ai_enabled():
                warning = check_analysis(output, target_language, source_texts(creator), v2=self._verify_author)
            if self._verify_author:
                warning = intent_validation.analysis_warning(creator, output) or warning
            return _LLMReasoningArtifact(
                evidence_warning=warning,
                metadata=_metadata(idea.metadata.domain_id, "reasoning"),
                source_idea_id=idea.metadata.artifact_id,
                creator_context=creator,
                notes=(
                    ReasoningNote(label="Original idea", content=idea.text),
                    ReasoningNote(label="Target response language", content=target_language),
                    ReasoningNote(label="Analysis summary", content=output.summary),
                    *(ReasoningNote(label=note.label, content=note.content) for note in output.notes),
                ),
                open_questions=tuple(output.missing_information[:3]),
                ai_suggestions=tuple(output.ai_suggestions),
            )


class LLMPlanningLayer(PlanningLayer):
    def __init__(
        self,
        provider: StructuredProvider,
        prompt_loader: PromptLoader,
        knowledge_loader: KnowledgeLoader,
        *,
        compact_context: bool = False,
        planner_override: bool = False,
        candidate=None,
        verify_author: bool = False,
    ) -> None:
        self._verify_author = verify_author
        self._provider = provider
        self._prompt_loader = prompt_loader
        self._knowledge_loader = knowledge_loader
        self._compact_context = compact_context
        self._planner_override = planner_override
        self._candidate = candidate

    def plan(self, reasoning: ReasoningArtifact, domain: DomainPlugin) -> PlanningArtifact:
        from app.application.author_sequence import PlanActionConflict, author_order, plan_order_problem
        from app.application.outline_cuts import authored_plan_sections, scene_requirements
        from app.application.story_turns import GUIDANCE, SHARED_WORK, story_sections_with_reason

        language = _find_note(reasoning, "Target response language")
        author = _vietnamese_author(reasoning)
        locked_sections = authored_plan_sections(author) if author else {}
        requirements = scene_requirements(author) if author else {}
        order = author_order(requirements)
        duration = _planning_duration(reasoning)
        short = self._verify_author and not self._candidate and moment_plan.choose(
            reasoning.creator_context, fixed=bool(duration or locked_sections or requirements),
            override=self._planner_override,
        )
        with progress_step("planning_context"):
            knowledge = None
            if not (short or self._compact_context):
                # Only craft guidance belongs here; worked stories supply competing facts.
                knowledge = {
                    "film_glossary": [
                        {key: entry[key] for key in ("term", "simple_definition", "why_it_matters")}
                        for entry in self._knowledge_loader.load("film_glossary", domain)["glossary"]
                    ],
                    "film_rules": [
                        {key: entry[key] for key in ("rule", "guidance")}
                        for entry in self._knowledge_loader.load("film_rules", domain)["rules"]
                    ],
                }
            input_text = _reasoning_input(reasoning, knowledge)
            if requirements:
                input_text += "\n\nAuthor scene requirements (JSON data):\n" + json.dumps({
                    "author_scene_requirements": requirements, "actions": [asdict(order)] if order else [],
                }, ensure_ascii=False)
            if locked_sections:
                input_text += ("\n\nThe following scene progression is already fixed by the author. Keep each event "
                               "in its assigned scene and use the time before each cut. Leave later responses open.\n"
                               + json.dumps(locked_sections, ensure_ascii=False))
            if author and (locked_sections or duration):
                input_text += GUIDANCE
            if duration:
                input_text += (
                    f"\n\nAuthor duration in seconds: {duration.minimum}–{duration.maximum}. "
                    f"Plan for {duration.target} seconds. Use the time before each cut for a visible "
                    "setup, a change in how characters respond, and a prepared ending. "
                    "In middle.turning_point, show what the other person notices and does differently as a "
                    "result. When the brief allows help, let the recipient take a small part in the work. "
                    "For a solo scene, let the obstacle change how the person proceeds. Keep the author's "
                    "order and stop. A suggestion must not close an unanswered question."
                )
        instructions = (writing_instructions(language, moment_plan.GUIDE[language]) if short else
                        self._prompt_loader.writing_prompt("story_planner", domain, language))
        if requirements:
            instructions += (
                "\nUse author_scene_requirements as source data. Preserve each actor, object, quantity, "
                "place and action order. An action follows the entry in its scene and precedes the event "
                "in after. A mention of a tool does not perform an action. Story sections can span scenes."
            )
        if self._candidate and not self._planner_override:
            instructions += "\n" + writing_profile.GUIDE
        if duration and locked_sections:
            instructions += SHARED_WORK
        result = request_with_cancellation(
            self._provider, StructuredRequest(
                instructions=instructions + (
                    "\nUnanswered questions are intentionally left open. Do not attribute proposed answers, "
                    "endings or messages to the creator. Your additions are proposals, not author constraints. "
                    "Quiet scenes, silence and open endings are valid." if getattr(reasoning, "leave_questions_open", False) else ""),
                input_text=input_text,
                response_model=moment_plan.MomentPlan if short else _PlanningOutput,
                stage="planning",
                prompt_name="moment_plan" if short else "story_planner",
                prompt_variant=self._prompt_loader.variant,
            )
        )
        pending_turn_reason = None
        with progress_step("planning_structure"):
            if short:
                moment = _expect_output(result.output, moment_plan.MomentPlan)
                logline, sections = moment.logline, moment.sections()
                sources = source_texts(reasoning.creator_context)
                title, warning = checked_plan_fields(moment.title, logline, [s.content for s in sections],
                    language, sources, locked=explicit_title(sources), v2=True)
                warning = intent_validation.moment_warning(reasoning.creator_context, logline, sections) or warning
            else:
                output = _expect_output(result.output, _PlanningOutput)
                story_plan = output.story_plan
                sections = tuple(_structured_plan_sections(story_plan, language))
                # Vietnamese cuts can inform an English request. Only assemble them verbatim in Vietnamese.
                if author and _is_vietnamese_language(language):
                    sections, pending_turn_reason = story_sections_with_reason(
                        sections, story_plan, author, locked_sections, duration)
                    if plan_order_problem(order, sections):
                        raise PlanActionConflict("Đề cương AI không giữ đúng thứ tự hành động đã chốt ở cảnh 2.")
                title, warning = story_plan.working_title.title, None
                if bilingual_ai_enabled():
                    sources = source_texts(getattr(reasoning, "creator_context", ""))
                    title, warning = checked_title(story_plan, sections, language, sources, v2=self._verify_author)
                if self._verify_author:
                    warning = intent_validation.plan_warning(reasoning.creator_context, story_plan, sections) or warning
                elif requirements:
                    # A summary can omit a beat restored at handoff. It cannot explicitly
                    # reassign an author's action to another scene, person or object.
                    from app.application.author_evidence import from_context

                    warning = intent_validation.check_plan(from_context(author), story_plan.logline.text, sections) or warning
                logline = story_plan.logline.text
            context = None
            if getattr(reasoning, "review_initial", False):
                context = review_context(
                    {"title": title, "logline": logline,
                     "sections": [{"title": s.title, "content": s.content} for s in sections]},
                    None, json.loads(reasoning.creator_context),
                    _is_vietnamese_language(_find_note(reasoning, "Target response language")),
                    open_questions=reasoning.open_questions,
                )
            return _LLMPlanningArtifact(
                pending_turn_reason=pending_turn_reason,
                evidence_warning=warning,
                metadata=_metadata(reasoning.metadata.domain_id, "planning"),
                source_reasoning_id=reasoning.metadata.artifact_id,
                title=title,
                logline=logline,
                sections=sections,
                target_response_language=language,
                creator_context=getattr(reasoning, "creator_context", ""),
                review_context=context,
            )


def card_review_guidance(*, english: bool, trial: bool, gemini: bool) -> str:
    """The Gemini comparison applies to both transports, independently of the language trial."""
    if not (trial or gemini):
        return ""
    guidance = "\n"
    if trial:
        guidance += (
            "Read actions in context. A paraphrase or a different language is not a contradiction. "
            "Keep author decisions fixed. Edit only the draft. "
            if english else
            "Xét nghĩa trong ngữ cảnh. Không coi khác cách diễn đạt hay khác ngôn ngữ là mâu thuẫn. "
            "Chỉ sửa bản thảo, giữ lựa chọn tác giả. "
        )
        if not gemini:
            guidance += ("Pick one main card and set related_card_id to null unless citing a distinct second card. "
                         if english else
                         "Đặt related_card_id là null trừ khi cần dẫn một thẻ thứ hai khác thẻ chính. ")
    guidance += (
        "Check two states. draft_comparison describes the cited text BEFORE the edit. "
        "For suggestion_comparison imagine applying just your proposed edit. Check the result "
        "AFTER it against each choice independently. Do not copy a draft mismatch into this field. "
        "Propose a minimal fix that resolves the violation without violating any other decision. "
        "Report any remaining conflict honestly."
        if english else
        "Tách hai lần kiểm. draft_comparison xét bản gốc TRƯỚC khi sửa. "
        "Để điền suggestion_comparison, hình dung kết quả SAU khi chỉ áp dụng đúng đề xuất. "
        "Đối chiếu lại từng lựa chọn. Không chép mismatch của bản gốc sang phần này. "
        "Đề xuất sửa tối thiểu, khắc phục vi phạm và giữ các lựa chọn khác. Báo đúng nếu vẫn "
        "còn mâu thuẫn. Khi không có đề xuất, mọi suggestion_comparison đều là not_applicable."
    )
    if english:
        guidance += (" With no suggestion, set every suggestion_comparison to not_applicable."
                     if gemini else " With no suggestion use not_applicable throughout.")
    if gemini:
        guidance += (
            "\nSelect one visible draft_quote.card_id per decision. For the decision named in the review "
            "this is the main card and is required. Only list other relevant cards in supporting_card_ids. "
            "Set related_source to none for a single card. For a comparison across cards, put the distinct "
            "second card first in its supporting_card_ids and choose first_support. "
            "With neighbor_checks use first_support for a listed pair. Describe the two actions by their "
            "order in the story, without card numbers or IDs. "
            "For other decisions use null only for uncertain or not_applicable without evidence. "
            "For an address mismatch choose a main card from address_evidence_card_ids with contrary speech "
            "or a contrary stated form of address. Absence of speech alone is not a violation. "
            "Do not mask text with dashes. Describe your finding without repeating dialogue. "
            "Never put internal IDs in observations or suggestions. Read visible cards in order. "
            "An earlier action alone does not contradict the cut. Check what actually follows it. "
            "If the plan ends on the required line, check the speaker and earlier state across cards. "
            "A missing cut note or an unchanged state omitted from the last card alone is no reason for "
            "uncertain or mismatch. Use spoken words to judge forms of address. "
            "Keep the full -part- suffix. Two fragments of one passage do not establish two scenes."
            "\nCards are evidence anchors. Acts, sections, cards, paragraphs and locations do not count as "
            "scenes. Keep the author's exact count or range separate from the draft. For a count mismatch "
            "cite the actual scene breaks, using headings or changes in time and action. If the visible "
            "excerpt does not establish a conflict, ask for clarification or mark it uncertain."
            if english else
            "\nChọn một draft_quote.card_id đang thấy cho mỗi quyết định. Với quyết định được nhận xét, "
            "đây là thẻ chính bắt buộc. Chỉ liệt kê các thẻ liên quan khác trong supporting_card_ids. "
            "Đặt related_source là none khi chỉ dẫn một thẻ. Nếu cần đối chiếu hai thẻ, đặt thẻ thứ hai "
            "khác thẻ chính ở đầu supporting_card_ids của chính quyết định đó và chọn first_support. "
            "Khi có neighbor_checks, dùng first_support cho một cặp đã liệt kê. Nêu hai hành động theo "
            "thứ tự trong truyện, không viết số hay mã thẻ. "
            "Với quyết định khác, chỉ dùng null cho uncertain hoặc not_applicable khi thiếu căn cứ. "
            "Muốn báo sai xưng hô, chọn thẻ chính trong address_evidence_card_ids có lời nói hoặc "
            "cách gọi thực sự trái yêu cầu. Thiếu thoại không tự tạo ra vi phạm. "
            "Không che chữ bằng dấu gạch. Nêu nhận xét mà không chép lại lời thoại. "
            "Không đưa mã nội bộ vào nhận xét hay góp ý. Đọc các thẻ đang thấy theo thứ tự. "
            "Một hành động trước điểm cắt tự nó không vi phạm điểm cắt. Kiểm tra điều thực sự diễn ra sau mốc. "
            "Khi bản kết đúng câu khóa, đối chiếu người nói và trạng thái từ các thẻ trước. "
            "Đừng chọn uncertain hay mismatch chỉ vì thẻ cuối không nhắc lại lệnh cắt hoặc trạng thái còn giữ. "
            "Xét xưng hô theo lời đã nói. Đừng ép viết thoại chỉ để chứng minh cách xưng hô. "
            "Quy ước xưng hô không bắt buộc hai bên lên tiếng. Khi tác giả để ngỏ câu hỏi, "
            "không đề nghị thêm lời đáp. Chỉ hỏi lại phần chưa rõ, không lặp mã thẻ. "
            "Giữ nguyên hậu tố -part-. Hai thẻ của cùng một đoạn chưa chứng minh có hai cảnh."
            "\nThẻ dùng để dẫn chứng. Không lấy số hồi, phần, thẻ, đoạn hay địa điểm làm số cảnh. "
            "Phân biệt giới hạn của tác giả với diễn biến thực tế. Muốn báo sai số cảnh, hãy dẫn đúng "
            "chỗ chuyển cảnh qua tiêu đề hoặc thay đổi thời gian và hành động. Nếu phần đang thấy "
            "chưa đủ kết luận, hãy hỏi lại hoặc chọn uncertain."
        )
        guidance += (
            "\nFor an edit, explain what changes and what stays the same in each suggestion_reason. "
            "A choice omitted from the edit can still be satisfied. For example, correcting only the location "
            "need not add a scene, character, dialogue or time. If needed, narrow the edit and check every "
            "clause again using the final wording. Use aligned only with evidence."
            if english else
            "\nKhi có đề xuất, nêu điều thay đổi và điều giữ nguyên trong từng suggestion_reason. "
            "Lựa chọn không được nhắc lại trong lời sửa vẫn có thể được đáp ứng. Ví dụ, chỉ sửa địa điểm "
            "có thể giữ nguyên số cảnh, nhân vật, lời thoại và thời lượng. Nếu cần, thu hẹp cách sửa rồi "
            "kiểm lại từng vế với đúng đề xuất cuối cùng. Chỉ dùng aligned khi có căn cứ."
        )
    return guidance


class LLMEvaluationLayer(EvaluationLayer):
    def __init__(
        self,
        provider: StructuredProvider,
        prompt_loader: PromptLoader,
        knowledge_loader: KnowledgeLoader,
        *, verify_author=False, candidate=None,
    ) -> None:
        self._candidate = candidate
        self._verify_author = verify_author
        self._provider = provider
        self._prompt_loader = prompt_loader
        self._knowledge_loader = knowledge_loader

    def evaluate(self, planning: PlanningArtifact, domain: DomainPlugin) -> EvaluationArtifact:
        rubric = self._knowledge_loader.load_rubric("story_rubric", domain)
        target_language = getattr(planning, "target_response_language", "English")
        # Small local models copy the critic's English examples despite a Vietnamese input header.
        prompt_name = "script_critic_vi" if _is_vietnamese_language(target_language) else "script_critic"
        review_context = getattr(planning, "review_context", None)
        if review_context is not None:
            prompt_name = "card_review_vi" if _is_vietnamese_language(target_language) else "card_review"
        provider = self._provider.metadata
        ordered = (review_context is not None and _is_vietnamese_language(target_language)
                   and provider.provider == "ollama" and provider.model == "qwen3.5:9b-q4_K_M")
        trial = bilingual_ai_enabled()
        english = not _is_vietnamese_language(target_language)
        conflict = (conflicting_cut_review(review_context, english=english)
                    if review_context is not None and (trial or not english) else None)
        if conflict:
            with progress_step("evaluation"):
                review = _RevisionReviewOutput(reviews=[conflict], passed=False)
                output = revision_evaluation(review, review_context)
        else:
            checks = (story_evidence_checks.collect(review_context)
                        if self._verify_author and review_context is not None and not ordered else None)
            evidence = None if self._candidate else checks
            card_source = review_context is not None and provider.provider == "gemini"
            if ordered:
                schema = ordered_story_review_schema(review_context)
                prompt_name = "card_review_compact_vi"
            else:
                schema = (_card_review_schema(review_context, with_beats=evidence is not None, card_source=card_source)
                          if review_context is not None else _EvaluationOutput)
            instructions = self._prompt_loader.writing_prompt(prompt_name, domain, target_language)
            if card_source:
                # The shared local-model prompt still asks for a literal excerpt.
                instructions = re.sub(r"(?m)^- draft_quote:.*\n?", "", instructions)
            if review_context is not None and not ordered:
                instructions += card_review_guidance(english=english, trial=trial, gemini=card_source)
            if evidence is not None:
                instructions += story_evidence_checks.GUIDE[english]
            if ordered:
                instructions = compact_review_prompt(instructions, review_context)
            raw = request_with_cancellation(self._provider, StructuredRequest(
                instructions=instructions,
                input_text=_evaluation_input(planning, rubric, card_source=card_source, evidence=evidence),
                response_model=schema, stage="evaluation",
                prompt_name=prompt_name, prompt_variant=self._prompt_loader.variant, think=False if ordered else None,
            )).output
            if ordered and isinstance(raw, OrderedStoryReview):
                review, output = ordered_revision_evaluation(raw, review_context)
            elif review_context is None:
                output = _expect_output(raw, _EvaluationOutput)
            elif not ordered and isinstance(raw, _TargetedRevisionReviewOutput):
                review = raw
                if card_source:
                    review = render_gemini_references(raw, review_context, english=english)
                    review = resolve_secondary_quotes(review, review_context)
                    review = _observation_only(review, review_context) or review
                if self._verify_author and not card_source:
                    review = derive_empty_advice(raw)
                output = revision_evaluation(review, review_context)
                validate_feedback_for_publication(review.reviews[0], review.decision_checks, review_context)
                if checks is not None:
                    story_evidence_checks.validate(review, checks, review_context, local_only=bool(self._candidate))
                if card_source:
                    validate_scene_count_basis(review.reviews[0], review.decision_checks, review_context)
            else:
                raise MalformedProviderResponseError("Card review is missing grounded decision checks.")
            if trial:
                if review_context is None:
                    sources = [getattr(planning, "title", None), getattr(planning, "logline", None),
                               *(section.content for section in planning.sections)]
                    fields = {"strengths": output.strengths, "weaknesses": output.weaknesses,
                              "suggestions": output.suggestions}
                else:
                    item = review.reviews[0]
                    sources = [card["text"] for card in review_context["cards"]
                               if card["id"] in item.source_ids]
                    # Both grounded paths have already checked every observation quote, including
                    # an explicitly attributed constraint and excerpts spanning adjacent cards.
                    fields = {"observation": [INLINE_QUOTE.sub(" ", item.observation)],
                              "suggestions": [item.suggestion]}
                _check_feedback(target_language, fields, sources, v2=self._verify_author)
        metadata = _metadata(planning.metadata.domain_id, "evaluation")
        return EvaluationArtifact(
            metadata=metadata,
            source_planning_id=planning.metadata.artifact_id,
            passed=output.passed,
            findings=tuple(_evaluation_findings(output, target_language)),
            revision_notes=revision_notes(review.reviews, review_context, metadata.artifact_id)
                if review_context is not None else None,
        )


class CreativeReasoningHarness:
    def __init__(
        self,
        domains: DomainRegistry,
        reasoning_layer: ReasoningLayer,
        planning_layer: PlanningLayer,
        evaluation_layer: EvaluationLayer,
    ) -> None:
        self.domains = domains
        self._reasoning_layer = reasoning_layer
        self._planning_layer = planning_layer
        self._evaluation_layer = evaluation_layer

    def generate(self, idea: IdeaArtifact) -> HarnessRun:
        domain = self.domains.get(idea.metadata.domain_id)
        reasoning = self._reasoning_layer.reason(idea, domain)
        return self.plan(reasoning)

    def analyze(self, idea: IdeaArtifact) -> ReasoningArtifact:
        return self._reasoning_layer.reason(idea, self.domains.get(idea.metadata.domain_id))

    def plan(
        self, reasoning: ReasoningArtifact,
        on_planned: Callable[[StoryPlanArtifact], None] | None = None,
    ) -> HarnessRun:
        domain = self.domains.get(reasoning.metadata.domain_id)
        planning = self._planning_layer.plan(reasoning, domain)
        story_plan = StoryPlanArtifact(
            metadata=_metadata(reasoning.metadata.domain_id, "story_plan"),
            source_planning_id=planning.metadata.artifact_id,
            title=getattr(planning, "title", None) or "Untitled Short Film",
            logline=getattr(planning, "logline", None)
            or _make_logline(_find_note(reasoning, "Original idea")),
            sections=planning.sections,
            evidence_warning=getattr(planning, "evidence_warning", None),
            pending_turn_reason=getattr(planning, "pending_turn_reason", None),
        )
        if on_planned is not None:
            on_planned(story_plan)
        evaluation = self._evaluation_layer.evaluate(planning, domain)
        return HarnessRun(analysis=reasoning, story_plan=story_plan, evaluation=evaluation)

    def review(self, planning: PlanningArtifact) -> EvaluationArtifact:
        return self._evaluation_layer.evaluate(
            planning, self.domains.get(planning.metadata.domain_id)
        )


class StoryGenerationService:
    def __init__(
        self, harness: CreativeReasoningHarness, selected: writing_profile.WritingProfile | None = None
    ) -> None:
        self._harness = harness
        self.writing_profile = selected

    def analyze(
        self,
        idea_text: str,
        constraints: tuple[Constraint, ...] = (),
        answers: tuple[tuple[str, str], ...] = (),
        response_language: ResponseLanguage = "auto",
    ) -> ReasoningArtifact:
        return self._harness.analyze(
            IdeaArtifact(
                metadata=_metadata(DEFAULT_DOMAIN_ID, "idea"),
                text=idea_text,
                constraints=(
                    *constraints,
                    Constraint(
                        name="target_response_language",
                        value=resolve_response_language(idea_text, response_language),
                    ),
                ),
                clarifications=answers,
            )
        )

    def plan(
        self,
        idea_text: str,
        answers: tuple[tuple[str, str], ...],
        constraints: tuple[Constraint, ...] = (),
        response_language: ResponseLanguage = "auto",
        on_planned: Callable[[StoryPlanArtifact], None] | None = None,
        structured_review: bool = False,
        pending_questions: tuple[str, ...] = (),
    ) -> HarnessRun:
        return self._harness.plan(
            _LLMReasoningArtifact(
                metadata=_metadata(DEFAULT_DOMAIN_ID, "reasoning"),
                source_idea_id=str(uuid4()),
                creator_context=_creator_input(idea_text, constraints, answers),
                review_initial=structured_review,
                open_questions=pending_questions,
                leave_questions_open=bool(pending_questions),
                notes=(
                    ReasoningNote(label="Original idea", content=idea_text),
                    ReasoningNote(
                        label="Target response language",
                        content=resolve_response_language(idea_text, response_language),
                    ),
                    ReasoningNote(
                        label="Creator constraints",
                        content=json.dumps(
                            [item.value for item in constraints], ensure_ascii=False
                        ),
                    ),
                    *(
                        ReasoningNote(label=question, content=answer)
                        for question, answer in answers
                    ),
                ),
            ),
            on_planned=on_planned,
        )

    def review(
        self,
        idea_text: str,
        title: str,
        logline: str,
        sections: tuple[PlanSection, ...],
        creator_context: str,
        response_language: ResponseLanguage = "auto",
        review_context: dict | None = None,
    ) -> EvaluationArtifact:
        return self._harness.review(
            _LLMPlanningArtifact(
                metadata=_metadata(DEFAULT_DOMAIN_ID, "planning"),
                source_reasoning_id=str(uuid4()),
                title=title,
                logline=logline,
                sections=sections,
                target_response_language=resolve_response_language(idea_text, response_language),
                creator_context=creator_context,
                review_context=review_context,
            )
        )

    def generate(
        self,
        idea_text: str,
        domain_id: str = DEFAULT_DOMAIN_ID,
        constraints: tuple[Constraint, ...] = (),
        response_language: ResponseLanguage = "auto",
    ) -> HarnessRun:
        target_response_language = resolve_response_language(idea_text, response_language)
        idea = IdeaArtifact(
            metadata=_metadata(domain_id, "idea"),
            text=idea_text,
            constraints=(
                *constraints,
                Constraint(name="target_response_language", value=target_response_language),
            ),
        )
        return self._harness.generate(idea)


def create_story_generation_service(
    provider: StructuredProvider | None = None,
    *,
    prompt_overrides: Mapping[str, str] | None = None,
    draft_config: dict | None = None,
) -> StoryGenerationService:
    selected_provider = provider if provider is not None else create_provider()
    if draft_config is None:
        selected = writing_profile.select([selected_provider], bilingual=bilingual_ai_enabled())
    else:
        # A queued draft already validated the providers against the saved configuration.
        saved = draft_config.get("qwen_writing")
        selected = writing_profile.WritingProfile(**saved) if saved else None
    selected_provider = recording_provider(TracedStoryProvider(selected_provider))
    metadata = selected_provider.metadata
    compact = metadata.provider == "ollama" and metadata.model == "qwen2.5:3b"
    variant = selected.variant if selected else ("ollama-qwen2.5-3b" if compact else None)
    prompt_loader = PromptLoader(variant=variant, overrides=prompt_overrides)
    knowledge_loader = KnowledgeLoader()
    registry = DomainRegistry(
        [
            StaticDomainPlugin(
                metadata=DomainMetadata(
                    domain_id=DEFAULT_DOMAIN_ID,
                    display_name="Short Film Story Development",
                    version="0.1.0",
                    description="Demo domain for short film story planning.",
                    tags=("story", "film", "demo"),
                ),
                resources=DomainResourceCatalog(
                    knowledge=(
                        DomainResource(
                            resource_id="short-film-placeholder-knowledge",
                            title="Short Film Knowledge Placeholder",
                            path=Path("domains/short-film/knowledge"),
                            description="Reserved for future short-film knowledge assets.",
                        ),
                    )
                ),
            )
        ]
    )
    harness = CreativeReasoningHarness(
        domains=registry,
        reasoning_layer=LLMReasoningLayer(selected_provider, prompt_loader, verify_author=bool(selected)),
        planning_layer=LLMPlanningLayer(
            selected_provider,
            prompt_loader,
            knowledge_loader,
            compact_context=compact,
            planner_override="story_planner" in (prompt_overrides or {}),
            candidate=selected.candidate if selected else None,
            verify_author=bool(selected),
        ),
        # Compact critic trials broke intent/feedback pairing; retain its full prompt and context.
        evaluation_layer=LLMEvaluationLayer(
            selected_provider,
            PromptLoader(overrides=prompt_overrides) if compact else prompt_loader,
            knowledge_loader, verify_author=bool(selected),
            candidate=selected.candidate if selected else None,
        ),
    )
    return StoryGenerationService(harness, selected)


def _metadata(domain_id: str, kind: ArtifactKind) -> ArtifactMetadata:
    return ArtifactMetadata(
        artifact_id=str(uuid4()),
        domain_id=domain_id,
        kind=kind,
        created_at=datetime.now(UTC),
    )


def _target_response_language(idea: IdeaArtifact) -> str:
    for constraint in idea.constraints:
        if constraint.name == "target_response_language":
            return constraint.value
    return _detect_response_language(idea.text)


def _detect_response_language(text: str) -> str:
    return resolve_response_language(text)


def _is_vietnamese_language(language: str) -> bool:
    return language.strip().lower() in {"vietnamese", "tiếng việt", "tieng viet", "vi"}


def _find_note(reasoning: ReasoningArtifact, label: str) -> str:
    for note in reasoning.notes:
        if note.label == label:
            return note.content
    return "A vague creative idea."


def _make_logline(idea_text: str) -> str:
    return (
        "When an unresolved situation starts closing in, one character must make a visible "
        f"choice that transforms the idea: {idea_text}"
    )


def _creator_input(
    idea_text: str,
    constraints: tuple[Constraint, ...],
    answers: tuple[tuple[str, str], ...] = (),
) -> str:
    return json.dumps(
        {
            "idea": idea_text,
            "constraints": [
                constraint.value
                for constraint in constraints
                if constraint.name != "target_response_language"
            ],
            "clarifications": [
                {"question": question, "answer": answer} for question, answer in answers
            ],
        },
        ensure_ascii=False,
    )


def _story_language_header(target_language: str) -> str:
    return (
        f"Target response language: {target_language}\n"
        "Write new narrative, explanations and questions in the target language, even when "
        "the brief uses another language. Keep author terms, names and verbatim source "
        "quotations in their original language. Preserve JSON field names in English.\n\n"
    )


def _idea_input(idea: IdeaArtifact) -> str:
    target_language = _target_response_language(idea)
    domain = f"Domain ID: {idea.metadata.domain_id}\n\n"
    header = _story_language_header(target_language)
    order = header + domain if bilingual_ai_enabled() else domain + header
    return (
        f"{order}"
        f"Creator brief (JSON data):\n"
        f"{_creator_input(idea.text, idea.constraints, idea.clarifications)}"
    )


def _planning_duration(reasoning):
    from app.application.film_duration import film_duration

    author = getattr(reasoning, "creator_context", "")
    if not author:
        return None
    intent = json.loads(author)
    return film_duration(intent["idea"], intent["constraints"])


def _vietnamese_author(reasoning):
    author = getattr(reasoning, "creator_context", "")
    if author and (has_vietnamese_source(author) if bilingual_ai_enabled()
                   else _is_vietnamese_language(_find_note(reasoning, "Target response language"))):
        from app.api.schemas.projects import AuthorContext
        return AuthorContext(**json.loads(author), pending_questions=[])


def _reasoning_input(
    reasoning: ReasoningArtifact,
    knowledge: dict[str, object] | None,
) -> str:
    notes = "\n".join(f"- {note.label}: {note.content}" for note in reasoning.notes)
    questions = "\n".join(f"- {question}" for question in reasoning.open_questions)
    if bilingual_ai_enabled():
        # The creator JSON already contains every decision. Never replay answers as instructions.
        notes = json.dumps([n.content for n in reasoning.notes if n.label == "Analysis summary"],
                           ensure_ascii=False)
        questions = json.dumps(list(reasoning.open_questions), ensure_ascii=False)
    target_language = _find_note(reasoning, "Target response language")
    context = (
        f"{_story_language_header(target_language)}"
        f"Creator intent and decisions:\n{getattr(reasoning, 'creator_context', '')}\n\n"
        f"Reasoning notes:\n{notes}\n\n"
        f"Missing information / mentor questions:\n{questions or '- None'}"
    )
    if knowledge is not None:
        context += f"\n\nShort-film domain knowledge:\n{json.dumps(knowledge, ensure_ascii=False)}"
    return context


def compact_qwen_planning_input(input_text: str) -> str:
    # Legacy replay helper: serialized reference JSON follows the LAST heading.
    # Runtime planning omits references structurally, without scanning author text.
    context, separator, _ = input_text.rpartition("\n\nShort-film domain knowledge:\n")
    return context if separator else input_text


def _structured_plan_sections(story_plan: _StructuredStoryPlanOutput, language="English") -> list[PlanSection]:
    section_specs = [
        (
            "Core idea",
            "State the short film's central promise.",
            story_plan.logline.text,
        ),
        (
            "Main character",
            "Define the protagonist and key character pressure.",
            _characters_text(story_plan.characters),
        ),
        (
            "Main conflict",
            "Describe the obstacle and stakes.",
            _conflict_text(story_plan.conflict),
        ),
        (
            "Beginning",
            "Set up the story world and first dramatic turn.",
            _beginning_text(story_plan.beginning),
        ),
        (
            "Middle",
            "Escalate pressure and reveal the emotional turn.",
            _middle_text(story_plan.middle),
        ),
        (
            "Ending",
            "Resolve the short film through a visible choice or image.",
            _ending_text(story_plan.ending),
        ),
        (
            "Theme",
            "Name the human idea underneath the plot.",
            story_plan.theme.statement,
        ),
        (
            "Visual Style",
            "Capture the visual approach and recurring motifs.",
            _visual_style_text(story_plan.visual_style, language),
        ),
        (
            "Tone",
            "Describe the intended emotional register.",
            story_plan.tone.description,
        ),
        (
            "Production Notes",
            "Keep the idea grounded for short-film production.",
            _production_notes_text(story_plan.production_notes),
        ),
    ]
    return [
        PlanSection(
            section_id=f"section-{index + 1}",
            title=title,
            purpose=purpose,
            content=content,
        )
        for index, (title, purpose, content) in enumerate(section_specs)
    ]


def _characters_text(characters: Characters) -> str:
    details = [characters.protagonist]
    if characters.supporting_characters:
        details.append(", ".join(characters.supporting_characters))
    if characters.antagonist_or_obstacle:
        details.append(characters.antagonist_or_obstacle)
    return " ".join(details)


def _conflict_text(conflict: Conflict) -> str:
    details = [conflict.external]
    if conflict.internal:
        details.append(conflict.internal)
    if conflict.stakes:
        details.append(conflict.stakes)
    return " ".join(details)


def _beginning_text(beginning: Beginning) -> str:
    if beginning.key_event:
        return f"{beginning.setup} {beginning.key_event}"
    return beginning.setup


def _middle_text(middle: Middle) -> str:
    if middle.turning_point:
        return f"{middle.escalation} {middle.turning_point}"
    return middle.escalation


def _ending_text(ending: Ending) -> str:
    if ending.final_image:
        return f"{ending.resolution} {ending.final_image}"
    return ending.resolution


def _visual_style_text(visual_style: VisualStyle, language="English") -> str:
    details: list[str] = []
    if visual_style.description:
        details.append(visual_style.description)
    if visual_style.visual_motifs:
        details.append(", ".join(visual_style.visual_motifs))
    if not details and bilingual_ai_enabled() and _is_vietnamese_language(language):
        return "Dùng hình ảnh giản dị, rõ ràng để thể hiện cảm xúc."
    return " ".join(details) or "Use simple, readable visual choices that support the emotion."


def _production_notes_text(production_notes: ProductionNotes) -> str:
    details = [production_notes.notes]
    if production_notes.locations:
        details.append(", ".join(production_notes.locations))
    if production_notes.cast_size:
        details.append(production_notes.cast_size)
    return " ".join(details)


def _planning_input(planning: PlanningArtifact) -> str:
    return json.dumps(
        {
            "title": getattr(planning, "title", None),
            "logline": getattr(planning, "logline", None),
            "sections": [
                {"title": section.title, "content": section.content}
                for section in planning.sections
            ],
        },
        ensure_ascii=False,
    )


def _feedback_language_header(target_language: str) -> str:
    return (
        f"Target response language: {target_language}\n"
        "Write explanations and new revision examples in the target language, even when the "
        "draft uses another language. Keep author terms, names, section anchors and verbatim "
        "quotations from the CURRENT draft in their original language. Newly invented examples "
        "are not quotations from the draft. Preserve JSON field names in English.\n\n"
    )


def _check_feedback(language, fields, sources, *, v2=False):
    # A new line of dialogue can be embedded in a much longer instruction.
    # Only verbatim excerpts from the cited draft can be ignored.
    if v2:
        sources = [unicodedata.normalize("NFC", s) for s in sources if s]
        fields = {k: [unicodedata.normalize("NFC", s) for s in group] for k, group in fields.items()}
    samples = [m.group(m.lastindex) for group in fields.values() for text in group
               for m in INLINE_QUOTE.finditer(text)
               if not any(source and m.group(m.lastindex) in source for source in sources)]
    check_generated(target_code(language), "evaluation", {**fields, "example": samples}, sources=sources, v2=v2)


def _evaluation_input(planning: PlanningArtifact, rubric: object, *, card_source: bool = False, evidence=None) -> str:
    target_language = getattr(planning, "target_response_language", "English")
    review_context = getattr(planning, "review_context", None)
    if review_context is not None:
        scope = set(review_card_ids(review_context))
        cards = [card for card in review_context["cards"] if card["id"] in scope]
        card_ids = {card["id"] for card in cards}
        context = {"passages": [passage for passage in review_context.get("passages", [])
                                if card_ids.intersection(passage["card_ids"])],
                   "decisions": review_context["decisions"], "cards": cards,
                   "open_questions": review_context.get("open_questions", []),
                   "neighbor_checks": review_context["neighbor_checks"],
                   "focus_card_ids": review_context["focus_card_ids"]}
        if card_source:
            context["address_evidence_card_ids"] = address_evidence_card_ids(cards)
        if evidence is not None:
            context["story_evidence"] = [ref.wire(key) for key, ref in evidence.items()]
        if card_source or evidence is not None:
            # Each sentence has one source ID. Keep the complete passages server-side for validation.
            context["passages"] = [
                {"section": p["section"], "card_ids": [key for key in p["card_ids"] if key in card_ids]}
                for p in context["passages"]
            ]
        return (_feedback_language_header(target_language) + "Card review context (JSON data):\n"
                + json.dumps(context, ensure_ascii=False))
    return (
        _feedback_language_header(target_language)
        + f"Creator intent and decisions:\n{getattr(planning, 'creator_context', '')}\n\n"
        f"Current draft (JSON data):\n{_planning_input(planning)}\n\n"
        f"Short-film story rubric:\n{json.dumps(rubric, ensure_ascii=False)}"
    )


def revision_evaluation(review: _RevisionReviewOutput, context: dict) -> RevisionEvaluation:
    if isinstance(review, _CheckedRevisionReviewOutput):
        validate_decision_checks(review.reviews, review.decision_checks, context,
                                 require_target_quote=isinstance(review, _TargetedRevisionReviewOutput))
    strengths, weaknesses, suggestions, clarifications = feedback_messages(review.reviews, context)
    passed = False if weaknesses else None if clarifications else True
    return RevisionEvaluation(passed=passed, strengths=strengths, weaknesses=weaknesses,
                              suggestions=suggestions, clarifications=clarifications)


def _observation_only(review: _TargetedRevisionReviewOutput, context: dict) -> _TargetedRevisionReviewOutput | None:
    """Propose an observation without a directive. All source checks still apply before publication."""
    if len(review.reviews) != 1:
        return None
    card = review.reviews[0]
    if card.comparison != "uncertain" or not card.suggestion or card.suggestion.endswith("?"):
        return None
    target = [check for check in review.decision_checks if check.decision_id == card.decision_id]
    if len(target) != 1:
        return None
    selected = target[0]
    # Only discard uncertainty about the same proposal. The draft evidence
    # for any other affected decision must independently pass as aligned.
    for check in review.decision_checks:
        if check.suggestion_comparison == "mismatch":
            return None
        if check.suggestion_comparison == "uncertain" and check is not selected:
            if (selected.suggestion_comparison != "uncertain" or len(set(selected.card_ids)) < 2
                    or check.draft_comparison != "aligned"):
                return None
    directive = (r"(?:^|[.!?;:\n]\s*)(?:hãy|cần|nên|phải|bổ sung|thêm|viết|gộp|làm rõ|"
                 r"please|add|write|you should|merge|combine|clarify)\b")
    if (selected.draft_comparison != "uncertain" or not selected.draft_quote.strip()
            or card.suggestion.casefold().rstrip(".!") in card.observation.casefold()
            or re.search(directive, card.observation, re.IGNORECASE)):
        return None
    card = checked_observation(card, selected, review.decision_checks, context)
    # Do not change the provider response in the durable call log. Validate the
    # published view separately so findings and actionable notes stay consistent.
    checks = [check.model_copy(update={"suggestion_comparison": "not_applicable",
                                        "suggestion_reason": "No suggestion published."})
              for check in review.decision_checks]
    return review.model_copy(update={"reviews": [card.model_copy(update={"suggestion": ""})],
                                     "decision_checks": checks})


def ordered_revision_evaluation(raw: OrderedStoryReview, context: dict):
    card, checks = raw.grounded(context)
    review = _TargetedRevisionReviewOutput(reviews=[card], decision_checks=checks, passed=False)
    output = revision_evaluation(review, context)
    validate_feedback_for_publication(card, checks, context)
    return review, output


def _evaluation_findings(
    output: _EvaluationOutput | RevisionEvaluation,
    target_language: str = "English",
) -> list[EvaluationFinding]:
    findings: list[EvaluationFinding] = []
    scores = output.rubric_scores.model_dump() if output.rubric_scores else {}
    for criterion_id, score in scores.items():
        findings.append(
            EvaluationFinding(
                criterion_id=criterion_id,
                message=_score_message(criterion_id, score, target_language),
                severity="info",
                score=score,
            )
        )
    for index, strength in enumerate(output.strengths, start=1):
        findings.append(
            EvaluationFinding(
                criterion_id=f"strength-{index}",
                message=strength,
                severity="info",
            )
        )
    for index, weakness in enumerate(output.weaknesses, start=1):
        findings.append(
            EvaluationFinding(
                criterion_id=f"weakness-{index}",
                message=weakness,
                severity="warning",
            )
        )
    for index, suggestion in enumerate(output.suggestions, start=1):
        findings.append(
            EvaluationFinding(
                criterion_id=f"suggestion-{index}",
                message=suggestion,
                severity="info",
            )
        )
    if isinstance(output, RevisionEvaluation):
        for index, clarification in enumerate(output.clarifications, start=1):
            findings.append(EvaluationFinding(
                criterion_id=f"clarification-{index}", message=clarification, severity="info",
            ))
    return findings


def _score_message(criterion_id: str, score: int, target_language: str) -> str:
    if _is_vietnamese_language(target_language):
        labels = {
            "story_clarity": "Độ rõ của câu chuyện",
            "character": "Nhân vật",
            "conflict": "Xung đột",
            "emotional_impact": "Tác động cảm xúc",
            "ending": "Kết thúc",
            "production_feasibility": "Tính khả thi sản xuất",
        }
        return f"{labels.get(criterion_id, criterion_id.replace('_', ' '))}: {score}/5."
    return f"{criterion_id.replace('_', ' ').title()} score: {score}/5."


def _expect_output(output: BaseModel, expected_type: type[OutputT]) -> OutputT:
    if not isinstance(output, expected_type):
        raise TypeError("Provider returned an unexpected structured response type.")
    return output
