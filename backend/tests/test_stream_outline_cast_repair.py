"""The provider owns the cast. A reserved line cannot supply missing people."""
import json
from uuid import uuid4

import pytest
from test_langfuse_export import langfuse, staging  # noqa: F401
from test_scene_review_anchors import project_client, proposal  # noqa: F401
from test_stream_closing_cast import Outline, ReviewReached, RULE, run
from test_workflow_trace import events, sink  # noqa: F401

from app.application.ai_provider import response_schema
from app.application.scene_count import SceneCountConflict
from app.application.workflow_tracing import action


class Repair(Outline):
    def __init__(self, corrected=""):
        super().__init__("", "Mẹ")
        self.corrected = corrected
        self.requests = []

    def request_structured(self, request):
        if request.stage == "scene_generation":
            if self.requests:
                self.cast = self.corrected
            self.requests.append(request)
        return super().request_structured(request)


def test_draft_cast_requested_in_both_schemas(proposal):
    engine = Repair()
    with pytest.raises(SceneCountConflict) as blocked:
        run(proposal, engine, [RULE])
    assert blocked.value.outline_hints["2"][:2] == ["speaker_cast", "empty_cast"]
    assert engine.calls == ["scene_generation"] * 2
    for request in engine.requests:
        schema = response_schema(request, "gemini")
        scenes = schema["properties"]["scenes"]
        assert scenes["minItems"] == scenes["maxItems"] == 2
        item = schema["$defs"][scenes["items"]["$ref"].split("/")[-1]]
        assert "characters" in item["required"]
        assert "default" not in item["properties"]["characters"]
        assert "closing_speaker" in item["properties"]["characters"]["description"]


def test_repair_targets_missing_field_and_keeps_first_scene(proposal):
    engine = Repair("Huy và Mẹ")
    with pytest.raises(ReviewReached) as review:
        run(proposal, engine, [RULE])
    assert engine.calls == ["scene_generation", "scene_generation", "outline_cut_review"]
    data = json.loads(engine.requests[1].input_text)
    assert data["preserve_scenes"] == [1]
    assert data["previous_candidate"][-1]["characters"] == ""
    target, = data["repair_targets"]
    assert target["scene"] == 2
    speaker, = [v for v in target["violations"] if v["code"] == "speaker"]
    assert speaker["field"] == "characters" and speaker["evidence"] == ""
    assert "closing_speaker" in speaker["requirement"]
    first, final = review.value.args[0]["scenes"]
    assert first["characters"] == "Huy" and final["characters"] == "Huy, Mẹ"


@pytest.mark.parametrize("cast,reason", [(" , / ", "empty_cast"), ("Huy", "not_listed")])
def test_incomplete_repair_does_not_infer_cast_or_add_calls(proposal, cast, reason):
    engine = Repair(cast)
    with pytest.raises(SceneCountConflict) as blocked:
        run(proposal, engine, [RULE])
    assert reason in blocked.value.outline_hints["2"]
    assert engine.calls == ["scene_generation"] * 2


def test_trace_shows_only_counts_before_normalization_and_after_assembly(proposal, sink):
    trace_id = uuid4().hex
    with pytest.raises(ReviewReached), action("draft_run", trace_id):
        run(proposal, Repair("Huy và Mẹ"), [RULE])
    counts = [r["metadata"] for r in events(sink, trace_id) if r["name"] == "outline_cast"]
    assert [r["attempt"] for r in counts] == [1, 2]
    assert [r["cast_counts"] for r in counts] == [
        [[1, 0], [1, 0], [1, 0]], [[1, 1], [1, 2], [1, 2]]]
    assert all(set(r) == {"status", "attempt", "cast_counts"} for r in counts)


@pytest.mark.parametrize("bad", ["name", True, -1, 1001, None, 1.5, {"role": "actor"}])
def test_invalid_count_drops_whole_field(sink, bad):
    from app.application.trace_policy import export_fields

    data = {"metadata": {"cast_counts": [[1], [bad], [0]]}}
    assert "cast_counts" not in export_fields(data).get("metadata", {})


def test_direct_cut_schema_keeps_transition_locked_and_omission_repairable():
    from pydantic import ValidationError

    from app.application.scene_suggestions import _DirectCastScene

    schema = _DirectCastScene.model_json_schema()
    assert "characters" in schema["required"]
    assert "transition" not in schema["properties"]
    assert _DirectCastScene(title="Bếp", action="Mẹ chờ.").characters == ""
    with pytest.raises(ValidationError):
        _DirectCastScene(title="Bếp", action="Mẹ chờ.", transition="Đổi cảnh.")
