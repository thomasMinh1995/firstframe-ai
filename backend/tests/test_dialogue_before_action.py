"""Permission, performance and coordination in a timed family film."""
import pytest

from app.application.outline_cuts import outline_cut_problem
from app.application.screenplay_composition import SceneSourceConflict
from test_staging_scene_evidence import ASK, BEGIN, END, NOD, PREP, RULE, scene, source
from test_scene_dialogue_timing import deliver, scene as dialogue_scene, spoken


QUESTION = "Lan nhờ bố cho thu tiếng đàn."
FIRST = "Lan mở ứng dụng."
SOUND = "Ông Hải đánh đàn."
LAST = "Lan bấm dừng."
ORDER = f"{NOD} {BEGIN} {SOUND} {LAST}"


def check(first, second=ORDER, *, intro=PREP, count="Ông đánh đàn một lần.", **kwargs):
    context = source(ASK, "Đúng hai cảnh.", intro, " ".join([RULE, count, END]))
    return outline_cut_problem(context, [scene(first + " " + FIRST), scene(second)], **kwargs)


@pytest.mark.parametrize("words", [
    QUESTION, "Lan cất tiếng xin phép bố cho thu tiếng đàn.",
    "Lan nhìn bố rồi cất lời nhờ bố cho con ghi âm tiếng đàn.",
    "Lan ngồi xuống. Cô nhìn ông Hải và cất lời nhờ ông cho thu tiếng đàn.",
    "Lan khẽ đề nghị bố cho thu tiếng đàn.",
])
def test_actual_request_in_the_opening(words):
    assert not check(words)


@pytest.mark.parametrize("words", [
    "Lan chưa cất lời nhờ bố cho thu tiếng đàn.", "Ông Hải cất tiếng xin phép bố cho thu tiếng đàn.",
    "Lan định cất lời nhờ bố cho thu tiếng đàn.", "Cô cất tiếng xin phép bố cho thu tiếng đàn.",
    "Lan định nhờ bố cho thu tiếng đàn.", "Lan giục ông Hải cất tiếng xin phép bố cho thu.",
    "Lan nhìn mẹ và cất lời nhờ mẹ cho thu tiếng đàn.", "Lan nhờ bố cho mang đàn.",
    "Lan đến gần ông Hải. Ông Hải cất lời nhờ ông cho thu tiếng đàn.",
    "Lan đến. Cô nhìn ông Vinh và cất lời nhờ ông cho thu tiếng đàn.",
])
def test_intentions_wrong_people_and_unidentified_speakers_do_not_suffice(words):
    assert "Cảnh 1" in (check(words, target=1) or "")
    assert not check(words, target=2)


@pytest.mark.parametrize("early", [NOD, "Ông Hải khẽ gật đầu.", "Ông Hải im lặng rồi khẽ gật đầu đồng ý."])
def test_consent_cannot_migrate_to_request_or_transition(early):
    first = QUESTION + " " + early
    assert "Cảnh 1" in (check(first, target=1) or "")
    assert "Cảnh 1" in (check(QUESTION, transitions={"one": early}) or "")
    assert not check(first, target=2)
    assert "Cảnh 2" in (check(first, ORDER.replace(NOD, ""), target=2) or "")
    assert not check(first, intro="Cảnh một, ông Hải đồng ý. " + PREP)


@pytest.mark.parametrize("action", [
    "Ông Hải chưa gật đầu.", "Lan chờ ông Hải gật đầu.", "Ông Hải định gật đầu.",
    "Ông Hải chỉ nhìn Lan.", "Lan nghĩ ông Hải sẽ đồng ý.",
])
def test_awaiting_an_answer_is_not_an_answer(action):
    assert not check(QUESTION + " " + action)
    assert check(QUESTION, ORDER.replace(NOD, action))


