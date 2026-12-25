"""A cut cannot certify missing setup, new props, or an after-the-fact helping hand."""
from types import SimpleNamespace

import pytest

from app.api.schemas.projects import AuthorContext
from app.application.outline_cuts import outline_cut_problem
from app.application.scene_dialogue import in_sequence
from app.application.story_turns import PENDING, story_sections
from app.application.short_film_beats import _reported_lines
from test_dialogue_confirmation import source as dialogue_source
from test_performed_action_order import Section
from test_continuous_support import END, OPENING, THREAD, stage
from test_staging_scene_evidence import scene, source
from test_dialogue_before_action import CUT as RELEASE, LEAD, MOVE as LIFT, REPLY, setup_scene
from test_scene_dialogue_timing import deliver, spoken
from test_story_turn_guidance import BUTTON, PLACE, SEW, assembled

HELP = "Nam giữ chặt phần vạt áo"
TOGETHER_WITH_MOM = f"{HELP} cùng mẹ."
SHARED = f"{SEW[:-1]} trong lúc {HELP}. {PLACE}"
CHAIR = "Bà Thu ngồi trên ghế cạnh Nam."
STITCH = "Bà Thu cầm chiếc áo sơ mi lên rồi dùng kim chỉ khâu lại chiếc cúc áo đang lỏng."
DOWN = "Bà Thu đặt chiếc áo đã sửa nằm ngay ngắn lên mặt bàn ăn."
ORDER = "Cảnh hai là mẹ xỏ chỉ, khâu rồi đặt áo lên bàn."
GOAL = "Bà Thu cầm kim và sợi chỉ để xỏ chỉ qua lỗ kim."
LIMIT = "Cảnh hai, Lan chia nước bằng hai ca có sẵn."


@pytest.mark.parametrize("hold", [HELP, "Nam đỡ vạt áo", "Nam cầm mép áo"])
@pytest.mark.parametrize("side", ["", " đối diện", " bên kia"])
def test_partner_belongs_to_the_one_visible_task(hold, side):
    beginning = OPENING.replace("vạt áo", "mép áo") if "mép" in hold else OPENING
    result = assembled(hold + (side or " cùng mẹ") + ".", BUTTON, beginning)
    assert result == SHARED.replace(HELP, hold + side)

@pytest.mark.parametrize("turn,task,first,extra", [
    *((TOGETHER_WITH_MOM, BUTTON, OPENING, [ban]) for ban in (
        "Cấm Nam giữ vạt áo cùng mẹ.", "Không để Nam chạm vào áo.", "Nam chỉ giữ vạt áo sau khi bà khâu.")),
    *((TOGETHER_WITH_MOM, BUTTON.replace(a, b), OPENING, []) for a, b in (
        ("xỏ chỉ và", "nhìn Minh"), ("xỏ chỉ và", "để Minh"), ("Bà đặt", "Ông đặt"), ("Bà đặt", "Bà Mai đặt"),
        ("áo", "váy"), ("khâu cúc", "chưa khâu cúc"), ("xỏ chỉ", "khâu cúc lần đầu"))),
    (f"{HELP} cùng ba.", BUTTON, OPENING, []),
    (HELP + " đối diện.", BUTTON, OPENING, ["Cấm Nam giữ vạt áo đối diện."]),
    (HELP + " bên kia.", BUTTON, OPENING.replace("Nam", "Minh"), []),
    (HELP + " đối diện.", BUTTON, OPENING.replace("xếp áo", "xếp hai chiếc áo"), []),
    (TOGETHER_WITH_MOM, BUTTON, OPENING.replace("Nam", "Minh"), []),
    (TOGETHER_WITH_MOM, BUTTON, OPENING.replace("xếp áo", "xếp hai chiếc áo"), []),
])
def test_uncertain_partner_or_timing_needs_review(turn, task, first, extra):
    assert PENDING in assembled(turn, task, first, extra=extra)


@pytest.mark.parametrize("suffix", [" sau khi khâu.", " cùng mẹ rồi ra cửa.", " cùng mẹ của Minh."])
def test_no_reordering_another_event_or_an_unresolved_partner(suffix):
    assert " trong lúc " not in assembled(HELP + suffix, BUTTON, OPENING)


@pytest.mark.parametrize("work", [STITCH, "Bà Thu khâu chiếc cúc áo lại vào vạt áo.", "Bà khâu cúc vào vạt áo.",
    "Bà cầm chiếc áo sơ mi lên và đưa mũi kim xuyên qua lớp vải để khâu lại chiếc cúc."])
