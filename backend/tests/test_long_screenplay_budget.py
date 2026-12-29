from app.api.request_body import DEFAULT_API_MAX_REQUEST_BYTES
from app.api.schemas.screenplay_import import ScreenplayImport
from app.application.import_project import build_project
from scripts.long_screenplay_budget import build, measure, size


def test_reference_shape_replays_through_existing_v1():
    sample = build(3, 12, 800, 20, "ề")
    project = build_project(ScreenplayImport.model_validate(sample))
    assert len(project.screenplay.scenes) == 3
    assert len(project.screenplay.scenes[-1].blocks) == 4
    assert project.screenplay_versions[0].screenplay == project.screenplay
    assert len(sample["raw_text"]) == 800
    assert len(sample["segments"]) == 20


def test_bytes_include_json_escaping_and_multibyte_text():
    assert size("a") == 3
    assert size("ữ") == 5
    assert size("🎬") == 6
    assert size('"') == 4
    assert size("\n") == 4


def test_budget_has_separate_import_and_save_sizes():
    stats = measure(100, 2000, 150000, 4200, "ắ", 2)
    assert stats["import_bytes"] < DEFAULT_API_MAX_REQUEST_BYTES
    assert stats["edit_bytes"] < DEFAULT_API_MAX_REQUEST_BYTES
    assert stats["db_bytes"] >= stats["snapshot_bytes"] * 3
    assert stats["peak_bytes"] > 0
    assert stats["readback_ok"]
