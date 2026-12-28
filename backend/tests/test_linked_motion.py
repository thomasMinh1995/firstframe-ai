"""Invented props and actors. Check both the local gate and the existing review slot."""
import json

import pytest
from test_object_reference import END, RULES, START, Reviewer, verdict
from test_scene_review_anchors import (
    project_client,  # noqa: F401
    proposal,  # noqa: F401
)
from test_staging_scene_evidence import scene, source
from test_targeted_outline_repair import send

from app.application.ai_provider import StructuredResult
from app.application.outline_cuts import outline_cut_problem

TRIAL = "An thử dời bình. Rèm chắn ánh đèn."
STOP = "An dừng dời bình."
HOLD = "An cầm chiếc bình."
CARRY = "An mang bình sang bên trái."
BLOCK = "Rèm chắn ánh đèn."
ROOM = "Ngoài sân, mái hiên che chiếc xe."


def attempt(*actions):
    ctx = source(TRIAL, "Cảnh một kết khi " + STOP)
    return outline_cut_problem(ctx, [scene(" ".join((*actions, STOP)), "An, Hà")])


def test_setting_is_not_the_result_of_the_attempt():
    assert not attempt(ROOM, HOLD, CARRY, BLOCK)
    assert not attempt(ROOM, "An dời bình.", BLOCK)
    assert not attempt(HOLD, CARRY, BLOCK)


@pytest.mark.parametrize("actions", [
    (HOLD, CARRY, "Mái che xe."), (ROOM, HOLD, CARRY, "Rèm chắn cửa."),
    ("An cầm bình đỏ.", "An mang bình xanh sang trái.", BLOCK),
    (HOLD, "An mang bình vào phòng.", BLOCK),
    (HOLD, "An mang bình sang trái trong mơ.", BLOCK),
    (ROOM, HOLD, CARRY), (BLOCK, HOLD, CARRY, BLOCK),
    ("Cành cây che bình.", HOLD, CARRY, BLOCK),
    (HOLD, "An định mang bình sang trái.", BLOCK),
    (HOLD, "Hà mang bình sang trái.", BLOCK),
    ("An giữ đèn.", CARRY, BLOCK), (HOLD, "An mang nắp bình sang trái.", BLOCK),
    (HOLD, "An buông bình.", CARRY, BLOCK),
    (HOLD, CARRY, "Rèm không chắn ánh đèn."),
])
def test_keep_obstruction_and_performer_constraints(actions):
    assert attempt(*actions)


LIFT = "An nhấc giỏ rồi đặt giỏ sang trái."


@pytest.mark.parametrize("text", [LIFT, LIFT.replace("đặt giỏ", "đặt nó"),
                                  LIFT.replace("nhấc giỏ", "nhấc chiếc giỏ lên")])
def test_linked_action_is_one_displacement(text):
    assert verdict(text + END) == (None, [])


@pytest.mark.parametrize("bad", [
    "An nhấc giỏ.", "An đặt giỏ sang trái.", "An nhấc nắp giỏ rồi đặt nó sang trái.",
    "An nhấc giỏ rồi đặt lọ sang trái.", "An nhấc giỏ rồi Hà đặt giỏ sang trái.",
    "An nhấc giỏ rồi đặt giỏ sang phải.", "An định nhấc giỏ rồi đặt nó sang trái.",
    "An nhấc giỏ rồi chưa đặt nó sang trái.", "An nhấc giỏ rồi đặt giỏ khác sang trái.",
    "An nhấc giỏ rồi đặt nó sang trái?", "An nhấc giỏ rồi đặt nó xuống.",
    LIFT + " " + LIFT, END.strip() + " " + LIFT,
    "An nhấc giỏ tre rồi đặt giỏ đỏ sang trái.",
    "An nhấc giỏ rồi đặt nó vào xe chạy sang trái.",
    "An nhấc giỏ, định đi và đặt giỏ sang trái.",
    "An nhấc giỏ của Hà rồi đặt giỏ của An sang trái.",
    "An nhấc giỏ rồi đặt giỏ sang trái và đặt giỏ sang phải.",
    "An nhấc giỏ rồi đặt giỏ sang trái sau khi kéo ghế.",
    "An nhấc giỏ và đèn rồi đặt nó sang trái.",
    "An nhấc giỏ rồi đặt giỏ sang trái, trong giấc mơ.",
    "An nhấc giỏ rồi đặt giỏ sang trái, không thành.",
    "An nhấc cả giỏ tre rồi đặt nó sang trái. " + LIFT,
])
def test_no_review_override_for_contradictions(bad):
    issue, pending = verdict(bad + END)
    assert issue and not pending


