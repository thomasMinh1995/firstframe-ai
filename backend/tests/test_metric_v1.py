"""Offline metric checks. All screenplay fragments and labels are synthetic."""

import hashlib
import json

import pytest
from reportlab.pdfgen.canvas import Canvas

from scripts.golden_run_evidence import IDENTITY
from test_golden_run_evidence import fixture, write


def sample(root):
    capture = fixture(root)
    capture["findings"] = []
    case = {"id": "case-1", "brief_version": "v1", "idea": "Phim ngắn 2–3 phút.", "constraints": [],
            "scenes": [{"number": 1, "entry": "Le vao.", "ordered_actions": ["Le chao."],
                        "stop": {"kind": "dialogue", "actor": "Le", "event": "Con ve.", "state": "Cho."}}]}
    write(root, "brief.json", {"idea": case["idea"], "constraints": []})
    write(root, "plan.json", {"draft": {"sections": [{"content": "Le vao. Le chao. Con ve."}]}})
    outline = [{"id": "o1", "action": "Le vao. Le chao. Con ve."}]
    write(root, "raw.json", outline)
    write(root, "accepted.json", {"scenes": outline})
    blocks = [{"id": f"b{i}", "kind": "action", "text": text}
              for i, text in enumerate(("Le vao.", "Le chao.", "Con ve."), 1)]
    blocks[-1].update(kind="dialogue", speaker="Le")
    script = {"scenes": [{"id": "s1", "source_scene_id": "o1", "blocks": blocks}]}
    pdf = root / "script.pdf"
    canvas = Canvas(str(pdf))
    canvas.drawString(60, 600, "Le vao. Le chao. Con ve.")
    canvas.save()
    capture["stages"]["pdf"]["sha256"] = hashlib.sha256(pdf.read_bytes()).hexdigest()
    export(root, script)
    sheet = {**{k: capture[k] for k in IDENTITY}, "grader": "tool:test", "ratings": {},
             "reading": {"seconds": [135, 155], "basis": "Timed actions and pauses."}}
    for stage in ("story_plan", "outline_proposed", "outline_approved", "writer", "pdf"):
        for i, name in enumerate(("entry", "action-1", "stop")):
            block = {"story_plan": "section-1", "writer": f"b{i+1}", "pdf": f"b{i+1}"}.get(stage, "action")
            ref = {"block": block, "quote": blocks[i]["text"], **({"page": 1} if stage == "pdf" else {})}
            sheet["ratings"][f"{stage}/1/{name}"] = {"label": "pass", "note": "Matches.", "evidence": [ref]}
    sheet["quality"] = {key: {"level": "clear", "scene": 1, "note": "Reply.", "evidence": [{"block": "b3", "quote": "Con ve."}]}
                        for key in ("arc", "relationship", "dialogue_silence", "ending_pace")}
    return capture, case, sheet


def export(root, script):
    write(root, "writer.json", script)
    write(root, "handoff.json", {"id": "selected", "screenplay": script, "screenplay_sketch_ids": {"s1": "image-1"}})


def assess(root, *args):
    from scripts.metric_v1 import score_run
    return score_run(root, *args)


def test_complete_review_is_bound_to_the_declared_run(tmp_path):
    data = sample(tmp_path)
    score = assess(tmp_path, *data)
    assert score["continuity"] == "pass" and score["technical"] == "unverified"
    mark = score["stages"]["writer"]["marks"]["1/stop"]
    assert mark["evidence"][0]["block"] == "b3" and mark["source"]["actor"] == "Le"
    assert score["grader"] == "tool:test" and score["duration"]["status"] == "within"
    assert score["quality"]["arc"]["level"] == "clear"


@pytest.mark.parametrize("field", ["case_id", "qa_run_id", "metric_version", "grader"])
def test_wrong_review_identity_is_rejected(tmp_path, field):
    capture, case, sheet = sample(tmp_path)
    sheet[field] = "wrong" if field != "grader" else " "
    with pytest.raises(ValueError):
        assess(tmp_path, capture, case, sheet)


@pytest.mark.parametrize("invalid", [{"block": "b2"}, {"quote": "Absent"}, {"page": 2}, {"quote": ""}])
def test_no_credit_for_a_quote_outside_its_block_or_page(tmp_path, invalid):
    capture, case, sheet = sample(tmp_path)
    sheet["ratings"]["pdf/1/stop"]["evidence"][0].update(invalid)
    assert assess(tmp_path, capture, case, sheet)["continuity"] == "unverified"


def test_missing_source_and_repaired_drift(tmp_path):
    capture, case, sheet = sample(tmp_path)
    (tmp_path / "plan.json").unlink()
    sheet["ratings"]["outline_proposed/1/action-1"]["label"] = "fail"
    result = assess(tmp_path, capture, case, sheet)
    assert result["continuity"] == "fail"
    assert result["stages"]["story_plan"]["status"] == "unverified"
    assert result["stages"]["writer"]["status"] == "pass"
    assert result["first_drift"] == {"stage": "outline_proposed", "mark": "1/action-1", "qualification": "earliest_observed"}


def test_missing_pdf_is_technical_and_unverified(tmp_path):
    data = sample(tmp_path)
    (tmp_path / "script.pdf").unlink()
    result = assess(tmp_path, *data)
    assert result["technical"] == "fail" and result["continuity"] == "unverified"
    assert result["stages"]["pdf"]["status"] == "unverified"


