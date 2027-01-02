"""Separate character background from performed beats in a bounded final brief."""
import re

from app.application.review_opposition import normalized

CONTEXT = re.compile(r"^(?:phim ngắn|điều tôi muốn người xem|chủ đề|thể loại)\b")
AGE = r"(?P<age>[1-9]\d{0,2}) tuổi"
PERSON = r"(?P<who>\w+(?: \w+){0,2}?)"
MOVE = r"(?:dọn ra ở riêng|chuyển nhà)"
TOMORROW = r"(?:sáng hôm sau|sáng mai|ngày mai)"
PROFILE = re.compile(rf"{PERSON},? {AGE}(?:, (?P<action>.+))?")
PLAN = re.compile(rf"{PERSON} (?:sẽ )?{MOVE} (?:vào )?{TOMORROW}")
PRESENT = re.compile(r"^(tối nay|đêm nay), (.+)$")
SHIFT = re.compile(r"\b(?:hôm sau|ngày mai|sáng mai|hôm tới|chuyển cảnh|hồi tưởng)\b")


def split_background(prefix):
    """Only read a future plan as setup before a return to the present."""
    context, actions = [], []
    lines = [normalized(s).removesuffix(".") for s in prefix]
    start = next((i for i, line in enumerate(lines) if PRESENT.match(line)), None)
    bounded = start is not None and not any(SHIFT.search(s) for s in lines[start:])
    for i, line in enumerate(lines):
        if CONTEXT.match(line):
            context.append(line)
            continue
        if bounded and i == start:
            when, line = PRESENT.fullmatch(line).groups()
            context.append(when)
        profile = PROFILE.fullmatch(line)
        action = line
        if profile and profile["action"]:
            action = profile["who"] + " " + profile["action"]
        plan = PLAN.fullmatch(action)
        if not (profile or plan):
            actions.append(line)
            continue
        # Do not consume an instruction, a scene heading or a quoted assertion as a name.
        who = (profile or plan)["who"]
        original = prefix[i].split(", ", 1)[-1] if bounded and i == start else prefix[i]
        name = original.split()[:len(who.split())]
        if not all(word.istitle() for word in name) or who.split()[0] in {"cảnh", "phải", "cho", "thấy"}:
            actions.append(line)
            continue
        if plan and bounded and i < start and not actions:
            context.append(line)
        elif profile:
            context.append(f'{who} {profile["age"]} tuổi')
            if profile["action"]:
                actions.append(action)
        else:
            actions.append(line)
    return context, actions


def performed_clause(actual, context):
    """Remove only an introductory fact also present in the author's context."""
    present = PRESENT.fullmatch(actual)
    if present and present[1] in context:
        actual = present[2]
    profile = PROFILE.fullmatch(actual)
    if profile and profile["action"]:
        for fact in context:
            given = PROFILE.fullmatch(fact)
            if given and given["who"] == profile["who"] and given["age"] == profile["age"]:
                return profile["who"] + " " + profile["action"]
    return actual


def changed_plan(who, lines):
    subject = rf"(?:^|[,;:] ){re.escape(who)} "
    now = r"(?:tối nay|đêm nay|hôm nay|bây giờ|lúc này)"
    # Not having moved yet is compatible with a plan for tomorrow.
    changed = re.compile(
        rf"{subject}(?:hủy|bỏ|hoãn|đã) [^.!?;]*?\b{MOVE}\b|"
        rf"{subject}không [^.!?;]*?\b{MOVE}\b(?! (?:vào )?{now}\b)|"
        rf"{subject}(?:sẽ )?{MOVE} (?:ngay |vào )?(?:{now}|hôm qua|tuần sau)\b|"
        rf"{subject}{MOVE}(?:[.!]|$)"
    )
    return any(changed.search(line) for line in lines)


def conflicts(context, sources, scenes):
    """Check named facts even in uncited action and transition sentences."""
    if not context:
        return False
    lines = [normalized(text) for _, _, text in sources.values()]
    if any(t in context for t in ("tối nay", "đêm nay")):
        if any(SHIFT.search(normalized(getattr(scene, "time", "") or "")) for scene in scenes):
            return True
        if any(re.match(r"^(?:sáng hôm sau|ngày hôm sau|hôm sau|sáng mai)[,.:]", line) for line in lines):
            return True
    for fact in context:
        profile = PROFILE.fullmatch(fact)
        if profile:
            who = re.escape(profile["who"])
            ages = re.compile(rf"(?:^|[,;:] ){who},? (không phải )?(?:hiện |mới |đã )?(\d+) tuổi\b")
            for line in lines:
                for denied, age in ages.findall(line):
                    same = age == profile["age"]
                    if (denied and same) or (not denied and not same):
                        return True
            if not profile["action"]:
                continue
            fact = profile["who"] + " " + profile["action"]
        plan = PLAN.fullmatch(fact)
        if plan and changed_plan(plan["who"], lines):
            return True
    return False