@pytest.mark.parametrize("sound", [
    SOUND, "Ông Hải bắt đầu đánh đàn.", "Ông Hải đánh đàn một lần.",
    "Ông đánh đàn.", "Ông Hải chậm rãi đánh đàn.", "Ông Hải cất tiếng hát.", "Ông Hải khẽ hát một lần.",
])
def test_one_performance_after_the_start(sound):
    verb = "hát" if "hát" in sound else "đánh đàn"
    assert not check(QUESTION, ORDER.replace(SOUND, sound), count=f"Ông {verb} một lần.")


@pytest.mark.parametrize("second", [
    ORDER.replace(SOUND, ""), ORDER.replace(SOUND, "Lan đánh đàn."), ORDER.replace(SOUND, "Ông Vinh đánh đàn."),
    ORDER.replace(SOUND, "Ông Hải chuẩn bị đánh đàn."), ORDER.replace(SOUND, "Ông Hải không đánh đàn."),
    ORDER.replace(SOUND, "Ông Hải đánh đàn hai lần."), ORDER.replace(SOUND, SOUND + " " + SOUND),
    ORDER.replace(SOUND, "Ông Hải đánh đàn rồi đánh đàn thêm lần nữa."),
    ORDER.replace(SOUND, "Ông Hải đánh đàn 3 lần."), ORDER.replace(SOUND, "Ông Hải nghe tiếng đánh đàn."),
    ORDER.replace(SOUND, "Ông Hải muốn đánh đàn."), ORDER.replace(SOUND, "Lan nhìn ông Hải đánh đàn."),
    f"{SOUND} {NOD} {BEGIN} {LAST}", f"{NOD} {SOUND} {BEGIN} {LAST}",
    f"{NOD} {BEGIN} {SOUND} {BEGIN} {LAST}", f"{NOD} Lan bắt đầu ghi âm. Ông Hải hát. {LAST}",
])
def test_wrong_order_or_missing_performance_is_not_evidence(second):
    assert "Cảnh 2" in (check(QUESTION, second, target=2) or "")
    assert not check(QUESTION, second, target=1)


@pytest.mark.parametrize("answer", ["", "Lan gật đầu.", "Ông Hải chưa đồng ý.", NOD])
def test_prior_explicit_permission_has_to_happen_there_and_not_be_repeated(answer):
    intro = "Cảnh một, ông Hải đồng ý. " + PREP
    first = QUESTION + " " + answer
    following = ORDER.replace(NOD, "")
    if answer == NOD:
        assert not check(first, following, intro=intro)
        assert not check(first, following, intro=intro, target=2)
    else:
        assert "Cảnh 1" in (check(first, intro=intro) or "")


def test_earlier_recording_fault_is_local_when_deciding_which_rows_to_preserve():
    first = QUESTION + " " + BEGIN
    assert check(first) and check(first, target=1)
    assert not check(first, target=2)
    assert "Cảnh 2" in (check(first, ORDER.replace(BEGIN, ""), target=2) or "")


def test_early_performance_is_not_a_second_valid_take():
    assert check(QUESTION + " " + SOUND, target=1)
    assert not check(QUESTION, ORDER.replace(SOUND, ""), count="")


def test_performed_signal_is_required_only_when_it_was_specified():
    ending = "Lan bấm dừng theo dấu tay của ông."
    ctx = source(ASK, PREP, RULE + " Ông đánh đàn một lần. Cảnh kết khi " + ending)

    def issue(order):
        return outline_cut_problem(ctx, [scene(QUESTION + " " + FIRST), scene(order + " " + ending)])

    gesture = "Ông Hải giơ tay ra hiệu dừng."
    assert not issue(f"{NOD} {BEGIN} {SOUND} {gesture}")
    assert issue(f"{NOD} {BEGIN} {SOUND}")
    assert issue(f"{NOD} {BEGIN} {gesture} {SOUND}")
    assert issue(f"{NOD} {BEGIN} {SOUND} Lan giơ tay ra hiệu dừng.")