AMBIGUOUS = "An nhấc cả giỏ tre rồi đặt nó sang trái."


class MotionReviewer(Reviewer):
    def __init__(self, **change):
        super().__init__(**change)
        self.candidates[0][1] = AMBIGUOUS + END

    def request_structured(self, request):
        if request.stage != "outline_cut_review" or "reference" not in json.loads(request.input_text):
            return super().request_structured(request)
        self.calls.append(request.stage)
        ref = json.loads(request.input_text)["reference"]
        assert ref["evidence"] == AMBIGUOUS
        fields = dict(problem="", **ref, actor="An", object_name="giỏ", whole_object=True)
        return StructuredResult(request.response_model(**{**fields, **self.change}), "ok")


def test_uncertain_identity_uses_existing_review_and_rechecks(proposal):  # noqa: F811
    model = MotionReviewer()
    ready = send(proposal, model, *RULES)
    assert model.calls == ["scene_generation", "outline_cut_review"]
    assert ready.scenes[1].action == AMBIGUOUS.replace(" nó ", " giỏ ") + END
    assert not outline_cut_problem(ready.source_outline.source.context, ready.scenes)


@pytest.mark.parametrize("change", [{"scene": 1}, {"evidence": START}, {"actor": "Hà"},
                                    {"whole_object": False}, {"object_name": "rổ"}])
def test_bad_binding_cannot_approve(proposal, change):  # noqa: F811
    model = MotionReviewer(**change)
    send(proposal, model, *RULES)
    assert model.calls[:3] == ["scene_generation", "outline_cut_review", "scene_generation"]
    assert model.sent[-1]["repair_targets"][0]["violations"][0]["evidence"] == AMBIGUOUS


@pytest.mark.parametrize("text,ok", [
    ("An nhấc giỏ khỏi kệ rồi đặt giỏ lên bàn.", True),
    ("An nhấc giỏ khỏi kệ rồi đặt giỏ lên kệ.", False),
    ("An nhấc giỏ khỏi bàn rồi đặt giỏ xuống sàn.", False),
    ("An nhấc giỏ lên khỏi kệ rồi đặt giỏ lên kệ.", False),
    ("An nhấc giỏ rồi đặt giỏ xuống.", False),
])
def test_origin_and_final_destination(text, ok):
    ctx = source("Dọn nhà.", "Cảnh hai, An dời giỏ khỏi kệ rồi kéo ghế về phía phải.")
    rows = [scene(START, "An"), scene(text + END, "An")]
    assert (outline_cut_problem(ctx, rows) is None) is ok


def test_no_second_check_can_waive_a_contradiction(proposal):  # noqa: F811
    model = MotionReviewer()
    model.candidates[0][1] = AMBIGUOUS + END.replace("phải", "trái")
    send(proposal, model, *RULES)
    assert model.calls[:2] == ["scene_generation", "scene_generation"]

