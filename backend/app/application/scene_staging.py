import json
from pathlib import Path
from uuid import uuid4

from pydantic import ValidationError

from app.api.schemas.projects import SceneProposal
from app.api.schemas.scenes import StagingIdea, StagingResult, StagingSource
from app.application import writing_profile
from app.application.ai_provider import MalformedProviderResponseError, StructuredProvider, StructuredRequest
from app.application.bilingual_story import target_code, writing_instructions
from app.application.generated_language import bilingual_ai_enabled, check_fields
from app.application.language import resolve_response_language
from app.application.progress import progress_step
from app.application.stream_control import request_with_cancellation

PROMPT_VERSION = "scene-staging-v1"
PROMPT = Path(__file__).resolve().parents[3] / "domains/short-film/prompts/scene_staging_prompt.md"


def staging_sources(proposal: SceneProposal) -> list[StagingSource]:
    outline = proposal.source_outline
    index = next(i for i, s in enumerate(outline.scenes) if s.id == proposal.target_scene_id)
    selected = outline.scenes[index]
    sources = []
    def add(key, label, text):
        if text.strip():
            sources.append(StagingSource(id=key, label=label, text=text))
    labels = {"title": "Tên cảnh", "action": "Diễn tiến", "location": "Địa điểm", "time": "Thời điểm",
              "characters": "Nhân vật", "goal": "Nhân vật muốn gì", "purpose": "Mục đích cảnh",
              "viewer_intent": "Cảm nhận người xem", "keep_or_avoid": "Điều muốn giữ/tránh"}
    for key, text in selected.model_dump(exclude={"id", "staging_choices"}).items():
        add(f"scene:{selected.id}:{key}", labels[key], text)
    for key, text in selected.staging_choices.items():
        add(f"scene:{selected.id}:staging:{key}", "Phương án dàn cảnh đang giữ", text)
    for neighbor in outline.scenes[max(0, index - 1):index + 2]:
        if neighbor.id != selected.id:
            add(f"scene:{neighbor.id}:action", f"Cảnh liền kề: {neighbor.title}", neighbor.action)
    context, draft = outline.source.context, outline.source.draft
    add("intent:idea", "Ý tưởng tác giả", context.idea)
    for i, text in enumerate(context.constraints):
        add(f"intent:constraint:{i}", f"Giới hạn {i + 1}", text)
    for i, answer in enumerate(context.clarifications):
        add(f"intent:answer:{i}", answer.question, answer.answer)
    add("plan:logline", "Logline nguồn", draft.logline)
    for i, section in enumerate(draft.sections):
        add(f"plan:section:{i}", section.title, section.content)
    return sources


def suggest_staging(proposal: SceneProposal, provider: StructuredProvider) -> SceneProposal:
    sources = staging_sources(proposal)
    context = proposal.source_outline.source.context
    target = proposal.target_language or proposal.source_outline.source.response_language
    language = resolve_response_language(context.idea, target)
    instructions = PROMPT.read_text(encoding="utf-8")
    trial = bilingual_ai_enabled()
    profile = writing_profile.for_command(provider, bilingual=trial)
    warning = None
    if trial:
        instructions = writing_instructions(language, instructions)
    result = request_with_cancellation(provider, StructuredRequest(
        stage="staging_generation", instructions=instructions,
        input_text=json.dumps({
            "response_language": language,
            "target_scene_id": proposal.target_scene_id, "author_request": proposal.instructions,
            "sources": [s.model_dump() for s in sources],
        }, ensure_ascii=False), response_model=StagingResult,
    ))
    with progress_step("staging_validation"):
        try:
            output = StagingResult.model_validate(result.output.model_dump())
            texts = {s.id: s.text for s in sources}
            for idea in output.ideas:
                if not all(text.strip() for text in (idea.reason, idea.suggestion, idea.purpose)):
                    raise ValueError("Empty staging suggestion")
                if not any(e.source_id.startswith(f"scene:{proposal.target_scene_id}:") for e in idea.evidence):
                    raise ValueError("Missing evidence from selected scene")
                if any(e.source_id not in texts or not e.quote.strip() or e.quote not in texts[e.source_id]
                       for e in idea.evidence):
                    raise ValueError("Staging quote does not match source")
            ideas = [StagingIdea(id=str(uuid4()), **i.model_dump()) for i in output.ideas]
        except (ValueError, ValidationError) as error:
            raise MalformedProviderResponseError("Invalid staging evidence or suggestion", raw_output=result.raw_output) from error
        if trial:
            position = next(i for i, s in enumerate(proposal.source_outline.scenes, 1)
                            if s.id == proposal.target_scene_id)
            for idea in ideas:
                warning = check_fields(target_code(language), "staging_generation", {
                    key: [getattr(idea, key)] for key in ("suggestion", "reason", "purpose")
                }, sources=[e.quote for e in idea.evidence], scene=position, v2=bool(profile)) or warning
            warning = check_fields(target_code(language), "staging_generation", {"question": [output.question]},
                                   sources=texts.values(), scene=position, v2=bool(profile)) or warning
    if profile:
        proposal = proposal.model_copy(update={"evidence_warning": warning,
            "parameters": {**proposal.parameters, "qwen_writing_rules": profile.rules_version}})
    return proposal.model_copy(update={"status": "ready", "staging_ideas": ideas,
        "staging_sources": sources, "staging_question": output.question, "model": result.model,
        "prompt_version": PROMPT_VERSION})
