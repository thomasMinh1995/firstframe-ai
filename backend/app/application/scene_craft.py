"""Opt-in guidance for prompts and knowledge with published Qwen replays."""

import json
import os
from pathlib import Path


def trial(domain: Path) -> dict:
    if os.environ.get("FIRSTFRAME_SCENE_CRAFT_TRIAL") != "true":
        return {}
    return json.loads((domain / "scene_craft.json").read_text(encoding="utf-8"))


def extend_prompt(text: str, path: Path, domain: Path) -> str:
    prompts = trial(domain).get("prompts", {})
    if not prompts:
        return text
    name = path.relative_to(domain / "prompts").as_posix()
    extra = prompts.get(name)
    return f"{text.rstrip()}\n\n{extra}\n" if extra else text


def apply_guidance(resource: dict, name: str, domain: Path) -> None:
    """Update only a newly loaded resource, before it enters the loader cache."""
    candidate = trial(domain)
    if not candidate:
        return
    if name == "film_rules":
        rows, key, updates = resource["rules"], "rule", candidate["rules"]
    else:
        rows, key, updates = resource["rubric"]["criteria"], "name", candidate["criteria"]
    by_name = {entry[key]: entry for entry in rows}
    for label, change in updates.items():
        if label in by_name:
            by_name[label].update(change)
        elif key == "rule":
            rows.append(change)
