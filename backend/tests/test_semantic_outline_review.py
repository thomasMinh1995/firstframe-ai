"""Exercise the opt-in draft policy with an in-memory provider only."""
import json

import pytest
from test_draft_runs import begin, drafting  # noqa: F401
from test_scene_review_anchors import END, VALID, Provider, project_client, proposal  # noqa: F401

from app.api.schemas.scenes import Scene
from app.application import scene_suggestions, semantic_review
from app.application.ai_provider import (
    MalformedProviderResponseError,
    ProviderMetadata,
    StructuredResult,
)
from app.application.draft_workflow import configuration
from app.application.scene_suggestions import OutlineCutReview, suggest_scenes

FLAG = "FIRSTFRAME_OUTLINE_SEMANTIC_REVIEW"


class Judge:
    metadata = ProviderMetadata("gemini", "fixture")

    def __init__(self):
        self.calls = []

    def request_structured(self, request):
        self.calls.append(request)
        if request.response_model is OutlineCutReview:
            return StructuredResult(OutlineCutReview(problem=""), "fake")
        data = json.loads(request.input_text)
        rows = [row(id=r["id"], scene=r["scene"], quote=END)
                for r in data["requirements"]]
        for entry, rule in zip(rows, data["requirements"], strict=True):
            if "mở hộp" in rule["text"]:
                entry["quote"] = VALID
        return StructuredResult(request.response_model(scope=[1], results=rows), "fake")


def test_only_opt_in_replaces_existing_review(proposal, monkeypatch):  # noqa: F811
    generator, judge = Provider(VALID), Judge()
    providers = [generator] * 4 + [judge]
    monkeypatch.delenv(FLAG, raising=False)
    original = configuration(providers)
    assert "outline_semantic_review" not in original
    suggest_scenes(proposal, generator, reviewer=judge, draft_config=original)
    assert judge.calls[0].response_model is OutlineCutReview
    monkeypatch.setenv(FLAG, "true")
    enabled = configuration(providers)
    assert enabled != original
    assert suggest_scenes(proposal, generator, reviewer=judge, draft_config=enabled).status == "ready"
    assert [r.stage for r in judge.calls] == ["outline_cut_review"] * 2
    assert judge.calls[-1].response_model is not OutlineCutReview
    assert "outline_semantic_review" not in configuration([generator] * 5)


def row(**changes):
    return {"extra_ids": [], "id": "R1", "scene": 1, "field": "action", "quote": VALID, "verdict": "PASS",
            "reason": "supported", "explanation": "Đúng chủ thể.", "fix": "", **changes}


def response(rows, scope=(1,)):
    return semantic_review.ChecklistReview(scope=list(scope), results=rows)


def bind(rows, scope=(1,), action=VALID + " " + END, decisions=()):
    scene = Scene(id="00000000-0000-4000-8000-000000000001", action=action)
    rules = semantic_review.requirements({"1": ["Thu mở hộp."], "final": ["Thu mở hộp."]}, 1)
    return semantic_review.bind(response(rows, scope), rules, [scene], {scene.id: "Chuyển cảnh."}, decisions)


@pytest.mark.parametrize("rows", [
    [], [row(), row()], [row(id="R9")], [row(scene=2)], [row(field="transition")],
    [row(quote="")], [row(quote="khui hộp.")], [row(quote="Thu bịa thêm.")],
    [row(fix="Thêm cảnh.")], [row(verdict="FAIL")], [row(verdict="FAIL", reason="contradiction")],
    [row(verdict="FAIL", reason="missing", fix="Bổ sung.")],
])
def test_unbound_or_inconsistent_review_never_passes(rows):
    with pytest.raises(MalformedProviderResponseError):
        bind(rows)


def test_scope_exact_evidence_and_last_action_for_absence():
    assert not bind([row()])
    with pytest.raises(MalformedProviderResponseError):
        bind([row()], scope=[1, 2])
    with pytest.raises(MalformedProviderResponseError):
        bind([row()], action=f"{VALID} {VALID}")
    with pytest.raises(MalformedProviderResponseError):
        bind([row()], action="Thu nhìn sang.")
    issue = row(verdict="FAIL", reason="missing", quote=END, explanation="Thiếu mở hộp.", fix="Mở trước khi dừng.")
    assert bind([issue], action=END)[0][1].reason == "missing"
    with pytest.raises(semantic_review.UncertainReview):
        bind([row(verdict="UNCERTAIN", reason="ambiguous", quote="")])


def test_checklist_has_no_answer_key_or_fixed_names():
    data = semantic_review.requirements({"2": ["B"], "1": ["A"], "final": ["B", "C"]}, 2)
    assert [(r["scene"], r["text"]) for r in data] == [(2, "B"), (1, "A"), (2, "C")]
    assert len({r["id"] for r in data}) == 3
    assert semantic_review.review(None, {}, [], {}, [], "vi") == []
    with pytest.raises(MalformedProviderResponseError):
        semantic_review.requirements({"3": ["A"]}, 2)


