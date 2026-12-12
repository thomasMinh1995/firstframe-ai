"""QA snapshots and Langfuse v2 readback, no external calls."""

import json

import pytest

from app.application.workflow_tracing import fingerprints
from scripts.golden_run_evidence import IDENTITY, STAGES, build_report
from test_golden_run_evidence import fixture, write

TRACE = "1" * 32


def run(tmp_path):
    data = fixture(tmp_path)
    data.update(git_sha="3" * 40, workflow_trace_id=TRACE, environment="staging", findings=[])
    data["stages"]["story_plan"] = {"snapshot": "plan.json"}
    source = {"id": "source", "workflow_trace_id": TRACE, "version_id": "current", "draft": {"title": "Cửa"}}
    brief = {"idea": "Mai làm việc.", "constraints": []}
    outline = {"id": "o", "version": 1, "source": source, "scenes": [{"id": "a"}, {"id": "b"}]}
    scenes = [{"id": "s1", "source_scene_id": "a"}, {"id": "s2", "source_scene_id": "b"}]
    script = {"id": "w", "version": 2, "source_outline": outline, "scenes": scenes}
    images = {"s1": "image-1"}
    selection = {"id": "selected", "screenplay": script, "screenplay_sketch_ids": images}
    snapshots = [brief, source, outline["scenes"], outline, script, selection]
    for stage, snapshot in zip(STAGES, snapshots, strict=True):
        write(tmp_path, data["stages"][stage]["snapshot"], snapshot)
    data["run_binding"] = write(tmp_path, "binding.json", {
        **{key: data[key] for key in IDENTITY}, "workflow_trace_id": TRACE,
        "story_plan": ["source", "current"], "outline_approved": ["o", 1], "writer": ["w", 2],
    })
    rows = []

    def add(name, status="completed", **values):
        rows.append({"id": f"{len(rows)+1:016x}", "trace_id": TRACE, "name": name,
                     "release": data["git_sha"], "environment": "staging",
                     "start_time": f"2026-12-12T09:00:0{len(rows)}Z",
                     "metadata": {"status": status, **fingerprints(**values)}})

    add("brief", value=[brief["idea"], []])
    add("plan_applied", "applied", value=source["draft"])
    add("outline_ready", value=outline["scenes"])
    add("outline_applied", "applied", value=outline["scenes"])
    add("cut_check", value=outline["scenes"])
    for scene in scenes:
        add("scene_applied", "applied", scene=scene["id"], value=scene)
    add("selection", selection="selected", value=scenes, images=images)
    add("pdf", selection="selected", images=images, pdf=(tmp_path / "script.pdf").read_bytes())
    data["trace_readback"] = "readback.json"
    return data, rows


def report(tmp_path, data, rows):
    write(tmp_path, "readback.json", {"trace_id": TRACE, "observations": rows[::-1]})
    return build_report(tmp_path, data)


def test_staging_links_six_checkpoints_including_each_writer_scene(tmp_path):
    data, rows = run(tmp_path)
    result = report(tmp_path, data, rows)
    assert all(stage["trace_status"] == "verified" for stage in result["stages"].values())
    assert result["first_drift"] is None and result["unverified_stages"] == []
    assert len(result["stages"]["writer"]["observation_ids"]) == 2


@pytest.mark.parametrize("field", ["qa_run_id", "case_id", "project_id", "brief_version", "git_sha", "model"])
def test_wrong_binding_is_never_verified(tmp_path, field):
    data, rows = run(tmp_path)
    data[field] = "other"
    result = report(tmp_path, data, rows)
    assert result["first_drift"]["stage"] == "brief"
    assert all(e["trace_status"] == "mismatch" for e in result["stages"].values())


@pytest.mark.parametrize("index,key,stage", [
    (0, "release", "brief"), (1, "trace_id", "story_plan"), (2, "value_sha256", "outline_proposed"),
    (4, "status", "outline_approved"), (5, "scene_sha256", "writer"), (6, "value_sha256", "writer"),
    (7, "images_sha256", "pdf"), (8, "pdf_sha256", "pdf"), (8, "selection_sha256", "pdf"),
])
def test_wrong_checkpoint_identifies_first_drift(tmp_path, index, key, stage):
    data, rows = run(tmp_path)
    row = rows[index]
    (row if key in row else row["metadata"])[key] = "blocked" if key == "status" else "a" * 64
    result = report(tmp_path, data, rows)
    assert result["stages"][stage]["trace_status"] == "mismatch"
    assert result["first_drift"]["stage"] == stage


def test_rejects_wrong_version_even_when_handoff_and_writer_agree(tmp_path):
    data, rows = run(tmp_path)
    for name in ("writer.json", "handoff.json"):
        obj = json.loads((tmp_path / name).read_text())
        obj.get("screenplay", obj)["version"] += 1
        write(tmp_path, name, obj)
    result = report(tmp_path, data, rows)
    assert result["first_drift"]["stage"] == "writer"