@pytest.mark.parametrize("side", ["", " đối diện"])
def test_seat_is_not_help_and_grip_belongs_at_the_matching_stitch(work, side):
    source = assembled(HELP + (side or " cùng mẹ") + ".", BUTTON, OPENING)
    result = stage(CHAIR, THREAD, work, DOWN, source=source, first=OPENING)
    assert result == f"{CHAIR} {THREAD} {work[:-1]} trong lúc {HELP}{side}. {DOWN} {END}"


@pytest.mark.parametrize("other", [
    "Nam đã đỡ áo.", "Cậu quan sát bàn tay mẹ.", "Nam lùi lại.", "Bà Thu bảo Nam giữ áo.",
    "Bà Thu ngồi cạnh Nam rồi Nam ôm áo.", "Bà Thu ngồi cạnh Nam và giữ tay Nam.",
    "Bà Thu khâu cúc.", "Bà Thu đặt áo xuống ghế.", "Nam giữ vạt áo bên kia.",
])
def test_no_rewrite_of_existing_participation_or_ambiguous_task(other):
    text = f"{CHAIR} {other} {THREAD} {STITCH} {DOWN}"
    assert stage(text, source=SHARED, first=OPENING) == f"{text} {END}"


def problem(rule, action, target=None):
    ctx = source("Hai mẹ con chuẩn bị đồ.", rule)
    return outline_cut_problem(ctx, [scene("Lan ngồi xuống."), scene(action, "Lan, Bà Thu")], target=target)


@pytest.mark.parametrize("prep", [
    GOAL, "Bà Thu sắp xỏ chỉ.", "Bà Thu chưa xỏ chỉ.", "Bà Thu muốn xỏ chỉ.",
    "Bà Thu nói: “Mẹ xỏ chỉ.”", "Bà Thu cầm kim.", "Bà Thu chuẩn bị xỏ chỉ.",
])
def test_threading_must_happen_before_the_stitch(prep):
    text = f"{prep} {STITCH} {DOWN}"
    error = problem(ORDER, text)
    assert error and "Cảnh 2" in error and STITCH in error and ORDER in error
    assert problem(ORDER, text, 2) == error
    assert not problem(ORDER, text, 1)


@pytest.mark.parametrize("text,ok", [
    *((f"{prep} {STITCH}", True) for prep in (THREAD, f"{GOAL} {THREAD}", "Bà đưa sợi chỉ qua lỗ kim.",
       "Bà luồn chỉ qua kim.", "Bà xỏ chỉ.", "Bà xỏ chỉ vào kim.", "Bà cầm kim rồi xỏ chỉ.", "Bà kéo chỉ xuyên qua lỗ kim.")),
    (f"{STITCH} {THREAD}", False), ("Bà Thu xỏ chỉ và khâu cúc.", True),
    *((f"{GOAL} {act}", False) for act in ("Bà Thu dùng kim khâu cúc.", "Bà Thu khâu lại chiếc cúc.",
                                            "Bà Thu ngồi xuống, rồi khâu cúc lại.")),
    *((f"{goal} {THREAD} {STITCH}", True) for goal in ("Bà Thu sắp khâu cúc.", "Bà Thu mang kim khâu cúc đến bên bàn.",
                                                        "Bà Thu chuẩn bị khâu cúc.", "Bà Thu nói: “Để mẹ khâu cúc.”")),
])
def test_an_actual_threading_must_precede_the_first_completed_stitch(text, ok):
    assert (problem(ORDER, f"{text} {DOWN}") is None) is ok


@pytest.mark.parametrize("rule", [
    "Cảnh một là mẹ xỏ chỉ, khâu rồi đặt áo lên bàn.",
    "Cảnh hai không cần xỏ chỉ, khâu rồi đặt áo lên bàn.",
    "Cảnh hai, mẹ nói: “Xỏ chỉ, khâu rồi đặt áo lên bàn.”",
    "Cảnh hai, mẹ chỉ khâu cúc rồi đặt áo lên bàn.",
])
def test_do_not_infer_a_setup_requirement(rule):
    assert not problem(rule, f"{GOAL} {STITCH} {DOWN}")