AGREE = "Cảnh hai, hai mẹ con nói một lượt ngắn để thống nhất cách giữ trước khi chuyển khung."
LEAD = "Bà Tâm đến cạnh Lan."
OFFER = "Lan nhìn bà Tâm rồi nói mẹ nhấc cùng con nhé."
REPLY = "Bà Tâm gật đầu và bảo con cứ đếm đi."
MOVE = "Hai người nhấc khung đan."
CUT = "Bà Tâm buông tay."


def setup_scene(*parts, limit=AGREE):
    p = dialogue_scene(limit)
    outline = p.source_screenplay.source_outline
    outline.scenes[-1].action = " ".join((LEAD, *parts, CUT))
    return p, outline


@pytest.mark.parametrize("offer,reply", [
    (OFFER, REPLY), (OFFER.replace("nói mẹ", "nói: Mẹ"), REPLY),
    ("Lan nhìn bà Tâm rồi nói: Mẹ nhấc cùng con nhé.", "Bà Tâm gật đầu và đáp: Con cứ đếm đi."),
])
def test_approved_words_stay_between_the_right_actions(offer, reply):
    p, o = setup_scene(offer, reply, "Lan đếm đến ba.", MOVE)
    assert not outline_cut_problem(o.source.context, o.scenes)
    blocks, _, request = deliver(p, [(1, "Lan", "Con cầm nhé.")], [""] * 6)
    assert "dialogue" not in request.response_model.model_fields
    assert spoken(blocks) == [("Lan", "Mẹ nhấc cùng con nhé."), ("Bà Tâm", "Con cứ đếm đi.")]
    assert [b.text for b in blocks if b.kind == "action"] == [
        LEAD, "Lan nhìn bà Tâm.", "Bà Tâm gật đầu.", "Lan đếm đến ba.", MOVE, CUT,
    ]


@pytest.mark.parametrize("parts", [
    (MOVE, OFFER, REPLY), (REPLY, OFFER, MOVE), (OFFER, MOVE), (OFFER, MOVE, REPLY),
    (OFFER, REPLY.replace("Bà Tâm", "Lan"), MOVE),
    (OFFER.replace("mẹ", "ba"), REPLY, MOVE), (OFFER, "Bà Tâm đáp: Chưa, đừng nhấc.", MOVE),
    ("Lan nói: Mẹ ơi.", "Bà Tâm đáp: Ừ.", MOVE),
    ("Lan nói: Mẹ ơi.", MOVE), (OFFER, "Bà Tâm đáp: Ừ, con đi về.", MOVE),
])
def test_single_late_reversed_or_unrelated_words_do_not_bypass_the_exchange(parts):
    p, o = setup_scene(*parts)
    assert "Cảnh 2" in (outline_cut_problem(o.source.context, o.scenes, target=2) or "")
    with pytest.raises(SceneSourceConflict):
        deliver(p, [], [])


def test_spoken_cue_never_supersedes_silence():
    p, _ = setup_scene(OFFER, REPLY, MOVE, limit="Cảnh hai không có lời thoại.")
    with pytest.raises(SceneSourceConflict):
        deliver(p, [], [])


def test_permission_in_speech_is_not_a_second_opportunity_to_add_consent():
    p, _ = setup_scene("Lan cất tiếng xin phép mẹ cho mượn khung.", limit="")
    blocks, _, _ = deliver(p, [(1, "Bà Tâm", "Ừ.")], [""] * 3)
    assert spoken(blocks) == [("Lan", "Mẹ cho con mượn khung được không?")]
    assert blocks[-1].text == CUT


@pytest.mark.parametrize("intro", ["Lan nhìn bà Tâm rồi", "Lan nhìn bà Tâm và", "Lan cúi xuống và"])
def test_attached_request_keeps_the_performed_lead_without_consent(intro):
    p, _ = setup_scene(f"{intro} cất tiếng xin phép mẹ cho mượn khung.", limit="")
    blocks, _, _ = deliver(p, [(1, "Bà Tâm", "Ừ.")], [""] * 3)
    assert spoken(blocks) == [("Lan", "Mẹ cho con mượn khung được không?")]
    assert blocks[1].text == intro.rsplit(" ", 1)[0] + "."
    assert blocks[-1].text == CUT


