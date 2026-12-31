"""Use one repair for complementary findings, no paid work on uncertainty."""
import json
from uuid import uuid4

import pytest
from test_draft_runs import drafting, project_client  # noqa: F401
from test_motion_at_cut import CARRY, READY, RULE, STOP
from test_outline_action_sequence import project_with_prose, wrong_answer
from test_scene_review_anchors import proposal  # noqa: F401

from app.application import draft_progress
from app.application.ai_provider import ProviderMetadata, StructuredResult
from app.application.pending_scene import SceneReviewNeeded
from app.application.scene_count import SceneCountConflict
from app.application.scene_suggestions import suggest_scenes

LEAK = "Cảnh một dừng khi An buông tay."
BAD = f"{LEAK} {CARRY} {STOP}"
GOOD = f"{CARRY} {READY} {STOP}"


class Model:
    metadata = ProviderMetadata("fake", "demo")

    def __init__(self, *frames):
        self.candidates = frames
        self.sent = []

    def request_structured(self, request):
        if request.stage == "outline_cut_review":
            return StructuredResult(request.response_model(problem=""), "ok")
        self.sent.append(json.loads(request.input_text))
        lines = self.candidates[min(len(self.sent), len(self.candidates)) - 1]
        if focus := self.sent[-1].get("focus_scene"):
            lines = [lines[focus-1]]
        result = request.response_model(scenes=[
            dict(title="Bếp", characters="An, Bà Nhàn", action=s) for s in lines
        ])
        return StructuredResult(result, "draft")


def send(proposal, engine, *rules):
    context = proposal.source_outline.source.context
    proposal.target_language = "vi"
    context.idea = RULE.idea
    context.constraints = list(rules or RULE.constraints)
    return suggest_scenes(proposal, engine, draft_config={}, review_uncertain=True)


def test_leaked_direction_and_missing_action_get_one_joint_repair(proposal):
    provider = Model([BAD], [GOOD])
    ready = send(proposal, provider)
    assert len(provider.sent) == 2 and ready.scenes[0].action == GOOD
    first, retry = provider.sent
    assert "repair_targets" not in first
    assert "chỉ dẫn" in retry["handoff_feedback"]
    assert CARRY in retry["previous_candidate"][0]["action"] and "đặt" in retry["handoff_feedback"]
    target, = retry["repair_targets"]
    assert target["scene"] == 1 and "buông tay" in target["keep_end"]
    assert {p["code"] for p in target["violations"]} >= {"direction", "missing_action"}
    assert any(CARRY in p["evidence"] for p in target["violations"])
    assert not any(s in json.dumps(target) for s in ("golden", "metric", "reviewer", "source_content"))
    assert retry["author_intent"] == first["author_intent"]


