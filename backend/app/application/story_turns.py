"""Assemble the same proposed beats for review, saving and the scene outline."""
import re
from dataclasses import replace

from app.application.outline_cuts import (
    CUT, NUMBERED_SCENE, STOP_BUTTON, action_cuts, author_texts, closing_quotes, cut_instructions, production_text,
)
from app.application.prop_location import persistent_locations
from app.application.review_opposition import contains, normalized
from app.application.screenplay_composition import sentences

GUIDANCE = """
Build one filmable cause and effect chain in the existing fields. Beginning.setup shows
who wants what and the first obstacle. In middle.escalation show a choice in response.
In middle.turning_point give only the visible response to that choice and how it changes
what the two people do together BEFORE the next cut. Silence can be a choice. Show the
recipient's part, not another task by the helper. Do not repeat a locked action or a cue.
For a solo scene show a changed approach. In ending.resolution let that change prepare
the exact last gesture or question. final_image describes what is already visible at
that instant. Never add an answer, a later shot, a new setting, a quarrel, a flashback
or another scene to fill time. For fixed scenes keep each beat in its assigned scene.
If there is too little material for the requested time without expanding the author's
scope, return null for middle.turning_point and keep only the approved events.
"""
PENDING = "Cần tác giả duyệt trước khi lập dàn cảnh"
EXPANSION = re.compile(r"\b(?:cãi nhau|tranh cãi|hồi tưởng|rời (?:khỏi )?nhà|chạy ra ngõ|tuyến phụ)\b", re.I)


def pending_turn(draft):
    if any(PENDING in s.content for s in draft.sections):
        return PENDING + ". Hãy sửa phần thân trong bản đã lưu."


def _forbidden(text, author):
    return any(contains(text, term) for a in author for term in re.findall(
        r"\b(?:không (?:để |cho |thêm )?|cấm |tránh )([^.!?,;]+)", normalized(a)))


def _outside(text, author):
    return (_forbidden(text, author) or NUMBERED_SCENE.search(text) or CUT.search(text)
            or any(not any(contains(a, normalized(event[0])) and not re.search(
                r"\b(?:không|chưa|tránh|cấm)\b", a, re.I) for a in author)
                for event in EXPANSION.finditer(text)))


def _separate_response(turn, base, stops):
    # A second description of the same gesture does not license a second take.
    if any(STOP_BUTTON.search(normalized(s)) for s in stops) and (button := STOP_BUTTON.search(turn)):
        lead = turn[:button.start()].rstrip()
        return re.sub(r" (?:rồi|và)$", ".", lead) if re.search(r" (?:rồi|và)$", lead) else ""
    if re.search(r"\bmột lượt\b", base) and re.match(r"[^.]*\bmột lượt\b", turn):
        _, _, turn = turn.partition(".")
        turn = turn.strip()
    action, link, purpose = turn.rpartition(" để ")
    words = normalized(action).split()
    if link and len(words) >= 5 and contains(base, " ".join(words[-5:])):
        return "để " + purpose
    return turn


def _before_cut(base, beat):
    # The middle can itself be a complete numbered scene, with its own stop.
    boundaries = list(re.finditer(r"\b(?:cảnh(?: \w+)? )?" + CUT.pattern, base, re.I))
    pos = boundaries[-1].start() if boundaries else len(base)
    prior = base[:pos].rstrip()
    if beat.startswith("để ") and prior.endswith("."):
        prior = prior[:-1]
    return " ".join(filter(None, [prior, beat, base[pos:]]))


# Count shared work, not names or generic scene vocabulary.
WORK = re.compile(r"\b(?:tháo|nới|gỡ|chà|khâu|xỏ|đặt|buộc|kéo|mở|đóng|trượt)\b")


def _repeat_work(line, base):
    def actions(text):
        body = re.sub(r"\b(?:xong|chiếc|cái|một) ", "", normalized(text))
        return [(m[0], body[m.end():].strip().split(" ")[0].rstrip(".,!?")) for m in WORK.finditer(body)]

    parts, prior = actions(line), actions(base)
    verbs = [verb for verb, _ in prior]
    # Require an object or complement in common too. The same verbs may act on different props.
    return any(a in verbs and b in verbs[verbs.index(a) + 1:] and ((a, x) in prior or (b, y) in prior)
               for (a, x), (b, y) in zip(parts, parts[1:]))


