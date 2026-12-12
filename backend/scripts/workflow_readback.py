"""Read only checkpoint metadata on the staging backend. Never trigger generation."""

import argparse
import json
import re

from app.application.workflow_tracing import workflow_client
from app.runtime import profile

EVENTS = {"brief", "plan_applied", "outline_ready", "outline_applied", "cut_check",
          "screenplay_generation", "scene_applied", "selection", "pdf"}
HASHES = {"value_sha256", "scene_sha256", "images_sha256", "selection_sha256", "pdf_sha256"}


def readback(client, project, trace_id):
    if not re.fullmatch("[0-9a-f]{32}", trace_id) or [p.name for p in client.api.projects.get().data] != [project]:
        raise ValueError("Check project and trace ID")
    observations, seen, cursor = [], set(), None
    while True:
        page = client.api.observations.get_many(
            trace_id=trace_id, fields="core,basic,metadata,trace_context", limit=100, cursor=cursor,
        )
        for row in page.data:
            if row.name not in EVENTS:
                continue
            meta = row.metadata or {}
            filtered = {k: v for k, v in meta.items() if k in HASHES and re.fullmatch("[0-9a-f]{64}", str(v))}
            if meta.get("status") in ("applied", "completed", "failed", "blocked", "partial", "interrupted"):
                filtered["status"] = meta["status"]
            observations.append({
                "id": row.id, "trace_id": row.trace_id, "name": row.name, "start_time": row.start_time.isoformat(),
                "release": row.release, "environment": row.environment, "metadata": filtered,
            })
        cursor = page.meta.cursor
        if not cursor:
            return {"trace_id": trace_id, "observations": observations}
        if cursor in seen:
            raise ValueError("Repeated cursor")
        seen.add(cursor)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--trace-id", required=True)
    args = parser.parse_args()
    if profile() != "staging" or not (client := workflow_client()):
        raise SystemExit("Staging tracing unavailable")
    try:
        print(json.dumps(readback(client, args.project, args.trace_id)))
    except Exception as error:
        raise SystemExit(f"Readback failed ({type(error).__name__})") from None
    finally:
        client.shutdown()
