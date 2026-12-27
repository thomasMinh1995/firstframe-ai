"""Synthetic action pairs. A review must never act as a general override."""
import json

import pytest
from test_scene_review_anchors import proposal, project_client  # noqa: F401
from test_staging_scene_evidence import scene, source
from test_targeted_outline_repair import Model, send

from app.application.ai_provider import StructuredResult
from app.application.outline_cuts import outline_cut_problem
from app.application.scene_count import SceneCountConflict

RULE = "Cảnh hai, An dời giỏ sang trái rồi kéo ghế về phía phải."
CUT = "Cảnh một dừng khi An ngồi xuống."
START = "An ngồi xuống."
LINE = "An giữ vững hai cạnh giỏ rồi nhấc nó sang trái."
CLEAR = LINE.replace("nó", "giỏ")
END = " An kéo ghế sang phải."
RULES = ("Đúng hai cảnh.", CUT, RULE)


def verdict(text):
    findings = []
    rows = [scene(START, "An"), scene(text, "An, Bà Nhàn")]
    issue = outline_cut_problem(source("Dọn đồ.", *RULES), rows, decisions=findings)
    return issue, [d for d in findings if d.verdict == "UNCERTAIN"]


def test_reference_is_not_missing_or_passed():
    issue, pending = verdict(LINE + END)
    assert issue and len(pending) == 1
    assert pending[0].evidence == LINE and pending[0].scene == 2
    assert verdict(CLEAR + END) == (None, [])


@pytest.mark.parametrize("text", [
    END.strip(), LINE, LINE.replace("trái", "phải") + END,
    LINE.replace("nhấc", "định nhấc") + END, LINE.replace("nhấc", "Bà Nhàn nhấc") + END,
    LINE.replace("giỏ", "sọt") + END, LINE.replace("nó", "hai cạnh") + END,
    END.strip() + " " + LINE, LINE + " " + LINE + END,
])
def test_definite_errors_cannot_be_approved(text):
    issue, pending = verdict(text)
    assert issue and not pending


class Reviewer(Model):
    def __init__(self, **change):
        super().__init__([START, LINE + END], ["An bỏ đi.", CLEAR + END])
        self.change = change
        self.calls = []

    def request_structured(self, request):
        self.calls.append(request.stage)
        if request.stage != "outline_cut_review":
            return super().request_structured(request)
        data = json.loads(request.input_text)
        if "reference" not in data:
            return super().request_structured(request)
        assert data["reference"]["evidence"] == LINE
        evidence = dict(problem="", scene=2, requirement=RULE, evidence=LINE,
                        actor="An", object_name="giỏ", whole_object=True)
        return StructuredResult(request.response_model(**{**evidence, **self.change}), "ok")


def test_positive_binding_is_recheckable_without_a_model(proposal):
    provider = Reviewer()
    ready = send(proposal, provider, *RULES)
    assert provider.calls == ["scene_generation", "outline_cut_review"]
    assert [s.action for s in ready.scenes] == [START, CLEAR + END]
    assert not outline_cut_problem(ready.source_outline.source.context, ready.scenes)


@pytest.mark.parametrize("change", [
    dict(scene=1), dict(evidence=END.strip()), dict(actor="Bà Nhàn"), dict(object_name="ghế"),
    dict(whole_object=False), dict(requirement=CUT), dict(problem="Chưa rõ vật."),
])
def test_unbound_review_uses_one_existing_targeted_repair(proposal, change):
    provider = Reviewer(**change)
    ready = send(proposal, provider, *RULES)
    assert provider.calls == ["scene_generation", "outline_cut_review"] * 2
    first, retry = provider.sent
    assert "repair_targets" not in first and retry["preserve_scenes"] == [1]
    target, = retry["repair_targets"]
    assert target["scene"] == 2
    assert any(v["code"] == "object_reference" and v["evidence"] == LINE for v in target["violations"])
    assert [s.action for s in ready.scenes] == [START, CLEAR + END]


def test_repeated_ambiguity_stops(proposal):
    provider = Reviewer(whole_object=False)
    provider.candidates = provider.candidates[:1]
    with pytest.raises(SceneCountConflict):
        send(proposal, provider, *RULES)
    assert len(provider.sent) == 2
    assert provider.calls.count("outline_cut_review") == 1


def test_no_new_review_stage_without_cut_locks(proposal):
    provider = Reviewer()
    ready = send(proposal, provider, "Đúng hai cảnh.", RULE)
    assert provider.calls == ["scene_generation", "scene_generation"]
    assert ready.scenes[1].action == CLEAR + END
    assert provider.sent[-1]["repair_targets"][0]["violations"][0]["code"] == "object_reference"


def test_review_must_not_override_an_unrelated_cut(proposal):
    provider = Reviewer()
    provider.candidates = [["An bước đi.", LINE + END]]
    with pytest.raises(SceneCountConflict):
        send(proposal, provider, *RULES)
    assert "outline_cut_review" not in provider.calls


def test_cannot_reuse_positive_claim_after_edit(proposal):
    ready = send(proposal, Reviewer(), *RULES)
    ready.scenes[1].action = LINE + END
    assert outline_cut_problem(ready.source_outline.source.context, ready.scenes)
