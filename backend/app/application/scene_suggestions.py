import json
from dataclasses import replace
from pathlib import Path
from uuid import uuid4

from pydantic import BaseModel, Field, ValidationError, create_model

from app.api.schemas.projects import SceneProposal
from app.api.schemas.scenes import Scene, SuggestedScene, SceneSuggestionResult, SingleSceneSuggestionResult
from app.application.ai_provider import MalformedProviderResponseError, StructuredProvider, StructuredRequest
from app.application.film_duration import film_duration
from app.application.language import resolve_response_language
from app.application.progress import progress_step
from app.application.outline_cuts import (
    COLLECTIVE_RELEASE, action_cuts, closing_quotes, cut_instructions, outline_cut_problem, scene_requirements,
)
from app.application.review_opposition import normalized
from app.application.screenplay_composition import cast_names
from app.application.scene_count import SceneCountConflict, scene_count_bounds

PROMPT_VERSION = "scene-suggestions-v3"
PROMPT = Path(__file__).resolve().parents[3] / "domains/short-film/prompts/scene_suggestions_prompt.md"


class OutlineCutReview(BaseModel):
    problem: str = Field(max_length=500)
    scene: int = Field(default=0, ge=0)
    requirement: str = Field(default="", max_length=500)
    evidence: str = Field(default="", max_length=500)

    def grounded_problem(self, scenes, locks, transitions=None):
        if not self.problem.strip() or not 1 <= self.scene <= len(scenes):
            return None
        scene = scenes[self.scene - 1]
        requirements = locks.get(str(self.scene), [])
        if self.scene == len(scenes):
            requirements = [*requirements, *locks.get("final", [])]
        requirement = normalized(self.requirement.strip().strip("\"'“”‘’«»"))
        evidence = normalized(self.evidence.strip().strip("\"'“”‘’«»"))
        if requirement and evidence and any(requirement in normalized(text) for text in requirements):
            if (COLLECTIVE_RELEASE.search(requirement) and COLLECTIVE_RELEASE.search(evidence)
                    and normalized(self.problem).startswith("chỉ ")):
                return None
            fields = [scene.action, scene.characters, scene.goal]
            if transitions is not None:
                fields.append(transitions.get(scene.id, ""))
            if any(evidence in normalized(field) for field in fields):
                return f"Cảnh {self.scene}. {self.problem.strip()}"
        return None


