"""Compare private FirstFrame QA captures offline, one case, sample and stage at a time."""

import argparse
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

from scripts.golden_run_evidence import IDENTITY
from scripts.metric_v1 import CRITERIA
from scripts.outline_replay import COUNTS

SERIES = ("brief_version", "dataset_version", "dataset_sha256", "metric_version", "git_sha")
HASHES = ("input_sha256", "prompt_sha256", "schema_sha256", "rules_sha256")
MEASURES = ("attempts", "latency_ms", "input_tokens", "output_tokens", "total_tokens", "cost_usd")


def configuration(capture, stage):
    fields = {key: capture.get(key) for key in SERIES}
    fields.update({key: stage.get(key, capture.get(key)) for key in ("model", "provider", "environment")})
    fields.update({key: stage.get(key) for key in HASHES})
    if "environment" not in capture and "environment" not in stage:
        del fields["environment"]
    missing = []
    for key, value in fields.items():
        length = 40 if key == "git_sha" else 64 if key.endswith("_sha256") else None
        if not isinstance(value, str) or not value.strip() or length and not re.fullmatch(f"[0-9a-f]{{{length}}}", value):
            missing.append(key)
    params, overrides = capture.get("parameters", {}), stage.get("parameters", {})
    params = {**params, **overrides} if isinstance(params, dict) and isinstance(overrides, dict) else None
    if not isinstance(params, dict) or not params:
        missing.append("parameters")
    else:
        for name, value in params.items():
            key = "parameters." + name
            if (re.search(r"key|secret|password|authorization|credential|access_token|bearer", name, re.I)
                    or not isinstance(value, (str, int, float)) or isinstance(value, str) and not value.strip()
                    or type(value) is float and not math.isfinite(value)):
                missing.append(key)
            else:
                fields[key] = value
    return fields, missing


def measure(stage, key):
    value = stage.get(key)
    if type(value) is int or type(value) is float and key in ("latency_ms", "cost_usd") and math.isfinite(value):
        return value if value >= 0 else None


def failed(record):
    capture = record["capture"]
    return bool(capture.get("failure") or (record.get("score") or {}).get("technical") == "fail"
                or any(s.get("error") for s in capture["stages"].values()))


def read_row(record, name):
    capture, score = record["capture"], record.get("score") or {}
    stage = capture["stages"].get(name, {})
    grade = score.get("stages", {}).get(name, {})
    links = ("trace_id", "model", "provider", "parameters", *HASHES)
    if grade and (grade.get("snapshot") != stage.get("snapshot")
                  or any(k in grade and grade[k] != stage.get(k) for k in links)):
        raise ValueError("Score belongs to a different stage capture")
    error = stage.get("error") or (capture.get("failure") if name == capture.get("last_step") else None)
    if error and (not isinstance(error, str) or not re.fullmatch(r"[\w.-]{1,80}", error)):
        error = "unspecified"
    if not error and name in score.get("technical_steps", []):
        error = "technical"
    config, missing = configuration(capture, stage)
    quality = {k: score["quality"][k]["level"] for k in CRITERIA
               if name == "writer" and k in score.get("quality", {})}
    stops = {k: v["label"] for k, v in grade.get("marks", {}).items() if k.endswith("/stop")}
    replay = stage.get("review", {})
    expected = {"sample": capture.get("sample_id"), "stage": name, "timeout_seconds": config.get("parameters.timeout_seconds"),
                "hashes": {k: config[k] for k in HASHES if k != "rules_sha256"}}
    if replay.keys() & expected.keys() and any(replay.get(k) != v for k, v in expected.items()):
        raise ValueError("Review belongs to a different request")
    review = {k: v for k, v in replay.items() if k in COUNTS and type(v) is bool}
    return {
        "qa_run_id": capture["qa_run_id"], "project_id": capture.get("project_id"),
        "config": config, "missing_config": missing, "stage_recorded": bool(stage),
        "trace_id": stage.get("trace_id") or capture.get("workflow_trace_id"),
        "trace_status": grade.get("trace_status", stage.get("trace_status")),
        "snapshot": stage.get("snapshot"), "score_file": record.get("score_file") if grade or review else None,
        "grader": score.get("grader"), "technical": score.get("technical"), "continuity": score.get("continuity"),
        "failed": failed(record), "failure_stage": capture.get("last_step") if failed(record) else None,
        "error": error, "stage_status": grade.get("status"),
        "stops": stops, "quality": quality, "review": review,
        "measurements": {key: measure(stage, key) for key in MEASURES},
    }


