"""Only public development inputs. No model calls or independent test briefs."""
import hashlib
import json
from pathlib import Path

import pytest
from pydantic_core import to_json

from app.api.schemas.projects import AuthorContext
from app.application.outline_cuts import action_cuts, closing_quotes, cut_instructions
from app.application.scene_count import scene_count_bounds
from scripts import metric_v1_1 as rubric

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "demo/evaluations/family-film-duration-v1"
CASES = json.loads((DATA / "cases.json").read_bytes())
AUDIT = json.loads((DATA / "working_set.json").read_bytes())
MANIFEST = json.loads((DATA / "manifest.json").read_bytes())


def test_two_duration_pairs_and_four_stories():
    assert hashlib.sha256((DATA / "cases.json").read_bytes()).hexdigest() == MANIFEST["dataset_sha256"]
    assert rubric.digest(AUDIT) == MANIFEST["audit_sha256"]
    assert len(CASES) == len({c["id"] for c in CASES}) == len(set(MANIFEST["input_sha256"].values())) == 6
    assert len({c["title"] for c in CASES if c["split"] == "development"}) == 4
    public = json.loads((DATA.parent / "family-short-film-golden-v1/cases.json").read_bytes())
    sources = json.loads((ROOT / "docs/evaluations/screenplay-quality-rubric-v1-1/working_set.json").read_bytes())
    for old in public[:2]:
        time, extra = [c for c in CASES if c["origin"] == old["id"]]
        assert time["split"] == "duration_control" and extra["split"] == "development"
        assert time["title"] == extra["title"] == old["title"] and old["language"] == "vi"
        assert time["idea"] == old["idea"].replace("2–3 phút", "5–7 phút")
        assert time["constraints"] == [s.replace("2–3 phút", "5–7 phút") for s in old["constraints"]]
        assert time["scenes"] == rubric.revised(old, sources["cases"][old["id"]])[0]["scenes"]
        assert extra["constraints"][:-1] == time["constraints"]
        assert extra["scenes"][-1]["stop"] == time["scenes"][-1]["stop"]


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_brief_contract_and_review(tmp_path, case):
    name, scenes = case["id"], case["scenes"]
    entry = AUDIT["cases"][name]
    assert entry["case_sha256"] == rubric.digest(case)
    assert case["language"] == "vi" and case["goal"]
    wire = dict(title=case["title"], idea=case["idea"], constraints=case["constraints"], response_language="vi")
    assert hashlib.sha256(to_json(wire)).hexdigest() == MANIFEST["input_sha256"][name]
    ctx = AuthorContext(idea=case["idea"], constraints=case["constraints"], clarifications=[], pending_questions=[])
    assert scene_count_bounds(ctx) == (len(scenes), len(scenes))
    cuts = cut_instructions(ctx)
    if case["origin"] is None:
        assert action_cuts(cuts, include_hands=True) == {
            str(s["number"]): [s["stop"]["event"].removesuffix(".")] for s in scenes
        }
    timing = {}
    for i, scene in enumerate(scenes, 1):
        assert i == scene["number"] and scene["purpose"] and scene["entry"] and scene["stop"]["state"]
        if scene["stop"]["kind"] == "dialogue":
            assert i == len(scenes) and closing_quotes(ctx) == {scene["stop"]["event"]}
        else:
            assert str(i) in cuts
        for key in ["variation", "exclusion", *(k for k, _ in rubric.v1.requirements(scene))]:
            assert all(entry[f"{i}/{key}"])
        timing[str(i)] = dict(kind="read", seconds=[360 // len(scenes)] * 2, basis="test")
    result = rubric.pacing(case, True, timing)
    assert result["target_seconds"] == [300, 420] and result["status"] == "within"
    cap = dict(dataset_version=MANIFEST["dataset_version"], dataset_sha256=MANIFEST["dataset_sha256"],
               case_id=name, brief_version=case["brief_version"], stages={})
    for changed in (dict(case_id="other"), dict(brief_version="v1"), dict(dataset_version="v1"), dict(dataset_sha256="x")):
        with pytest.raises(ValueError):
            rubric.blank_review(tmp_path, cap | changed, case, {}, AUDIT)
    with pytest.raises(ValueError):
        rubric.blank_review(tmp_path, cap, dict(case, idea="edited"), {}, AUDIT)
    with pytest.raises(ValueError):
        rubric.blank_review(tmp_path, cap, case, {}, dict(AUDIT, altered=True))
    if name.endswith("-extended"):
        assert case["approval"] == "pending"
        with pytest.raises(ValueError):
            rubric.duration_brief(case, AUDIT)
        with pytest.raises(ValueError):
            rubric.duration_brief(dict(case, approval="ready"), AUDIT)
        with pytest.raises(ValueError):
            rubric.blank_review(tmp_path, cap, case, {}, AUDIT)
    else:
        assert case["approval"] == "ready"
        assert rubric.duration_brief(case, AUDIT) == wire
        with pytest.raises(ValueError):
            rubric.duration_brief(case, dict(AUDIT, altered=True))
        assert not rubric.blank_review(tmp_path, cap, case, {}, AUDIT)["changes"]
