"""One project and one immutable source per confirmed request, scoped to its owner."""

import json
from hashlib import sha256

from app.api.schemas.projects import ProjectResponse
from app.api.schemas.pdf_import import PdfImport
from app.api.schemas.screenplay_import import ScreenplayImport
from app.application.import_project import build_project
from app.application.project_store import ProjectConflict, ProjectNotFound, ProjectStore


def _scope(owner: str | None):
    if owner is None:
        return "local"
    if not owner.strip():
        raise ValueError("Missing import owner")
    return "user:" + owner


def _ensure(db):
    db.execute("""CREATE TABLE IF NOT EXISTS screenplay_imports (
        project_id TEXT PRIMARY KEY NOT NULL, scope TEXT NOT NULL, request_id TEXT NOT NULL,
        fingerprint TEXT NOT NULL, source TEXT NOT NULL, created_at TEXT NOT NULL,
        UNIQUE(scope, request_id))""")
    db.execute("""CREATE TRIGGER IF NOT EXISTS delete_screenplay_import
        AFTER DELETE ON projects BEGIN
        DELETE FROM screenplay_imports WHERE project_id = OLD.id; END""")


def _source(request, project):
    script = project.screenplay
    mapping = []
    for row in request.segments:
        ref = row.model_dump(by_alias=True, exclude_none=True)
        if row.scene is not None:
            scene = script.scenes[row.scene]
            ref.update(scene_id=scene.id, source_scene_id=scene.source_scene_id)
            if row.block is not None:
                ref["block_id"] = scene.blocks[row.block].id
        mapping.append(ref)
    extra = {}
    if isinstance(request, PdfImport):
        extra = {
            "decoder_version": request.decoder_version,
            "page_ends": request.page_ends,
            "edits": [edit.model_dump() for edit in request.edits],
        }
    return {
        **extra,
        "schema_version": request.schema_version,
        "parser_version": request.parser_version,
        "format": request.format,
        "raw_text": request.raw_text,
        "mapping": mapping,
        "decisions": [
            item.model_dump(by_alias=True, exclude_none=True) for item in request.decisions
        ],
        "screenplay": script.model_dump(),
        "version_id": project.import_version_id,
    }


class ImportStore:
    def __init__(self, projects: ProjectStore):
        self.projects = projects

    def create(self, request: ScreenplayImport | PdfImport, owner: str | None) -> tuple[ProjectResponse, bool]:
        scope = _scope(owner)
        fingerprint = sha256(
            request.model_dump_json(by_alias=True, exclude_none=True).encode()
        ).hexdigest()
        # Validate before acquiring the database write lock. Never save a supplied project.
        project = build_project(request)
        data = project.model_dump_json(exclude_computed_fields=True)
        source = json.dumps(_source(request, project), ensure_ascii=False)
        with self.projects._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            _ensure(db)
            existing = db.execute(
                """SELECT i.fingerprint,p.data,p.owner_uid
                 FROM screenplay_imports i JOIN projects p ON i.project_id=p.id
                 WHERE i.scope=? AND i.request_id=?""",
                (scope, request.request_id),
            ).fetchone()
            if existing:
                if existing[0] != fingerprint or existing[2] != owner:
                    raise ProjectConflict
                return ProjectResponse.model_validate_json(existing[1]), False
            db.execute(
                "INSERT INTO projects(id,revision,data,owner_uid) VALUES (?,?,?,?)",
                (project.id, project.revision, data, owner),
            )
            db.execute(
                """INSERT INTO screenplay_imports
                 (project_id,scope,request_id,fingerprint,source,created_at)
                 VALUES (?,?,?,?,?,?)""",
                (project.id, scope, request.request_id, fingerprint, source, project.updated_at),
            )
        return project, True

    def lookup(self, request_id: str, owner: str | None) -> str:
        with self.projects._connect() as db:
            _ensure(db)
            row = db.execute(
                """SELECT p.id FROM screenplay_imports i JOIN projects p
                    ON i.project_id=p.id WHERE i.scope=? AND i.request_id=? AND p.owner_uid IS ?""",
                (_scope(owner), request_id, owner),
            ).fetchone()
            if not row:
                raise ProjectNotFound
            return row[0]

    def source(self, project_id: str, owner: str | None) -> dict:
        with self.projects._connect() as db:
            _ensure(db)
            row = db.execute(
                """SELECT i.source FROM screenplay_imports i JOIN projects p
                ON i.project_id=p.id WHERE p.id=? AND p.owner_uid IS ?""",
                (project_id, owner),
            ).fetchone()
            if not row:
                raise ProjectNotFound
            return json.loads(row[0])
