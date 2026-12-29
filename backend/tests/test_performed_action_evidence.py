"""Synthetic contradictions on the same authored action, including after editing."""
from types import SimpleNamespace
from uuid import uuid4

import pytest
from test_critic_optional_advice import NOTE, critic
from test_critic_source_cards import select_cards
from test_linked_motion import CARRY as MOVE
from test_linked_motion import HOLD, attempt
from test_motion_at_cut import CARRY, READY, RULE, STOP, single
from test_scene_review_anchors import project_client, proposal  # noqa: F401
from test_targeted_outline_repair import GOOD, Model, send

from app.api.schemas.projects import Scene
from app.application.outline_cuts import outline_cut_problem
from app.application.review_failure import ReviewEvidenceError
from app.application.scene_count import SceneCountConflict
from app.application.scene_sequence import SequenceViolation
from app.application.screenplay_writing import _scene_order_error


@pytest.mark.parametrize("layer", ["outline", "writer"])
@pytest.mark.parametrize("action,ok", [
    (READY, True),
    ("An đâu có đặt bình nước trước mẹ.", False),
    ("An mơ thấy mình đặt bình nước trước mẹ.", False),
    ("An có lẽ đã đặt bình nước trước mẹ.", False),
    (READY + " An nhấc bình lên.", False),
    ("An đặt bình nước trước mẹ rồi nhấc bình lên.", False),
    (READY + " An nhấc chiếc bình ấy lên.", False),
    (READY + " An nhấc bình trà lên.", True),
    (READY + " An không nhấc bình lên.", True),
    (READY + " An nhấc cốc lên.", True),
])
def test_placement(layer, action, ok):
    if layer == "outline":
        assert (not outline_cut_problem(RULE, [single(CARRY + " " + action)])) == ok
        return
    frozen = Scene(id=str(uuid4()), title="Bàn", action=GOOD, characters="An, Bà Nhàn")
    script = SimpleNamespace(source_outline=SimpleNamespace(source=SimpleNamespace(context=RULE), scenes=[frozen]))
    target = SimpleNamespace(source_scene_id=frozen.id)
    blocks = [SimpleNamespace(kind="action", text=text) for text in (CARRY, action, STOP)]
    written = SimpleNamespace(blocks=blocks, heading="Bàn")
    if ok:
        assert not _scene_order_error(script, target, written)
    else:
        with pytest.raises(SequenceViolation):
            _scene_order_error(script, target, written)
    assert frozen.action == GOOD


def test_ambiguous_short_name_needs_confirmation():
    decisions = []
    line = CARRY + " " + READY + " An cầm bình trà. An nhấc bình lên."
    assert outline_cut_problem(RULE, [single(line)], decisions=decisions)
    assert decisions[-1].verdict == "UNCERTAIN"


@pytest.mark.parametrize("line,ok", [
    ("Rèm chắn ánh đèn.", True),
    ("Rèm đâu có chắn ánh đèn.", False),
    ("Rèm đã thôi chắn ánh đèn.", False),
    ("Rèm từng chắn ánh đèn.", False),
    ("Có lẽ rèm chắn ánh đèn.", False),
    ("An tưởng rèm chắn ánh đèn.", False),
    ("Rèm chắn ánh đèn trong mơ.", False),
    ("Ánh đèn bị rèm chắn.", True),
    ("Ánh đèn bị tấm rèm chắn, An không thấy đường.", True),
    ("Ánh đèn bị tấm rèm khác chắn.", False),
    ("Ánh đèn bị cây chắn.", False),
    ("Rèm bị ánh đèn chắn.", False),
    ("Rèm chắn ánh đèn, An không thấy đường.", True),
])
def test_obstacle(line, ok):
    assert (not attempt(HOLD, MOVE, line)) == ok


@pytest.mark.parametrize("mask", ["B---h", "---ơi", "Đ‐‐‐", "―――", "−−−"])
@pytest.mark.parametrize("field", ["observation", "suggestion"])
def test_masked_word(field, mask):
    def change(review, checks):
        select_cards(review, checks)
        if field == "observation":
            review[field] = NOTE + f" Lời ông nói là {mask}."

    calls = []
    with pytest.raises(ReviewEvidenceError) as err:
        critic(edit=change, calls=calls, suggestion=f"Giữ lời {mask}?" if field == "suggestion" else "")
    assert err.value.code == "invalid_quote" and calls == ["evaluation"]


def test_source_can_contain_literal_dashes():
    def change(review, checks):
        select_cards(review, checks)
        review["related_card_id"] = "section-0"
        review["observation"] = NOTE + " Mã trên bảng là A---B."

    assert "A---B" in critic(setup="Bình nhìn bảng A---B.", edit=change, suggestion="").revision_notes[0].observation


@pytest.mark.parametrize("fixed", [False, True])
def test_repair_checks_merged_scenes_and_keeps_author_source(proposal, fixed):  # noqa: F811
    first = "An nhìn bàn."
    bad = f"{CARRY} An đâu có đặt bình nước trước mẹ. {STOP}"
    model = Model([first, bad], ["An rời bếp.", GOOD if fixed else bad])
    rules = ("Đúng hai cảnh.", "Cảnh hai dừng khi " + STOP)
    if fixed:
        ready = send(proposal, model, *rules)
        assert [s.action for s in ready.scenes] == [first, GOOD]
        assert not outline_cut_problem(ready.source_outline.source.context, ready.scenes)
    else:
        with pytest.raises(SceneCountConflict):
            send(proposal, model, *rules)
    assert len(model.sent) == 2
    before, retry = model.sent
    assert retry["author_intent"] == before["author_intent"]
    assert retry["preserve_scenes"] == [1]
    assert [t["scene"] for t in retry["repair_targets"]] == [2]
