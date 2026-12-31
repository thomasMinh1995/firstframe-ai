"""Durable runs share the project database so adoption is atomic."""
import json
from hashlib import sha256
from datetime import UTC, datetime
from app.application.project_store import ProjectStore, ProjectConflict, ProjectNotFound
from app.application import draft_events, draft_progress as progress
from app.application.language import WritingLanguage, resolve_writing_target

ACTIVE = ("running", "needs_input", "partial", "failed", "interrupted")
MAX_RUNNING_DRAFTS = 4


class SupersededWriter(Exception):
    """A newer worker or a different candidate owns this draft."""


class DraftUnavailable(RuntimeError):
    pass


def check_capacity(connection):
    if connection.execute(
        "SELECT 1 FROM draft_runs WHERE json_extract(data, '$.status') = 'running' "
        "LIMIT 1 OFFSET ?", (MAX_RUNNING_DRAFTS - 1,),
    ).fetchone():
        raise DraftUnavailable("Hàng đợi tạo bản nháp đã đầy. Hãy thử lại sau.")


def active_run(run):
    return run["status"] in ACTIVE and run["adopted_revision"] is None


def now():
    return datetime.now(UTC).isoformat()


def source_key(project):
    return sha256(json.dumps({"brief": project.content_key(),
        "draft_provenance": {k:v.model_dump() for k,v in project.draft_provenance.items()},
        "outline": project.scene_outline.model_dump() if project.scene_outline else None,
        "screenplay": project.screenplay.model_dump(exclude={"writing_language"}) if project.screenplay else None,
    }, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


class DraftRunStore(ProjectStore):
    def connect(self):
        return self._connect()

    def setup(self, c):
        c.execute("CREATE TABLE IF NOT EXISTS draft_runs (id TEXT PRIMARY KEY, project_id TEXT NOT NULL, data TEXT NOT NULL)")
        c.execute(
            "CREATE INDEX IF NOT EXISTS draft_runs_running ON draft_runs(id) "
            "WHERE json_extract(data, '$.status') = 'running'"
        )

    def rows(self, project_id):
        with self.connect() as c:
            self.setup(c)
            return [json.loads(r[0]) for r in c.execute("SELECT data FROM draft_runs WHERE project_id=? ORDER BY rowid DESC", (project_id,))]

    def get_run(self, project_id, run_id):
        with self.connect() as c:
            self.setup(c)
            row = c.execute("SELECT data FROM draft_runs WHERE id=? AND project_id=?", (run_id, project_id)).fetchone()
        if row is None:
            raise ProjectNotFound
        return json.loads(row[0])

    def event_state(self, project_id, run_id, uid):
        # Authorize in the same SQLite snapshot. Keep candidate and provider data out of the feed.
        with self.connect() as c:
            self.setup(c)
            row = c.execute("""
                SELECT json_extract(r.data, '$.source_revision'), json_extract(r.data, '$.status'),
                       coalesce(json_extract(r.data, '$.progress_revision'), 0),
                       json_extract(r.data, '$.candidate_revision')
                FROM draft_runs r JOIN projects p ON p.id = r.project_id
                WHERE p.id=? AND r.id=? AND p.owner_uid IS ?
            """, (project_id, run_id, uid)).fetchone()
        if row is None:
            raise ProjectNotFound
        return row

    def pending_snapshot(self, project_id, run_id, owner_uid):
        """Read the owner, source and private record in a single database snapshot."""
        from app.api.schemas.projects import ProjectResponse
        with self.connect() as c:
            self.setup(c)
            row = c.execute(
                "SELECT r.data, p.data, p.owner_uid FROM draft_runs r JOIN projects p ON r.project_id=p.id "
                "WHERE r.id=? AND p.id=?", (run_id, project_id),
            ).fetchone()
        if not row or row[2] != owner_uid:
            raise ProjectNotFound
        run = json.loads(row[0])
        if (not run.get("pending_scene") or not run.get("review_scenes") or run.get("review_uid") != owner_uid
                or run["status"] != "partial" or run["cancel_requested"] or run["adopted_revision"] is not None):
            raise ProjectNotFound
        project = ProjectResponse.model_validate_json(row[1])
        stale = project.revision != run["source_revision"] or source_key(project) != run["source_content"]
        return run["pending_scene"], run["candidate_revision"], stale

    def create_run(self, project_id, run_id, revision, config, owner, revision_instructions="",
                   *, target_language: WritingLanguage | None = None, review_scenes=False):
        with self.connect() as c:
            self.setup(c)
            c.execute("BEGIN IMMEDIATE")
            old = c.execute("SELECT data FROM draft_runs WHERE id=?", (run_id,)).fetchone()
            if old:
                run = json.loads(old[0])
                if run["project_id"] != project_id or run["source_revision"] != revision or run.get("revision_instructions", "") != revision_instructions:
                    raise ProjectConflict
                return run, False
            row = c.execute("SELECT data,owner_uid FROM projects WHERE id=?", (project_id,)).fetchone()
            if row is None:
                raise ProjectNotFound
            from app.api.schemas.projects import ProjectResponse
            project = ProjectResponse.model_validate_json(row[0])
            if project.revision != revision:
                raise ProjectConflict
            runs = [json.loads(r[0]) for r in c.execute("SELECT data FROM draft_runs WHERE project_id=?", (project_id,))]
            if any(active_run(r) for r in runs) or len(runs) >= 100:
                raise ProjectConflict
            check_capacity(c)
            target = target_language or resolve_writing_target(project.idea, project.response_language)
            # Start from the author's brief, never recycle an old generated artifact.
            candidate = project.model_copy(deep=True)
            candidate.draft = candidate.scene_outline = candidate.screenplay = None
            candidate.draft_provenance = {}
            candidate.feedback = candidate.feedback_source = candidate.reviewed_content = None
            candidate.screenplay_reviews = []
            if revision_instructions.strip():
                candidate.constraints = [*candidate.constraints, revision_instructions]
                candidate.clarifications = dict(project.creator_answers())
                candidate.analysis = None
                candidate.answers = []
            run = dict(id=run_id, project_id=project_id, source_revision=revision,
                source_content=source_key(project), config=config, owner=owner,
                revision_instructions=revision_instructions, affected_scene_ids=[s.id for s in project.screenplay.scenes] if revision_instructions and project.screenplay else [],
                status="running", step="prepare", sending=False, cancel_requested=False,
                created_at=now(), updated_at=now(), candidate_revision=0,
                completed_scenes=0, total_scenes=0, error=None, review_error=None,
                adopted_revision=None, calls=[], candidate=candidate.model_dump(mode="json", exclude={"writing_targets"}), original=None)
            if review_scenes:
                run.update(review_scenes=True, review_uid=row[1])
            run.update(target_language=target, writing_source_key=progress.writing_source_key(run["candidate"], target))
            run.update(progress_version=1, progress_revision=0,
                       workflow_items=[progress.new_item(k) for k in progress.BASE])
            c.execute("INSERT INTO draft_runs VALUES (?,?,?)", (run_id, project_id, json.dumps(run, ensure_ascii=False)))
            return run, True

    def change(self, project_id, run_id, fn, *, repair_claim=None, review_source=False, expected_uid=None):
        with self.connect() as c:
            self.setup(c)
            c.execute("BEGIN IMMEDIATE")
            row = c.execute("SELECT data FROM draft_runs WHERE id=? AND project_id=?", (run_id, project_id)).fetchone()
            if row is None:
                raise ProjectNotFound
            run = json.loads(row[0])
            if repair_claim is not None:
                if (run["status"] != "running" or run["adopted_revision"] is not None
                        or (run["owner"], run["candidate_revision"]) != repair_claim):
                    raise SupersededWriter
                if run["cancel_requested"]:
                    raise InterruptedError("Đã hủy lượt sửa cảnh.")

            def verify_source():
                from app.api.schemas.projects import ProjectResponse
                raw = c.execute("SELECT data,owner_uid FROM projects WHERE id=?", (project_id,)).fetchone()
                if raw is None or (expected_uid is not None and raw[1] != expected_uid):
                    raise ProjectNotFound
                if run.get("review_scenes") and raw[1] != run.get("review_uid"):
                    raise ProjectNotFound
                project = ProjectResponse.model_validate_json(raw[0])
                if project.revision != run["source_revision"] or source_key(project) != run["source_content"]:
                    raise ProjectConflict("Nguồn đã đổi, dừng sửa cảnh.")

            if repair_claim is not None or review_source:
                verify_source()
            previous_status = run["status"]
            revisions = run.get("progress_revision", 0), run["candidate_revision"]
            progress_keys = ("workflow_items", "status", "step", "cancel_requested", "adopted_revision")
            before = json.dumps({k: run.get(k) for k in progress_keys}, sort_keys=True)
            if fn(run) is False and review_source:
                # Exact retry of an acknowledged decision. Keep the saved timestamp.
                return run
            if previous_status != "running" and run["status"] == "running":
                if run.get("review_receipt"):
                    verify_source()
                check_capacity(c)
            if "workflow_items" in run:
                progress.validate_progress(run)
                if before != json.dumps({k: run.get(k) for k in progress_keys}, sort_keys=True):
                    run["progress_revision"] = run.get("progress_revision", 0) + 1
            run["updated_at"] = now()
            c.execute("UPDATE draft_runs SET data=? WHERE id=?", (json.dumps(run, ensure_ascii=False), run_id))
        if previous_status != run["status"] or revisions != (run.get("progress_revision", 0), run["candidate_revision"]):
            draft_events.committed((self.path, project_id, run_id))
        return run

    def recover(self, owner):
        with self.connect() as c:
            self.setup(c)
            rows = list(c.execute("SELECT id,project_id FROM draft_runs"))
        for run_id, project_id in rows:
            run = self.get_run(project_id, run_id)
            if run["status"] != "running" or run["owner"] == owner:
                continue
            def interrupt(r):
                if r["status"] == "running" and r["owner"] != owner:
                    r["status"] = "interrupted"
                    r["error"] = "Tiến trình đã dừng. Phần hoàn tất vẫn giữ; chỉ tiếp tục bước chưa gửi AI."
                    progress.end_items(r, "interrupted", "restart")
            self.change(project_id, run_id, interrupt)

    def adopt(self, project_id, run_id, revision, candidate_revision):
        from app.api.schemas.projects import ProjectResponse
        from app.api.routes.projects import add_version, archive_scene_outline, archive_screenplay, archive_clarifications
        with self.connect() as c:
            self.setup(c)
            c.execute("BEGIN IMMEDIATE")
            row = c.execute("SELECT data FROM draft_runs WHERE id=? AND project_id=?", (run_id, project_id)).fetchone()
            raw = c.execute("SELECT data,owner_uid FROM projects WHERE id=?", (project_id,)).fetchone()
            if row is None or raw is None:
                raise ProjectNotFound
            run, p = json.loads(row[0]), ProjectResponse.model_validate_json(raw[0])
            if run.get("review_scenes") and raw[1] != run.get("review_uid"):
                raise ProjectNotFound
            if run["adopted_revision"] is not None:
                if run["candidate_revision"] != candidate_revision:
                    raise ProjectConflict
                return p
            if (p.revision != revision or source_key(p) != run["source_content"]
                or (run.get("review_receipt") and p.revision != run["source_revision"])
                or run["candidate_revision"] != candidate_revision or run["status"] not in ("ready", "partial")
                or run["cancel_requested"] or run.get("pending_scene")):
                raise ProjectConflict
            draft = ProjectResponse.model_validate(run["candidate"])
            if not draft.screenplay or not any(s.blocks for s in draft.screenplay.scenes):
                raise ProjectConflict
            # Existing unlabelled ready runs stay readable without fabricating a new language.
            if "target_language" in run or "writing_source_key" in run:
                target = progress.run_target(run, None)
                if (not target or draft.screenplay.writing_language != target
                        or draft.idea != p.idea or draft.response_language != p.response_language
                        or any(review.target_language not in (None, target) for review in draft.screenplay_reviews)):
                    raise ProjectConflict
            if run.get("config", {}).get("qwen_writing"):
                from app.application.screenplay_writing import check_draft_choice
                check_draft_choice(run, draft.screenplay)
            add_version(p)
            if (p.analysis, p.answers, p.clarifications) != (draft.analysis, draft.answers, draft.clarifications):
                archive_clarifications(p)
            archive_scene_outline(p)
            archive_screenplay(p)
            for key in ("constraints", "analysis", "answers", "clarifications", "draft", "draft_provenance", "scene_outline", "screenplay"):
                setattr(p, key, getattr(draft, key))
            p.workflow_trace_id = draft.workflow_trace_id
            p.screenplay_reviews.extend(draft.screenplay_reviews)
            p.feedback = p.feedback_source = p.reviewed_content = None
            p.edit_sessions = {}
            p.revision += 1
            p.updated_at = now()
            run["adopted_revision"] = p.revision
            if "workflow_items" in run:
                run["progress_revision"] += 1
            c.execute("UPDATE projects SET revision=?,data=? WHERE id=?", (p.revision, p.model_dump_json(exclude_computed_fields=True), project_id))
            c.execute("UPDATE draft_runs SET data=? WHERE id=?", (json.dumps(run, ensure_ascii=False), run_id))
            return p
