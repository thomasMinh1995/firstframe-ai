"""Transfers, offers, and an affirmative turn before work in a two-person scene."""
import pytest

from app.application.ai_provider import MalformedProviderResponseError
from app.application.outline_cuts import outline_cut_problem
from app.application.screenplay_composition import SceneSourceConflict
from test_dialogue_before_action import AGREE, CUT, LEAD, MOVE, OFFER, setup_scene
from test_scene_dialogue_timing import deliver, scene, spoken

FIRST = "Lan nhìn bà Tâm và nói mẹ giữ đầu kia nhé con nhấc cùng."
YES = "Bà Tâm gật đầu và bảo con nhấc đi."


@pytest.mark.parametrize("offer,words", [
    (FIRST, "Mẹ giữ đầu kia nhé con nhấc cùng."),
    (OFFER, "Mẹ nhấc cùng con nhé."),
    ("Lan nhìn bà Tâm và nói: Mẹ giữ giúp con được không?", "Mẹ giữ giúp con được không?"),
    ("Lan nhìn bà Tâm và nói mẹ giữ cạnh này giúp con nhé.", "Mẹ giữ cạnh này giúp con nhé."),
])
@pytest.mark.parametrize("lead,reply", [
    ("Bà Tâm gật đầu và bảo", "Con nhấc đi."),
    ("Bà Tâm gật đầu và nói", "Con cứ nhấc đi."),
    ("Bà Tâm đáp:", "Con cứ nhấc đi."),
    ("Bà Tâm khẽ gật đầu rồi bảo", "Con nhấc đi."),
])
def test_agreement_keeps_both_speakers_and_locks_the_motion_after_them(offer, words, lead, reply):
    cue = reply if lead.endswith(":") else reply.lower()
    p, o = setup_scene(offer, f"{lead} {cue}", MOVE)
    assert not outline_cut_problem(o.source.context, o.scenes)
    blocks, _, request = deliver(p, [], [""] * 5)
    assert "dialogue" not in request.response_model.model_fields
    assert spoken(blocks) == [("Lan", words), ("Bà Tâm", reply)]
    actions = [LEAD, "Lan nhìn bà Tâm."]
    if not lead.endswith(":"):
        actions.append(lead.rsplit(" ", 2)[0] + ".")
    assert [b.text for b in blocks if b.kind == "action"] == [*actions, MOVE, CUT]
    assert [b.text for b in blocks[-3:]] == [reply, MOVE, CUT]


@pytest.mark.parametrize("parts", [
    (FIRST, "Bà Tâm đáp: Mẹ cứ nhấc đi.", MOVE),
    (FIRST, "Bà Tâm đáp: Con cứ nhấc đi.", "Hai mẹ con chưa nhấc khung."),
    (FIRST, "Bà Tâm lắc đầu và bảo con cứ nhấc đi.", MOVE),
    (FIRST, "Bà Tâm đáp: Con cứ nhấc đi.", "Cả hai nhìn Lan nhấc khung."),
    (FIRST, "Bà Tâm đáp: Con cứ nhấc đi.", "Hai người nhìn vào khung rồi bưng lên."),
    ("Lan nói: Mẹ không giữ nữa nhé.", YES, MOVE),
    ("Lan hỏi: Mẹ giữ được không?", "Bà Tâm đáp: Ừ, nhưng mẹ không giữ.", MOVE),
    (FIRST, MOVE), (FIRST, MOVE, YES), (YES, FIRST, MOVE), (MOVE, FIRST, YES),
    (FIRST, YES.replace("Bà Tâm", "Lan"), MOVE), (FIRST, YES.replace("con", "ba"), MOVE),
    (FIRST, YES.replace("nhấc", "bưng"), MOVE), (FIRST, YES.replace("nhấc", "đặt"), MOVE),
    (FIRST, YES.replace("gật", "lắc"), MOVE), (FIRST, YES.replace("gật", "chưa gật"), MOVE),
    (FIRST, "Bà Tâm đáp: Con nhấc đi.", MOVE), (FIRST, "Bà Tâm đáp: Con cứ nhấc đi?", MOVE),
    (FIRST, "Bà Tâm gật đầu và nói con cứ nhấc một mình đi.", MOVE),
    (OFFER, "Bà Tâm đáp: Đừng cùng nhấc.", MOVE), (OFFER, "Bà Tâm nói: Ừ, để lúc khác.", MOVE),
    ("Lan nói: Mẹ đừng giữ nhé.", YES, MOVE), (FIRST, "Bà Tâm đáp: Con cứ nhấc đi.", "Lan nhấc khung."),
    ("Lan muốn nói mẹ giữ đầu kia nhé con nhấc cùng.", YES, MOVE),
])
def test_do_not_invent_agreement_from_an_incomplete_or_mismatched_pair(parts):
    p, o = setup_scene(*parts)
    assert "Cảnh 2" in (outline_cut_problem(o.source.context, o.scenes, target=2) or "")
    with pytest.raises(SceneSourceConflict):
        deliver(p, [], [])


