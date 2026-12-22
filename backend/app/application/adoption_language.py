"""Recheck unedited AI text at adoption, including previews saved before the trial."""
from app.application.generated_language import bilingual_ai_enabled, check_generated
from app.application.outline_cuts import author_texts
from app.application.screenplay_composition import sentences


def check_staging_choice(proposal, idea, value):
    v2 = bool(proposal.parameters.get("qwen_writing_rules"))
    if not ((v2 or bilingual_ai_enabled()) and proposal.target_language and value == idea.suggestion):
        return
    number = next(i for i, s in enumerate(proposal.source_outline.scenes, 1) if s.id == proposal.target_scene_id)
    check_generated(proposal.target_language, "staging_generation", {"suggestion": [value]},
                    sources=[e.quote for e in idea.evidence], scene=number, v2=v2)


def check_outline_choice(proposal, accepted):
    if proposal.parameters.get("qwen_writing_rules"):
        from app.application.intent_outline import accept
        accept(proposal, accepted)
    if not ((proposal.parameters.get("qwen_writing_rules") or bilingual_ai_enabled()) and proposal.target_language):
        return
    generated = {s.id: s for s in proposal.scenes}
    sources = [*author_texts(proposal.source_outline.source.context), proposal.instructions]
    for number, scene in enumerate(accepted, 1):
        if original := generated.get(scene.id):
            fields = {k: [getattr(scene, k)] for k in ("title", "location", "time", "goal", "purpose", "action")
                      if getattr(scene, k) == getattr(original, k)}
            if proposal.parameters.get("qwen_writing_rules") and "action" in fields:
                fields["transition"] = [proposal.transitions.get(scene.id, "")]
            check_generated(proposal.target_language, "scene_generation", fields, sources=sources, scene=number,
                            v2=bool(proposal.parameters.get("qwen_writing_rules")))


def check_screenplay_choice(proposal, accepted):
    if not proposal.parameters.get("qwen_writing_rules") and not (bilingual_ai_enabled() and proposal.target_language):
        return
    script = proposal.source_screenplay
    number, before = next((i, s) for i, s in enumerate(script.scenes, 1) if s.id == proposal.target_scene_id)
    source = next(s for s in script.source_outline.scenes if s.id == before.source_scene_id)
    generated = {b.id: b for b in proposal.scene.blocks}
    scoped = proposal.scope == "blocks"
    if proposal.parameters.get("qwen_writing_rules"):
        from app.application.author_evidence import from_screenplay
        from app.application.language import resolve_response_language
        from app.application.screenplay_writing import _check_written

        whole = accepted == proposal.scene
        fixed_blocks = {(b.kind, b.speaker, b.text) for b in generated.values() if not scoped or b.id in proposal.block_ids}
        ids = [b.id for b in accepted.blocks if (not scoped or b.id in proposal.block_ids)
               and (b.kind, b.speaker, b.text) in fixed_blocks]
        generated.update((b.id, b) for b in accepted.blocks if b.id in ids)
        if whole or ids:
            command = proposal if whole else proposal.model_copy(update={"scope": "blocks", "block_ids": ids})
            rows = from_screenplay(script, instructions=proposal.instructions, position=number - 1, blocks=proposal.block_ids)
            language = resolve_response_language(script.source_outline.source.context.idea, proposal.target_language)
            # The language pass below excludes approved beats copied verbatim.
            _check_written(command, before, source, accepted, language, number - 1, additions={}, evidence=rows)
    fields = {"action": [], "dialogue": []}
    if not scoped and accepted.heading == proposal.scene.heading and accepted.heading not in (before.heading, source.title):
        fields["heading"] = [accepted.heading]
    # Paced scenes and compositions can include previously approved author beats verbatim.
    fixed = proposal.parameters.get("approved_action_count") or proposal.parameters.get("composition")
    for block in accepted.blocks:
        original = generated.get(block.id)
        if (scoped and block.id not in proposal.block_ids) or not original or block.text != original.text:
            continue
        text = block.text
        if fixed and original.kind == "action":
            for beat in sentences(source.action):
                text = text.replace(beat, " ", 1)
        fields[original.kind].append(text)
    sources = [*author_texts(script.source_outline.source.context), source.action, proposal.instructions,
               *(b.text for b in before.blocks if not scoped or b.id in proposal.block_ids)]
    check_generated(proposal.target_language, "screenplay_generation", fields, sources=sources, scene=number,
                    v2=bool(proposal.parameters.get("qwen_writing_rules")))