def test_only_failed_scenes_have_repair_targets(proposal):
    provider = Model(["Bà Nhàn mở hộp.", "An đứng.", "An mở tủ."],
                     ["An mở hộp.", "An ngủ.", "Bà Nhàn mở tủ."])
    ready = send(proposal, provider, "Đúng ba cảnh.", "Cảnh một. An mở hộp.", "Cảnh ba. Bà Nhàn mở tủ.")
    retry = provider.sent[1]
    assert [t["scene"] for t in retry["repair_targets"]] == [1, 3]
    assert retry["preserve_scenes"] == [2]
    assert ready.scenes[1].action == "An đứng."
    for target in retry["repair_targets"]:
        assert target["violations"][0]["requirement"] in retry["author_intent"]["constraints"][target["scene"]//2+1]


def test_one_automatic_retry_for_all_missing_cuts_even_if_both_still_fail(proposal):
    engine = Model(["An đợi.", "An nhìn mẹ."])
    with pytest.raises(SceneCountConflict, match="lặp lại"):
        send(proposal, engine, "Đúng hai cảnh.", "Cảnh một kết khi An mở hộp.", "Cảnh hai kết khi An đóng hộp.")
    assert len(engine.sent) == 2 and "focus_scene" not in engine.sent[1]
    assert [t["scene"] for t in engine.sent[1]["repair_targets"]] == [1, 2]


def test_unchanged_result_cannot_pass_on_a_different_reviewer_answer(proposal):
    engine = Model([BAD])
    with pytest.raises(SceneCountConflict, match="lặp lại") as caught:
        send(proposal, engine)
    assert len(engine.sent) == 2
    assert "chưa thay đổi" in str(caught.value) and "đặt" in str(caught.value)


def test_unknown_performer_is_not_regenerated_to_resolve_an_unrelated_failure(proposal):
    engine = Model(["Cô mở hộp.", "An mở tủ."])
    with pytest.raises((SceneCountConflict, SceneReviewNeeded)):
        send(proposal, engine, "Cảnh một. An mở hộp.", "Cảnh hai. Bà Nhàn mở tủ.")
    assert len(engine.sent) == 1


def test_final_explanation_is_safe_and_uses_the_rejected_scenes(drafting, monkeypatch):
    client, providers = drafting
    url, project = project_with_prose(client)
    calls = []

    def answer(request):
        calls.append(request)
        return wrong_answer(request)

    monkeypatch.setattr(providers[1], "request_structured", answer)
    uid = str(uuid4())
    run = url + "/draft-runs/" + uid
    assert client.post(url + "/draft-runs", json={"revision": project["revision"], "request_id": uid}).is_success
    rev = client.get(run).json()["candidate_revision"]
    assert client.post(run + "/continue", json={"candidate_revision": rev}).is_success
    info = client.get(run).json()
    assert not info["can_continue"] and info["step"] == "outline"
    assert "Cảnh 1" in info["error"] and "chưa thay đổi" in info["error"]
    assert "An mở hộp" not in info["error"]
    assert len(calls) == 2 and not providers[2].requests
    forged = dict(error="PRIVATE", step="outline", outline_rejected=True,
                  outline_hints={"9": ["PRIVATE"], "1": ["PRIVATE"]})
    assert "PRIVATE" not in draft_progress.outline_message(forged)
    forged["outline_hints"] = {"2": ["recipient", "closing_cue", "PRIVATE"]}
    hint = draft_progress.outline_message(forged)
    assert "người nhận" in hint and "mốc cuối" in hint and "PRIVATE" not in hint


@pytest.mark.parametrize("lift", ["Hai người nâng kệ qua bậc.", "An đếm đến ba và cả hai cùng nhấc kệ gỗ lên."])
def test_directions_cannot_hide_missing_return_to_rest_for_a_joint_lift(proposal, lift):
    stop = "Kệ đã đứng vững trong phòng và hai người buông tay."
    rule = "Dừng khi " + stop
    engine = Model([lift + " " + rule], [lift + " Hai người đặt kệ xuống. " + stop])
    assert send(proposal, engine, rule).scenes[0].action.endswith(stop)
    data = engine.sent[1]
    row, = data["repair_targets"]
    items = row["violations"]
    assert {i["code"] for i in items} == {"direction", "missing_action"}
    assert any(i["evidence"] == lift for i in items)
    assert "trước khi buông" in data["handoff_feedback"]
    assert data["handoff_feedback"].count("chỉ dẫn") == 1


def test_missing_action_is_not_inferred_from_a_cue_if_already_performed(proposal):
    lift = "Hai người nâng kệ qua bậc. Hai người đặt kệ xuống."
    stop = "Kệ đã đứng vững trong phòng và hai người buông tay."
    rule = "Dừng khi " + stop
    engine = Model([lift + " " + rule], [lift + " " + stop])
    assert send(proposal, engine, rule).scenes[0].action.endswith(stop)
    assert [v["code"] for v in engine.sent[1]["repair_targets"][0]["violations"]] == ["direction"]


@pytest.mark.parametrize("unknown", [False, True])
def test_interruption_on_the_single_content_retry(drafting, monkeypatch, unknown):
    from app.application.ai_provider import ProviderTimeoutError, ProviderUnavailableError

    client, providers = drafting
    url, project = project_with_prose(client)
    sent = []

    def answer(request):
        sent.append(json.loads(request.input_text))
        if len(sent) == 2:
            if unknown:
                raise ProviderTimeoutError("missing receipt")
            raise ProviderUnavailableError("rejected")
        return wrong_answer(request)

    monkeypatch.setattr(providers[1], "request_structured", answer)
    uid = str(uuid4())
    run = url + "/draft-runs/" + uid
    assert client.post(url + "/draft-runs", json={"revision": project["revision"], "request_id": uid}).is_success

    def resume():
        current = client.get(run).json()["candidate_revision"]
        return client.post(run + "/continue", json={"candidate_revision": current})

    assert resume().is_success
    info = client.get(run).json()
    assert len(sent) == 2 and "repair_targets" in sent[1] and "repair_targets" not in sent[0]
    if unknown:
        assert not info["can_continue"] and resume().status_code == 409
        assert len(sent) == 2
    else:
        assert info["can_continue"] and "503" in info["error"] and resume().is_success
        assert len(sent) == 3 and sent[-1] == sent[-2]
        assert client.get(run).json()["continue_block_reason"] == "outline_rejected"
    assert not providers[2].requests


@pytest.mark.parametrize("fixed", [True, False])
def test_change_to_only_the_missing_speaker_is_a_real_correction(proposal, fixed):
    context = proposal.source_outline.source.context
    context.idea = "Trong bếp, mẹ hỏi “Mai con đi à?”. Cắt ngay sau câu này."
    context.constraints = ["Đúng một cảnh."]
    proposal.target_language = "vi"
    sent = []

    class Dialogue:
        metadata = ProviderMetadata("fake", "demo")

        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                return StructuredResult(request.response_model(problem=""), "ok")
            sent.append(json.loads(request.input_text))
            speaker = "Bà Lan" if len(sent) == 2 and fixed else "Người ngoài"
            return StructuredResult(request.response_model(closing_speaker=speaker, scenes=[
                dict(title="Hỏi", characters="Hà, Bà Lan", action="Bà Lan hỏi: “Mai con đi à?”."),
            ]), "demo")

    if fixed:
        assert suggest_scenes(proposal, Dialogue(), draft_config={}).scenes
    else:
        with pytest.raises(SceneCountConflict):
            suggest_scenes(proposal, Dialogue(), draft_config={})
    assert len(sent) == 2
    assert sent[1]["repair_targets"][0]["violations"][0]["code"] == "speaker"


@pytest.mark.parametrize("mode", ["list", "append", "develop"])
@pytest.mark.parametrize("missing_cut", [True, False])
def test_direct_edit_does_not_buy_an_answer_to_an_ambiguous_action(proposal, mode, missing_cut):
    from app.api.schemas.scenes import Scene

    proposal.mode = mode
    rules = ["Đúng một cảnh.", "Cảnh một. An mở hộp."]
    if missing_cut:
        rules.append("Cảnh một kết khi chuông reo.")
    proposal.source_outline.source.context.constraints = rules
    if mode == "develop":
        proposal.target_scene_id = str(uuid4())
        proposal.source_outline.scenes = [Scene(id=proposal.target_scene_id, title="Bếp", action="An ngồi.")]
    engine = Model(["Cô mở hộp."], ["An mở hộp."])
    with pytest.raises(SceneCountConflict):
        suggest_scenes(proposal, engine)
    assert len(engine.sent) == 1


@pytest.mark.parametrize("same", [False, True])
def test_review_links_the_actual_transition_on_a_retry(proposal, monkeypatch, same):
    seen = []
    monkeypatch.setattr("app.application.scene_suggestions.milestone", lambda name, **data:
                        seen.append((data["attempt"], data["status"])) if name == "cut_check" else None)
    sent = []
    cut = "Cảnh một kết khi chuông reo."
    proposal.source_outline.source.context.constraints = [cut]

    class Review:
        metadata = ProviderMetadata("fake", "demo")

        def request_structured(self, request):
            if request.stage == "outline_cut_review":
                finding = dict(problem="Sai mốc", scene=1, requirement=cut, evidence="An chạy ra sân.")
                return StructuredResult(request.response_model(**(finding if len(sent) == 1 else {"problem": ""})), "ok")
            sent.append(json.loads(request.input_text))
            scene = dict(title="Bếp", characters="An", action="An ngồi. Chuông reo.",
                         transition="An chạy ra sân." if same or len(sent) == 1 else "")
            return StructuredResult(request.response_model(scenes=[scene]), "demo")

    if same:
        with pytest.raises(SceneCountConflict, match="chưa thay đổi"):
            suggest_scenes(proposal, Review(), draft_config={})
        assert seen == [(1, "blocked"), (2, "blocked")]
    else:
        assert suggest_scenes(proposal, Review(), draft_config={}).status == "ready"
    violation, = sent[1]["repair_targets"][0]["violations"]
    assert violation["field"] == "transition" and violation["evidence"] == "An chạy ra sân."


PAIR_RULE = "Cảnh một, An chuyển hộp rồi kéo xe về phía trái."


def test_movement_hint_survives_unrecognized_first_step(proposal):  # noqa: F811
    wrong = "An kéo xe sang phải."
    engine = Model([f"An bê hộp ra sân. {wrong} An nhìn quanh."],
                   ["An chuyển hộp. An kéo xe sang trái."])
    ready = send(proposal, engine, PAIR_RULE)
    assert ready.status == "ready" and len(engine.sent) == 2
    retry = engine.sent[1]
    target, = retry["repair_targets"]
    by_code = {item["code"]: item for item in target["violations"]}
    assert by_code["movement_direction"]["evidence"] == wrong
    assert by_code["movement_direction"]["requirement"] == PAIR_RULE
    assert by_code["action_sequence"]["evidence"] == ""
    assert "hướng" in retry["handoff_feedback"] and "An nhìn quanh" not in retry["handoff_feedback"]


@pytest.mark.parametrize("line", ["An kéo xe sang trái.", "An định kéo xe sang phải.",
                                  "Bà Nhàn kéo xe sang phải.", "An nói “An kéo xe sang phải.”"])
def test_movement_hint_needs_performed_step(proposal, line):  # noqa: F811
    engine = Model([line])
    with pytest.raises(SceneCountConflict):
        send(proposal, engine, PAIR_RULE)
    target, = engine.sent[1]["repair_targets"]
    assert all(v["code"] != "movement_direction" for v in target["violations"])


def test_public_destination_and_movement_hint():
    message = draft_progress.outline_message({
        "step": "outline", "error": "PRIVATE", "outline_rejected": True,
        "outline_hints": {"1": ["movement_direction", "destination", "PRIVATE"]},
    })
    assert "hướng di chuyển" in message and "vị trí đặt" in message
    assert "PRIVATE" not in message and "bỏ chỉ dẫn" not in message


def test_movement_hint_alongside_order_error(proposal):  # noqa: F811
    engine = Model(["An kéo xe sang phải. An chuyển hộp."])
    with pytest.raises(SceneCountConflict):
        send(proposal, engine, PAIR_RULE)
    target, = engine.sent[1]["repair_targets"]
    assert {"movement_direction", "order"} <= {v["code"] for v in target["violations"]}


def test_recording_hints_do_not_blame_an_unrelated_end():
    from test_action_order_and_scene_dialogue import LAST_CUE, SET
    from test_dialogue_before_action import ORDER, QUESTION
    from test_staging_scene_evidence import ASK, RULE, scene, source

    from app.application.outline_cuts import scene_requirements
    from app.application.scene_evidence import dependency_problem

    context = source(ASK + " Cô chuẩn bị máy, đợi bố đồng ý.", "Cảnh một kết khi " + SET,
                     RULE + " Ông đánh đàn một lần. Cảnh kết khi Lan bấm dừng theo dấu tay của ông.", LAST_CUE)
    scenes = [scene(QUESTION + " " + SET), scene(ORDER), scene("Lan đợi. Nốt đàn đầu tiên vang lên.")]
    rules = scene_requirements(context)
    for i, expected in enumerate(["preparation", "signal", "handoff"], 1):
        findings = []
        dependency_problem(scenes, rules, i, idea=context.idea, hints=findings)
        (code, requirement, evidence, message), = findings
        assert requirement in rules[str(i)] and requirement in message
        assert code == expected and evidence == ""


def test_opening_target_and_unknown_failure_never_borrow_last_line():
    from types import SimpleNamespace

    from test_opening_activity import CUT, END, START, context

    from app.api.schemas.scenes import Scene
    from app.application.outline_cuts import cut_instructions, scene_requirements
    from app.application.outline_repair import targets

    ctx = context()
    first = "Lan bước vào."
    rows = [Scene(id=str(uuid4()), action=text, characters="Lan, Ông Hải")
            for text in [first + " " + CUT, END]]
    checks = [SimpleNamespace(verdict="FAIL"), SimpleNamespace(verdict="PASS")]
    selected, _ = targets(ctx, rows, {}, scene_requirements(ctx), cut_instructions(ctx), checks, "")
    target, = selected
    assert target["scene"] == 1
    assert {"code": "opening", "field": "action", "requirement": START,
            "evidence": first} in target["violations"]
    selected, _ = targets(ctx, rows, {}, {}, {}, checks, "")
    fallback, = selected[0]["violations"]
    assert fallback["code"] == "check" and fallback["evidence"] == ""
