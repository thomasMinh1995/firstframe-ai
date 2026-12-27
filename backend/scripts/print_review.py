"""Offline QA for a selected print and its reader's sheet. Never replace a missing run."""
import argparse
import json
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PyPdfError
from pydantic import ValidationError

from app.api.schemas.projects import ScreenplaySelection
from app.application.print_review import preflight
from app.application.screenplay_pdf import render_pdf
from scripts import metric_v1 as v1, metric_v1_1 as v11
from scripts.golden_run_evidence import pdf_status, read_snapshot, resolve_file


def verify_print(root, entry, writer, selection, marks=None):
    linked = pdf_status(root, entry, writer, selection)
    if linked != "linked":
        return dict(status="mismatch" if linked == "mismatch" else v1.UNKNOWN, reason=linked)
    if entry.get("include_images", True) and entry["expected_image_ids"]:
        return dict(status=v1.UNKNOWN, reason="illustrations_need_assets")
    expected, pages, parts = {}, {}, {}

    def record(page, block, labels, lines):
        expected.setdefault(page, [str(page)]).extend([*labels, *lines])
        if block is not None:
            parts[block, page] = v1.clean(" ".join(lines))
            pages.setdefault(block, []).append(page)

    try:
        saved = ScreenplaySelection.model_validate(selection)
        render_pdf(saved, record=record)
        actual = PdfReader(resolve_file(root, entry["file"])).pages
        ids = [b.id for scene in saved.screenplay.scenes for b in scene.blocks]
        if list(pages) != ids or len(actual) != len(expected):
            return dict(status="mismatch", reason="layout")
        for i, page in enumerate(actual, 1):
            if v1.clean(page.extract_text()) != v1.clean(" ".join(expected[i])):
                return dict(status="mismatch", reason="printed_text", page=i)
    except ValidationError:
        return dict(status=v1.UNKNOWN, reason="invalid_selection")
    except (PyPdfError, ValueError, OSError):
        return dict(status=v1.UNKNOWN, reason="unreadable")
    for mark in (marks or {}).values():
        for ref in mark.get("evidence", []):
            quote = v1.clean(ref.get("quote"))
            if not quote or quote not in parts.get((ref["block"], ref.get("page")), ""):
                return dict(status="mismatch", reason="citation_page")
    return dict(status="verified", pages=pages, sha256=entry["sha256"], selection_id=saved.id,
                version=saved.screenplay.version)


def review(root, capture, case, sheet, audit=None, form=None):
    score = v1.score_run(root, capture, case, sheet)
    result = dict(technical=score["technical"], continuity=score["continuity"],
                  first_drift=score["first_drift"], quality=score["quality"])
    result["technical_steps"] = score["technical_steps"]
    if (audit is None) != (form is None):
        raise ValueError("Provide both the v1.1 audit and its reader form.")
    if audit is not None:
        second = v11.score_run(root, capture, case, sheet, audit, form)
        result["v1.1"] = {k: second[k] for k in ("continuity", "choice", "duration", "deltas")}
    entry = capture["stages"].get("pdf", {})
    selected = read_snapshot(root, entry.get("snapshot"))
    writer = read_snapshot(root, capture["stages"].get("writer", {}).get("snapshot"))
    marks = score["stages"]["pdf"]["marks"]
    proof = result["print"] = verify_print(root, entry, writer, selected, marks)
    gates = [score["technical"], score["continuity"],
             {"verified": "pass", "mismatch": "fail"}.get(proof["status"], v1.UNKNOWN)]
    if isinstance(selected, dict) and writer and selected.get("screenplay") == writer:
        try:
            checks = result["preflight"] = preflight(ScreenplaySelection.model_validate(selected))
        except ValidationError:
            gates.append(v1.UNKNOWN)
        else:
            if checks["violations"]:
                gates.append("fail")
            if any(w["code"] == "check_closing_source" for w in checks["warnings"]):
                gates.append(v1.UNKNOWN)
            duration = result.get("v1.1", {}).get("duration", {})
            if duration.get("kind") == "read" and len(duration["scenes"]) == len(checks["scenes"]):
                checks["read_seconds"] = duration["seconds"][0]
    result["mandatory"] = v1.verdict(gates)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--audit", type=Path)
    args = parser.parse_args()
    root = args.directory.resolve()
    data = [read_snapshot(root, name + ".json") for name in ("capture", "case", "sheet")]
    if args.audit:
        data.extend([json.loads(args.audit.read_text(encoding="utf-8")), read_snapshot(root, "form11.json")])
    print(json.dumps(review(root, *data), ensure_ascii=False, indent=2))