def _closed_ending(ending, quote, author, completed=""):
    resolution, image = ending.resolution, ending.final_image or ""
    if quote in resolution:
        # Only a simultaneous, already visible state can precede a reserved line.
        cue = resolution
        before = image if image and quote not in image and not _outside(image, author) and (
            any(contains(a, normalized(image)) for a in author)
            or re.search(r"\b(?:vẫn|nằm yên|đứng yên)\b", image, re.I)
            and not re.search(r"\b(?:sau|rồi|trả lời|đáp|gật|lắc)\b", image, re.I)) else ""
    elif quote in image:
        before, cue = ("" if _repeat_work(resolution, completed) else resolution), image
    else:
        # Use the author's cue rather than any unrelated ending supplied by the planner.
        cue = next((s for a in author for s in re.split(r"(?<=[.!?])\s+", a) if quote in s), quote)
        before = ""
    prefix = cue.split(quote, 1)[0].rstrip('“"')
    for text in author:
        if quote not in text:
            continue
        source = re.split(r"(?<=[.!?])\s+", text.split(quote, 1)[0])[-1].rstrip('“"')
        if re.search(r"\b(?:hỏi|nói)\b", source, re.I) and not re.search(r"\bdo .+ nói nguyên văn", source, re.I):
            # Prefer the author's cue. Expand a family title only when the brief names that person.
            role = re.search(r"\b(cha|ba|bố|mẹ|bà|ông) (?:hỏi|nói)\b", source, re.I)
            if role:
                title = "bà" if role[1].lower() in {"mẹ", "bà"} else "ông"
                names = {m[0] for a in author for m in re.finditer(rf"\b{title} (\w+)", a) if m[1][0].isupper()}
                if len(names) == 1:
                    name = names.pop()
                    if speaker := re.search(rf"\b{re.escape(name)}\b", prefix, re.I):
                        states = sentences(prefix[:speaker.start()].rstrip(" ,"))
                        state = states[-1].rstrip(".") if states else ""
                        if (re.search(r"\b(?:nằm|vẫn|đứng yên)\b", state)
                                and not _outside(state, author)):
                            before = (before + " " + state + ".").strip()
                    source = name[0].upper() + name[1:] + source[role.end(1):]
            prefix = source
            break
    if (_outside(before, author) or re.search(r"\b(?:gật|lắc|đáp|trả lời|sau câu hỏi)\b", before, re.I)
            or normalized(before) in normalized(prefix)):
        before = ""
    if any(loc.assess(before) is False for loc in persistent_locations(author)):
        before = ""
    return " ".join(filter(None, (before, prefix + f"“{quote}”")))



def story_sections(sections, plan, context, fixed, duration):
    contents = {s.title: s.content for s in sections}
    contents.update(fixed)
    contents["Production Notes"] = production_text(contents["Production Notes"], context, "Vietnamese")
    if fixed or duration:
        author = list(author_texts(context))
        for location in persistent_locations(author):
            contents["Beginning"] = location.establish(contents["Beginning"])
        questions = closing_quotes(context)
        stops = action_cuts(cut_instructions(context), include_hands=True)
        turn = (plan.middle.turning_point or "").strip()
        base = fixed.get("Middle", plan.middle.escalation)
        outside = not fixed and _outside(base, author)
        if outside:
            base = ""
        reserved = [*questions, *(x for group in stops.values() for x in group)]
        if fixed:
            turn = _separate_response(turn, base, reserved)
        mixed = "Beginning" in fixed and "Ending" not in fixed and bool(questions)
        duplicate = False
        if mixed and turn:
            fresh = [line for line in sentences(turn) if not _repeat_work(line, base)]
            if fresh:
                turn = " ".join(fresh)
            else:
                duplicate = True
        duplicate = duplicate or (turn and contains(base, normalized(turn).rstrip(".!?")))
        if (outside or not turn or _outside(turn, author) or any(contains(turn, normalized(x).rstrip(".!?")) for x in reserved)
                or normalized(turn) == normalized(plan.middle.escalation) or len(base) + len(turn) >= 10000):
            proposal = (f"{PENDING}. Giữ mốc đã chọn. Trước mốc đó, nhân vật nhận thấy gì "
                        "và đáp lại bằng hành động hay khoảng lặng nào? "
                        "Hãy thay câu hỏi này bằng lựa chọn của bạn hoặc rút ngắn thời lượng.")
            contents["Middle"] = _before_cut(base, proposal)
        else:
            contents["Middle"] = base if duplicate else _before_cut(base, turn)
        if len(questions) == 1 and "Ending" not in fixed:
            contents["Ending"] = _closed_ending(plan.ending, next(iter(questions)), author, base if mixed else "")
    return tuple(replace(s, content=contents[s.title]) for s in sections)
