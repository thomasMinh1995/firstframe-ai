"""Ground the existing review in this revision, independently of the model's verdict."""
from types import SimpleNamespace
from uuid import uuid4

import pytest
from test_dialogue_before_action import MOVE, OFFER, setup_scene
from test_draft_runs import api, drafting  # noqa: F401
from test_pending_scene_decisions import SUFFIX, decide, ids, resume
from test_projects import develop_project, payload, project_client, start_project  # noqa: F401
from test_staging_scene_evidence import scene, source

from app.api.schemas.projects import Scene, SceneOutline, SceneProposal
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.outline_cuts import outline_cut_problem
from app.application.pending_scene import SceneReviewNeeded
from app.application.scene_count import SceneCountConflict
from app.application.scene_sequence import SequenceViolation
from app.application.screenplay_writing import _scene_order_error
from app.application.scene_suggestions import OutlineCutReview, suggest_scenes

RULE = "Cảnh một. Thu mở hộp."
CUT = "Cảnh một dừng khi Thu dừng tay."
END = "Thu dừng tay."
VALID = "Thu nhìn sang Duyên rồi khui hộp."
MAYBE = "Cô mở hộp."


@pytest.mark.parametrize("outcome,line", [
    *(("PASS", s) for s in [
        VALID, "Thu mở hộp.", "Thu nói “Vâng.” rồi mở hộp.", "Thu mở hộp bằng chìa khóa.", "Thu mở hộp từ từ.",
        "Thu thử mở hộp nhưng không được. Thu mở hộp.", "Thu mở hộp nhưng không được lấy đồ.",
        "Thu mở hộp thật nhẹ.", "Duyên nhìn Thu. Thu mở chiếc hộp đó.", "Thu mở hộp khẽ khàng.",
        "Thu nhìn Duyên, rồi tự mở hộp.", "Thu gật đầu và mở chiếc hộp.", "Duyên giữ khay trong khi Thu mở hộp.",
        "Duyên nhìn Thu, Thu khui hộp.", "Thu cầm hộp rồi mở nó.", "Thu cúi đầu rồi khẽ mở hộp."]),
    *(("FAIL", s) for s in [
        "Duyên gật đầu rồi khui hộp. Thu mở hộp.", "Thu chỉ cho Duyên cách mở hộp.", "Thu chọn cách mở hộp.",
        "Duyên nói “Đợi chút. Thu mở hộp.”", "Thu mở hộp nhạc.", "Thu bảo Duyên mở hộp.", "Thu đang chờ Duyên mở hộp.",
        "Duyên mở hộp.", "Thu đưa tay, Duyên mở hộp.", "Thu mở tủ.", "Thu không mở hộp.",
        "Thu đâu có mở hộp.", "Thu mơ thấy mình mở hộp.", "Thu thử mở hộp nhưng không được.",
        "Thu thử mở hộp, nhưng không thành.", "Thu có lẽ đã mở hộp.",
        "Thu kể đã mở hộp.", "Thu nhìn hộp.", "Duyên nói “Thu mở hộp.”", "Thu định mở hộp."]),
    ("UNCERTAIN", MAYBE), ("UNCERTAIN", "Thu ngắm Duyên mở hộp."),
])
def test_outline_and_writer_use_the_same_performed_action(outcome, line):
    ctx, decisions = source("Hai người dọn.", RULE, CUT), []
    item = Scene(id=str(uuid4()), title="Bếp", characters="Thu, Duyên", action=line + " " + END)
    assert bool(outline_cut_problem(ctx, [item], decisions=decisions)) == (outcome != "PASS")
    assert decisions and decisions[0].verdict == outcome and decisions[0].requirement in RULE
    assert decisions[0].scene == 1 and decisions[0].evidence in item.action
    item.action = VALID + " " + END
    script = SimpleNamespace(source_outline=SimpleNamespace(source=SimpleNamespace(context=ctx), scenes=[item]))
    target = SimpleNamespace(source_scene_id=item.id)
    blocks = [SimpleNamespace(kind=k, text=t) for k, t in [("dialogue", VALID), ("action", line), ("action", END)]]
    written = SimpleNamespace(blocks=blocks, heading="Bếp")
    if outcome == "PASS":
        assert _scene_order_error(script, target, written) is None
    else:
        with pytest.raises(SequenceViolation) as err:
            _scene_order_error(script, target, written)
        assert err.value.verdict == outcome
        if err.value.decision.evidence:
            assert err.value.decision.block_number == 2


def test_no_applicable_check():
    results = []
    outline_cut_problem(source("Hai người ngồi nhìn nhau."), [scene("Thu ngồi.")], decisions=results)
    assert results == []


