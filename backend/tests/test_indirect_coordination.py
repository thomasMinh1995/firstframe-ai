"""A narrated proposal and a silent response cannot stand for two spoken turns."""

import pytest
from test_dialogue_before_action import AGREE, MOVE, setup_scene
from test_scene_dialogue_timing import deliver

from app.application.outline_cuts import outline_cut_problem
from app.application.screenplay_composition import SceneSourceConflict

PROPOSAL = "Lan đề nghị mẹ cùng nhấc khi đếm đến ba."
NOD = "Bà Tâm gật đầu đồng ý."


@pytest.mark.parametrize("response", [NOD, "Bà Tâm khẽ gật đầu.", "Bà Tâm im lặng rồi gật đầu."])
@pytest.mark.parametrize("layer", ["outline", "writer"])
def test_narrated_offer_needs_a_spoken_answer(response, layer):
    p, o = setup_scene(PROPOSAL, response, MOVE)
    if layer == "outline":
        assert "Cảnh 2" in (outline_cut_problem(o.source.context, o.scenes, target=2) or "")
    else:
        with pytest.raises(SceneSourceConflict, match="xác nhận"):
            deliver(p, [], [])


@pytest.mark.parametrize("parts,limit", [
    ((PROPOSAL, NOD, MOVE), "Cảnh hai có thể giữ im lặng."),
    ((PROPOSAL, "Bà Tâm gật đầu rồi lên tiếng đồng ý.", MOVE), AGREE),
    ((PROPOSAL, NOD, "Hai người thống nhất bằng lời cách nhấc khung.", MOVE), AGREE),
    (("Bà Tâm nhìn Lan.", MOVE), AGREE),
    (("Lan đề nghị nghỉ một lát.", NOD, MOVE), AGREE),
])
def test_preserve_speech_or_an_open_slot(parts, limit):
    _, o = setup_scene(*parts, limit=limit)
    assert not outline_cut_problem(o.source.context, o.scenes, target=2)


@pytest.mark.parametrize("reply", ["Bà Tâm lên tiếng đồng ý rồi gật đầu.", "Bà Tâm vừa nói vừa gật đầu."])
def test_a_nod_can_accompany_a_spoken_reply(reply):
    _, o = setup_scene(PROPOSAL, reply, MOVE)
    assert not outline_cut_problem(o.source.context, o.scenes, target=2)


@pytest.mark.parametrize("compound", [
    "Lan nhấc khung rồi đề nghị mẹ cùng nhấc.",
    "Lan đề nghị mẹ cùng nhấc rồi tự nâng khung.",
])
def test_an_offer_cannot_hide_a_physical_lift_in_the_same_sentence(compound):
    _, o = setup_scene(compound, "Hai người thống nhất bằng lời cách nhấc khung.", MOVE)
    assert outline_cut_problem(o.source.context, o.scenes, target=2)