@pytest.mark.parametrize("outcome,unsupported", [
    ("outline_uncertain", False), ("outline_review_invalid", False), ("outline_uncertain", True),
])
def test_draft_stops_without_repair_writer_or_duplicate(drafting, monkeypatch, outcome, unsupported):  # noqa: F811
    monkeypatch.setenv(FLAG, "true")
    monkeypatch.setattr(scene_suggestions, "cut_instructions", lambda _: {"1": ["Cha đặt lá thư."]})
    if unsupported:
        monkeypatch.setattr(scene_suggestions, "cut_instructions", lambda _: {"1": ["Cha mở hộp."]})
    judge = Judge()
    drafting[1].append(judge)

    def reply(req):
        judge.calls.append(req)
        entry = row(verdict="UNCERTAIN", reason="ambiguous", quote="", explanation="PRIVATE")
        if unsupported:
            scene = json.loads(req.input_text)["scenes"][0]
            assert scene["sources"]["1a1"] == "Cha đặt lá thư."
            entry = row(quote=scene["sources"]["1a1"], explanation="PRIVATE")
        return StructuredResult(response([entry] if outcome == "outline_uncertain" else [], [1, 2]), "fake")

    monkeypatch.setattr(judge, "request_structured", reply)
    client, providers, _, _, path, _ = begin(drafting)
    rev = client.get(path).json()["candidate_revision"]
    assert client.post(path + "/continue", json={"candidate_revision": rev}).is_success
    info = client.get(path).json()
    assert info["continue_block_reason"] == outcome and "PRIVATE" not in str(info)
    assert not info["can_continue"] and not providers[2].requests
    assert client.post(path + "/continue", json={"candidate_revision": info["candidate_revision"]}).status_code == 409
    assert len(judge.calls) == len(providers[1].requests) == 1
    assert client.get(path + "/candidate").json()["project"]["draft"]


def test_two_violations_share_one_retry_and_preserve_unrelated_scene(proposal, monkeypatch):  # noqa: F811
    from test_targeted_outline_repair import Model

    context = proposal.source_outline.source.context
    context.constraints = ["Đúng ba cảnh.", "Cảnh một, An nhìn ra vườn.", "Cảnh ba, An ngồi xuống."]
    monkeypatch.setattr(scene_suggestions, "cut_instructions", lambda _: {
        "1": [context.constraints[1]], "3": [context.constraints[2]]})
    first = ["An nhìn lên trần.", "An đợi.", "An đứng lên."]
    fixed = ["An nhìn ra vườn.", "An bỏ đi.", "An ngồi xuống."]
    model = Model(first, fixed)
    judge = Judge()

    def reply(req):
        judge.calls.append(req)
        data = json.loads(req.input_text)
        assert set(data) == {"requirements", "scenes", "response_language"}
        assert len(data["requirements"]) == 2
        changes = {"verdict": "FAIL", "reason": "contradiction", "explanation": "Sai hành động.",
                   "fix": "Giữ hành động tác giả chốt."} if len(judge.calls) == 1 else {}
        rows = [row(id=r["id"], scene=r["scene"], quote=data["scenes"][r["scene"]-1]["action"], **changes)
                for r in data["requirements"]]
        return StructuredResult(response(rows, [1, 2, 3]), "fake")

    monkeypatch.setattr(judge, "request_structured", reply)
    monkeypatch.setenv(FLAG, "true")
    result = suggest_scenes(proposal, model, reviewer=judge, draft_config=configuration([model, judge]))
    assert len(judge.calls) == len(model.sent) == 2
    assert result.scenes[1].action == first[1]
    retry = model.sent[1]
    assert retry["preserve_scenes"] == [2]
    assert [t["violations"][0]["evidence"] for t in retry["repair_targets"]] == [first[0], first[2]]


def test_disagreement_or_ambiguity_cannot_authorize_repair():
    from types import SimpleNamespace

    conflict = row(verdict="FAIL", reason="contradiction", fix="Đổi người thực hiện.")
    local = SimpleNamespace(scene=1, verdict="PASS", requirement="Thu mở hộp.", evidence=VALID)
    with pytest.raises(semantic_review.UncertainReview):
        bind([conflict], decisions=[local])
    assert bind([row(field="transition", quote="Chuyển cảnh.", verdict="FAIL",
                     reason="contradiction", fix="Giữ mốc.")])[0][1].field == "transition"
    rules = semantic_review.requirements({"1": ["A", "B"]}, 1)
    mixed = response([conflict, row(id="R2", verdict="UNCERTAIN", reason="ambiguous", quote="")])
    with pytest.raises(semantic_review.UncertainReview):
        semantic_review.bind(mixed, rules, [SimpleNamespace(action=VALID)], {}, [])


def test_review_503_reuses_generation_and_freezes_policy(drafting, monkeypatch):  # noqa: F811
    from app.application.ai_provider import ProviderUnavailableError

    monkeypatch.setenv(FLAG, "true")
    monkeypatch.setattr(scene_suggestions, "cut_instructions", lambda _: {"1": ["Cha đặt lá thư."]})
    judge = Judge()
    drafting[1].append(judge)

    def reply(req):
        judge.calls.append(req)
        if len(judge.calls) == 1:
            raise ProviderUnavailableError("busy")
        assert json.loads(req.input_text)["scenes"][0]["action"].startswith("Cha đặt lá thư.")
        return StructuredResult(response([row(quote="Cha đặt lá thư.")], [1, 2]), "fake")

    monkeypatch.setattr(judge, "request_structured", reply)
    client, providers, _, _, path, _ = begin(drafting)

    def resume():
        revision = client.get(path).json()["candidate_revision"]
        return client.post(path + "/continue", json={"candidate_revision": revision})

    assert resume().is_success
    assert client.get(path).json()["provider_rejection"] == "unavailable"
    with monkeypatch.context() as patch:
        patch.setattr(semantic_review, "PROMPT", "different")
        assert client.get(path).json()["continue_block_reason"] == "configuration_changed"
        assert resume().status_code == 409
    assert resume().is_success
    assert client.get(path).json()["status"] == "ready"
    assert len(providers[1].requests) == 1
    assert len(judge.calls) == 2 and judge.calls[0] == judge.calls[1]
