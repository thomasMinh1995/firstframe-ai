"""Frozen input and evidence checks for the local language benchmark."""

import hashlib
import json
import unicodedata
from collections import Counter


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Duplicate key in sealed file")
    return dict(pairs)


def private_samples(holdout, root):
    path, digest = holdout
    if path.resolve().is_relative_to(root):
        raise ValueError("Keep private samples outside the repository")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Holdout digest mismatch")
    data = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(data, dict) or set(data) != {"K1", "K2", "K3", "K4"}:
        raise ValueError("Expected exactly four holdout pairs")
    for key, sample in data.items():
        if (
            not isinstance(sample, dict)
            or set(sample) != {"vi", "en", "route", "revise_dialogue"}
            or sample["route"] != ("manual" if key in {"K1", "K2"} else "draft")
            or sample["revise_dialogue"] is not (key != "K1")
            or any(not isinstance(sample[k], str) or not sample[k].strip() for k in ("vi", "en"))
        ):
            raise ValueError("Unexpected sealed fields, route or dialogue requirement")
    return data


def scenes(project):
    return (project.get("screenplay") or {}).get("scenes", [])


def reviewed(project, review_id, scene_id):
    matches = [r for r in project["screenplay_reviews"] if r["id"] == review_id]
    return (
        len(matches) == 1
        and matches[0]["status"] == "ready"
        and matches[0]["target_scene_id"] == scene_id
        and review_id in project["current_screenplay_review_ids"]
    )


def draft_ok(run, candidate):
    project = candidate["project"]
    ids = [s["id"] for s in scenes(project)]
    items = run["workflow_items"]
    kinds = Counter(["analysis", "intent", "plan", "plan_review", "outline", "review", "draft"])
    kinds["write"] = len(ids)
    if (
        not ids
        or len(ids) != len(set(ids))
        or not project["draft"]
        or run["status"] != "ready"
        or run["review_error"]
        or run["candidate_revision"] != candidate["revision"]
        or not (run["completed_scenes"] == run["total_scenes"] == len(ids) <= 6)
        or Counter(i["kind"] for i in items) != kinds
        or any(i["status"] != "completed" for i in items)
    ):
        return False
    writes = [i for i in items if i["kind"] == "write"]
    children = next(i for i in items if i["kind"] == "review")["children"]
    return (
        [i["scene_id"] for i in writes] == ids == [i["scene_id"] for i in children]
        and all((i.get("result") or {}).get("id") == i["scene_id"] for i in writes)
        and all(
            i["kind"] == "review_scene"
            and i["status"] == "completed"
            and reviewed(project, (i.get("result") or {}).get("id"), i["scene_id"])
            for i in children
        )
    )


def dialogue_ok(report, before, after, selected):
    def line(scene):
        return next((b for b in scene["blocks"] if b["id"] == selected), None)

    old, new = line(before), line(after)
    if not old or not new or old["kind"] != "dialogue":
        return False
    report["dialogue_lengths"] = [
        len(unicodedata.normalize("NFC", b["text"]).strip()) for b in (old, new)
    ]
    expected = [{**b, "text": new["text"]} if b is old else b for b in before["blocks"]]
    return after == {**before, "blocks": expected}


def complete(report):
    """Recheck the required path from the log, including the final re-review."""
    if (
        any(report.get(k) for k in ("measurement_error", "review_error", "error", "budget_reached"))
        or report["critic"] not in {"reviewed", "completed"}
        or not report["checkpoint"]
        or report.get("target_saved") != report["target"]
        or any(step.get("error") for step in report["steps"])
    ):
        return False
    if report["route"] == "diagnostic":
        return True
    ids, checks = report["scene_ids"], report["checks"]
    manual, revise = report["route"] == "manual", report["revise_dialogue"]
    if (
        not ids
        or len(set(ids)) != len(ids)
        or not checks.get("saved")
        or not checks.get("outline" if manual else "draft")
        or (not manual and not report.get("adopted"))
    ):
        return False
    actions = report["actions"]
    if not all(a[4] for a in actions) or any(
        len({a[i] for a in actions}) != len(actions) for i in (1, 3)
    ):
        return False
    if revise:
        if not actions or report.get("dialogue") != "revised" or "dialogue_lengths" not in report:
            return False
        *actions, last = actions
        if last[0] not in ids or len(last[2]) != 1:
            return False
    return [a[0] for a in actions] == (ids if manual else []) and not any(a[2] for a in actions)