@pytest.mark.parametrize("item,expected", [
    ("bộ đèn ngủ", "UNCERTAIN"), ("góc tủ cạnh đèn ngủ", "FAIL"),
    ("dây đèn", "FAIL"), ("bộ đèn ngủ khác", "FAIL"),
])
def test_compound_name_needs_source_and_review(item, expected):
    ctx = source("Bộ đèn ngủ ở trên giá.", "Cảnh hai, An dời đèn khỏi giá rồi kéo ghế về phía phải.")
    line = f"An nhấc {item} khỏi giá rồi đặt nó xuống bàn."
    rows = [scene(START, "An"), scene(line + END, "An")]
    decisions = []
    assert outline_cut_problem(ctx, rows, decisions=decisions)
    assert ("UNCERTAIN" if decisions else "FAIL") == expected


def test_ambiguous_motion_is_not_proof_for_second_action():
    ctx = source("Dọn nhà.", "Cảnh hai, An kéo ghế rồi dời giỏ sang trái.")
    assert outline_cut_problem(ctx, [scene(START, "An"), scene(END.strip() + " " + AMBIGUOUS, "An")])


@pytest.mark.parametrize("side,ok", [("trái", True), ("phải", False)])
def test_second_action_checks_direction_at_placement(side, ok):
    ctx = source("Dọn nhà.", "Cảnh hai, An kéo ghế rồi dời giỏ về phía trái.")
    text = "An kéo ghế. " + LIFT.replace("trái", side)
    assert (outline_cut_problem(ctx, [scene(START, "An"), scene(text, "An")]) is None) is ok


@pytest.mark.parametrize("line", [
    "An nhấc giỏ sang trái rồi đặt nó xuống.",
    "An nhấc giỏ sang trái rồi đặt đèn lên kệ.",
    "An nhấc giỏ sang trái rồi Hà đặt đèn lên kệ.",
    "An nhấc giỏ lên sang trái rồi đặt giỏ xuống bàn.",
])
def test_directed_lift_survives_following_action(line):
    assert verdict(line + END) == (None, [])


@pytest.mark.parametrize("line", [
    "An nhấc giỏ rồi đặt giỏ xuống đất.",
    "An nhấc giỏ khỏi kệ rồi đặt nó vào chỗ cũ.",
    "An nhấc giỏ khỏi kệ rồi đặt nó xuống bàn. An đặt giỏ lên kệ.",
])
def test_new_destination_requires_source_and_must_survive(line):
    ctx = source("Dọn nhà.", "Cảnh hai, An dời giỏ khỏi kệ rồi kéo ghế về phía phải.")
    assert outline_cut_problem(ctx, [scene(START, "An"), scene(line + END, "An")])


@pytest.mark.parametrize("line", [
    "Cửa chắn ánh đèn.", "Rèm có thể chắn ánh đèn.", "Cửa che bình.",
])
def test_only_the_authored_obstacle_counts(line):
    assert attempt(HOLD, CARRY, line)


@pytest.mark.parametrize("purpose", ["", " để tìm nơi đặt", " để thử tìm nơi đặt", " để tìm hộp"])
def test_named_carry_cannot_switch_props(purpose):
    ctx = source("An mang bình xanh ra hiên thử tìm chỗ đặt. " + BLOCK, "Cảnh một kết khi " + STOP)
    line = f"An cầm bình đỏ. An mang bình xanh sang trái{purpose}. {BLOCK} {STOP}"
    assert outline_cut_problem(ctx, [scene(line, "An")])


@pytest.mark.parametrize("path", ["lại gần quầy", "đi từ bàn tới quầy"])
@pytest.mark.parametrize("qualifier,ok", [("", True), (" lớn", True), (" nhỏ", False)])
def test_direction_is_separate_from_prop_description(path, qualifier, ok):
    ctx = source("An mang hộp lớn ra sân thử tìm chỗ. " + BLOCK, "Cảnh một kết khi An dừng dời hộp.")
    line = f"An cầm hộp lớn trên tay. An mang hộp{qualifier} {path} để tìm chỗ. {BLOCK} An dừng dời hộp."
    assert (outline_cut_problem(ctx, [scene(line, "An")]) is None) is ok
