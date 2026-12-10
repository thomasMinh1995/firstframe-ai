import hashlib
import json

from scripts.golden_run_evidence import build_report


def write(tmp_path, name, data):
    (tmp_path / name).write_text(json.dumps(data), encoding="utf-8")
    return name


def fixture(tmp_path):
    script = {"id": "script", "version": 2, "scenes": [{"id": "s1"}]}
    pdf = tmp_path / "script.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    capture = {
        "qa_run_id": "run-1", "case_id": "case-1", "project_id": "p1",
        "brief_version": "v1", "metric_version": "v1", "git_sha": "dev-a", "model": "qa",
        "stages": {
            "brief": {"snapshot": write(tmp_path, "brief.json", {"idea": "Mai làm việc."})},
            "story_plan": {
                "snapshot": write(tmp_path, "plan.json", {"draft": {"id": "plan"}}),
                "trace_id": "t1",
                "trace_readback": write(tmp_path, "trace.json", {"trace_id": "t1", "observations": [{"id": "o1"}]}),
                "dataset_runs": ["dr1"],
            },
            "outline_proposed": {"snapshot": write(tmp_path, "raw.json", [{"id": "scene"}])},
            "outline_approved": {"snapshot": write(tmp_path, "accepted.json", {"id": "outline"})},
            "writer": {"snapshot": write(tmp_path, "writer.json", script)},
            "pdf": {
                "snapshot": write(tmp_path, "handoff.json", {
                    "id": "selected", "screenplay": script, "screenplay_sketch_ids": {"s1": "image-1"},
                }),
                "file": pdf.name, "sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
                "selection_id": "selected", "expected_image_ids": {"s1": "image-1"},
            },
        },
        "findings": [
            {"stage": "writer", "requirement": "cut", "observed": "Writer giữ lỗi."},
            {"stage": "outline_proposed", "requirement": "cut", "observed": "Cảnh kết muộn."},
        ],
    }
    return capture


def test_links_versions_and_orders_drift(tmp_path):
    report = build_report(tmp_path, fixture(tmp_path))
    assert report["stages"]["story_plan"]["trace_status"] == "verified"
    assert report["stages"]["story_plan"]["dataset_runs"] == ["dr1"]
    assert report["pdf_status"] == "linked"
    assert report["first_drift"]["stage"] == "outline_proposed"
    assert report["first_drift"]["qualification"] == "first"


def test_missing_source_and_trace_qualify_drift(tmp_path):
    capture = fixture(tmp_path)
    (tmp_path / "plan.json").unlink()
    (tmp_path / "trace.json").unlink()
    report = build_report(tmp_path, capture)
    assert report["stages"]["story_plan"]["trace_status"] == "unverified"
    assert report["stages"]["story_plan"]["status"] == "missing"
    assert report["first_drift"]["qualification"] == "earliest_observed"


def test_rejects_mismatched_selection_or_export(tmp_path):
    capture = fixture(tmp_path)
    handoff = tmp_path / "handoff.json"
    correct = handoff.read_text()
    selection = json.loads(correct)
    selection["screenplay"]["version"] += 1
    write(tmp_path, "handoff.json", selection)
    assert build_report(tmp_path, capture)["pdf_status"] == "mismatch"
    handoff.write_text(correct)
    capture["stages"]["pdf"]["expected_image_ids"]["s1"] = "another-image"
    assert build_report(tmp_path, capture)["pdf_status"] == "mismatch"
    capture["stages"]["pdf"]["expected_image_ids"]["s1"] = "image-1"
    (tmp_path / "script.pdf").write_bytes(b"%PDF-1.4\nwrong")
    assert build_report(tmp_path, capture)["pdf_status"] == "mismatch"