@pytest.mark.parametrize("unit", ["ca", "ly", "hộp"])
@pytest.mark.parametrize("move", ["chia", "rót", "san", "đổ", "múc", "chuyển"])
def test_explicitly_new_destination_breaks_existing_stock_before_the_cut(unit, move):
    rule = LIMIT.replace(" ca ", f" {unit} ")
    transfer = f"Lan {move} nước vào hai {unit} không có sẵn trên bàn."
    text = f"Lan nhấc bình. {transfer} Lan buông tay."
    error = problem(rule, text)
    assert error and "Cảnh 2, câu 2" in error and transfer in error and rule in error
    assert problem(rule, text, 2) == error
    assert not problem(rule, text, 1)


@pytest.mark.parametrize("line", [
    "Lan sắp chia nước vào hai ca không có sẵn.",
    "Lan chia nước vào hai ca có sẵn.", "Lan chia nước vào hai ca không có sẵn nước.",
    "Lan không rót nước vào hai ca không có sẵn.", "Lan muốn múc nước vào hai ca không có sẵn.",
    "Lan nói: “Chia nước vào hai ca không có sẵn.”", "Lan rót nước vào hai hộp không có sẵn.",
    "Lan rót nước vào hai ca không có vạch.", "Lan đổ nước vào hai ca có sẵn trên bàn.",
])
def test_no_new_destination_conflict_without_a_performed_transfer(line):
    assert not problem(LIMIT, line)


SIGNAL = "Bà Hồng giơ tay ra hiệu dừng"
RESPONSE = "Linh bấm nút dừng quay theo dấu tay của bà."
TAKE = "Cảnh hai chỉ quay sau khi bà Hồng đồng ý. Bà múa một lượt."
CUT = "Cảnh kết khi Linh bấm dừng theo dấu tay của bà và máy còn trên bàn."


def performance(turn, take=TAKE, cut=CUT):
    fixed = {"Beginning": "Linh đặt máy.", "Middle": f"{take} {cut}", "Ending": "Bà xem lại."}
    ctx = AuthorContext(idea="Linh ghi lại điệu múa.", constraints=[fixed["Middle"]],
                        clarifications=[], pending_questions=[])
    plan = SimpleNamespace(middle=SimpleNamespace(turning_point=turn, escalation="Chờ nhau."))
    sections = [Section(k) for k in (*fixed, "Production Notes")]
    start, middle, end, _ = story_sections(sections, plan, ctx, fixed, SimpleNamespace(target=120))
    assert start.content == fixed["Beginning"] and end.content == fixed["Ending"]
    return middle.content


@pytest.mark.parametrize("join", [", ", " rồi ", ". ", ", rồi ", " và "])
@pytest.mark.parametrize("signal", [SIGNAL, "Bà Hồng ra dấu dừng bằng tay"])
def test_keep_signal_but_perform_only_the_authorized_stop(signal, join):
    assert performance(signal + join + RESPONSE) == f"{TAKE} {signal}. {CUT}"


def test_another_performer_and_another_operator():
    lead = "Ông An ra hiệu dừng bằng tay"
    take = TAKE.replace("bà Hồng", "ông An").replace("Bà múa", "Ông hát")
    cut = CUT.replace("Linh", "Minh Anh").replace("của bà", "của ông")
    reply = "Minh Anh nhấn dừng ghi hình theo dấu tay của ông."
    assert performance(lead + ", " + reply, take, cut) == f"{take} {lead}. {cut}"


@pytest.mark.parametrize("turn", [
    f"Bà Chi giơ tay ra hiệu dừng, {RESPONSE}", f"{SIGNAL}, Bà Hồng bấm dừng.",
    f"{SIGNAL}, Nam bấm dừng.", f"{SIGNAL}, Linh chưa bấm dừng.",
    f"{SIGNAL}, Linh bấm dừng theo dấu tay của ông.", f"{SIGNAL}, {RESPONSE} Linh chào.",
    f"{SIGNAL}, Linh bấm dừng hai lần.", f"{RESPONSE} {SIGNAL}.",
    f"Bà Hồng không giơ tay ra hiệu dừng, {RESPONSE}", f"Linh nói: “{SIGNAL}, {RESPONSE}”",
    *(f"{SIGNAL}, Linh bấm dừng {suffix}." for suffix in ("rồi đi theo dấu tay của bà", "lần nữa theo dấu tay của bà",
        "hai lần theo dấu tay của bà", "quay theo dấu tay của bà rồi đi")),
])
def test_unconfirmed_or_overrunning_stop_still_needs_review(turn):
    assert PENDING in performance(turn)


