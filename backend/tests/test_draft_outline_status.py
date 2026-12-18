"""A saved outline shell is a checkpoint, not a published set of scenes."""
import pytest

from app.api.routes import draft_runs as api
from app.application import draft_workflow as flow
from app.application.scene_count import SceneCountConflict
from app.application.screenplay_composition import SceneSourceConflict
from test_draft_runs import begin, drafting, project_client  # noqa: F401


PRIVATE = "PRIVATE-PROVIDER-DATA"


def pause(drafting, monkeypatch, failure):
    client, providers, project, base, path, _ = begin(drafting)

    def reject(*args, **kwargs):
        raise failure

    monkeypatch.setattr(flow, "suggest_scenes", reject)
    revision = client.get(path).json()["candidate_revision"]
    assert client.post(path + "/continue", json={"candidate_revision": revision}).status_code == 200
    info = client.get(path).json()
    candidate = client.get(path + "/candidate").json()["project"]
    assert info["step"] == "outline" and info["status"] == "partial"
    assert info["total_scenes"] == info["completed_scenes"] == 0
    assert candidate["draft"] and not candidate["scene_outline"]["scenes"]
    assert candidate["screenplay"] is None and not providers[2].requests
    assert PRIVATE not in str(info) and PRIVATE not in client.get(base).text
    return client, path, info, api.store().get_run(project["id"], path.split("/")[-1])


@pytest.mark.parametrize("error,scene", [
    (SceneCountConflict("Lỗi lặp lại sau khi thử sửa. Cảnh 1. " + PRIVATE), 1),
    (SceneCountConflict("Cảnh 2. " + PRIVATE), 2),
    (SceneSourceConflict("Cảnh 3. " + PRIVATE), 3),
    (SceneCountConflict("Dàn cảnh có 8 cảnh. " + PRIVATE), None),
    (SceneCountConflict("Cảnh 123456789. " + PRIVATE), None),
    (SceneCountConflict("Dữ liệu bên ngoài. Cảnh 4. " + PRIVATE), None),
])
def test_rejected_outline_explains_next_step_without_publishing_private_text(drafting, monkeypatch, error, scene):
    client, path, info, saved = pause(drafting, monkeypatch, error)
    assert PRIVATE in saved["error"]
    if scene:
        assert f"Cảnh {scene}" in info["error"] and "điểm dừng" in info["error"]
    else:
        assert "Cảnh " not in info["error"] and "số cảnh" in info["error"]
    assert "Dàn cảnh" in info["error"] or "dàn cảnh" in info["error"]
    assert info["continue_block_reason"] == "outline_rejected" and not info["can_continue"]
    assert "lượt mới" in info["continue_block_message"]
    item = next(i for i in info["workflow_items"] if i["kind"] == "outline")
    assert item["status"] == "failed" and item["result"] is None
    assert item["error_code"] == "outline_rejected"
    resume = client.post(path + "/continue", json={"candidate_revision": info["candidate_revision"]})
    assert resume.status_code == 409 and PRIVATE not in resume.text
    assert client.get(path).json() == info


def test_unclassified_failure_cannot_pretend_to_be_a_cut(drafting, monkeypatch):
    _, _, info, _ = pause(drafting, monkeypatch, RuntimeError("Cảnh 1. " + PRIVATE))
    assert "Cảnh 1" not in info["error"] and "điểm dừng" not in info["error"]
    assert info["can_continue"]


def test_legacy_empty_shell_is_still_safe_and_identifiable(drafting, monkeypatch):
    _, _, _, saved = pause(drafting, monkeypatch,
                          SceneCountConflict("Lỗi lặp lại sau khi thử sửa. Cảnh 1. " + PRIVATE))
    saved.pop("outline_rejected", None)
    for row in saved["workflow_items"]:
        if row["kind"] == "outline":
            row["error_code"] = "provider_error"
    report = api.brief(saved)
    assert PRIVATE not in str(report)
    assert "Cảnh 1" in report["error"] and "điểm dừng" in report["error"]
    assert not report["can_continue"]


def test_no_offer_to_export_a_nonexistent_screenplay(drafting, monkeypatch):
    _, _, _, saved = pause(drafting, monkeypatch, SceneCountConflict("Cảnh 1. " + PRIVATE))
    saved["review_error"] = "Card review contains an invalid anchor or missing next step."
    report = api.brief(saved)
    assert report["review_error_code"] == "invalid_anchor"
    assert "liên kết card" in report["review_error"] and "PDF" not in report["review_error"]


def test_overload_at_outline_keeps_the_saved_plan_and_can_recover(drafting, monkeypatch):
    from app.application.ai_provider import ProviderUnavailableError

    client, providers, _, _, path, _ = begin(drafting)
    original = providers[1].request_structured

    def unavailable(request):
        raise ProviderUnavailableError(PRIVATE)

    def resume():
        revision = client.get(path).json()["candidate_revision"]
        assert client.post(path + "/continue", json={"candidate_revision": revision}).status_code == 200
        return client.get(path).json(), client.get(path + "/candidate").json()["project"]

    monkeypatch.setattr(providers[1], "request_structured", unavailable)
    run, saved = resume()
    assert run["status"] == "partial" and run["step"] == "outline"
    assert not saved["scene_outline"]["scenes"] and saved["screenplay"] is None
    assert "503" in run["error"] and PRIVATE not in str(run)
    assert run["can_continue"] and "điểm dừng" not in run["error"]
    monkeypatch.setattr(providers[1], "request_structured", original)
    finished, project = resume()
    assert finished["status"] == "ready" and project["draft"] == saved["draft"]
    assert project["scene_outline"]["scenes"] and finished["completed_scenes"] == finished["total_scenes"] > 0