def test_wrong_scene_or_transition_cannot_supply_an_action():
    ctx = source("Hai người dọn.", "Cảnh một. Duyên ra sân.", "Cảnh hai. Thu mở hộp.")
    pair = [scene("Thu mở hộp.", "Thu"), scene("Thu ngồi.", "Thu")]
    assert outline_cut_problem(ctx, pair, target=1)
    assert outline_cut_problem(source("Thu đến xem.", RULE), [scene("Duyên mở hộp.", "Duyên")])
    pair[0].action = "Duyên ra sân."
    assert outline_cut_problem(ctx, pair, target=2, transitions={"one": "Thu mở hộp."})
    ctx = source("Trong bếp.", "Cảnh một. Thu tự mở hộp. Cắt ở tiếng khóa bật lên.")
    assert outline_cut_problem(ctx, [scene("Thu nhìn hộp. Tiếng khóa bật lên.", "Thu")])


@pytest.fixture
def proposal(project_client):
    client, _ = project_client
    initial = start_project(client)
    url = f"/api/projects/{initial['id']}"
    inputs = {**payload(initial), "idea": "Hai chị em dọn bàn.", "constraints": ["Đúng một cảnh.", RULE, CUT]}
    p = develop_project(client, client.put(url, json=inputs).json())
    saved = client.post(url+"/scene-outline", json={"revision": p["revision"]}).json()
    return SceneProposal(id=str(uuid4()), created_at="QA", source_revision=1, source_content="old",
                         source_outline=SceneOutline.model_validate(saved["scene_outline"]), mode="list")


class Provider:
    metadata = ProviderMetadata("fake", "test")

    def __init__(self, line, complaint=None):
        self.line, self.complaint, self.requests = line, complaint, []

    def request_structured(self, request):
        self.requests.append(request.stage)
        if request.stage == "outline_cut_review":
            result = OutlineCutReview(**(self.complaint or {"problem": ""}))
        else:
            result = request.response_model(scenes=[dict(title="Bếp", characters="Thu, Duyên",
                                                          action=self.line + " " + END)])
        return StructuredResult(result, "test")


@pytest.mark.parametrize("mode,pause", [("list", True), ("list", False), ("append", False), ("develop", False)])
def test_unresolved_role_cannot_reach_writer_or_trigger_regeneration(proposal, mode, pause):
    engine, proposal.mode = Provider(MAYBE), mode
    if mode == "develop":
        proposal.target_scene_id = str(uuid4())
        proposal.source_outline.scenes = [Scene(id=proposal.target_scene_id, title="Bếp", action=VALID)]
    with pytest.raises(SceneReviewNeeded if pause else SceneCountConflict) as caught:
        suggest_scenes(proposal, engine, review_uncertain=pause)
    if pause:
        assert caught.value.record["number"] == 1 and caught.value.record["verdict"] == "UNCERTAIN"
    assert engine.requests == ["scene_generation"]


@pytest.mark.parametrize("override", [
    *({"evidence": s} for s in ["Thu nhìn Duyên.", "Thu định mở hộp.", "Thu nói “Mở hộp đi.”"]),
    {}, {"requirement": "Cảnh hai. Thu mở hộp."}, {"scene": 2},
    {"evidence": "Duyên khui hộp."}, {"evidence": "Thu, Duyên"}, {"evidence": "khui hộp"},
])
def test_wrong_review_cannot_overrule_locally_established_performance(proposal, override):
    finding = dict(problem="Duyên mở thay Thu.", scene=1, requirement=RULE, evidence=VALID)
    actions = "Thu nhìn Duyên. Thu định mở hộp. Thu nói “Mở hộp đi.” " + VALID
    engine = Provider(actions, {**finding, **override})
    result = suggest_scenes(proposal, engine, review_uncertain=True)
    assert result.scenes[0].action == actions + " " + END
    assert engine.requests == ["scene_generation", "outline_cut_review"]


def test_an_early_equivalent_completion_is_not_cancelled_by_the_literal_end():
    ctx = source("Dọn nhà.", "Cảnh một dừng khi Thu mở hộp.")
    for lead, bad in ((VALID, True), ("Thu định khui hộp.", False), ("Thu chưa khui hộp.", False),
                      ("Duyên khui lọ.", False), ("Thu gật đầu.", False)):
        item = scene(lead + " Thu đặt khăn xuống. Thu mở hộp.", "Thu, Duyên")
        assert bool(outline_cut_problem(ctx, [item])) is bad


def test_review_citations_are_bound_to_one_complete_field_and_current_revision():
    from app.application.scene_review import review_claim

    line = "Duyên đặt ấm lên kệ."
    rule = "Cảnh một cắt lúc chuông reo."
    review = OutlineCutReview(problem="Sai mốc", scene=1, requirement=rule, evidence=line)
    current = scene(line, "Duyên")
    locks = {"1": [rule]}
    assert review_claim(review, [current], locks, {"one": line}, [])[1] == "ambiguous_field"
    assert review_claim(review, [current], locks, {}, [])[1] == "grounded"
    assert review_claim(review, [current], {"2": [rule]}, {}, [])[1] == "unbound"
    current.action = "Duyên chưa đặt ấm lên kệ."
    assert review_claim(review, [current], locks, {}, [])[1] == "unbound"
    review.evidence = current.action
    assert review_claim(review, [current], locks, {}, [])[1] == "not_performed"