@pytest.mark.parametrize("take,cut", [
    ("Cảnh hai bà Hồng múa một lượt.", CUT),
    (TAKE, CUT.replace("của bà", "của ông")),
    (TAKE, CUT.replace("Linh", "Linh Chi")),
])
def test_no_new_signal_without_the_same_performer_and_locked_operator(take, cut):
    assert PENDING in performance(f"{SIGNAL}, {RESPONSE}", take, cut)


BRIGHT = "Cảnh hai, Lan chuyển đèn khỏi kệ rồi đẩy hộp về phía sáng."
MOVE = "Lan chuyển đèn khỏi kệ. Lan đẩy hộp về phía "


@pytest.mark.parametrize("where,lit", [
    ("khung cửa sổ có ánh sáng", True), ("cửa sổ có nắng", True), ("góc phòng được chiếu sáng", True),
    ("khung cửa sổ", False), ("khung cửa sổ không có ánh sáng", False), ("góc phòng tối rồi nhìn về phía sáng", False),
    ("cửa sổ để có ánh sáng", False), ("cửa sổ khuất nắng", False), ("kệ tối. Lan đi về phía cửa sổ có nắng", False),
])
def test_the_destination_itself_must_be_lit(where, lit):
    assert (problem(BRIGHT, MOVE + where + ".", 2) is None) is lit


def test_light_cannot_substitute_for_another_direction():
    assert problem(BRIGHT.replace("phía sáng", "phía trái"), MOVE + "cửa sổ có nắng.", 2)


def test_a_signal_already_in_the_source_is_not_repeated():
    take = f"{TAKE} Bà Hồng ra dấu dừng bằng tay."
    assert performance(f"{SIGNAL}, {RESPONSE}", take) == f"{take} {CUT}"


SHIRT = f"{SEW[:-1]} trong lúc Nam giữ chặt vạt áo sơ mi. {PLACE}"
BUTTONHOLE = "Bà Thu khâu chiếc cúc áo lỏng trên chiếc áo sơ mi."
GAZE = "Bà Thu nhìn Nam."


@pytest.mark.parametrize("look", ["", GAZE, "Bà Thu nhìn sang Nam."])
@pytest.mark.parametrize("work", [BUTTONHOLE, "Bà Thu khâu cúc áo."])
@pytest.mark.parametrize("down", [DOWN, "Bà đặt chiếc áo đã sửa phẳng phiu lên trên mặt bàn."])
def test_looking_at_someone_is_not_their_contribution(look, work, down):
    text = " ".join(filter(None, (THREAD, work, down, look)))
    result = stage(text, source=SHIRT, first=OPENING)
    joint = f"{work[:-1]} trong lúc Nam giữ chặt vạt áo sơ mi."
    assert result == f"{text.replace(work, joint)} {END}"
    assert stage(result.removesuffix(" " + END), source=SHIRT, first=OPENING) == result


@pytest.mark.parametrize("text", [
    f"{THREAD} {BUTTONHOLE} {DOWN} Nam nhìn bà Thu.",
    f"{THREAD} {BUTTONHOLE} {DOWN} Bà Thu nhìn Nam rồi Nam gật đầu.",
    f"{THREAD} {BUTTONHOLE} Nam thả tay. {DOWN} {GAZE}",
    f"{THREAD} {BUTTONHOLE} {DOWN} {GAZE} {GAZE}",
    f"{THREAD} Bà Thu khâu cúc áo trên chiếc áo khác. {DOWN} {GAZE}",
    f"{THREAD} Bà Thu khâu cúc áo lại vào vạt váy. {DOWN}", f"{THREAD} Bà Thu khâu cúc vào nẹp áo. {DOWN}",
    f"{THREAD} {BUTTONHOLE} {BUTTONHOLE} {DOWN} {GAZE}",
    f"{THREAD} {BUTTONHOLE} Bà Thu đặt áo xuống ghế. {GAZE}",
    f"{THREAD} {BUTTONHOLE} {DOWN} {GAZE} Nam cầm áo.",
    f"{THREAD} {BUTTONHOLE} {DOWN} Bà Thu không nhìn Nam.",
])
def test_no_new_contact_when_performer_or_item_is_ambiguous(text):
    assert stage(text, source=SHIRT, first=OPENING) == f"{text} {END}"


def test_never_override_a_ban_or_a_second_shirt_to_restore_a_grip():
    text = f"{THREAD} {BUTTONHOLE} {DOWN} {GAZE}"
    assert stage(text, source=SHIRT, first=OPENING, extra=["Cấm Nam giữ áo."]) == f"{text} {END}"
    assert stage(text, source=SHIRT, first=OPENING + " Nam lấy áo khác.") == f"{text} {END}"

