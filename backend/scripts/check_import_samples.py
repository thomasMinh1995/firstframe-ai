"""Replay only the synthetic JSON from frontend/tests/import-acceptance.cjs."""

import json
import os
import sqlite3
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


def main(samples: Path):
    rows = json.loads(samples.read_text(encoding="utf-8"))
    assert len(rows) == 24
    with TemporaryDirectory(prefix="firstframe-import-") as directory:
        root = Path(directory)
        os.environ.update(
            AUTH_MODE="local",
            PYTHON_DOTENV_DISABLED="1",
            FIRSTFRAME_SCREENPLAY_IMPORT="true",
            AI_PROVIDER="disabled",
            DATASET_DIR=str(root / "datasets"),
        )
        from fastapi.testclient import TestClient

        from app.api.routes import projects
        from app.application.project_store import ProjectStore
        from app.main import create_app

        database = root / "new.db"
        with patch.object(projects, "get_project_store", lambda: ProjectStore(database)):
            client = TestClient(create_app())
            endpoint = "/api/screenplay-imports"
            for row in rows:
                response = client.post(endpoint, json=row)
                assert response.status_code == 201
                project = response.json()
                source_url = "/api/projects/" + project["id"] + "/import-source"
                source = client.get(source_url).json()
                assert row["raw_text"] == source["raw_text"]
                assert source["screenplay"] == project["screenplay"]
                for actual, expected in zip(
                    project["screenplay"]["scenes"], row["reviewed"]["scenes"], strict=True
                ):
                    assert actual["heading"] == expected["heading"]
                    assert [
                        {k: b[k] for k in ("kind", "speaker", "text")} for b in actual["blocks"]
                    ] == expected["blocks"]

            backup = root / "backup.db"
            with sqlite3.connect(database) as src, sqlite3.connect(backup) as dest:
                src.backup(dest)
            database = root / "restored.db"
            with sqlite3.connect(backup) as src, sqlite3.connect(database) as dest:
                src.backup(dest)
            os.environ["FIRSTFRAME_SCREENPLAY_IMPORT"] = "false"
            assert len(client.get("/api/projects").json()) == 24
            assert client.post(endpoint, json=row).status_code == 404
            assert client.get(source_url).json() == source
            assert client.get(endpoint + "/" + row["request_id"]).json() == {
                "project_id": project["id"]
            }
            print("24 imports match preview. Restore, disabled creation and source lookup passed.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
