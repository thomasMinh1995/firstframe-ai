"""Link evidence collected by one isolated golden-dataset QA run."""

import argparse
import hashlib
import json
from pathlib import Path

STAGES = ("brief", "story_plan", "outline_proposed", "outline_approved", "writer", "pdf")
IDENTITY = ("qa_run_id", "case_id", "project_id", "brief_version", "metric_version", "git_sha", "model")


def resolve_file(root, name):
    if not isinstance(name, str) or not name:
        return None
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        return None
    return path


def read_snapshot(root, name):
    path = resolve_file(root, name)
    if path is None:
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeError, json.JSONDecodeError):
        return None


def trace_status(root, entry):
    trace_id = entry.get("trace_id")
    if not trace_id:
        return "missing"
    readback = read_snapshot(root, entry.get("trace_readback"))
    if isinstance(readback, dict) and readback.get("trace_id") == trace_id and readback.get("observations"):
        return "verified"
    return "unverified"


def pdf_status(root, entry, writer, selection):
    pdf = resolve_file(root, entry.get("file"))
    if not pdf or not isinstance(selection, dict) or not isinstance(writer, dict):
        return "missing"
    if not entry.get("selection_id") or not entry.get("sha256") or "expected_image_ids" not in entry:
        return "unverified"
    if selection.get("id") != entry["selection_id"] or selection.get("screenplay") != writer:
        return "mismatch"
    if selection.get("screenplay_sketch_ids", {}) != entry["expected_image_ids"]:
        return "mismatch"
    data = pdf.read_bytes()
    if not data.startswith(b"%PDF-") or hashlib.sha256(data).hexdigest() != entry["sha256"]:
        return "mismatch"
    return "linked"


def build_report(directory, capture):
    root = Path(directory).resolve()
    report = {key: capture[key] for key in IDENTITY}
    for key in ("provider", "parameters", "dataset_version", "dataset_sha256"):
        if key in capture:
            report[key] = capture[key]
    workflow = (capture.get("environment") == "staging"
                or any(k in capture for k in ("workflow_trace_id", "run_binding", "trace_readback")))
    stages = {}
    snapshots = {}
    entries = capture["stages"]
    for stage in STAGES:
        entry = entries.get(stage, {})
        name = entry.get("snapshot")
        snapshots[stage] = read_snapshot(root, name)
        stages[stage] = {
            **entry,
            "status": "linked" if snapshots[stage] is not None else "missing",
            "trace_status": "missing" if workflow else trace_status(root, entry),
        }
    report["stages"] = stages
    report["pdf_status"] = pdf_status(root, entries.get("pdf", {}), snapshots["writer"], snapshots["pdf"])
    statuses = {name: evidence["status"] for name, evidence in stages.items()}
    statuses["pdf"] = report["pdf_status"]
    findings = list(capture.get("findings", []))
    if report["pdf_status"] == "mismatch":
        findings.append({"stage": "pdf", "requirement": "exported_version", "observed": "PDF, kịch bản hoặc ảnh chọn khác hồ sơ đã lưu."})
    report["findings"] = findings
    if workflow:
        from scripts.workflow_evidence import verify_workflow

        verify_workflow(report, snapshots, read_snapshot(root, capture.get("run_binding")),
                        read_snapshot(root, capture.get("trace_readback")), capture.get("workflow_trace_id"), IDENTITY)
        if stages["pdf"]["trace_status"] in ("unverified", "missing") and report["pdf_status"] == "linked":
            report["pdf_status"] = "unverified"
        if stages["pdf"]["trace_status"] == "mismatch":
            report["pdf_status"] = "mismatch"
    supported = [item for item in findings if statuses.get(item["stage"]) in ("linked", "mismatch")]
    first = min(supported, key=lambda item: STAGES.index(item["stage"]), default=None)
    if first is not None:
        prefix = STAGES[:STAGES.index(first["stage"])]
        complete = all(statuses[name] == "linked" and name not in report.get("unverified_stages", []) for name in prefix)
        first = {
            **first,
            "snapshot": entries[first["stage"]].get("snapshot"),
            "qualification": "first" if complete else "earliest_observed",
        }
    report["first_drift"] = first
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    capture = json.loads(args.capture.read_text(encoding="utf-8"))
    print(json.dumps(build_report(args.capture.parent, capture), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
