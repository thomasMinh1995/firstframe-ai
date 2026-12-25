"""A proposed response must not restart a job already completed in the author's middle."""
from types import SimpleNamespace

import pytest

from app.api.schemas.projects import AuthorContext
from app.application.story_turns import story_sections
from test_performed_action_order import Section
from test_story_turn_guidance import BUTTON, PLACE, SEW, assembled

FIRST = "Nam kiểm tra vạt áo trước khi thả tay."
ORDER = "Cúc còn lỏng. Xỏ chỉ trước khi khâu."
EXTRA = "Nam, xỏ chỉ vào lỗ kim."


@pytest.mark.parametrize("name", ["Nam", "Lan Anh"])
@pytest.mark.parametrize("line", [EXTRA, "Nam xỏ chỉ.", "Nam xỏ chỉ qua lỗ kim."])
def test_do_not_reassign_completed_preparation_to_recipient(name, line):
    def change(s):
        return s.replace("Nam", name)

    assert assembled(change(line), change(BUTTON), change(FIRST), extra=[ORDER]) == change(BUTTON)


def test_use_the_author_order_for_other_preparations():
    base = "Bà Hoa rửa rau rồi thái rau. Bà đặt đĩa rau lên bàn."
    assert assembled("Yến rửa rau.", base, "Yến vừa đi làm về.", extra=["Rửa rau trước khi thái."]) == base


@pytest.mark.parametrize("line", [
    "Nam nhìn bà xỏ chỉ.", "Nam chưa xỏ chỉ.", "Nam định xỏ chỉ.",
    "Nam xỏ chỉ vào chiếc kim khác.", "Nam xỏ chỉ qua lỗ kim lần nữa.",
    "Nam gấp quần áo.", "Nam hỏi mẹ cách xỏ chỉ.", "Nam, xỏ dây vào lỗ kim.",
])
def test_responses_with_a_different_meaning_are_not_discarded(line):
    assert assembled(line, BUTTON, FIRST, extra=[ORDER]) == f"{BUTTON} {line}"


@pytest.mark.parametrize("permission", [
    "Sau khi đặt áo, Nam xỏ chỉ vào lỗ kim.", "Mẹ và Nam xỏ chỉ hai lần.",
    "Cậu xỏ chỉ lần nữa.", "Nam xỏ lại chỉ sau mẹ.",
])
def test_repetition_can_be_intentional(permission):
    assert assembled(EXTRA, BUTTON, FIRST, extra=[ORDER, permission]).endswith(EXTRA)


@pytest.mark.parametrize("middle", [
    "Bà Thu dặn Nam xỏ chỉ và khâu cúc. " + PLACE,
    "Bà Thu muốn xỏ chỉ và khâu cúc. " + PLACE,
    SEW, "Mẹ Nam chưa xỏ chỉ và khâu cúc. " + PLACE,
    "Mẹ Nam khâu cúc. " + PLACE, "Mẹ Nam xỏ chỉ. " + PLACE,
])
def test_require_a_completed_sequence(middle):
    assert assembled(EXTRA, middle, FIRST, extra=[ORDER]).endswith(EXTRA)


def test_keep_real_contribution_and_preserve_author_work():
    grip = "Nam giữ vạt áo."
    assert assembled(grip, BUTTON, FIRST, extra=[ORDER]) == f"{SEW[:-1]} trong lúc {grip} {PLACE}"
    assert assembled(EXTRA, BUTTON, FIRST).endswith(EXTRA)


OPEN = "Linh thấy một cốc sữa và một cốc trống."
SHARE = "Bà An đẩy cốc sữa sang. Linh chia sữa vào hai cốc rồi đẩy một phần cho bà."
SERVE = "Linh chia thành hai phần bằng hai cốc có sẵn."
STOP = "Dừng khi Linh buông tay khỏi cốc đã đặt trước bà."
TAKE = "Bà An cầm lấy một chiếc cốc trống và đặt nó xuống sát cạnh khay."


