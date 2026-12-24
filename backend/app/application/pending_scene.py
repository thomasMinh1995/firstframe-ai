"""Only normalized scene fields can cross the draft review boundary."""
from app.application import draft_progress as progress
from app.application.project_store import ProjectConflict


class SceneReviewNeeded(Exception):
    """Pause only after all independent checks have accepted this content."""

    def __init__(self, decision, *, scene=None, scenes=None, transitions=None):
        super().__init__("Author review required")
        if decision.verdict != "UNCERTAIN":
            raise ValueError("Expected unresolved evidence")
        self.record = dict(step="write" if scene else "outline", number=decision.scene,
                           verdict=decision.verdict, reason=decision.reason,
                           requirement=decision.requirement, block=decision.block_number)
        if scene:
            if not progress.valid_scene(scene):
                raise ValueError("Incomplete scene")
            self.record.update(scene=scene.model_dump(mode="json"))
        else:
            self.record.update(scenes=[s.model_dump(mode="json") for s in scenes], transitions=transitions)

    def pause(self, run):
        record = self.record
        if (run["step"] != record["step"] or run.get("pending_scene") or not run.get("review_scenes")
                or not run["calls"] or "output" not in run["calls"][-1]):
            raise ProjectConflict
        item = "outline"
        if record["step"] == "write":
            scene = record["scene"]
            target = run["candidate"]["screenplay"]["scenes"][record["number"] - 1]
            if scene["id"] != target["id"] or target["blocks"]:
                raise ProjectConflict
            item = "write:" + target["id"]
        elif run["candidate"]["scene_outline"]["scenes"]:
            raise ProjectConflict
        run["candidate_revision"] += 1
        run.update(status="partial", pending_scene=record, sending=False, error=None)
        progress.update_item(run, item, "needs_input")


def action_texts(record):
    """Only action prose is editable. Never accept IDs, speakers, headings or sources."""
    if record["step"] == "outline":
        return [record["scenes"][record["number"] - 1]["action"]]
    return [b["text"] for b in record["scene"]["blocks"] if b["kind"] == "action"]


def checked_copy(run, actions):
    """Normalize an isolated copy against the frozen source without calling any provider."""
    from copy import deepcopy
    from app.api.schemas.projects import ProjectResponse
    from app.application.language import resolve_response_language

    if not progress.run_target(run, run["config"]):
        raise ProjectConflict
    record = deepcopy(run["pending_scene"])
    original = action_texts(record)
    if len(actions) != len(original) or not actions or any(not t.strip() or len(t) > 10000 for t in actions):
        raise ValueError("Invalid action count or text")
    project = ProjectResponse.model_validate(run["candidate"])
    language = resolve_response_language(project.idea, run["target_language"])
    if record["step"] == "outline":
        record["scenes"][record["number"] - 1]["action"] = actions[0]
        result = _check_outline(run, record, project, language)
    else:
        edits = iter(actions)
        for block in record["scene"]["blocks"]:
            if block["kind"] == "action":
                block["text"] = next(edits)
        result = _check_writer(run, record, project, language)
    if not result or result.requirement != record["requirement"] or result.scene != record["number"]:
        raise ProjectConflict
    changed = {i for i, (a, b) in enumerate(zip(original, actions, strict=True)) if a != b}
    record.update(verdict=result.verdict, reason=result.reason, block=result.block_number,
                  edited=sorted(changed.union(record.get("edited", []))))
    return record


def _check_outline(run, record, project, language):
    from app.api.schemas.scenes import Scene
    from app.application import intent_outline
    from app.application.outline_cuts import author_texts, outline_cut_problem
    from app.application.provenance import scene_fields
    from app.application.scene_suggestions import _check_scene
    from app.application.screenplay_writing import validate_writing_language

    outline = project.scene_outline
    context = outline.source.context
    scenes = [Scene.model_validate(row) for row in record["scenes"]]
    links = record["transitions"]
    config = run["config"]
    if project.screenplay or outline.scenes or len(scenes) > config["max_scenes"]:
        raise ProjectConflict
    validate_writing_language(scenes[record["number"] - 1].action, outline.source.model_dump_json())
    if config["bilingual_ai"]:
        for i, scene in enumerate(scenes, 1):
            _check_scene(scene, links[scene.id], i, language, author_texts(context), v2=bool(config.get("qwen_writing")))
    if config.get("qwen_writing"):
        rules = intent_outline.verify_source(outline)
        intent_outline.timeline(rules, scenes, set(scene_fields(scenes)), links)
    findings = []
    issue = outline_cut_problem(context, scenes, transitions=links, decisions=findings, defer_uncertain=True)
    if not issue and findings and findings[0].verdict == "PASS":
        issue = outline_cut_problem(context, scenes)
    if not findings or (issue and issue != findings[0].message):
        raise ValueError("Independent outline conflict")
    return findings[0]