def changes(left, right):
    return {key: [left.get(key), right.get(key)] for key in sorted(left.keys() | right.keys())
            if json.dumps(left.get(key)) != json.dumps(right.get(key))}


def compare_row(row, base, vary):
    diff = changes(base["config"], row["config"])
    extra = sorted(diff.keys() - {vary})
    if row is base:
        kind = "baseline"
    elif (row["missing_config"] or base["missing_config"]
          or vary not in row["config"] or vary not in base["config"]):
        kind = "unverified"
    elif extra:
        kind = "incompatible"
    else:
        kind = "variant" if diff else "repeat"
    row.update(comparison=kind, unexpected=extra, delta=None, stop_changes=None, quality_changes=None)
    if kind in ("repeat", "variant"):
        before, after = base["measurements"], row["measurements"]
        row["delta"] = {k: after[k] - before[k] if None not in (before[k], after[k]) else None for k in MEASURES}
        row["stop_changes"] = changes(base["stops"], row["stops"])
        row["quality_changes"] = changes(base["quality"], row["quality"])


def summary(rows, stage):
    missing = {key: sum(row["measurements"][key] is None for row in rows) for key in MEASURES}
    missing.update(stage=sum(not row["stage_recorded"] for row in rows),
                   score=sum(not (set(r["stops"].values()) - {"unverified"} or r["review"]) for r in rows),
                   config=sum(bool(row["missing_config"]) for row in rows))
    if stage == "writer":
        missing["quality"] = sum(not set(r["quality"].values()) - {"unverified"} for r in rows)
    if stage == "outline_cut_review":
        missing.update({k: sum(k not in r["review"] for r in rows) for k in COUNTS})
    for key in ("trace_id", "snapshot", "score_file"):
        missing[key] = sum(not row[key] for row in rows)
    return {"runs": len(rows), "failed": sum(row["failed"] for row in rows), "missing": missing,
            "errors": Counter(row["error"] for row in rows if row["error"]),
            "stops": Counter(label for row in rows for label in row["stops"].values()),
            "comparisons": Counter(row["comparison"] for row in rows)}


def compare_runs(records, vary="model"):
    if (vary not in ("model", "provider", "git_sha", "prompt_sha256")
            and not re.fullmatch(r"parameters\.[\w-]+", vary)):
        raise ValueError("Choose one experimental variable")
    if not isinstance(records, list) or len(records) < 2:
        raise ValueError("At least two runs required")
    seen, cases = set(), defaultdict(list)
    for record in records:
        capture, score = record["capture"], record.get("score")
        run = capture["qa_run_id"]
        if not run or run in seen or not capture["case_id"]:
            raise ValueError("Expected unique run IDs and a named case")
        if score is not None and any(capture.get(k) != score.get(k) for k in (*IDENTITY, "workflow_trace_id")):
            raise ValueError("Score belongs to a different run")
        seen.add(run)
        cases[capture["case_id"], capture.get("sample_id")].append(record)
    groups = []
    for (case, sample), series in cases.items():
        stages = {}
        for entry in series:
            capture = entry["capture"]
            stages.update(capture["stages"])
            stages.update((entry.get("score") or {}).get("stages", {}))
            if capture.get("last_step"):
                stages[capture["last_step"]] = None
        for stage in stages or ["unknown"]:
            rows = [read_row(item, stage) for item in series]
            for row in rows:
                compare_row(row, rows[0], vary)
            by_model = defaultdict(list)
            for row in rows:
                by_model[row["config"]["model"] or "unknown"].append(row)
            groups.append({"case_id": case, "sample_id": sample, "stage": stage, "rows": rows,
                           "summary": summary(rows, stage),
                           "by_model": {k: summary(v, stage) for k, v in by_model.items()}})
    return {"vary": vary, "runs": len(records), "failed_runs": sum(map(failed, records)), "groups": groups}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--vary", default="model")
    args = parser.parse_args()
    try:
        report = compare_runs(json.loads(args.manifest.read_text(encoding="utf-8")), args.vary)
        print(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2))
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        parser.error(str(error))