def shared(turn, *, work=SHARE, start=OPEN, rules=(SERVE,), end=STOP):
    fixed = {"Beginning": start, "Middle": work, "Ending": end}
    ctx = AuthorContext(idea=" ".join(fixed.values()), constraints=list(rules),
                        clarifications=[], pending_questions=[])
    plan = SimpleNamespace(middle=SimpleNamespace(turning_point=turn, escalation="Hai người chia phần."))
    sections = [Section(t) for t in (*fixed, "Production Notes")]
    opening, middle, ending, _ = story_sections(sections, plan, ctx, fixed, SimpleNamespace(target=150))
    assert opening.content == start and ending.content == end
    return middle.content


@pytest.mark.parametrize("item", ["cốc", "ly", "bát"])
@pytest.mark.parametrize("turn", [TAKE, "Bà An chỉnh lại chiếc cốc trống.", "Bà An chỉnh vị trí cốc trống."])
def test_preparation_may_not_reintroduce_an_empty_container_after_filling_both(item, turn):
    def swap(text):
        return text.replace("cốc", item)

    assert shared(swap(turn), work=swap(SHARE), start=swap(OPEN),
                  rules=[swap(SERVE)], end=swap(STOP)) == swap(SHARE)


@pytest.mark.parametrize("line,change", [
    (TAKE, {"rules": []}), (TAKE, {"start": "Linh thấy hai cốc trống và một cốc sữa."}),
    (TAKE, {"work": "Bà An nói Linh chia sữa vào hai cốc."}),
    (TAKE, {"work": "Bà An muốn chia sữa vào hai cốc."}),
    (TAKE, {"work": "Bà An chưa chia sữa vào hai cốc."}),
    (TAKE, {"rules": [SERVE, "Sau đó bà lấy thêm một cốc trống."]}),
    (TAKE, {"rules": [SERVE, TAKE]}),
    (TAKE, {"rules": [SERVE, "Bà An được phép lấy thêm chiếc cốc thứ ba."]}),
    (TAKE, {"work": SHARE + " Linh uống hết phần sữa của mình."}),
    (TAKE.replace("cốc trống", "đĩa trống"), {}),
    (TAKE.replace("cốc trống", "cốc trống khác"), {}),
    ("Bà An cầm lấy cốc sữa của mình.", {}),
    ("Bà An nhìn chiếc cốc trước đó còn trống.", {}), ("Bà An định chỉnh lại cốc trống.", {}),
    ("Bà An chỉnh lại cốc trống.", {"rules": [SERVE, "Bà An chỉnh lại cốc trống."]}),
])
def test_only_discard_a_provably_stale_setup(line, change):
    assert shared(line, **change).endswith(line)


SINGLE = "Chỉ bật đèn sau khi bà An đồng ý. Bà hát một lần."
BREATH = "Bà An hít nhẹ một hơi."
LAST = "Cảnh kết khi đèn tắt."


@pytest.mark.parametrize("anticipation", ["hát", "cất tiếng hát"])
@pytest.mark.parametrize("cut", ["", " " + LAST])
@pytest.mark.parametrize("lead", [BREATH, "Bà An chạm tay vào ghế để giữ thăng bằng."])
def test_stage_the_preparation_before_the_single_performance(anticipation, cut, lead):
    turn = f"{lead[:-1]} trước khi {anticipation}."
    expected = SINGLE.replace("Bà hát", lead + " Bà hát") + cut
    assert shared(turn, work=SINGLE + cut) == expected


@pytest.mark.parametrize("turn,work", [
    (BREATH, SINGLE),
    ("Bà Hoa hít vào trước khi hát.", SINGLE),
    ("Bà An hít vào trước khi nói.", SINGLE),
    ("Bà An hít vào trước khi hát.", SINGLE.replace("một lần", "hai lần")),
    ("Bà An hít vào trước khi hát.", SINGLE.replace("Bà hát", "Ông hát")),
    ("Bà An nói “Hít vào trước khi hát.”", SINGLE),
    ("Bà An lùi lại sau khi hát.", SINGLE),
    ("Bà An hít vào trước khi hát.", SINGLE + " Bà ngồi xuống."),
])
def test_no_reordering_without_an_unambiguous_preparatory_beat(turn, work):
    assert shared(turn, work=work) == f"{work} {turn}"
