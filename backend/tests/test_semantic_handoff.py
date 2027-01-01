import json

import pytest
from test_draft_runs import drafting  # noqa: F401
from test_scene_review_anchors import END, MAYBE, Provider, project_client, proposal  # noqa: F401
from test_semantic_outline_review import FLAG, Judge, response, row

from app.application.ai_provider import StructuredResult
from app.application.draft_workflow import configuration
from app.application.scene_suggestions import suggest_scenes

LINE = "Thu bước đến bàn. " + MAYBE


class Reviewer(Judge):
    def request_structured(self, request):
        self.calls.append(request)
        data = json.loads(request.input_text)
        rows = [row(id=r["id"], quote=MAYBE if "mở hộp" in r["text"] else END,
                    explanation="Đại từ chỉ người vừa tới bàn.") for r in data["requirements"]]
        return StructuredResult(response(rows), "test")


def test_existing_review_can_resolve_unclear_actor(proposal, monkeypatch):  # noqa: F811
    monkeypatch.setenv(FLAG, "true")
    engine, judge = Provider(LINE), Reviewer()
    result = suggest_scenes(proposal, engine, reviewer=judge, draft_config=configuration([engine, judge]))
    assert result.status == "ready" and result.scenes[0].action == LINE + " " + END
    assert engine.requests == ["scene_generation"] and len(judge.calls) == 1


@pytest.mark.parametrize("change", ["none", "scene", "rule", "link", "keys", "copy", "config", "id"])
def test_only_original_source_and_decision_survive_checkpoint(proposal, monkeypatch, change):  # noqa: F811
    from app.application import semantic_review
    from app.application.outline_cuts import outline_cut_problem

    monkeypatch.setenv(FLAG, "true")
    engine, judge = Provider(LINE), Reviewer()
    config = configuration([engine, judge])
    approved = []
    result = suggest_scenes(proposal, engine, reviewer=judge, draft_config=config, approved=approved)
    outline = proposal.source_outline
    outline.scenes = result.scenes
    record = json.loads(json.dumps(semantic_review.seal(outline, result.transitions, approved, config)))
    other = outline.model_copy(deep=True)
    if change == "scene":
        outline.scenes[0].action = "Duyên mở hộp."
    if change == "rule":
        outline.source.context.constraints.append("Giữ nắp đóng.")
    if change == "link":
        record["links"][outline.scenes[0].id] = "Duyên đi ra."
    if change == "keys":
        record["keys"].clear()
    if change == "config":
        config["outline_semantic_review"] = "changed"
    if change == "id":
        outline.scenes[0].id = "00000000-0000-4000-8000-000000000001"
    if change == "copy":
        other.scenes[0].location = "Ngoài sân"
    else:
        other = outline.model_copy(deep=True)
    if change != "none":
        with pytest.raises(semantic_review.UncertainReview):
            semantic_review.restore(record, outline, other, config)
        return
    allowed = semantic_review.restore(record, outline, other, config)
    assert len(approved) == 1 and allowed(approved[0])
    assert outline_cut_problem(outline.source.context, outline.scenes)
    assert not outline_cut_problem(outline.source.context, outline.scenes, resolved=allowed)
    from dataclasses import replace
    assert not allowed(replace(approved[0], scene=2))
    assert not allowed(replace(approved[0], verdict="FAIL"))


@pytest.mark.parametrize("tamper", [False, True])
def test_resume_writer_after_503(drafting, monkeypatch, tamper):  # noqa: F811
    from uuid import uuid4

    from test_draft_runs import api
    from test_pending_scene_decisions import ids, resume
    from test_projects import payload, start_project
    from test_scene_review_anchors import CUT, RULE

    from app.application.ai_provider import ProviderUnavailableError

    monkeypatch.setenv(FLAG, "true")
    client, providers = drafting
    engine, judge = Provider(LINE), Reviewer()
    providers[1] = engine
    providers.append(judge)
    writer = providers[2]
    writer.error = ProviderUnavailableError("503")
    writer.output.scene.blocks[0].text = "Thu mở hộp. Thu dừng tay."
    writer.output.scene.blocks = writer.output.scene.blocks[:1]
    project = start_project(client)
    url = f"/api/projects/{project['id']}"
    saved = client.put(url, json={**payload(project), "idea": "Hai chị em dọn bàn.",
                                  "constraints": ["Đúng một cảnh.", RULE, CUT]}).json()
    uid = str(uuid4())
    path = url + "/draft-runs/" + uid
    assert client.post(url + "/draft-runs", json={"revision": saved["revision"], "request_id": uid}).is_success
    if client.get(path).json()["status"] == "needs_input":
        assert resume(client, path).is_success
    info = client.get(path).json()
    assert info["provider_rejection"] == "unavailable" and len(writer.requests) == 1, info
    assert "outline_review_source" not in info
    if tamper:
        api.store().change(*ids(path), lambda r: r["outline_review_source"]["keys"].clear())
    writer.error = None
    assert resume(client, path).is_success
    final = client.get(path).json()
    if tamper:
        assert final["continue_block_reason"] == "outline_uncertain" and len(writer.requests) == 1
    else:
        assert final["status"] == "ready", final
        assert len(writer.requests) == 2 and writer.requests[0].input_text == writer.requests[1].input_text
    assert len(engine.requests) == len(judge.calls) == 1


@pytest.mark.parametrize("text", ["Duyên mở hộp.", "Thu chưa mở hộp.", "Thu định mở hộp."])
def test_unambiguous_violation_cannot_be_overridden(proposal, monkeypatch, text):  # noqa: F811
    from app.application.scene_count import SceneCountConflict

    monkeypatch.setenv(FLAG, "true")
    engine, judge = Provider(text), Reviewer()
    with pytest.raises(SceneCountConflict):
        suggest_scenes(proposal, engine, reviewer=judge, draft_config=configuration([engine, judge]))
    assert not judge.calls and engine.requests == ["scene_generation"] * 2


