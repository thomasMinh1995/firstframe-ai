"""Offline second reading of a frozen v1 run from the original family-film brief."""
import argparse
import hashlib
import json
from copy import deepcopy
from pathlib import Path

from scripts import metric_v1 as v1

# Canonical JSON hashes of the public and QA-only source tables, respectively.
AUDITS = {"9bdf146fefff3c165e31ad16138d2756de86e94310cd028ab652aa8fcd67e4ce",
          "7c44c3621d617e288999865d26e76684353f3db365aada6e30ce2ef0c73623fd"}
DURATION_AUDIT = "66aabdc556697b9bf3a75422e5767a64a16d4b2c663db9b95ca00824602906cd"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def duration_brief(case, audit):
    """Export just author input from a frozen, released duration case."""
    if (digest(audit) != DURATION_AUDIT or case.get("approval") != "ready"
            or digest(case) != audit["cases"].get(case["id"], {}).get("case_sha256")):
        raise ValueError("Duration brief is pending or does not match the audit")
    return dict(title=case["title"], idea=case["idea"], constraints=list(case["constraints"]),
                response_language=case["language"])


def revised(case, source):
    reference, changes = deepcopy(case), []
    for scene in reference["scenes"]:
        for name, original in v1.requirements(scene):
            key = f"{scene['number']}/{name}"
            if name == "stop" or source[key][1] == original:
                continue
            changes.append(key)
            if name == "entry":
                scene[name] = source[key][1]
            else:
                scene["ordered_actions"][int(name.split("-")[1]) - 1] = source[key][1]
    return reference, changes


def blank_review(root, capture, case, sheet, audit):
    source = audit["cases"].get(case["id"], {})
    version = capture.get("dataset_version")
    verified = version == "v1" and digest(audit) in AUDITS
    if version == "family-duration-v1-r2":
        duration_brief(case, audit)
        verified = (capture.get("case_id") == case["id"]
                    and capture.get("brief_version") == case["brief_version"])
    if (not verified or capture.get("dataset_sha256") != audit["dataset_sha256"]
            or digest(case) != source.get("case_sha256")):
        raise ValueError("Expected the audited dataset and original case")
    _, changes = revised(case, source)
    rows = [capture] + [capture["stages"][name] for name in sorted(capture["stages"])]
    names = [row.get(key) for row in rows
             for key in ("snapshot", "file", "trace_readback", "run_binding")]
    hashes = [hashlib.sha256(p.read_bytes()).hexdigest() if p else None
              for p in (v1.resolve_file(Path(root).resolve(), name) for name in names)]
    scenes = [str(s["number"]) for s in case["scenes"]]
    return {"metric_version": "v1.1", "input_sha256": digest([capture, case, sheet, audit, hashes]),
            "grader": "", "choice": {}, "timing": {n: {} for n in scenes},
            "changes": {f"{s}/{k}": {} for s in v1.STAGES[1:] for k in changes},
            "scope": {f"{s}/{n}": {} for s in v1.STAGES[1:] for n in scenes}}


def choice_effect(writer, grade):
    unknown = {"level": v1.UNKNOWN}
    refs = grade.get("evidence", [])
    if grade.get("level") not in ("unclear", "emerging", "clear") or len(refs) != 2:
        return unknown
    positions = []
    for ref in refs:
        scene = ref.get("scene")
        texts = v1.blocks("writer", writer, scene)
        if not v1.grounded({"note": grade.get("note"), "evidence": [ref]}, texts):
            return unknown
        block, quote = ref["block"], v1.clean(ref["quote"])
        text = v1.clean(texts[block])
        if text.count(quote) != 1:
            return unknown
        positions.append((scene, list(texts).index(block), text.index(quote)))
    return grade if positions[0] < positions[1] else unknown


def pacing(case, writer, timing):
    total, kinds, scenes = [0, 0], set(), {}
    for n, row in timing.items():
        result = v1.duration(case, row)
        kind, seconds = row.get("kind"), result["seconds"]
        if (not writer or result["status"] == v1.UNKNOWN or kind not in ("read", "estimate")
                or kind == "read" and seconds[0] != seconds[1]):
            scenes[n] = {"kind": v1.UNKNOWN}
            continue
        scenes[n] = {"kind": kind, "seconds": seconds, "basis": result["basis"]}
        kinds.add(kind)
        total = [a + b for a, b in zip(total, seconds)]
    kind = v1.UNKNOWN
    if all(s["kind"] != v1.UNKNOWN for s in scenes.values()):
        kind = "read" if kinds == {"read"} else "estimate"
    reading = {} if kind == v1.UNKNOWN else {"seconds": total, "basis": "Sum of consecutive scenes"}
    return {**v1.duration(case, reading), "kind": kind, "scenes": scenes}