@pytest.mark.parametrize("intro", ["Lan định", "Lan muốn", "Lan chưa", "Lan giục bà Tâm"])
def test_do_not_turn_a_pending_or_ambiguous_request_into_speech(intro):
    p, _ = setup_scene(f"{intro} cất tiếng xin phép mẹ cho mượn khung.", limit="")
    blocks, _, _ = deliver(p, [], [""] * 3)
    assert not spoken(blocks)
    assert intro in blocks[1].text


@pytest.mark.parametrize("words", ["Bà Tâm chưa nói con cứ đếm đi.", "Bà Tâm định nói con cứ đếm đi.",
                                   "Bà Tâm nói con đã về.", "Bà Tâm nhìn Lan đi.",
                                   "Bà Tâm bảo con đã đi.", "Lan nói mẹ vừa đi.",
                                   "Lan nói mẹ đang chuẩn bị đi.", "Lan bảo mẹ sẽ đi."])
def test_other_actions_remain_actions(words):
    p, _ = setup_scene(words, limit="")
    blocks, _, _ = deliver(p, [], [""] * 3)
    assert not spoken(blocks) and blocks[1].text == words


@pytest.mark.parametrize("continuation", [
    "Lan định gật đầu.", "Ông Hải nhìn Lan gật đầu.", "Lan nhìn ông Hải rồi gật đầu.",
    "Ông Hải nghe Lan nói ông đồng ý.", "Ông Hải chưa ra hiệu đồng ý.",
])
def test_someone_else_or_a_mention_never_is_consent(continuation):
    assert check(QUESTION, ORDER.replace(NOD, continuation))


def test_generic_coordination_marker_after_joint_motion_is_too_late():
    p, o = setup_scene(MOVE, "Hai người thống nhất bằng lời cách nhấc khung.")
    assert outline_cut_problem(o.source.context, o.scenes, target=2)
    with pytest.raises(SceneSourceConflict):
        deliver(p, [], [])


def test_clear_speech_then_an_unspecified_second_exchange_cannot_double_the_line():
    marker = "Hai người thống nhất bằng lời cách nhấc khung."
    p, o = setup_scene(OFFER, REPLY, marker, MOVE)
    assert outline_cut_problem(o.source.context, o.scenes, target=2)
    with pytest.raises(SceneSourceConflict):
        deliver(p, [], [])


@pytest.mark.parametrize("ask,answer,valid", [
    ("Mẹ giúp con nhé.", "Được, con nhấc cùng mẹ nhé.", True),
    ("Mẹ phụ con một tay.", "Ừ, mẹ giữ bên này.", True),
    ("Mẹ giúp con nhé.", "Ừ.", False),
    ("Mẹ phụ con nhé.", "Vâng, con mệt à?", False),
    ("Cùng đi chơi nhé.", "Ừ.", False),
])
def test_either_turn_can_propose_the_way_to_coordinate(ask, answer, valid):
    p, o = setup_scene("Lan hỏi: " + ask, "Bà Tâm đáp: " + answer, MOVE)
    problem = outline_cut_problem(o.source.context, o.scenes, target=2)
    assert bool(problem) != valid
    if valid:
        assert spoken(deliver(p, [], [""] * 5)[0]) == [("Lan", ask), ("Bà Tâm", answer)]


def test_request_for_coordination_does_not_ban_another_earlier_exchange():
    p, o = setup_scene("Lan hỏi: Mẹ đau không?", "Bà Tâm đáp: Đỡ rồi.", OFFER, REPLY, MOVE,
                       limit=AGREE.replace("một lượt ngắn ", ""))
    assert not outline_cut_problem(o.source.context, o.scenes, target=2)
    assert len(spoken(deliver(p, [], [""] * 7)[0])) == 4
