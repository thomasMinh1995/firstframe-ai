"""Resolve a purpose only with an explicit pair, an existing part and one joint test."""
from types import SimpleNamespace

import pytest

from app.api.schemas.projects import AuthorContext
from app.application.story_turns import PENDING, SHARED_WORK, story_sections_with_reason
from test_performed_action_order import Section
from test_story_turn_guidance import TEST
from test_work_response_timing import START

PAIR = "Hai nhân vật xuất hiện là Lan và cha là ông Thành."
INTRO = "Cha của Lan là ông Thành nhìn thấy."
WORK = "Ông ngồi xuống, gỡ mép vải và chà nến lên răng khóa."
BASE = f"{INTRO} {WORK} {TEST}"
ACTION = "Lan giữ lấy mép vải"
TURN = ACTION + " để ông kéo thử"


def assembled(turn, base, first, *, extra):
    cue = 'Cha hỏi: “Mai con đi à?”'
    context = AuthorContext(
        idea=f"{first} {base} {cue}.", clarifications=[], pending_questions=[],
        constraints=['Câu thoại cuối do cha nói nguyên văn “Mai con đi à?”. Cắt ngay sau câu này.', *extra],
    )
    plan = SimpleNamespace(middle=SimpleNamespace(escalation=base, turning_point=turn),
                           ending=SimpleNamespace(resolution=cue, final_image=None))
    sections = [Section(title) for title in ("Beginning", "Middle", "Ending", "Production Notes")]
    result, reason = story_sections_with_reason(
        sections, plan, context, {"Beginning": first, "Middle": base}, SimpleNamespace(target=150)
    )
    assert result[0].content == first
    father = base.split("là ông ")[1].split()[0]
    assert result[2].content in (cue, cue.replace("Cha", f"Ông {father}"))
    middle = result[1].content
    assert reason == ("unverified" if PENDING in middle else None)
    return middle


@pytest.mark.parametrize("child,father", [("Lan", "Thành"), ("Minh Anh", "Đức")])
def test_only_the_preparation_is_added(child, father):
    def rename(text):
        return text.replace("Lan", child).replace("Thành", father)

    result = assembled(rename(TURN), rename(BASE), rename(START), extra=[rename(PAIR)])
    assert result == rename(f"{INTRO} {WORK} {ACTION}. {TEST}")


@pytest.mark.parametrize("turn,base,rules", [
    (TURN, BASE, []),
    (TURN, BASE, [PAIR.replace("Thành", "Hưng")]),
    (TURN, BASE.replace("của Lan", "của An"), [PAIR]),
    (TURN, BASE.replace("Ông ngồi", "Ông Hải ngồi"), [PAIR]),
    (TURN, BASE, [PAIR, "Ông Hùng cũng có mặt."]),
    (TURN, BASE, [PAIR, "Lan không được chạm vào vải."]),
    (TURN, BASE.replace("cha con", "mẹ con"), [PAIR]),
    (TURN.replace("ông", "ông Hải"), BASE, [PAIR]),
    (TURN.replace("mép vải", "quai va-li"), BASE, [PAIR]),
    (TURN + " lần nữa", BASE, [PAIR]),
    (TURN + " cho trượt qua chỗ khác", BASE, [PAIR]),
])
def test_do_not_guess_or_overwrite_author(turn, base, rules):
    result = assembled(turn, base, START.replace("túi", "va-li"), extra=rules)
    assert PENDING in result and result.startswith(base) and result.count("kéo thử") == 1


def test_prompt_checks_part_and_purpose_before_returning_a_turn():
    assert "Do not infer a new part" in SHARED_WORK
    assert "omit the purpose" in SHARED_WORK


def test_adult_qualifier_and_address_terms_do_not_introduce_a_third_actor():
    pair = PAIR.replace("Lan", "Lan đã trưởng thành") + " Lan gọi cha là ba, ông xưng ba."
    assert assembled(TURN, BASE, START, extra=[pair]) == f"{INTRO} {WORK} {ACTION}. {TEST}"


@pytest.mark.parametrize("extra", [
    "Ông Thành Nam cũng đến.",
    "Ông không được kéo thử.",
    "Ông là người hàng xóm.",
])
def test_ambiguous_or_forbidden_reference(extra):
    assert PENDING in assembled(TURN, BASE, START, extra=[PAIR, extra])