def test_unrelated_real_quote_does_not_resolve_actor(proposal, monkeypatch):  # noqa: F811
    from app.application.semantic_review import UncertainReview

    monkeypatch.setenv(FLAG, "true")
    engine, judge = Provider(LINE), Reviewer()

    def reply(req):
        data = json.loads(req.input_text)
        return StructuredResult(response([row(id=r["id"], quote=END) for r in data["requirements"]]), "test")

    monkeypatch.setattr(judge, "request_structured", reply)
    with pytest.raises(UncertainReview):
        suggest_scenes(proposal, engine, reviewer=judge, draft_config=configuration([engine, judge]))
    assert engine.requests == ["scene_generation"]


def test_new_writer_blocks_must_pass_independently(proposal, monkeypatch):  # noqa: F811
    from types import SimpleNamespace

    from app.application.scene_sequence import SequenceViolation
    from app.application.screenplay_writing import _scene_order_error

    monkeypatch.setenv(FLAG, "true")
    engine, judge = Provider(LINE), Reviewer()
    checked = []
    result = suggest_scenes(proposal, engine, reviewer=judge, draft_config=configuration([engine, judge]),
                            approved=checked)
    outline = proposal.source_outline
    outline.scenes = result.scenes
    script = SimpleNamespace(source_outline=outline)
    target = SimpleNamespace(source_scene_id=outline.scenes[0].id)
    assert _scene_order_error(script, target)
    assert not _scene_order_error(script, target, resolved=checked.__contains__)
    for text in [MAYBE, "Duyên mở hộp."]:
        replacement = SimpleNamespace(heading="", blocks=[SimpleNamespace(kind="action", text=text)])
        with pytest.raises(SequenceViolation):
            _scene_order_error(script, target, replacement, resolved=checked.__contains__)


def test_repair_preserves_resolved_scene_then_reviews_full_merge(proposal, monkeypatch):  # noqa: F811
    from test_targeted_outline_repair import Model

    monkeypatch.setenv(FLAG, "true")
    context = proposal.source_outline.source.context
    context.constraints = ["Đúng hai cảnh.", "Cảnh một. An mở hộp.", "Cảnh một dừng khi An dừng tay.",
                           "Cảnh hai. An ngồi xuống."]
    first = "An bước đến bàn. Cô mở hộp. An dừng tay."
    engine = Model([first, "An đứng lên."], ["An đi về.", "An ngồi xuống."])
    judge = Reviewer()

    def reply(req):
        data = json.loads(req.input_text)
        judge.calls.append(req)
        assert data["scenes"][0]["action"] == first
        rows = []
        for rule in data["requirements"]:
            second = rule["scene"] == 2
            changes = {}
            if second and len(judge.calls) == 1:
                changes = {"verdict": "FAIL", "reason": "contradiction", "fix": "An ngồi xuống.",
                           "explanation": "An đứng thay vì ngồi."}
            quote = MAYBE if "mở hộp" in rule["text"] else "An dừng tay."
            rows.append(row(id=rule["id"], scene=rule["scene"],
                            quote=data["scenes"][1]["action"] if second else quote, **changes))
        return StructuredResult(response(rows, [1, 2]), "test")

    monkeypatch.setattr(judge, "request_structured", reply)
    approved = []
    result = suggest_scenes(proposal, engine, reviewer=judge,
                            draft_config=configuration([engine, judge]), approved=approved)
    assert engine.sent[1]["preserve_scenes"] == [1]
    assert [s.action for s in result.scenes] == [first, "An ngồi xuống."]
    assert len(judge.calls) == 2 and len(approved) == 1


@pytest.mark.parametrize("quote,valid", [
    ("Thu bật nắp hộp.", True), ("Thu dừng tay.", False), ("Duyên bật nắp hộp.", False),
    ("Thu định bật nắp hộp.", False), ("Thu kể chuyện bật nắp hộp.", False),
    ("Thu chưa bật nắp hộp.", False), ("Thu định mở hộp.", False), ("Thu nói “Mở hộp đi.”", False),
])
def test_no_local_match_needs_positive_evidence(quote, valid):
    from types import SimpleNamespace

    from app.application.scene_sequence import SequenceDecision
    from app.application.semantic_review import supports

    decision = SequenceDecision("FAIL", "missing_action", 1, "Thu mở hộp.", "", "action")
    item = SimpleNamespace(field="action", quote=quote)
    assert supports(decision, item, SimpleNamespace(characters="Thu, Duyên")) is valid


def test_unrecognized_paraphrase_needs_checklist_pass(proposal, monkeypatch):  # noqa: F811
    monkeypatch.setenv(FLAG, "true")
    text = "Thu bật nắp hộp."
    engine, judge = Provider(text), Reviewer()

    def reply(req):
        judge.calls.append(req)
        rows = [row(id=r["id"], quote=text if "mở hộp" in r["text"] else END)
                for r in json.loads(req.input_text)["requirements"]]
        return StructuredResult(response(rows), "test")

    monkeypatch.setattr(judge, "request_structured", reply)
    approved = []
    result = suggest_scenes(proposal, engine, reviewer=judge, draft_config=configuration([engine, judge]),
                            approved=approved)
    assert result.scenes[0].action == text + " " + END
    assert [d.reason for d in approved] == ["missing_action"]
    assert len(judge.calls) == len(engine.requests) == 1