@pytest.mark.parametrize("verb", ["nhấc", "nâng", "bưng"])
def test_same_words_work_in_a_reserved_exchange_for_an_actual_joint_lift(verb):
    p = scene(AGREE)
    p.source_screenplay.source_outline.scenes[-1].action = (
        f"{LEAD} Hai người thống nhất bằng lời cách nhấc khung. Hai mẹ con {verb} khung. {CUT}")
    offer = ("Lan", "Mẹ giữ đầu này nhé.")
    answer = ("Bà Tâm", f"Con cứ {verb} đi.")
    blocks, _, _ = deliver(p, [(1, *offer), (1, *answer)], [""] * 4)
    assert spoken(blocks) == [offer, answer]
    assert blocks[-1].text == CUT
    with pytest.raises(MalformedProviderResponseError):
        deliver(p, [(1, *offer), (1, "Bà Tâm", "Con cứ nhấc một mình đi.")], [])


def between(past, action, lines):
    p, _ = setup_scene(past, action, limit="")
    blocks, _, _ = deliver(p, [(2, *turn) for turn in lines], [""] * 4)
    assert blocks[-1].text == CUT
    return spoken(blocks)


@pytest.mark.parametrize("past,following,line", [
    ("Bà Tâm ngồi bên Lan.", "Bà Tâm nhìn khung.", "Mẹ ngồi đi ạ."),
    ("Bà Tâm ngồi xuống.", "Lan cầm nan.", "Mẹ ngồi xuống nhé."),
    ("Lan chia bó nan.", "Lan đẩy phần vừa chia về phía mẹ.", "Để con chia đều ra."),
    ("Lan chia bó nan.", "Lan giữ phần nan đã chia.", "Con chia nhé."),
    ("Lan giữ khung.", "Lan nhìn mép khung được giữ chặt.", "Để con giữ."),
    ("Lan nhấc khung.", "Lan chỉ vào khung mới nhấc lên.", "Để con nhấc nhé."),
    ("Bà Tâm đứng chờ.", "Lan đẩy ghế cho bà Tâm.", "Mẹ ngồi đi."),
])
def test_an_invitation_needs_a_next_action_by_the_right_person(past, following, line):
    assert not between(past, following, [("Lan", line), ("Bà Tâm", "Ừ.")])


@pytest.mark.parametrize("action", [
    "Bà Tâm đặt khung xuống.", "Bà Tâm cầm lấy khung.", "Bà Tâm nhìn Lan cầm khung.",
    "Bà Tâm đưa khung cho Lan.", "Lan đặt khung xuống.", "Lan nhìn tay người cầm nan.",
])
def test_neither_side_can_commit_the_other_to_an_absent_transfer(action):
    assert not between("Lan nhìn mẹ.", action,
                       [("Bà Tâm", "Con cầm lấy nhé."), ("Lan", "Vâng để con cầm lên.")])


@pytest.mark.parametrize("action,words", [
    ("Bà Tâm ngồi xuống.", "Mẹ ngồi đi ạ."), ("Bà Tâm ngồi sát Lan.", "Mẹ ngồi đây nhé."),
    ("Bà Tâm cầm khung bằng hai tay.", "Mẹ cầm lấy nhé."),
    ("Bà Tâm cầm lấy khung.", "Mẹ cầm lên đi."),
    ("Bà Tâm giữ nan vừa chia.", "Mẹ giữ giúp con nhé."),
    ("Bà Tâm vừa chia nan vừa nói chuyện.", "Mẹ chia nan nhé."),
    ("Bà Tâm chia nan.", "Mẹ chia giúp con."),
])
def test_keep_the_same_offer_before_work_and_do_not_erase_a_simultaneous_action(action, words):
    turns = [("Lan", words), ("Bà Tâm", "Ừ.")]
    assert between("Lan nhìn mẹ.", action, turns) == turns
