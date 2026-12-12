"""Match saved checkpoints with metadata-only Langfuse observations."""

import re
from datetime import datetime

from app.application.workflow_tracing import fingerprints


def checkpoint(name, status="completed", **values):
    hashes = fingerprints(**values)
    if len(hashes) != len(values):
        raise ValueError("missing_input")
    return name, {"status": status, **hashes}


def checkpoints(stage, snapshot, pdf):
    if stage == "brief":
        values = [snapshot["idea"], snapshot["constraints"]]
        if "answers" in snapshot:
            values.append(snapshot["answers"])
        return [checkpoint("brief", value=values)]
    if stage == "story_plan":
        return [checkpoint("plan_applied", "applied", value=snapshot["draft"])]
    if stage == "outline_proposed":
        return [checkpoint("outline_ready", value=snapshot)]
    if stage == "outline_approved":
        return [checkpoint("outline_applied", "applied", value=snapshot["scenes"]),
                checkpoint("cut_check", value=snapshot["scenes"])]
    if stage == "writer":
        return [checkpoint("scene_applied", "applied", scene=s["id"], value=s) for s in snapshot["scenes"]]
    images = pdf["expected_image_ids"]
    return [checkpoint("selection", selection=snapshot["id"], images=images, value=snapshot["screenplay"]["scenes"]),
            ("pdf", {"status": "completed", "pdf_sha256": pdf["sha256"],
                     **fingerprints(selection=snapshot["id"], images=images if pdf.get("include_images", True) else {})})]


def source_problem(stage, snapshot, snapshots, binding, trace_id):
    if snapshot is None:
        return None
    if stage in ("story_plan", "outline_approved", "writer"):
        version = "version_id" if stage == "story_plan" else "version"
        if [snapshot["id"], snapshot[version]] != binding[stage]:
            return "version"
    if stage == "story_plan" and snapshot["workflow_trace_id"] != trace_id:
        return "source_trace"
    if stage == "outline_approved":
        if snapshot["source"]["workflow_trace_id"] != trace_id:
            return "source_trace"
        if snapshots["story_plan"] and snapshot["source"] != snapshots["story_plan"]:
            return "plan_source"
    if stage == "writer":
        outline = snapshot["source_outline"]
        if len({s["id"] for s in snapshot["scenes"]}) != len(snapshot["scenes"]):
            return "duplicate_scene"
        if outline["source"]["workflow_trace_id"] != trace_id:
            return "source_trace"
        if snapshots["outline_approved"] and outline != snapshots["outline_approved"]:
            return "outline_source"
        if [s["source_scene_id"] for s in snapshot["scenes"]] != [s["id"] for s in outline["scenes"]]:
            return "scene_order"


def moment(row):
    value = datetime.fromisoformat(row["start_time"])
    if not value.tzinfo:
        raise ValueError("timezone")
    return value


def match_event(rows, name, expected, trace_id, release, previous):
    candidates = [r for r in rows if r.get("name") == name and isinstance(r.get("metadata"), dict)]
    for key in ("scene_sha256", "selection_sha256"):
        if key in expected:
            candidates = [r for r in candidates if r["metadata"].get(key) == expected[key]
                          or r["metadata"].get("value_sha256") == expected.get("value_sha256", "")
                          or r["metadata"].get("pdf_sha256") == expected.get("pdf_sha256", "")]
    if not candidates:
        return "unverified", None
    missing = False
    for row in sorted(candidates, key=moment):
        if (not all(row.get(k) for k in ("id", "trace_id", "release", "environment"))
                or not expected.keys() <= row["metadata"].keys()):
            missing = True
            continue
        if (row["trace_id"] == trace_id and row["release"] == release and row["environment"] == "staging"
                and (not previous or moment(row) >= previous)
                and all(row["metadata"][k] == v for k, v in expected.items())):
            return "verified", row
    return ("unverified" if missing else "mismatch"), None


def check_stage(report, snapshots, stage, rows, trace_id, previous, ids):
    snapshot = snapshots[stage]
    if snapshot is None:
        return "unverified", "snapshot", previous
    if stage == "pdf" and report["pdf_status"] != "linked":
        status = "mismatch" if report["pdf_status"] == "mismatch" else "unverified"
        return status, "export", previous
    events = checkpoints(stage, snapshot, report["stages"]["pdf"])
    if not events:
        return "unverified", "empty", previous
    times = []
    for index, (name, fields) in enumerate(events):
        status, row = match_event(rows, name, fields, trace_id, report["git_sha"], previous)
        if not row:
            if stage == "writer":
                report["stages"][stage]["trace_scene_id"] = snapshot["scenes"][index]["id"]
            return status, name, previous
        if row["id"] in ids:
            return "unverified", "duplicate_observation", previous
        ids.append(row["id"])
        times.append(moment(row))
        if stage == "pdf":  # Selection must precede export.
            previous = times[-1]
    if stage == "outline_approved":  # Apply and cut check switch order in automatic drafts.
        writers = [moment(r) for r in rows if r["name"] in ("screenplay_generation", "scene_applied")
                   and (not previous or moment(r) >= previous)]
        if writers and min(writers) < max(times):
            return "mismatch", "late_gate", previous
    return "verified", None, max(times)


def verify_workflow(report, snapshots, binding, readback, trace_id, identity_keys):
    rows = readback.get("observations") if isinstance(readback, dict) else None
    previous, used = None, set()
    bound_id = binding.get("workflow_trace_id") if isinstance(binding, dict) else None
    report.update(workflow_trace_id=trace_id, unverified_stages=[])
    for stage, entry in report["stages"].items():
        ids = []
        row_data = isinstance(rows, list) and bool(rows)
        if not bound_id or not all(binding.get(k) for k in identity_keys):
            status, reason = ("unverified", "binding") if trace_id else ("missing", "trace_id")
        elif (not re.fullmatch("[a-f0-9]{32}", str(bound_id)) or not re.fullmatch("[a-f0-9]{40}", str(report["git_sha"]))
              or (trace_id and (entry.get("trace_id", trace_id) != trace_id or bound_id != trace_id))
              or any(binding[k] != report[k] for k in identity_keys)):
            status, reason = "mismatch", "run_binding"
        else:
            try:
                problem = source_problem(stage, snapshots[stage], snapshots, binding, bound_id)
                if not trace_id or not row_data:
                    status, reason = ("unverified", "readback") if trace_id else ("missing", "trace_id")
                    if problem:
                        report["findings"].append({"stage": stage, "requirement": "checkpoint", "observed": problem})
                elif readback.get("trace_id") != trace_id or problem:
                    status, reason = "mismatch", problem or "trace_id"
                else:
                    status, reason, last = check_stage(report, snapshots, stage, rows, trace_id, previous, ids)
                    if used.intersection(ids):
                        status, reason = "unverified", "duplicate_observation"
                    else:
                        used.update(ids)
                        previous = last
            except (KeyError, AttributeError, TypeError, ValueError):
                status, reason = "unverified", "incomplete_evidence"
        entry.update(trace_status=status, observation_ids=ids)
        if status != "verified":
            entry["trace_issue"] = reason
            if status == "mismatch":
                report["findings"].append({"stage": stage, "requirement": "workflow_evidence", "observed": reason})
            else:
                report["unverified_stages"].append(stage)
