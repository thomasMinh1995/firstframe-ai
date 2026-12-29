"""Check a visible pair between two actions and contact sourced to a specific scene."""
import re

from app.application.author_sequence import NON_EVENT, unquoted
from app.application.review_opposition import normalized
from app.application.scene_observations import collect
from app.application.scene_sequence import SequenceDecision
from app.application.screenplay_composition import cast_names, sentences
from app.application.shared_work import GRIP

ONE = r"(?:một|1) (?:(?:chiếc|cái) )?"
EMPTY = r"(?:trống|rỗng|trống không)"
NOTICE = r"(?:nhìn thấy|thấy|nhận ra|nhìn vào|nhìn|quan sát)"
PAIR = re.compile(
    rf"(?:nhấc|nâng|mở) (?P<cover>\w+(?: \w+){{0,2}}?)(?:,| rồi| và) (?:nhìn )?thấy "
    rf"{ONE}(?P<unit>\w+) (?P<content>\w+(?: \w+)?) và {ONE}(?P=unit) {EMPTY}[.]?$"
)


def _visible(window, subject, unit, content):
    vessel = rf"{ONE}{unit} "
    filled = vessel + rf"(?:(?:sứ|nhựa|thủy tinh) )?(?:(?:có|đựng|chứa|đầy) )?{content}\b"
    empty = vessel + EMPTY + r"\b"
    pair = rf"(?:{filled}(?: (?:nóng|ấm|lạnh|lớn|nhỏ|chứa đầy {content})){{0,3}} và {empty}|{empty} và {filled})"
    # An omitted subject is local to the lifting clause. After a sentence
    # boundary the person looking must be identified again.
    lead = rf"(?:^[^.!?;,]{{0,60}}?(?:,| rồi| và) |[.,;] *{subject} )"
    if re.search(lead + NOTICE + " " + pair, window):
        return True
    # An establishing shot can be followed by a look at both objects.
    stock = re.search(rf"\bcó {pair}", window)
    if stock and not NON_EVENT.search(window[:stock.start()].rsplit(".", 1)[-1]):
        return bool(re.search(rf"[.;] *{subject} {NOTICE} (?:cả )?(?:hai|2) (?:chiếc )?{unit}\b",
                              window[stock.end():]))
    return False


def _pair_problem(rules, stops, scene, number):
    from app.application.outline_cuts import solo_cast

    solo = solo_cast(rules)
    if len(solo) != 1:
        return
    actor = solo[0]
    subject = rf"(?:{re.escape(actor)}|cô|anh|cậu|bà|ông)"
    for rule in rules:
        for line in sentences(rule):
            text = normalized(unquoted(line))
            if NON_EVENT.search(text):
                continue
            cue = re.match(rf"^(?:(?:ở|tại|trong) [\w ]+, )?{subject} ", text)
            if not cue or not (pair := PAIR.fullmatch(text, cue.end())):
                continue
            cover, unit, content = pair.groups()
            if not any(re.match(rf"{subject} (?:đặt|hạ|đóng|đậy) {cover}\b", normalized(s)) for s in stops):
                continue
            action = unquoted(normalized(scene.action))
            events = collect(action, number, (actor,), "action", None)
            changes = [b for b in events if b.mode == "performed" and re.match(rf"{cover}\b", b.item)]
            end = next((b.offset for b in changes if b.change in {"placed", "closed"}), len(action))
            start = "opened" if pair[0].startswith("mở ") else "lifted"
            uncertain = False
            for beat in changes:
                if beat.change != start or beat.offset >= end:
                    continue
                hand = rf"(?:bàn )?tay (?:phải |trái )?{re.escape(actor)} chạm (?:vào )?[^.!?,]+ rồi"
                lead = rf"(?:^|[.]) *(?:{subject} đưa tay|{hand}) $"
                if not beat.actors and not re.search(lead, action[:beat.offset]):
                    continue
                window = action[beat.offset:end]
                if _visible(window, subject, unit, content):
                    return
                # Both states may be present in a different construction.
                if (re.search(rf"[.;] *{subject} {NOTICE} (?:hai|2) (?:chiếc )?{unit}\b", window)
                        and re.search(rf"\b{content}\b", window) and re.search(rf"\b{EMPTY}\b", window)):
                    uncertain = True
            return line, uncertain


def _contacts(text, cast):
    """Keep a named grip and its explicit simultaneous work together."""
    for line in sentences(text):
        visible = unquoted(line).rstrip(".")
        if lead := re.match(r"trong (?:khi|lúc) ([^,]+), (.+)", visible, re.I):
            raw = lead.groups()
        else:
            raw = re.split(r" trong (?:khi|lúc) ", visible, flags=re.I)
        parts = [normalized(s) for s in raw]
        # A purpose attached to the partner's work must not erase actual
        # contact. "Minh đưa tay để giữ ..." still does not perform the grip.
        action = " ".join(s.partition(" để ")[0] for s in parts)
        if (len(parts) > 2 or NON_EVENT.search(action) or line.endswith("?")
                or re.search(r"\b(?:có thể|tùy chọn|hoặc|tùy ý|khuyến khích)\b", action)):
            continue
        for i, part in enumerate(parts):
            part = re.sub(r" (?:vẫn|đang) (?=giữ|cầm|nắm|đỡ|ghì)", " ", part)
            grip = GRIP.match(part)
            if not grip or NON_EVENT.search(grip["name"]) or not re.match(r"(?:$| )", part[grip.end():]):
                continue
            name = grip["name"]
            if name not in cast and not all(w.istitle() for w in raw[i][:len(name)].split()):
                continue
            work = parts[1-i] if len(parts) == 2 else ""
            yield (name, grip["part"], work), line


def prerequisites(scene, number, rules, stops, approved):
    from app.application.outline_cuts import NUMBERED_SCENE

    field = "blocks" if approved is not None else "action"

    def missing(line, hint, uncertain=False):
        return SequenceDecision("UNCERTAIN" if uncertain else "FAIL", "missing_action", number, line, "", field,
                                message=f"Cảnh {number}. {hint} ‘{line}’", code="order", detail="missing_action")

    if stops and (problem := _pair_problem(rules, stops, scene, number)):
        line, uncertain = problem
        yield missing(line, "Giữ đúng người nhìn thấy cả hai vật và trạng thái của chúng trước điểm dừng.", uncertain)

    if approved is None and not rules:
        return
    source = approved or scene
    cast = set(map(normalized, cast_names([source], joined=True))) if getattr(source, "characters", "") else set()
    required = {}
    for rule in rules:
        if heading := NUMBERED_SCENE.match(rule):
            required.update(_contacts(rule[heading.end():].lstrip(" ,:"), cast))
    if approved is not None:
        required.update(_contacts(approved.action, cast))
    if not required:
        return
    seen = set(key for key, _ in _contacts(scene.action, cast))
    for (actor, part, work), line in required.items():
        partners = {w for a, p, w in seen if a == actor and p == part}
        if not partners or work and work not in partners:
            yield missing(line, f"Giữ đúng phần việc của {actor} theo nguồn.", any(partners))