def test_continued_possession_is_not_an_additional_pickup_or_inventory():
    ctx = source("Bên bờ ao.", "Cảnh hai. Hạnh cầm hai chiếc giỏ.")
    left = scene("Hạnh cầm hai chiếc giỏ.", "Hạnh")
    right = scene("Minh dúi túi vào tay Hạnh.", "Hạnh, Minh")
    right.id = "two"
    assert outline_cut_problem(ctx, [left, right])  # Action only in the wrong scene.
    left.action = "Hạnh đang cầm hai chiếc giỏ."
    checks = []
    assert not outline_cut_problem(ctx, [left, right], decisions=checks) and not checks
    right.action = "Cô cầm hai chiếc giỏ."
    assert outline_cut_problem(ctx, [left, right], decisions=checks) and checks[-1].verdict == "UNCERTAIN"
    right.action = "Hạnh vẫn cầm hai chiếc giỏ."
    assert not outline_cut_problem(ctx, [left, right])
    right.action = "Minh cầm hai chiếc giỏ."
    assert outline_cut_problem(ctx, [left, right], target=2)


@pytest.mark.parametrize("who", ["Bà Diệp", "Ông Hải", "Minh An"])
def test_multi_word_subject_matches_the_whole_cast_entry(who):
    ctx = source("Gặp nhau ở sân.", f"Cảnh một. {who} mở tủ.")
    cast = f"{who}, Thu"
    assert outline_cut_problem(ctx, [scene("Thu mở tủ.", cast)])
    assert not outline_cut_problem(ctx, [scene(f"{who} gật đầu rồi mở tủ.", cast)])
    other = source("Gặp nhau ở sân.", f"Cảnh một. {who} nhìn Thu mở tủ.")
    assert not outline_cut_problem(other, [scene("Thu mở tủ.", cast)])


def test_two_pending_scenes_keep_each_selected_edit_private_until_both_pass(drafting, monkeypatch):
    client, providers = drafting
    p = start_project(client)
    url = f"/api/projects/{p['id']}"
    p = client.put(url, json={**payload(p), "idea": "Hai chị em dọn bàn.",
                              "constraints": ["Đúng ba cảnh.", RULE, "Cảnh hai. Duyên mở tủ."]}).json()
    lines = [MAYBE, "Cô mở tủ.", "Thu ngồi."]
    def generate(request):
        return StructuredResult(request.response_model(scenes=[
            dict(title="Bếp", characters="Thu, Duyên", action=line) for line in lines]), "test")
    monkeypatch.setattr(providers[1], "request_structured", generate)
    uid = str(uuid4())
    path = url + "/draft-runs/" + uid
    assert client.post(url + "/draft-runs", json=dict(revision=p["revision"], request_id=uid, review_scenes=True)).is_success
    assert resume(client, path).is_success
    rows = api.store().get_run(*ids(path))["pending_scene"]["scenes"]
    fixed = ["Thu mở hộp.", "Duyên mở tủ."]
    for i, action in enumerate(fixed):
        held = client.get(path + SUFFIX).json()
        assert held["number"] == i + 1 and held["actions"] == [lines[i]]
        rev = held["candidate_revision"]
        assert decide(client, path, rev, "use").status_code == 409
        assert decide(client, path, rev, "check", actions=[action]).is_success
    assert not client.get(path + "/candidate").json()["project"]["scene_outline"]["scenes"]
    assert decide(client, path, rev + 1, "use").is_success and not providers[2].requests
    outline = client.get(path + "/candidate").json()["project"]["scene_outline"]
    assert outline["scenes"] == [{**s, "action": a} for s, a in zip(rows, [*fixed, lines[2]], strict=True)]
    assert [outline["provenance"][f"m2:{s['id']}:action"]["origin"] for s in rows] == [
        "author_input", "author_input", "ai_proposal"]

@pytest.mark.parametrize("lead,ok", [("gật đầu", True), ("lắc đầu", False), ("định gật đầu", False)])
def test_joint_instruction_in_a_reply_is_not_the_first_lift(lead, ok):
    reply = f"Bà Tâm {lead} và đáp con giữ mép này để mẹ nâng bên kia cùng lúc."
    _, outline = setup_scene(OFFER, reply, MOVE)
    assert bool(outline_cut_problem(outline.source.context, outline.scenes)) != ok
    _, outline = setup_scene(OFFER, MOVE, reply)
    assert outline_cut_problem(outline.source.context, outline.scenes)
