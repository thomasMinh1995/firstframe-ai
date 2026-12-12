"""Apply v1 to a named reader's or tool's evidence. No model calls or grades from length."""

import argparse
import json
from math import isfinite
from pathlib import Path
from unicodedata import normalize

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from app.application.film_duration import film_duration
from scripts.golden_run_evidence import IDENTITY, STAGES, build_report, pdf_status, read_snapshot, resolve_file

UNKNOWN = "unverified"
CRITERIA = ("arc", "relationship", "dialogue_silence", "ending_pace")


def clean(text):
    return normalize("NFC", " ".join(text.split())) if isinstance(text, str) else ""


def verdict(labels):
    scores = set(labels) - {"unlocked"}
    if "fail" in scores:
        return "fail"
    if not scores:
        return "unlocked"
    return "pass" if scores == {"pass"} else UNKNOWN


def duration(case, reading):
    target = film_duration(case["idea"], case["constraints"])
    seconds = reading.get("seconds")
    result = {"target_seconds": [target.minimum, target.maximum] if target else None,
              "seconds": seconds, "basis": clean(reading.get("basis")), "status": UNKNOWN}
    if (not result["basis"] or not isinstance(seconds, list) or len(seconds) != 2
            or not all(type(v) in (int, float) and isfinite(v) and v > 0 for v in seconds)):
        return result
    low, high = seconds
    if target and low <= high:
        if high < target.minimum:
            result["status"] = "short"
        elif low > target.maximum:
            result["status"] = "long"
        elif target.minimum <= low and high <= target.maximum:
            result["status"] = "within"
        else:
            result["status"] = "overlap"
    return result


def blocks(stage, snapshot, number):
    if not snapshot or type(number) is not int or number < 1:
        return {}
    if stage == "story_plan":
        return {f"section-{i}": s["content"] for i, s in enumerate(snapshot["draft"]["sections"], 1)}
    scenes = snapshot if stage == "outline_proposed" else snapshot["scenes"]
    if number > len(scenes):
        return {}
    scene = scenes[number - 1]
    if stage in ("writer", "pdf"):
        return {b["id"]: b["text"] for b in scene["blocks"] if clean(b["text"])}
    return {k: scene.get(k, "") for k in ("action", "characters", "goal", "location", "time")}


def grounded(rating, texts, pages=None):
    evidence = rating.get("evidence", [])
    if not clean(rating.get("note")) or not evidence or not isinstance(evidence, list):
        return False
    for ref in evidence:
        if not isinstance(ref, dict) or not clean(ref.get("block")):
            return False
        quote = clean(ref.get("quote"))
        if not quote or quote not in clean(texts.get(ref.get("block"))):
            return False
        if pages is not None:
            page = ref.get("page")
            if type(page) is not int or quote not in pages.get(page, ""):
                return False
    return True


def requirements(scene):
    yield "entry", scene["entry"]
    for number, action in enumerate(scene["ordered_actions"], 1):
        yield f"action-{number}", action
    yield "stop", scene["stop"]


def check_script(script, number, texts, name, mark, previous, pages):
    """Veto mechanically impossible passes. A reader still checks meaning and state."""
    ref = mark["evidence"][0]
    block = ref["block"]
    index = list(texts).index(block)
    position = (index, clean(texts[block]).find(clean(ref["quote"])))
    if previous and position < previous:
        mark.update(label="fail", reason="wrong_order")
    if name == "stop":
        if index + 1 < len(texts):
            following = list(texts)[index + 1]
            extra = {"block": following, "quote": texts[following]}
            if pages is not None:
                hits = [p for p, content in pages.items() if p >= ref["page"] and clean(texts[following]) in content]
                if len(hits) != 1:
                    mark.update(label=UNKNOWN, reason="check_pdf_tail")
                    return position
                extra["page"] = hits[0]
            mark["evidence"].append(extra)
            mark.update(label="fail", reason="after_cut")
        lock = mark["source"]
        if lock["kind"] == "dialogue":
            item = next(b for b in script["scenes"][number - 1]["blocks"] if b["id"] == block)
            if (item["kind"] != "dialogue" or clean(item.get("speaker")).casefold() != clean(lock["actor"]).casefold()
                    or clean(item["text"]) != clean(lock["event"])):
                mark.update(label="fail", reason="locked_line")
    return position


def score_stage(stage, case, sheet, snapshot, pages):
    marks = {}
    for scene in case["scenes"]:
        number = scene["number"]
        texts = blocks(stage, snapshot, number)
        previous = None
        for name, source in requirements(scene):
            key = f"{number}/{name}"
            grade = sheet.get("ratings", {}).get(f"{stage}/{key}") or {}
            mark = {"label": UNKNOWN, "source": source}
            if name == "stop" and source is None:
                mark["label"] = "unlocked"
            elif source and grade.get("label") in ("pass", "fail") and grounded(grade, texts, pages):
                mark.update(label=grade["label"], evidence=list(grade["evidence"]), note=grade["note"])
                ref = mark["evidence"][0]
                if stage.startswith("outline_") and ref["block"] == "action" and mark["label"] == "pass":
                    action, quote = clean(texts["action"]), clean(ref["quote"])
                    if action.count(quote) == 1:
                        start = action.index(quote)
                        if previous is not None and start + len(quote) <= previous:
                            mark.update(label="fail", reason="wrong_order")
                        previous = max(previous or 0, start)
                if stage in ("writer", "pdf") and mark["label"] == "pass":
                    previous = check_script(snapshot, number, texts, name, mark, previous, pages)
            marks[key] = mark
    status = verdict(v["label"] for v in marks.values())
    if stage != "story_plan" and snapshot:
        scenes = snapshot if stage == "outline_proposed" else snapshot["scenes"]
        if len(scenes) != len(case["scenes"]):
            marks["scene_count"] = {"label": "fail", "expected": len(case["scenes"]), "actual": len(scenes)}
            status = "fail"
    return {"marks": marks, "status": status if snapshot else UNKNOWN}