ASK = "Lan nói với bà Tâm rằng mẹ nhấc cùng con nhé."


def test_named_addressee_does_not_require_a_second_exchange():
    p, o = setup_scene(ASK, REPLY, "Lan đếm đến ba.", LIFT)
    assert not outline_cut_problem(o.source.context, o.scenes)
    blocks, _, req = deliver(p, [], [""] * 6)
    assert "dialogue" not in req.response_model.model_fields
    assert spoken(blocks) == [("Lan", "Mẹ nhấc cùng con nhé."), ("Bà Tâm", "Con cứ đếm đi.")]
    assert [b.text for b in blocks] == [LEAD, "Mẹ nhấc cùng con nhé.", "Bà Tâm gật đầu.", "Con cứ đếm đi.",
                                       "Lan đếm đến ba.", LIFT, RELEASE]


@pytest.mark.parametrize("parts", [(ASK, LIFT), (LIFT, ASK, REPLY), (ASK, LIFT, REPLY), (ASK, "Bà Tâm gật đầu.", LIFT),
    (ASK, "Bà Tâm nói con nhấc cùng mẹ nhé.", LIFT), (ASK, "Bà Tâm lắc đầu và nói con nhấc cùng mẹ nhé.", LIFT),
    (ASK, "Bà Tâm gật đầu và nói con chưa nhấc cùng mẹ nhé.", LIFT),
    (ASK, "Bà Tâm gật đầu và nói con nhấc cùng con nhé.", LIFT), (ASK, "Bà Tâm gật đầu và nói con nhấc cùng bố nhé.", LIFT)])
def test_invalid_answer_or_order_stops_before_writer(parts):
    _, o = setup_scene(*parts)
    assert outline_cut_problem(o.source.context, o.scenes)


@pytest.mark.parametrize("s", ["Lan chưa nói với bà Tâm rằng mẹ nhấc", "Lan nói với Lan rằng mẹ nhấc", "Lan nói với bà Tâm rằng mẹ đã nhấc"])
def test_named_request_needs_two_distinct_people_and_a_present_action(s):
    assert not _reported_lines([s + " cùng con nhé.", RELEASE], ["Lan", "Bà Tâm"])

GRIP = "Lan nói với bà Tâm rằng mẹ giữ cạnh bên này với con."
TOGETHER = "Bà Tâm đáp lại lời Lan rằng con nhấc cùng mẹ nhịp này nhé."
NOD_LIFT = "Bà Tâm gật đầu và nói con nhấc cùng mẹ nhé."

@pytest.mark.parametrize("reply", [TOGETHER, NOD_LIFT])
@pytest.mark.parametrize("slot", range(3))
@pytest.mark.parametrize("names", ["", "Lan", "Lan, Bà Tâm"])
def test_agree_before_first_lift_with_both_roles_known(reply, slot, names):
    parts = [GRIP, reply]
    parts.insert(slot, LIFT)
    p, o = setup_scene(*parts)
    o.scenes[-1].characters = names
    if names == "Lan, Bà Tâm" and slot == 2:
        assert not outline_cut_problem(o.source.context, o.scenes)
        blocks, _, request = deliver(p, [], [""] * 5)
        assert "dialogue" not in request.response_model.model_fields
        last = "Con nhấc cùng mẹ nhé." if reply == NOD_LIFT else "Con nhấc cùng mẹ nhịp này nhé."
        assert spoken(blocks) == [("Lan", "Mẹ giữ cạnh bên này với con."), ("Bà Tâm", last)]
    else:
        assert "Cảnh 2" in (outline_cut_problem(o.source.context, o.scenes, target=2) or "")

@pytest.mark.parametrize("cue", ["Bà Mai ra dấu dừng bằng tay.", "Bà Mai giơ tay lên làm hiệu dừng."])
@pytest.mark.parametrize("stop", ["Quân bấm dừng theo dấu tay của bà.", "Quân bấm dừng theo đúng dấu tay của bà."])
def test_preserve_the_signal_to_stop_without_silencing_other_turns(cue, stop):
    turn = dict(speaker="Bà Mai", text="Để mẹ xem nào.")
    assert not in_sequence(turn, 1, [], dialogue_source(cue, stop), ())
    assert in_sequence(turn, 1, [], dialogue_source(cue, "Quân nhìn mẹ."), ())
    assert in_sequence(turn, 1, [], dialogue_source("Bà Mai gật đầu.", stop), ())
