"""Only server-selected closing speaker codes may leave the saved draft run."""
import json

import pytest
from test_draft_outline_status import PRIVATE, pause
from test_draft_runs import drafting, project_client  # noqa: F401
from test_scene_review_anchors import proposal  # noqa: F401

from app.api.routes.draft_runs import brief
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.scene_count import SceneCountConflict
from app.application.scene_suggestions import suggest_scenes


class ClosingSpeaker:
    metadata = ProviderMetadata("fake", "scene")

    def __init__(self, reason):
        self.reason = reason
        self.sent = []

    def request_structured(self, request):
        assert request.stage == "scene_generation"
        self.sent.append(json.loads(request.input_text))
        # Change the failure on repair to verify that only the last verdict survives.
        reason = self.reason if len(self.sent) == 2 else "speaker_cast"
        speaker = "Minh" if reason == "speaker_cast" else "Bà Lan"
        action = "Hà cất lời hỏi" if reason == "speaker_cue" else "Bà Lan hỏi"
        if reason == "speaker_length":
            action = "Bà Lan " + "a" * 9980 + "."
        return StructuredResult(request.response_model(closing_speaker=speaker, scenes=[
            dict(title="Bếp", characters="Hà", action="Hà buông tay khỏi chén."),
            dict(title="Ở lại", characters="Hà, Bà Lan", action=action),
        ]), "draft")


@pytest.mark.parametrize("code,label", [
    ("speaker_cast", "danh sách nhân vật"),
    ("speaker_cue", "lời dẫn"),
    ("speaker_length", "10.000"),
])
def test_last_speaker_failure_is_specific_but_repair_stays_generic(
        proposal, drafting, monkeypatch, code, label):
    context = proposal.source_outline.source.context
    context.idea = ("Phim ngắn trong bếp. Cảnh một dừng khi Hà buông tay khỏi chén. "
                    "Cảnh hai, mẹ hỏi “Mai con đi à?”. Cắt ngay sau câu này.")
    context.constraints = ["Đúng hai cảnh.", "Cảnh một chỉ có Hà."]
    engine = ClosingSpeaker(code)
    with pytest.raises(SceneCountConflict) as failure:
        suggest_scenes(proposal, engine, draft_config={}, review_uncertain=True)
    first, retry = engine.sent
    assert "repair_targets" not in first
    assert any(v["code"] == "speaker" for t in retry["repair_targets"] for v in t["violations"])
    hints = failure.value.outline_hints
    assert code in hints["2"] and "speaker" not in hints["2"]
    _, _, info, _ = pause(drafting, monkeypatch, failure.value)
    expected = {"scene": 2, "code": code}
    if code == "speaker_cast":
        expected["reason"] = "not_listed"
    assert info["outline_speaker_issue"] == expected
    assert "Cảnh 2" in info["error"] and label in info["error"].lower()
    assert "outline_hints" not in info and info["error_code"] == "outline_rejected"
    assert info["continue_block_reason"] == "outline_rejected" and not info["can_continue"]


def test_old_and_malformed_hints_do_not_publish_speaker_data(drafting, monkeypatch):
    _, _, info, saved = pause(drafting, monkeypatch, SceneCountConflict(
        PRIVATE, outline_hints={"2": ["speaker", PRIVATE]}))
    assert "kiểm người nói" in info["error"].lower()
    assert "outline_speaker_issue" not in info
    for detail in ([], [PRIVATE], ["empty_cast", "not_listed"], [{}]):
        legacy = brief(dict(saved, outline_hints={"2": ["speaker_cast", *detail]}))
        assert legacy["outline_speaker_issue"] == {"scene": 2, "code": "speaker_cast"}
        assert PRIVATE not in str(legacy) and "danh sách nhân vật" in legacy["error"]
    for hints in ({"7": ["speaker_cast"]}, {"1": "speaker_cast"}, {"2": [PRIVATE, {}]}, None):
        result = brief(dict(saved, outline_hints=hints, outline_speaker_issue={"scene": 2, "code": PRIVATE}))
        assert PRIVATE not in str(result) and "outline_speaker_issue" not in result