def scope_mark(source, grade, marks, number):
    """Anchor the reader's exclusion check in a verified mark of this scene and stage."""
    mark = marks.get(f"{number}/{grade.get('anchor')}", {})
    result = {"label": v1.UNKNOWN, "open": source[f"{number}/variation"], "banned": source[f"{number}/exclusion"]}
    if mark.get("evidence") and v1.clean(grade.get("note")) and grade.get("label") in ("pass", "fail"):
        result.update(label=grade["label"], note=grade["note"], evidence=mark["evidence"])
    return result


def score_run(root, capture, case, sheet, audit, form):
    blank = blank_review(root, capture, case, sheet, audit)
    if not v1.clean(form.get("grader")):
        raise ValueError("Identify the reviewer of the v1.1 form")
    if (set(form) != set(blank) or form.get("metric_version") != "v1.1" or form.get("input_sha256") != blank["input_sha256"]
            or any(set(form.get(k, {})) != set(blank[k]) for k in ("changes", "scope", "timing"))):
        raise ValueError("Wrong review version, frozen inputs or review keys")
    baseline = v1.score_run(root, capture, case, sheet)
    source = audit["cases"][case["id"]]
    reference, _ = revised(case, source)
    revised_sheet = {**sheet, "ratings": {**sheet["ratings"], **form["changes"]}}
    result = v1.score_run(root, capture, reference, revised_sheet)
    stages = result["stages"]
    cuts, deltas = [], {}
    first, gap = None, "brief" in result["technical_steps"]
    for stage in v1.STAGES[1:]:
        row = stages[stage]
        marks = row["marks"]
        for scene in case["scenes"]:
            n = scene["number"]
            cuts.append(marks[f"{n}/stop"]["label"])
            marks[f"{n}/scope"] = scope_mark(source, form["scope"][f"{stage}/{n}"], marks, n)
        for key, mark in marks.items():
            before = baseline["stages"][stage]["marks"].get(key)
            if before and before["label"] != mark["label"]:
                deltas[f"{stage}/{key}"] = {"v1": before["label"], "v1.1": mark["label"],
                                           "source": source[key], "note": mark.get("note", v1.UNKNOWN)}
        row["status"] = v1.verdict([row["status"], *(m["label"] for m in marks.values())])
        if first is None and row["status"] == "fail":
            failure = next(k for k, m in marks.items() if m["label"] == "fail")
            first = {"stage": stage, "mark": failure, "qualification": "earliest_observed" if gap else "first"}
        gap |= any(m["label"] == v1.UNKNOWN for m in marks.values())
    writer = None
    if "writer" not in result["technical_steps"]:
        writer = v1.read_snapshot(Path(root).resolve(), stages["writer"].get("snapshot"))
    result.update(metric_version="v1.1", capture_metric_version="v1", input_sha256=blank["input_sha256"],
                  review_sha256=digest(form), audit_sha256=digest(audit), dataset_sha256=audit["dataset_sha256"],
                  reviewer=v1.clean(form["grader"]), first_drift=first, deltas=deltas,
                  cuts=v1.verdict(cuts), choice=choice_effect(writer, form["choice"]),
                  duration=pacing(case, writer, form["timing"]),
                  continuity=v1.verdict([result["continuity"], *(s["status"] for s in stages.values())]))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("audit", type=Path)
    parser.add_argument("review", type=Path, nargs="?", help="Omit to print a blank second review")
    args = parser.parse_args()
    paths = [args.directory / name for name in ("capture.json", "case.json", "sheet.json")] + [args.audit]
    if args.review:
        paths.append(args.review)
    run = score_run if args.review else blank_review
    output = run(args.directory, *(json.loads(p.read_text(encoding="utf-8")) for p in paths))
    print(json.dumps(output, ensure_ascii=False, indent=2))