def quality(sheet, writer):
    result = {}
    for key in CRITERIA:
        grade = sheet.get("quality", {}).get(key, {})
        number = grade.get("scene")
        level = grade.get("level")
        if level in ("unclear", "emerging", "clear") and grounded(grade, blocks("writer", writer, number)):
            result[key] = grade
        else:
            result[key] = {"level": UNKNOWN}
    result["silent_scenes"] = [n for n, scene in enumerate((writer or {}).get("scenes", []), 1)
                               if not any(b["kind"] == "dialogue" and clean(b["text"]) for b in scene["blocks"])]
    return result


def score_run(directory, capture, case, sheet):
    root = Path(directory).resolve()
    evidence = build_report(root, {**capture, "findings": []})
    if (not clean(sheet.get("grader")) or evidence["metric_version"] != "v1"
            or any(sheet.get(k) != evidence[k] for k in IDENTITY)
            or case["id"] != evidence["case_id"] or case["brief_version"] != evidence["brief_version"]
            or sheet.get("workflow_trace_id") != evidence.get("workflow_trace_id")):
        raise ValueError("Review must match this run, case, trace and metric")
    scenes = case["scenes"]
    if not scenes or [s["number"] for s in scenes] != list(range(1, len(scenes) + 1)):
        raise ValueError("Expected numbered reference scenes")
    stages = evidence["stages"]
    snapshots = {s: read_snapshot(root, e.get("snapshot")) if e.get("complete", True) is True else None
                 for s, e in stages.items()}
    if not ((snapshots["story_plan"] or {}).get("draft") or {}).get("sections"):
        snapshots["story_plan"] = None
    for stage in ("outline_approved", "writer"):
        output = (snapshots[stage] or {}).get("scenes")
        if not output or stage == "writer" and not all(s.get("blocks") for s in output):
            snapshots[stage] = None
    brief = snapshots["brief"]
    if brief and any(brief.get(k) != case[k] for k in ("idea", "constraints")):
        raise ValueError("Case and saved brief differ")
    missing = [s for s in STAGES if not snapshots[s]]
    errors = [f["stage"] for f in evidence["findings"]]
    pages = {}
    pdf = stages["pdf"]
    linked = pdf_status(root, pdf, snapshots["writer"], snapshots["pdf"])
    if linked == "linked" and evidence["pdf_status"] != "mismatch":
        try:
            pdf_path = resolve_file(root, pdf.get("file"))
            pages = {i: clean(p.extract_text()) for i, p in enumerate(PdfReader(pdf_path).pages, 1)}
        except (PdfReadError, OSError, ValueError):
            errors.append("pdf")
    if not pages or not snapshots["pdf"] or snapshots["pdf"].get("screenplay") != snapshots["writer"]:
        snapshots["pdf"] = None
        missing.append("pdf")
    else:
        snapshots["pdf"] = snapshots["pdf"]["screenplay"]
    result = {k: evidence[k] for k in IDENTITY}
    result.update(grader=sheet["grader"], workflow_trace_id=evidence.get("workflow_trace_id"),
                  quality=quality(sheet, snapshots["writer"]), duration=duration(case, sheet.get("reading", {}) if snapshots["writer"] else {}))
    verified = evidence.get("workflow_trace_id") and all(e["trace_status"] == "verified" for e in stages.values())
    result["technical"] = "fail" if missing or errors or capture.get("failure") else "pass" if verified else UNKNOWN
    result["technical_steps"] = sorted(set(errors + missing), key=STAGES.index)
    result["failure_stage"] = capture.get("last_step") if capture.get("failure") else None
    result["unverified_stages"] = evidence.get("unverified_stages", list(STAGES))
    result["technical_drift"] = evidence["first_drift"]
    first, by_stage, gap = None, {}, not brief
    for stage in STAGES[1:]:
        scored = score_stage(stage, case, sheet, snapshots[stage], pages if stage == "pdf" else None)
        by_stage[stage] = {**stages[stage], "snapshot_status": stages[stage]["status"], **scored}
        if first is None and scored["status"] == "fail":
            mark = next(k for k, v in scored["marks"].items() if v["label"] == "fail")
            first = {"stage": stage, "mark": mark, "qualification": "earliest_observed" if gap else "first"}
        gap |= any(m["label"] == UNKNOWN for m in scored["marks"].values())
    labels = [row["status"] for row in by_stage.values()]
    result.update(stages=by_stage, first_drift=first, continuity=verdict(labels + ([UNKNOWN] if not brief else [])))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("capture", "case", "sheet"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    inputs = (json.loads(p.read_text(encoding="utf-8")) for p in (args.capture, args.case, args.sheet))
    print(json.dumps(score_run(args.capture.parent, *inputs), ensure_ascii=False, indent=2))