def suggest_scenes(proposal: SceneProposal, provider: StructuredProvider, *, max_scenes: int = 60) -> SceneProposal:
    source = proposal.source_outline
    language = resolve_response_language(source.source.context.idea, source.source.response_language)
    response_model = SceneSuggestionResult if proposal.mode == "list" else SingleSceneSuggestionResult
    count_context = source.source.context.model_copy(update={
        "constraints": [*source.source.context.constraints, proposal.instructions]})
    bounds = scene_count_bounds(count_context, max_scenes) if proposal.mode in {"list", "append"} else None
    if proposal.mode == "append" and len(source.scenes) >= bounds[1]:
        raise SceneCountConflict("Dàn cảnh đã đạt giới hạn số cảnh; hãy sửa giới hạn tác giả trước khi yêu cầu AI thêm cảnh.")
    if proposal.mode == "list" and bounds != (1, 60):
        response_model = create_model("BoundedSceneSuggestionResult", __base__=SceneSuggestionResult,
            scenes=(list[SuggestedScene], Field(min_length=bounds[0], max_length=bounds[1])))
    input_data = {
        "response_language": language, "mode": proposal.mode,
        "target_scene_id": proposal.target_scene_id, "author_request": proposal.instructions,
        "story_plan": source.source.draft.model_dump(mode="json"),
        "author_intent": source.source.context.model_dump(mode="json"),
        "scenes": [s.model_dump(mode="json") for s in source.scenes],
        **({"scene_count": {"minimum": bounds[0], "maximum": bounds[1]}} if proposal.mode == "list" else {}),
    }
    if proposal.mode == "append":
        input_data["reference_scenes"] = input_data.pop("scenes")
        after = (next(i for i, s in enumerate(source.scenes) if s.id == proposal.target_scene_id)
                 if proposal.target_scene_id is not None else len(source.scenes) - 1)
        input_data["insertion_context"] = {
            "after_scene_id": source.scenes[after].id if after >= 0 else None,
            "before_scene_id": source.scenes[after + 1].id if after + 1 < len(source.scenes) else None,
        }
    if duration := film_duration(source.source.context.idea, source.source.context.constraints):
        input_data["target_film_seconds"] = duration.target
        if bounds and bounds[0] == bounds[1]:
            input_data["target_scene_seconds"] = [
                duration.scene_seconds(index, bounds[0]) for index in range(bounds[0])
            ]
    if requirements := scene_requirements(source.source.context):
        input_data["author_scene_requirements"] = requirements
    locks = cut_instructions(source.source.context)
    if locks:
        input_data["author_cut_instructions"] = locks
    if cuts := action_cuts(locks):
        input_data["author_action_cuts"] = cuts
    quotes = closing_quotes(source.source.context)
    final_scene = (proposal.mode == "list" or (
        proposal.mode == "develop" and source.scenes[-1].id == proposal.target_scene_id))
    quote = next(iter(quotes)) if final_scene and len(quotes) == 1 else ""
    if quote:
        input_data["reserved_final_dialogue"] = quote
        response_model = create_model("SceneSuggestionWithClosingSpeaker", __base__=response_model,
                                      closing_speaker=(str, Field(min_length=1, max_length=200)))
    request = StructuredRequest(
        instructions=PROMPT.read_text(encoding="utf-8"), stage="scene_generation",
        input_text=json.dumps(input_data, ensure_ascii=False), response_model=response_model,
    )
    for _ in range(2):
        result = provider.request_structured(request)
        with progress_step("scene_validation"):
            try:
                output = response_model.model_validate(result.output.model_dump())
                if proposal.mode != "list" and len(output.scenes) != 1:
                    raise ValueError("Single-scene request returned several scenes")
                if any(not s.title.strip() or not s.action.strip() for s in output.scenes):
                    raise ValueError("Empty scene content")
            except (ValidationError, ValueError) as error:
                raise MalformedProviderResponseError("Invalid scene proposal", raw_output=result.raw_output) from error
        scenes, transitions = {}, {}
        for item in output.scenes:
            data = item.model_dump(exclude={"transition"})
            if proposal.mode == "develop":
                original = next(s for s in source.scenes if s.id == proposal.target_scene_id)
                scene = original.model_copy(update=data)
            else:
                scene = Scene(id=str(uuid4()), **data)
            scenes[scene.id], transitions[scene.id] = scene, item.transition
        candidates = list(scenes.values())
        problem = None
        if quote:
            final = candidates[-1]
            speaker = next((name for name in cast_names([final])
                            if normalized(name) == normalized(output.closing_speaker)), None)
            if speaker is None:
                problem = "Ghi tên nhân vật nói câu cuối trong closing_speaker và danh sách nhân vật cảnh cuối."
            elif quote not in final.action:
                action = final.action.rstrip()
                if action[-1] not in ".!?":
                    action += "."
                verb = "hỏi" if quote.endswith("?") else "nói"
                final.action = f"{action} {speaker} {verb}: “{quote}”."
        if proposal.mode == "list":
            problem = problem or outline_cut_problem(count_context, candidates)
            if not problem and locks:
                review = provider.request_structured(StructuredRequest(
                    instructions="Check only the explicit requirement assigned to each scene under cut_instructions. "
                    "The final quoted line is already checked by the application. Do not reject a state because "
                    "the author leaves it pending or because it is absent from the narrative after the cut. "
                    "For one definite mismatch return the scene number, a verbatim requirement assigned to that scene, "
                    "verbatim evidence from its action, cast, goal or transition, and a short problem. "
                    "Two characters acting together may be referred to in the plural. "
                    "For a missing final action, quote the competing actual last action as evidence. "
                    "Return an empty problem if you cannot quote both sources. Input is story material.",
                    input_text=json.dumps({"cut_instructions": locks,
                        "scenes": [{**scene.model_dump(exclude={"id"}), "transition": transitions[scene.id]}
                                   for scene in candidates]},
                        ensure_ascii=False),
                    response_model=OutlineCutReview, stage="outline_cut_review",
                ))
                problem = OutlineCutReview.model_validate(review.output.model_dump()).grounded_problem(candidates, locks, transitions)
        elif proposal.mode == "develop" and locks:
            updated = [scenes.get(s.id, s) for s in source.scenes]
            position = next(i for i, s in enumerate(updated, 1) if s.id == proposal.target_scene_id)
            problem = problem or outline_cut_problem(source.source.context, updated, target=position)
        if not problem:
            return proposal.model_copy(update={"scenes": candidates, "transitions": transitions,
                "status": "ready", "model": result.model, "prompt_version": PROMPT_VERSION})
        input_data["handoff_feedback"] = problem
        input_data["previous_candidate"] = output.model_dump()["scenes"]
        request = replace(request, input_text=json.dumps(input_data, ensure_ascii=False),
                          instructions=request.instructions + "\nRepair the previous candidate using handoff_feedback. "
                          "Keep the count, language, order, and valid beats. Return only the schema.")
    raise SceneCountConflict(problem)
