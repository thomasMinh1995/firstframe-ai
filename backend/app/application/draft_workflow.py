"""Sequential, checkpointed drafting for the local single-process application."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from hashlib import sha256
import json
import os
from pathlib import Path
from uuid import uuid4

from pydantic import TypeAdapter, ValidationError
from app.runtime import profile, release, required
from app.core.artifacts import EvaluationArtifact
from app.application import draft_progress as progress
from app.application import semantic_review, writing_profile
from app.application.workflow_tracing import action, draft_trace_id, milestone, TracedStoryProvider, workflow_enabled

from app.api.schemas.projects import (ProjectResponse, StoryDraft, ScenePlanSource, SceneOutline,
    Screenplay, SceneProposal, ScreenplayProposal, ScreenplayReview)
from app.api.schemas.story import AnalysisResponse
from app.api.schemas.screenplays import ScriptScene
from app.api.schemas.provenance import TextProvenance
from app.application.ai_provider import (
    TruncatedOutline, InvalidCompletedReview, MalformedProviderResponseError, ProviderRequestError, ProviderUnavailableError, StructuredResult,
)
from app.application.film_duration import film_duration
from app.application.generated_language import GeneratedLanguageMismatch, MISMATCH, bilingual_ai_enabled, writing_check
from app.application import intent_outline
from app.application.intent_validation import CONFLICT, IntentConflict
from app.application.outline_cuts import outline_cut_problem
from app.application.provenance import ai_draft, scene_fields
from app.application.pending_scene import SceneReviewNeeded
from app.application.project_store import ProjectConflict, ProjectNotFound
from app.application.review_failure import plan_review_failure
from app.application.screenplay_composition import SceneSourceConflict
from app.application.scene_count import SceneCountConflict
from app.application.story_turns import pending_turn
from app.application.scene_suggestions import suggest_scenes
from app.application.screenplay_writing import PROMPT_VERSION as WRITING_PROMPT_VERSION, RejectedRepair, WriterSequenceError, write_scene
from app.application.screenplay_review import PROMPT_VERSION as REVIEW_PROMPT_VERSION, review_scene, review_sources
from app.application.workflow import card_review_guidance, create_story_generation_service
from app.application.draft_run_store import DraftUnavailable, SupersededWriter, now

OWNER = str(uuid4())
POOL = ThreadPoolExecutor(max_workers=2, thread_name_prefix="draft-run")
MAX_AUTO_SCENES = 6


def scene_request(context):
    count = "within the author's scene count; do not impose a minimum of two."
    if not film_duration(context.idea, context.constraints):
        return "Create concise scenes " + count
    return (
        f"Develop visible actions across target_film_seconds {count} Follow scene_pacing when supplied. "
        "Establish the required position of each object before the cut. Name the working part in motion "
        "at each attempt and keep it distinct from anything held steady. Show the work in stages. "
        "After resistance, show what changes in the next approach. When help is allowed, give each "
        "person a concrete contribution before the result. Keep the original setting, people, objects and cuts."
    )


def configuration(providers):
    prompts = Path(__file__).resolve().parents[3] / "domains/short-film/prompts"
    config = {"bilingual_ai": bilingual_ai_enabled(),
        "writing_target_policy": 1, "author_scene_policy": 36, "providers": [asdict(p.metadata) for p in providers],
        "prompts": {str(p.relative_to(prompts)): sha256(p.read_bytes()).hexdigest()
                    for p in sorted(prompts.rglob("*.md"))},
        "writer_prompt_version": WRITING_PROMPT_VERSION, "max_scenes": MAX_AUTO_SCENES}
    config["outline_cast_policy"] = 2
    config["outline_repair_policy"] = 5
    if (os.getenv("FIRSTFRAME_OUTLINE_SEMANTIC_REVIEW") == "true" and len(providers) > 1
            and providers[4 if len(providers) > 4 else 1].metadata.provider == "gemini"):
        config["outline_semantic_review"] = semantic_review.policy()
    # These instructions live outside the prompt files. Only the first provider reviews the plan.
    if config["providers"] and config["providers"][0]["provider"] == "gemini":
        guidance = [card_review_guidance(english=en, trial=config["bilingual_ai"], gemini=True)
                    for en in (False, True)]
        config["gemini_plan_review"] = sha256(json.dumps(guidance).encode()).hexdigest()
    selected = writing_profile.select(providers, bilingual=config["bilingual_ai"])
    if selected is not None:
        config["qwen_writing"] = asdict(selected)
    if profile() == "benchmark":
        config["benchmark"] = {
            "release": release(),
            "metric_version": required("METRIC_VERSION"),
            "dataset_version": required("GOLDEN_DATASET_VERSION"),
        }
    return config


class RunCallLimitReached(ProviderRequestError):
    """A new step needs another slot after cached responses were replayed."""


def _request_key(request):
    return sha256((request.stage + request.instructions + request.input_text
                   + json.dumps(request.response_model.model_json_schema(), sort_keys=True)).encode()).hexdigest()


def _interrupted_review_version(run):
    """Only replay the window between a durable response and publication of its evaluation."""
    if (run["step"] != "plan_review" or run["cancel_requested"] or run.get("plan_review_result") is not None
            or not run["calls"]):
        return
    items = {item["id"]: item for item in run.get("workflow_items", [])}
    review = items.get("plan_review", {})
    plan = items.get("plan", {})
    if (review.get("status") != "interrupted" or review.get("error_code") != "restart"
            or plan.get("status") != "completed" or not plan.get("result")):
        return
    calls = [c for c in run["calls"] if c["stage"] == "evaluation" and not progress.confirmed_rejection(c)]
    if len(calls) != 1 or calls[0] is not run["calls"][-1]:
        return
    receipt, = calls
    if failure := run.get("plan_review_failure"):
        previous = run["calls"][-2] if len(run["calls"]) > 1 else {}
        if (failure.get("stage") != "provider" or previous.get("stage") != "evaluation"
                or previous.get("key") != receipt.get("key")
                or progress.confirmed_rejection(previous) != failure["code"]):
            return
    if ("output" in receipt and not {"invalid_review_sha256", "rejection"}.intersection(receipt)
            and not any(map(progress.unknown_call, run["calls"]))):
        return plan["result"]["candidate_revision"]


class _SupersededReview(Exception):
    """A later worker or an author edit now owns the draft."""


class ReceivedPlanReview:
    """No live provider. A cache miss cannot fall through to an outbound request."""
    def __init__(self, metadata, calls):
        self.metadata = metadata
        self.calls = calls

    def request_structured(self, request):
        key = _request_key(request)
        matches = [c for c in self.calls if c.get("stage") == request.stage and c.get("key") == key
                   and "output" in c and c.get("model") and "rejection" not in c]
        if request.stage not in {"planning", "evaluation"} or len(matches) != 1:
            raise ProviderRequestError("The saved review does not match this request.")
        receipt, = matches
        try:
            output = request.response_model.model_validate(receipt["output"])
        except ValidationError as error:
            raise MalformedProviderResponseError("Invalid stored response.") from error
        milestone("provider_replay", status="replay")
        return StructuredResult(output=output, model=receipt["model"],
                                reported_model=receipt.get("reported_model"))


class RecordedProvider:
    """Reuse a durable received result; never repeat an uncertain model request."""
    def __init__(self, provider, store, project_id, run_id, *, scene_id=None, repair_of=None, claim=None):
        self.scene_id, self.repair_of, self.claim = scene_id, repair_of, claim
        self.provider, self.store, self.project_id, self.run_id = provider, store, project_id, run_id
        self.metadata = provider.metadata

    def request_structured(self, request):
        key = _request_key(request)
        if self.repair_of:
            key = sha256(f"repair-v1:{self.scene_id}:{self.repair_of}:{key}".encode()).hexdigest()
        run = self.store.get_run(self.project_id, self.run_id)
        old = next((c for c in run["calls"] if c["key"] == key and not progress.confirmed_rejection(c)), None)
        if not old and self.repair_of:
            # Older repair hints had a different key. Only replay the single saved
            # correction of this exact original request in this scene and run.
            matches = [c for c in run["calls"] if c.get("repair_of") == self.repair_of
                       and c.get("writer_scene") == self.scene_id and c["stage"] == request.stage]
            if len(matches) == 1 and "output" in matches[0]:
                old = matches[0]
        if old:
            if progress.truncated(old):
                raise TruncatedOutline(old["truncated_sha256"], old["usage"])
            if progress.invalid_review(old):
                raise InvalidCompletedReview("The saved Critic response was unusable.")
            if "output" not in old:
                raise RuntimeError("Lần gọi AI chưa rõ kết quả; không gửi lại tự động.")
            milestone("provider_replay", status="replay", value=old["output"])
            return StructuredResult(output=request.response_model.model_validate(old["output"]), model=old["model"],
                                    reported_model=old.get("reported_model"))
        if request.stage == "planning" and run.get("candidate", {}).get("draft"):
            raise RuntimeError("Không thể phát lại Story Plan đã lưu.")
        if run["cancel_requested"]:
            raise InterruptedError("Đã hủy trước khi gửi AI.")
        def begin(r):
            if r["cancel_requested"]:
                raise InterruptedError("Đã hủy trước khi gửi AI.")
            if self.repair_of:
                # Reserve exactly once under the same lock as the durable send marker.
                receipts = [c for c in r["calls"] if c.get("key") == self.repair_of
                            and c.get("writer_scene") == self.scene_id and "output" in c]
                if (len(receipts) != 1 or any(map(progress.unknown_call, r["calls"]))
                        or any(c.get("writer_scene") == self.scene_id and c.get("repair_of") for c in r["calls"])):
                    raise ProviderRequestError("Không thể gửi lại lượt sửa cảnh.")
            # All draft steps share the durable log, including calls made before a restart.
            limit = self.metadata.parameters.get("max_calls")
            if self.metadata.provider == "gemini" and isinstance(limit, int):
                if any(map(progress.unknown_call, r["calls"])):
                    raise ProviderRequestError("Gemini run stopped or call limit reached.")
                if len(r["calls"]) >= limit:
                    raise RunCallLimitReached("Gemini run stopped or call limit reached.")
            r["sending"] = True
            call = {"key": key, "stage": request.stage, "sent_at": now()}
            if self.scene_id:
                call["writer_scene"] = self.scene_id
            if self.repair_of:
                call["repair_of"] = self.repair_of
            r["calls"].append(call)
        options = {"repair_claim": self.claim} if self.repair_of else {}
        review_call = run.get("review_scenes") and request.stage in {"scene_generation", "screenplay_generation"}
        if review_call and not self.repair_of:
            options["repair_claim"] = self.claim or (run["owner"], run["candidate_revision"])
        self.store.change(self.project_id, self.run_id, begin, **options)
        try:
            result = self.provider.request_structured(request)
        except TruncatedOutline as error:
            if self.metadata.provider != "gemini" or request.stage != "scene_generation":
                raise

            def truncated(r, error=error):
                call = r["calls"][-1]
                if call["key"] != key or "output" in call:
                    raise SupersededWriter
                call.update(truncated_sha256=error.digest, usage=error.usage)
                r["sending"] = False

            self.store.change(self.project_id, self.run_id, truncated, **(options if review_call else {}))
            raise
        except InvalidCompletedReview as error:
            if self.metadata.provider != "gemini" or request.stage != "evaluation" or not error.raw_output:
                raise
            digest = sha256(error.raw_output.encode()).hexdigest()

            def invalid(r):
                r["calls"][-1]["invalid_review_sha256"] = digest
                r["sending"] = False

            self.store.change(self.project_id, self.run_id, invalid)
            raise
        except ProviderUnavailableError as error:
            reason = error.rejection
            retry_at = error.retry_not_before
            # Keep this attempt in the run budget. Only an explicit continue starts a new worker.
            def rejected(r):
                r["calls"][-1]["rejection"] = reason
                if retry_at:
                    r["calls"][-1]["retry_not_before"] = retry_at
                r["sending"] = False
            self.store.change(self.project_id, self.run_id, rejected, **(options if review_call else {}))
            raise

        def received(r):
            call = r["calls"][-1]
            if call["key"] != key or "output" in call:
                raise SupersededWriter
            call.update(output=result.output.model_dump(mode="json"), model=result.model)
            if reported := getattr(result, "reported_model", None):
                call["reported_model"] = reported

        # The same source and worker must own both send and receipt.
        self.store.change(self.project_id, self.run_id, received, **(options if review_call else {}))
        return result


def launch(store, project_id, run_id, providers):
    try:
        return POOL.submit(execute, store, project_id, run_id, providers)
    except RuntimeError as error:
        def interrupt(run):
            run["status"] = "interrupted"
            progress.end_items(run, "interrupted", "restart")

        store.change(project_id, run_id, interrupt)
        raise DraftUnavailable("Chưa thể chạy lượt tạo bản nháp. Hãy thử tiếp tục sau.") from error


def execute(store, project_id, run_id, providers):
    with action("draft_run", draft_trace_id(project_id, run_id)) as trace:
        _execute(store, project_id, run_id, providers, trace)


def _review_failure(run, error, *, plan=False, saving=False, reviewed_revision=None):
    if run["cancel_requested"]:
        return "cancelled", "cancelled"
    if plan:
        revision = run.get("candidate_revision", 0) if reviewed_revision is None else reviewed_revision
        cause = plan_review_failure(error, revision, saving=saving)
        run["plan_review_failure"] = cause
        run["review_error"] = cause["code"]
        if str(error) == "Card review contains an invalid anchor or missing next step.":
            run["review_error"] = "invalid_anchor"
        run["review_error_code"] = MISMATCH if isinstance(error, GeneratedLanguageMismatch) else None
        code = cause["code"] if cause["code"] in ("unsafe_suggestion", MISMATCH) else "review_unavailable"
        return "warning", code
    wrong_language = isinstance(error, GeneratedLanguageMismatch)
    run["review_error"] = MISMATCH if wrong_language else str(error)
    run["review_error_code"] = MISMATCH if wrong_language else None
    return "warning", MISMATCH if wrong_language else "review_unavailable"


def _execute(store, project_id, run_id, providers, trace):
    final = None
    wrapped = [RecordedProvider(p, store, project_id, run_id) for p in providers]
    run = store.get_run(project_id, run_id)
    if run.get("pending_scene") or run.get("review_scenes") and run["status"] != "running":
        return
    p = ProjectResponse.model_validate(run["candidate"])
    p.workflow_trace_id = draft_trace_id(project_id, run_id) if workflow_enabled() else None
    milestone("resume" if run["candidate_revision"] else "brief", timing=p, value=[p.idea, p.constraints, p.answers])

    def checkpoint(step, *, completed=None, active=(), evidence_warning=None, repair_claim=None, **updates):
        def keep(r):
            progress.ensure_progress(r)
            r.update(candidate=p.model_dump(mode="json", exclude={"writing_targets"}), step=step, sending=False, **updates)
            r["candidate_revision"] += 1
            progress.add_scenes(r, p.screenplay)
            for key, artifact_id in (completed or {}).items():
                progress.complete_item(r, key, artifact_id, evidence_warning=evidence_warning)
            for key in active:
                progress.update_item(r, key, "running")
        options = {"repair_claim": repair_claim} if repair_claim else {}
        return store.change(project_id, run_id, keep, **options)

    def mark(key, status, error_code=None):
        def keep(r):
            progress.ensure_progress(r)
            progress.update_item(r, key, status, error_code=error_code)
            if key == "plan_review" and status in {"warning", "skipped"}:
                r["review_error"] = "Góp ý story plan chưa hoàn tất sau gián đoạn."
        store.change(project_id, run_id, keep)

    def cancelled():
        return store.get_run(project_id, run_id)["cancel_requested"]

    review_options = {"review_uncertain": True} if run.get("review_scenes") else {}
    scene = repair_claim = None
    try:
        # A queued worker can outlive the prompt and language policy it was created under.
        config = configuration(providers)
        target = progress.run_target(run, config)
        if config != run["config"] or not target:
            def stop(r):
                r.update(status="interrupted", sending=False, error=progress.CONTINUE_MESSAGES["configuration_changed"])
                progress.end_items(r, "interrupted", "restart")
            final = store.change(project_id, run_id, stop)
            return
        service = create_story_generation_service(wrapped[0], draft_config=config)
        if p.analysis is None:
            checkpoint("clarify", active=("analysis",))
            reasoning = service.analyze(
                p.idea, _constraints(p), answers=p.creator_answers(), response_language=target)
            p.analysis = AnalysisResponse(evidence_warning=getattr(reasoning, "evidence_warning", None),
                target_language=target, artifact_id=reasoning.metadata.artifact_id,
                summary=next((n.content for n in reasoning.notes if n.label == "Analysis summary"), ""),
                missing_information=list(reasoning.open_questions), ai_suggestions=list(getattr(reasoning, "ai_suggestions", ())))
            p.answers = [""] * len(p.analysis.missing_information)
            checkpoint("plan", completed={"analysis": p.analysis.artifact_id}, evidence_warning=p.analysis.evidence_warning)
            if p.analysis.missing_information and not cancelled():
                def wait_for_author(r):
                    r["status"] = "needs_input"
                    progress.update_item(r, "intent", "needs_input")
                final = store.change(project_id, run_id, wait_for_author)
                return
        if cancelled():
            return
        def confirmed_intent(r):
            progress.ensure_progress(r)
            progress.complete_item(r, "analysis", p.analysis.artifact_id)
            progress.complete_item(r, "intent", p.analysis.artifact_id)
        store.change(project_id, run_id, confirmed_intent)
        last = run["calls"][-1] if run["calls"] else {}
        retry_critic = last.get("stage") == "evaluation" and progress.confirmed_rejection(last) is not None
        reviewed_revision = _interrupted_review_version(run) if p.draft is not None else None
        if p.draft is None or retry_critic or reviewed_revision is not None:
            claim = run

            def verify_claim(r):
                if (r["status"] != "running" or r["owner"] != run["owner"]
                        or r["candidate_revision"] != claim["candidate_revision"]
                        or r.get("plan_review_result") is not None or r["cancel_requested"]):
                    raise _SupersededReview
                if reviewed_revision is not None:
                    return reviewed_revision
                plan = next(i for i in r["workflow_items"] if i["id"] == "plan")
                return (plan["result"] or {}).get("candidate_revision", r["candidate_revision"])

            if reviewed_revision is not None:
                replay = ReceivedPlanReview(providers[0].metadata, run["calls"])
                service = create_story_generation_service(replay, draft_config=config)
            elif retry_critic:
                claim = checkpoint("plan_review", active=("plan_review",))
            else:
                checkpoint("plan", active=("plan",))

            def require_reviewable_plan():
                if p.draft and (reason := pending_turn(p.draft)):
                    def skip(r):
                        verify_claim(r)
                        r["review_error"] = None
                        progress.update_item(r, "plan_review", "skipped", error_code="not_run")
                    store.change(project_id, run_id, skip)
                    raise SceneSourceConflict(reason)

            def planned(plan):
                nonlocal claim
                draft = StoryDraft(title=plan.title or ("Phim ngắn" if target == "vi" else "Short film"), logline=plan.logline or "",
                    sections=[dict(title=s.title, purpose=s.purpose, content=s.content) for s in plan.sections])
                if reviewed_revision is not None:
                    if draft != p.draft:
                        raise ProviderRequestError("The candidate differs from the reviewed plan.")
                    require_reviewable_plan()
                    return
                p.draft = draft
                p.draft_provenance = ai_draft(p.draft)
                claim = checkpoint("plan_review", completed={"plan": None}, active=("plan_review",),
                                   evidence_warning=plan.evidence_warning,
                                   pending_turn_reason=getattr(plan, "pending_turn_reason", None))
                milestone("plan_applied", status="applied", timing=p, value=p.draft)
                # An author decision prompt must not be sent to the critic as a story beat.
                require_reviewable_plan()
            if retry_critic:
                require_reviewable_plan()
            saving_review = False
            try:
                planned_run = service.plan(p.idea, p.creator_answers(), _constraints(p), target,
                    on_planned=None if retry_critic else planned, structured_review=True,
                    pending_questions=tuple(p.author_context.unanswered_questions()))
                def save_plan_review(r):
                    revision = verify_claim(r)
                    r["review_error"] = None
                    r["review_error_code"] = None
                    r.pop("plan_review_failure", None)
                    r["plan_review_result"] = TypeAdapter(EvaluationArtifact).dump_python(
                        planned_run.evaluation, mode="json")
                    result = progress.result_ref(r, "plan_review", planned_run.evaluation.metadata.artifact_id)
                    result["candidate_revision"] = revision
                    progress.update_item(r, "plan_review", "completed", result=result)
                saving_review = True
                store.change(project_id, run_id, save_plan_review)
            except (SceneSourceConflict, _SupersededReview, IntentConflict):
                raise
            except Exception as error:
                if p.draft is None:
                    raise
                def failed_plan_review(r, failure=error):
                    revision = verify_claim(r)
                    status, code = _review_failure(r, failure, plan=True, saving=saving_review,
                                                   reviewed_revision=revision)
                    progress.update_item(r, "plan_review", status, error_code=code)
                store.change(project_id, run_id, failed_plan_review)
                if isinstance(error, ProviderUnavailableError):
                    raise
        else:
            # A restart after the plan checkpoint must not invent a successful critic.
            current = store.get_run(project_id, run_id)
            progress.ensure_progress(current)
            critic = next(i for i in current["workflow_items"] if i["id"] == "plan_review")
            if critic["status"] not in {"completed", "warning", "skipped", "unknown"}:
                calls = [c for c in current["calls"] if c["stage"] == "evaluation"]
                if calls:
                    code = "unknown_result" if any(map(progress.unknown_call, calls)) else "review_unavailable"
                    mark("plan_review", "warning", code)
                else:
                    mark("plan_review", "skipped", "not_run")
        if cancelled():
            return
        if p.scene_outline is None:
            if reason := pending_turn(p.draft):
                raise SceneSourceConflict(reason)
            p.scene_outline = SceneOutline(id=str(uuid4()), version=1, scenes=[], source=ScenePlanSource(
                workflow_trace_id=p.workflow_trace_id,
                id=str(uuid4()), project_revision=run["source_revision"], version_id="current",
                draft=p.draft, draft_provenance=p.draft_provenance, context=p.author_context,
                response_language=p.response_language))
            checkpoint("outline")
        outline_warning = None
        record = run.get("outline_review_source")
        approved = []
        if not p.scene_outline.scenes:
            # Allocate slots before the first send. An interrupted replay must
            # recover the same scene IDs without putting IDs in the AI prompt.
            slots = run.get("outline_slots") or [[str(uuid4()) for _ in range(MAX_AUTO_SCENES)] for _ in range(2)]
            pending = checkpoint("outline", active=("outline",), outline_slots=slots)
            wrapped[1].claim = (run["owner"], pending["candidate_revision"])
            proposal = suggest_scenes(SceneProposal(target_language=target, id=str(uuid4()), created_at=now(),
                source_revision=p.revision, source_content=p.content_key(), source_outline=p.scene_outline,
                mode="list", instructions=scene_request(p.scene_outline.source.context)),
                TracedStoryProvider(wrapped[1]), max_scenes=MAX_AUTO_SCENES,
                reviewer=TracedStoryProvider(wrapped[4]) if len(wrapped) > 4 else None,
                draft_config={**config, "outline_slots": slots}, approved=approved, **review_options)
            if len(proposal.scenes) > MAX_AUTO_SCENES:
                raise ValueError("Tạo tự động hỗ trợ tối đa 6 cảnh; không cắt bỏ cảnh. Hãy giữ story plan và tạo lượt mới ngắn hơn; bạn cũng có thể tiếp tục tự viết.")
            from app.application.scene_timing import approved_seconds
            if config.get("qwen_writing"):
                rules = intent_outline.verify_source(p.scene_outline)
                outline_warning = intent_outline.validate(proposal, rules, proposal.scenes, proposal.transitions)
            p.scene_outline.scenes = proposal.scenes
            p.scene_outline.scene_budgets = approved_seconds(p.scene_outline)
            p.scene_outline.provenance = {k: TextProvenance(origin="ai_proposal") for k in scene_fields(proposal.scenes)}
            if approved:
                record = semantic_review.seal(p.scene_outline, proposal.transitions, approved, config)
        if config.get("qwen_writing"):
            intent_outline.verify_source(p.screenplay.source_outline if p.screenplay else p.scene_outline)
        source = p.screenplay.source_outline if p.screenplay else p.scene_outline
        resolved = semantic_review.restore(record, source, p.scene_outline, config)
        if resolved:
            review_options["resolved"] = resolved
        if p.screenplay is None:
            problem = outline_cut_problem(p.scene_outline.source.context, p.scene_outline.scenes, resolved=resolved)
            milestone("cut_check", timing=p, value=p.scene_outline.scenes, status="blocked" if problem else "completed")
            if problem:
                raise SceneSourceConflict(problem)
            p.screenplay = Screenplay(writing_language=target, id=str(uuid4()), version=1, source_revision=p.revision,
                source_outline=p.scene_outline.model_copy(deep=True),
                scenes=[ScriptScene(id=str(uuid4()), source_scene_id=s.id, heading=s.title) for s in p.scene_outline.scenes])
            checkpoint("write", completed={"outline": p.scene_outline.id}, evidence_warning=outline_warning,
                       total_scenes=len(p.scene_outline.scenes), **({"outline_review_source": record} if record else {}))
            milestone("outline_applied", timing=p, value=p.scene_outline.scenes, status="applied")
        else:
            # A resumed Writer may already have an empty screenplay shell.
            source = p.screenplay.source_outline
            if problem := outline_cut_problem(source.source.context, source.scenes, resolved=resolved):
                raise SceneSourceConflict(problem)
        for index, scene in enumerate(p.screenplay.scenes):
            if scene.blocks:
                continue
            if cancelled():
                return
            pending = checkpoint("write", active=(f"write:{scene.id}",))
            repair_claim = None
            with action("writer", scene=scene.id, script=p.screenplay):
                command = ScreenplayProposal(target_language=target, id=str(uuid4()), created_at=now(),
                    source_revision=p.revision, source_content=p.content_key(), source_screenplay=p.screenplay.model_copy(deep=True),
                    source_outline=p.scene_outline, target_scene_id=scene.id, prompt_version=WRITING_PROMPT_VERSION)
                writer = RecordedProvider(providers[2], store, project_id, run_id, scene_id=scene.id,
                                          claim=(run["owner"], pending["candidate_revision"]))
                try:
                    result = write_scene(command, TracedStoryProvider(writer, scene.id), draft_config=config, **review_options)
                except WriterSequenceError as problem:
                    repair_claim = (run["owner"], pending["candidate_revision"])
                    correction = RecordedProvider(providers[2], store, project_id, run_id, scene_id=scene.id,
                                                  repair_of=_request_key(problem.original_request), claim=repair_claim)
                    result = write_scene(command, TracedStoryProvider(correction, scene.id),
                                         draft_config=config, repair=problem, **review_options)
            p.screenplay.scenes[index] = result.scene
            p.screenplay.provenance.update({k: TextProvenance(origin="ai_proposal") for k in scene_fields([result.scene], True)})
            checkpoint("write", completed={f"write:{scene.id}": scene.id}, evidence_warning=result.evidence_warning,
                       repair_claim=repair_claim,
                       completed_scenes=sum(progress.valid_scene(s) for s in p.screenplay.scenes))
            milestone("scene_applied", script=p.screenplay, value=result.scene, status="applied", scene=scene.id)
        # Text is durable and readable before optional reviews begin.
        checkpoint("review", completed={"draft": p.screenplay.id})
        if not cancelled():
            mark("review", "running")
            for scene in p.screenplay.scenes:
                if cancelled():
                    break
                saved_review = next((r for r in p.screenplay_reviews if r.target_scene_id == scene.id and r.status == "ready"), None)
                if saved_review:
                    checkpoint("review", completed={f"review_scene:{scene.id}": saved_review.id})
                    continue
                mark(f"review_scene:{scene.id}", "running")
                try:
                    review = ScreenplayReview(target_language=target, id=str(uuid4()), created_at=now(), source_revision=p.revision,
                        source_content=p.content_key(), source_screenplay=p.screenplay.model_copy(deep=True),
                        source_outline=p.scene_outline, target_scene_id=scene.id, prompt_version=REVIEW_PROMPT_VERSION)
                    review.sources = review_sources(review)
                    with action("feedback", scene=scene.id):
                        p.screenplay_reviews.append(review_scene(review, TracedStoryProvider(wrapped[3], scene.id)))
                    checkpoint("review", completed={f"review_scene:{scene.id}": review.id})
                except Exception as error:
                    def failed_review(r, failure=error):
                        status, code = _review_failure(r, failure)
                        progress.update_item(r, f"review_scene:{scene.id}", status, error_code=code)
                        progress.update_item(r, "review", status, error_code=code)
                        summary = next(i for i in r["workflow_items"] if i["id"] == "review")
                        for item in summary["children"]:
                            if item["status"] == "pending":
                                progress.update_item(r, item["id"], "skipped", error_code="not_run")
                    store.change(project_id, run_id, failed_review)
                    break
        def finish(r):
            r.update(status="cancelled" if r["cancel_requested"] else "ready", step="done", sending=False)
            r["original"] = r["original"] or r["candidate"]
            summary = next(i for i in r["workflow_items"] if i["id"] == "review")
            if all(i["status"] == "completed" for i in summary["children"]):
                progress.complete_item(r, "review", p.screenplay.id)
            if r["cancel_requested"]:
                progress.end_items(r, "cancelled", "cancelled")
        final = store.change(project_id, run_id, finish)
    except SceneReviewNeeded as problem:
        claim = (run["owner"], pending["candidate_revision"])
        try:
            final = store.change(project_id, run_id, problem.pause, repair_claim=claim)
        except (SupersededWriter, InterruptedError):
            return
        except (ProjectConflict, ProjectNotFound):
            def stale(r):
                if (r["owner"], r["candidate_revision"]) != claim or r["status"] != "running":
                    raise SupersededWriter
                r.update(status="partial", source_conflict=True, error="Nguồn đã đổi.", sending=False)
                progress.end_items(r, "failed", "provider_error")
            try:
                final = store.change(project_id, run_id, stale)
            except SupersededWriter:
                return
    except (_SupersededReview, SupersededWriter):
        return
    except Exception as error:
        def failed(r, error=error):
            if run.get("review_scenes") and (r["owner"] != run["owner"] or r["status"] != "running"):
                raise SupersededWriter
            uncertain = any(map(progress.unknown_call, r["calls"]))
            r.update(status="cancelled" if r["cancel_requested"] else "interrupted" if uncertain else "partial" if p.draft else "failed",
                error=str(error), source_conflict=isinstance(error, SceneSourceConflict), sending=uncertain)
            if (isinstance(error, MalformedProviderResponseError) and not uncertain
                    and not r["cancel_requested"] and r["step"] == "write" and r["calls"]):
                last = r["calls"][-1]
                if last.get("repair_of") and "output" in last and last.get("writer_scene") == getattr(scene, "id", None):
                    if (r["owner"], r["candidate_revision"]) != repair_claim:
                        raise SupersededWriter
                    r["repair_failure"] = {
                        "scene": scene.id, "revision": r["candidate_revision"],
                        "reason": error.reason if isinstance(error, RejectedRepair) else "invalid",
                    }
            if isinstance(error, semantic_review.UncertainReview):
                r["outline_review_block"] = "outline_uncertain"
            elif (r["step"] == "outline" and r["config"].get("outline_semantic_review")
                    and r["calls"] and r["calls"][-1]["stage"] == "outline_cut_review"):
                if isinstance(error, MalformedProviderResponseError):
                    r["outline_review_block"] = "outline_review_invalid"
            if isinstance(error, RunCallLimitReached):
                r["call_limit_reached"] = True
            r["outline_rejected"] = r["step"] == "outline" and isinstance(error, (SceneCountConflict, SceneSourceConflict))
            if r["outline_rejected"] and isinstance(error, SceneCountConflict) and error.outline_hints:
                r["outline_hints"] = error.outline_hints
            code = "outline_rejected" if r["outline_rejected"] else "provider_error"
            if isinstance(error, GeneratedLanguageMismatch) and not uncertain and not r["cancel_requested"]:
                code = MISMATCH
                r.update(error_code=code, error=code)
            if isinstance(error, IntentConflict) and not uncertain and not r["cancel_requested"]:
                code = CONFLICT
                r.update(error_code=code, error=code, error_params=error.params)
            progress.end_items(r, "cancelled" if r["cancel_requested"] else "interrupted" if uncertain else "failed",
                               "cancelled" if r["cancel_requested"] else "unknown_result" if uncertain else code)
        try:
            final = store.change(project_id, run_id, failed)
        except SupersededWriter:
            return
    finally:
        if cancelled():
            def finish_cancel(r):
                r["status"] = "cancelled"
                progress.end_items(r, "cancelled", "cancelled")
            final = store.change(project_id, run_id, finish_cancel)
        if final:
            if final["status"] in {"cancelled", "interrupted"}:
                writing_check("draft_run", "interrupted", final.get("target_language"))
            trace.result = final["status"]
            milestone("draft_result", status=final["status"], value=final["candidate_revision"])


def _constraints(p):
    from app.core.artifacts import Constraint
    return tuple(Constraint(name=f"constraint-{i}", value=v) for i, v in enumerate(p.constraints))