def _check_writer(run, record, project, language):
    from app.api.schemas.projects import ScreenplayProposal
    from app.api.schemas.screenplays import ScriptScene, WrittenScene
    from app.application import author_evidence, intent_outline, screenplay_writing as writing
    from app.application.scene_sequence import SequenceViolation

    position = record["number"] - 1
    script = project.screenplay
    scene = ScriptScene.model_validate(record["scene"])
    written = WrittenScene(heading=scene.heading, blocks=[b.model_dump(exclude={"id"}) for b in scene.blocks])
    target = script.scenes[position]
    source = script.source_outline.scenes[position]
    if target.blocks or (scene.id, scene.source_scene_id) != (target.id, source.id):
        raise ProjectConflict
    config = run["config"]
    command = ScreenplayProposal(id=run["id"], created_at=run["created_at"], source_revision=project.revision,
        source_content=project.content_key(), source_screenplay=script, source_outline=project.scene_outline,
        target_scene_id=scene.id, target_language=run["target_language"], prompt_version=config["writer_prompt_version"])
    writing.validate_writing_language(written.model_dump(), script.source_outline.model_dump_json())
    if config["bilingual_ai"]:
        evidence = None
        if config.get("qwen_writing"):
            intent_outline.verify_source(script.source_outline)
            evidence = author_evidence.from_screenplay(script, position=position)
        writing._check_written(command, target, source, scene, language, position, evidence=evidence)
    findings = []
    try:
        issue = writing._scene_order_error(script, target, scene, decisions=findings)
    except SequenceViolation as error:
        return error.decision
    if issue or not findings:
        raise ValueError("Independent screenplay conflict")
    return findings[0]


def enabled():
    import os
    return os.getenv("FIRSTFRAME_PENDING_SCENES", "false") == "true"


def decide(run, revision, action, actions, fingerprint):
    """Mutate a single run inside its source-checked transaction. No worker launch."""
    if (run["status"] != "partial" or run["cancel_requested"] or run["adopted_revision"] is not None
            or not run.get("review_scenes")):
        raise ProjectConflict
    if revision + 1 == run["candidate_revision"] and fingerprint == run.get("review_receipt"):
        return False
    record = run.get("pending_scene")
    if not record or revision != run["candidate_revision"] or record["step"] != run["step"]:
        raise ProjectConflict
    if action != "discard" and not enabled():
        raise ProjectConflict
    if (action == "check") != (actions is not None):
        raise ValueError("Supply text only for a local check")
    run["candidate_revision"] += 1
    if action == "check":
        run["pending_scene"] = checked_copy(run, actions)
        run["progress_revision"] += 1
    elif action == "discard":
        progress.end_items(run, "skipped", "not_run")
        run["pending_discarded"] = True
        del run["pending_scene"]
    elif action == "use" and record["verdict"] == "PASS":
        verified = checked_copy(run, action_texts(record))
        if verified["verdict"] != "PASS":
            raise ProjectConflict
        _accept(run, verified)
        del run["pending_scene"]
    else:
        raise ProjectConflict
    run["review_receipt"] = fingerprint


def _accept(run, record):
    from app.api.schemas.projects import ProjectResponse
    from app.api.schemas.scenes import Scene
    from app.api.schemas.screenplays import ScriptScene
    from app.application.provenance import TextProvenance, scene_fields
    from app.application.scene_timing import approved_seconds

    def attribute(fields, changed):
        return {key: TextProvenance(origin="author_input" if key in changed else "ai_proposal") for key in fields}

    p = ProjectResponse.model_validate(run["candidate"])
    position = record["number"] - 1
    if record["step"] == "outline":
        outline = p.scene_outline
        outline.scenes = [Scene.model_validate(s) for s in record["scenes"]]
        outline.scene_budgets = approved_seconds(outline)
        changed = {f"m2:{outline.scenes[position].id}:action"} if record["edited"] else set()
        outline.provenance = attribute(scene_fields(outline.scenes), changed)
        progress.complete_item(run, "outline", outline.id)
        run["total_scenes"] = len(outline.scenes)
    else:
        scene = ScriptScene.model_validate(record["scene"])
        p.screenplay.scenes[position] = scene
        blocks = [b for b in scene.blocks if b.kind == "action"]
        changed = {f"block:{blocks[i].id}:text" for i in record["edited"]}
        p.screenplay.provenance.update(attribute(scene_fields([scene], True), changed))
        run["completed_scenes"] = sum(progress.valid_scene(s) for s in p.screenplay.scenes)
        progress.complete_item(run, f"write:{scene.id}", scene.id)
    candidate = p.model_dump(mode="json", exclude={"writing_targets"})
    ProjectResponse.model_validate(candidate)
    run["candidate"] = candidate
