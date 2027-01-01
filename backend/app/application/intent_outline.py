"""Validate one outline timeline without counting goals or a synopsis as events."""
from dataclasses import replace

from app.application.author_evidence import from_context, from_outline, passages, relevant
from app.application.intent_validation import WARNING, IntentConflict, check_plan, check_rows
from app.application.outline_cuts import outline_cut_problem
from app.application.provenance import draft_fields, scene_fields
from app.application.screenplay_context import check_context_budget, request_context_size

STAGE = "scene_generation"
COMPACT = """
Use only the input as story material. Preserve the author's cast, names, choices, silence,
exact words, action order and objects. Do not resolve an open decision. Leave questions open.
Suggest feeling through action, sound or silence. Overlap compatible gestures only where order
allows. Tie any speech to a goal. Skip filler.
List the ordered scenes within scene_count, or develop just the target, or append one scene at
insertion_context as requested. No extra scenes or IDs. Give each a title, visible action and
purpose. In a repair, follow handoff_feedback and preserve_scenes including transitions.
Keep author_scene_requirements at their assigned scene. Never repeat an earlier transfer
or act out a later event. Stop exactly at each cut including in transition. Follow scene_pacing.
If reserved_final_dialogue is supplied, return closing_speaker and leave the line for the app.
"""


def _generated(fields, provenance):
    return fields.keys() - {ref for ref, item in provenance.items() if item.is_author_choice}


def verify_source(outline):
    plan = outline.source
    sources = from_context(plan.context, draft=plan.draft, provenance=plan.draft_provenance)
    check_plan(sources, plan.draft.logline, plan.draft.sections,
               changed=_generated(draft_fields(plan.draft), plan.draft_provenance))
    rules = from_outline(outline)
    if outline.scenes:
        timeline(rules, outline.scenes, _generated(scene_fields(outline.scenes), outline.provenance), {})
    return rules


def timeline(rules, scenes, changed, links):
    events, unclear = [], False
    for i, scene in enumerate(scenes, 1):
        key = f"m2:{scene.id}:"
        events.extend(passages(key + "action", scene.action, scene=i))
        if scene.id in links:
            events.extend(passages(key + "transition", links[scene.id], scene=i))
            changed.add(key + "transition")
        for field in ("goal", "purpose"):
            if key + field in changed and (text := getattr(scene, field)):
                unclear |= check_rows(rules, passages(key + field, text, scene=i), STAGE, field)
    unclear |= check_rows(rules, events, STAGE, "action", changed=changed)
    return WARNING if unclear else None


def position_of(proposal):
    if proposal.mode == "list":
        return None
    old = proposal.source_outline.scenes
    pos = next((i for i, s in enumerate(old, 1) if s.id == proposal.target_scene_id), len(old))
    return pos + (proposal.mode == "append")


def requirements(proposal, *, automatic=False):
    rules = verify_source(proposal.source_outline)
    pos = position_of(proposal)
    if proposal.mode == "append":
        rules = tuple(replace(r, scene=r.scene + 1) if r.source_ref.startswith("m2:") and r.scene >= pos
                      else r for r in rules)
    if not automatic:
        rules += tuple(replace(r, scene=pos) if r.scene is None else r
                       for r in passages("instructions", proposal.instructions))
    return rules


def validate(proposal, rules, candidates, links):
    combined = list(proposal.source_outline.scenes)
    if pos := position_of(proposal):
        combined[pos - 1:pos - 1 + (proposal.mode == "develop")] = candidates
    else:
        combined = candidates
    return timeline(rules, combined, set(scene_fields(candidates)), links)


def accept(proposal, accepted):
    rules = requirements(proposal)
    original = scene_fields(proposal.scenes)
    changed = {k for k, v in scene_fields(accepted).items() if k in original and v == original[k]}
    links = {k: v for k, v in proposal.transitions.items() if f"m2:{k}:action" in changed}
    timeline(rules, accepted, changed, links)
    for i, scene in enumerate(accepted, 1):
        if f"m2:{scene.id}:action" in changed and outline_cut_problem(
            proposal.source_outline.source.context, accepted, target=i, transitions=links
        ):
            raise IntentConflict(STAGE, "action", i)


def narrow(proposal, rules, data):
    pos = position_of(proposal)
    if not pos:
        return
    # Keep the target and its immediate neighbours, including both sides of an insertion.
    key = "reference_scenes" if proposal.mode == "append" else "scenes"
    data[key] = data[key][max(0, pos - 2):pos + (proposal.mode == "develop")]
    total = len(proposal.source_outline.scenes) + (proposal.mode == "append")
    data["focus_scene"] = pos
    data["author_intent"] = [r.text for r in relevant(rules, pos - 1)
                             if r.source_ref.startswith(("idea", "constraint:", "clarification:", "answer:"))]
    for section in data["story_plan"]["sections"]:
        content = section["content"]
        parts = list(passages("content", content))
        if any(r.scene and r.scene != pos for r in parts):
            section["content"] = " ".join(r.text for r in relevant(parts, pos - 1))
    for key in ("author_scene_requirements", "author_cut_instructions", "author_action_cuts"):
        if key in data:
            data[key] = {k: v for k, v in data[key].items() if k == str(pos) or (k == "final" and pos == total)}


def bounded(request, provider, fallback=None):
    if fallback:
        size, budget = request_context_size(request, provider)
        if size > budget:
            request = replace(request, instructions=fallback)
    check_context_budget(request, provider)
    return request