def test_missing_trace_or_checkpoint_cannot_certify_later_drift(tmp_path):
    data, rows = run(tmp_path)
    result = build_report(tmp_path, data)
    assert result["unverified_stages"] == list(STAGES) and result["first_drift"] is None
    del rows[4]
    rows[-1]["metadata"]["pdf_sha256"] = "b" * 64
    result = report(tmp_path, data, rows)
    assert result["unverified_stages"] == ["outline_approved"]
    assert result["first_drift"]["stage"] == "pdf"
    assert result["first_drift"]["qualification"] == "earliest_observed"


def test_cut_check_after_writer_must_not_verify_gate(tmp_path):
    data, rows = run(tmp_path)
    rows[4]["start_time"] = "2026-12-12T09:00:10Z"
    result = report(tmp_path, data, rows)
    assert result["stages"]["outline_approved"]["trace_status"] == "mismatch"


def test_staging_must_not_fall_back_to_matching_legacy_id(tmp_path):
    data, rows = run(tmp_path)
    data["stages"]["story_plan"].update(trace_id=TRACE, trace_readback="readback.json")
    rows[1]["release"] = "4" * 40
    assert report(tmp_path, data, rows)["stages"]["story_plan"]["trace_status"] == "mismatch"


def test_staging_blank_trace_cannot_certify_any_step(tmp_path):
    data, rows = run(tmp_path)
    del data["workflow_trace_id"]
    data["stages"]["brief"].update(trace_id=TRACE, trace_readback="readback.json")
    assert report(tmp_path, data, rows)["stages"]["brief"]["trace_status"] == "missing"


def test_missing_scene_is_a_gap_not_a_failing_cut(tmp_path):
    data, rows = run(tmp_path)
    del rows[6]
    result = report(tmp_path, data, rows)
    assert result["stages"]["writer"]["trace_scene_id"] == "s2"
    assert result["unverified_stages"] == ["writer"]
    assert result["first_drift"] is None


def test_reader_filters_metadata_and_follows_cursor(tmp_path):
    from datetime import datetime
    from types import SimpleNamespace as Item
    from unittest.mock import Mock
    from scripts.workflow_readback import readback

    data, rows = run(tmp_path)
    client = Mock()
    client.api.projects.get.return_value.data = [Item(name="staging-qa")]

    def page(records, cursor=None):
        events = []
        for row in records:
            row["start_time"] = datetime.fromisoformat(row["start_time"])
            row["metadata"]["private"] = "QA-NEVER-EXPORT"
            events.append(Item(**row))
        return Item(data=events, meta=Item(cursor=cursor))

    get = client.api.observations.get_many
    get.side_effect = [page(rows[:4], "cursor2"), page(rows[4:])]
    with pytest.raises(ValueError):
        readback(client, "production", TRACE)
    result = readback(client, "staging-qa", TRACE)
    assert get.call_count == 2 and get.call_args.kwargs["cursor"] == "cursor2"
    assert "QA-NEVER-EXPORT" not in json.dumps(result)
    write(tmp_path, "readback.json", result)
    assert build_report(tmp_path, data)["pdf_status"] == "linked"


def test_missing_file_cannot_be_verified_by_hash_alone(tmp_path):
    data, rows = run(tmp_path)
    (tmp_path / "script.pdf").unlink()
    result = report(tmp_path, data, rows)
    assert result["unverified_stages"] == ["pdf"] and result["pdf_status"] == "missing"


def test_included_image_ids_are_separate_from_selected_ids(tmp_path):
    data, rows = run(tmp_path)
    data["stages"]["pdf"]["include_images"] = False
    assert report(tmp_path, data, rows)["pdf_status"] == "mismatch"
    rows[-1]["metadata"].update(fingerprints(images={}))
    assert report(tmp_path, data, rows)["pdf_status"] == "linked"


@pytest.mark.parametrize("has_id", [True, False])
def test_local_version_drift_remains_visible_if_trace_unavailable(tmp_path, has_id):
    data, _ = run(tmp_path)
    if not has_id:
        del data["workflow_trace_id"]
    binding = json.loads((tmp_path / "binding.json").read_text())
    binding["writer"][1] += 1
    write(tmp_path, "binding.json", binding)
    result = build_report(tmp_path, data)
    assert result["first_drift"]["stage"] == "writer"
    assert result["first_drift"]["qualification"] == "earliest_observed"
    assert result["unverified_stages"] == list(STAGES)


def test_never_reuse_observation_across_stages(tmp_path):
    data, rows = run(tmp_path)
    rows[1]["id"] = rows[0]["id"]
    assert report(tmp_path, data, rows)["stages"]["story_plan"]["trace_status"] == "unverified"