@pytest.mark.parametrize("change", ["speaker", "late", "order"])
def test_invalid_stop_cannot_be_offset_by_quality(tmp_path, change):
    data = sample(tmp_path)
    script = json.loads((tmp_path / "writer.json").read_text())
    blocks = script["scenes"][0]["blocks"]
    if change == "speaker":
        blocks[-1]["speaker"] = "Ba"
    elif change == "late":
        blocks.append({"id": "b4", "kind": "action", "text": "Ba quay di."})
    else:
        blocks[0], blocks[1] = blocks[1], blocks[0]
    export(tmp_path, script)
    result = assess(tmp_path, *data)
    assert result["continuity"] == "fail" and result["first_drift"]["stage"] == "writer"
    if change == "late":
        assert result["stages"]["writer"]["marks"]["1/stop"]["evidence"][-1]["block"] == "b4"


def test_no_lock_is_source_driven_and_missing_rating_never_passes(tmp_path):
    capture, case, sheet = sample(tmp_path)
    del sheet["ratings"]["writer/1/stop"]
    assert assess(tmp_path, capture, case, sheet)["continuity"] == "unverified"
    case["scenes"][0]["stop"] = None
    score = assess(tmp_path, capture, case, sheet)
    assert score["stages"]["writer"]["marks"]["1/stop"]["label"] == "unlocked"


@pytest.mark.parametrize("seconds,expected", [([100, 119], "short"), ([181, 210], "long"),
                                              ([110, 150], "overlap"), ([0, 0], "unverified")])
def test_measured_duration_is_independent(tmp_path, seconds, expected):
    capture, case, sheet = sample(tmp_path)
    sheet["reading"]["seconds"] = seconds
    result = assess(tmp_path, capture, case, sheet)
    assert result["duration"]["status"] == expected and result["continuity"] == "pass"


@pytest.mark.parametrize("field", ["selection_id", "sha256", "expected_image_ids"])
def test_unbound_export_is_not_read_as_the_selected_script(tmp_path, field):
    capture, case, sheet = sample(tmp_path)
    del capture["stages"]["pdf"][field]
    result = assess(tmp_path, capture, case, sheet)
    assert result["stages"]["pdf"]["status"] == "unverified"


def test_review_rejects_a_changed_approved_brief(tmp_path):
    capture, case, sheet = sample(tmp_path)
    case["constraints"] = ["Changed direction."]
    with pytest.raises(ValueError):
        assess(tmp_path, capture, case, sheet)


def test_no_role_for_word_count_or_silence_as_a_grade(tmp_path):
    capture, case, sheet = sample(tmp_path)
    script = json.loads((tmp_path / "writer.json").read_text())
    script["scenes"][0]["blocks"][-1]["kind"] = "action"
    export(tmp_path, script)
    sheet["quality"]["arc"]["evidence"][0]["quote"] = "Wrong."
    result = assess(tmp_path, capture, case, sheet)
    assert result["quality"]["silent_scenes"] == [1]
    assert result["quality"]["arc"]["level"] == "unverified"
    assert result["quality"]["dialogue_silence"]["level"] == "clear"


def test_trace_drift_does_not_invent_a_story_failure(tmp_path):
    capture, case, sheet = sample(tmp_path)
    capture["workflow_trace_id"] = "4" * 32
    sheet["workflow_trace_id"] = capture["workflow_trace_id"]
    result = assess(tmp_path, capture, case, sheet)
    assert result["technical"] == "unverified" and result["continuity"] == "pass"
    assert result["unverified_stages"] and result["first_drift"] is None


def test_unverified_if_reading_basis_or_stage_completion_is_absent(tmp_path):
    capture, case, sheet = sample(tmp_path)
    sheet["reading"]["basis"] = ""
    capture["stages"]["writer"]["complete"] = False
    result = assess(tmp_path, capture, case, sheet)
    assert result["duration"]["status"] == "unverified"
    assert result["stages"]["writer"]["status"] == "unverified"
    assert result["technical"] == "fail"


def test_no_false_pdf_failure_if_reader_cannot_find_a_following_block(tmp_path):
    capture, case, sheet = sample(tmp_path)
    script = json.loads((tmp_path / "writer.json").read_text())
    script["scenes"][0]["blocks"].append({"id": "b4", "kind": "action", "text": "Ba quay di."})
    export(tmp_path, script)
    result = assess(tmp_path, capture, case, sheet)
    assert result["stages"]["writer"]["status"] == "fail"
    assert result["stages"]["pdf"]["marks"]["1/stop"]["label"] == "unverified"


@pytest.mark.parametrize("file,stage", [("raw.json", "outline_proposed"), ("accepted.json", "outline_approved")])
def test_reversed_outline_action_overrules_pass(tmp_path, file, stage):
    data = sample(tmp_path)
    scenes = [{"action": "Le vao. Con ve. Le chao."}]
    write(tmp_path, file, scenes if file == "raw.json" else {"scenes": scenes})
    score = assess(tmp_path, *data)
    assert score["continuity"] == "fail" and score["first_drift"]["stage"] == stage
    assert score["stages"][stage]["marks"]["1/stop"]["reason"] == "wrong_order"


def test_empty_reference_is_not_grounded(tmp_path):
    capture, case, sheet = sample(tmp_path)
    sheet["ratings"]["writer/1/stop"]["evidence"] = [None]
    assert assess(tmp_path, capture, case, sheet)["continuity"] == "unverified"


@pytest.mark.parametrize("file,partial", [("plan", {"draft": {}}), ("accepted", {"id": "o1"}),
                                          ("writer", {"id": "w1"}), ("writer", {"scenes": [{"id": "s1"}]})])
def test_partial_snapshot_is_not_a_verdict(tmp_path, file, partial):
    data = sample(tmp_path)
    write(tmp_path, file + ".json", partial)
    result = assess(tmp_path, *data)
    assert result["technical"] == "fail" and result["continuity"] == "unverified"
    assert result["stages"]["outline_proposed"]["status"] == "pass"
