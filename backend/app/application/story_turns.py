"""Assemble the same proposed beats for review, saving and the scene outline."""
import re
from dataclasses import replace

from app.application.author_transition import authored_transition, conflicts_with_transition
from app.application.closing_gesture import trim_repeated_pull
from app.application.generated_language import QUOTES
from app.application.outline_cuts import (
    CUT, NUMBERED_SCENE, OBJECT_CLASSIFIER, PLACEMENT, STOP_BUTTON, action_cuts, author_texts,
    closing_quotes, cut_instructions, production_text,
)
from app.application.prop_location import persistent_locations
from app.application.shared_work import completed_setup, concurrent_response, forbidden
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
SHARED_WORK = """
For a shared task, a small change in participation is a turn. In middle.turning_point
give one simple action without a preamble, purpose or outcome. Start with the recipient's
name, then how they steady or adjust part of the object if the brief allows it.
Use the exact name of the part already handled. Give only the action in progress.
Do not infer a new part from the whole object. Before returning the turn, check
the part against the opening and omit the purpose, even if the helper is known.
Leave out any next action, deadline or purpose ("rồi", "trước khi", "để").
Keep this contribution during the work, before placing the finished object down or
before testing the result together. Do not restate the result. A change of attention
can work when touch is not allowed. A quiet scene or an unanswered
question does not require an empty middle. Return null only if there is no safe response
within the author's scope and requested time. Never answer the closing question.
"""
PENDING = "Cần tác giả duyệt trước khi lập dàn cảnh"
EXPANSION = re.compile(r"\b(?:cãi nhau|tranh cãi|hồi tưởng|rời (?:khỏi )?nhà|chạy ra ngõ|tuyến phụ)\b", re.I)


def pending_turn(draft):
    if any(PENDING in s.content for s in draft.sections):
        return PENDING + ". Hãy sửa phần thân trong bản đã lưu."


def _signal_before_stop(turn, base, stops, button):
    """Keep the signal, not a second stop, when two named people share one sentence."""
    consent = re.search(r"\bsau khi ((ông|bà)(?: \w+){1,3}) đồng ý\.", base, re.I)
    if not consent:
        return ""
    name, role = map(re.escape, consent.groups())
    gesture = rf"{name} (?:(?:giơ|đưa) (?:bàn )?tay (?:ra dấu|ra hiệu|làm hiệu) dừng|ra (?:dấu|hiệu) dừng bằng tay)"
    pair = re.fullmatch(rf"({gesture})(?:,? (?:rồi |và )?|\. )(\w+(?: \w+){{0,2}}) ", turn[:button.start()], re.I)
    if not pair:
        return ""
    cue = rf"theo (?:đúng )?dấu tay của {role}"
    medium = r"(?:(?:quay|ghi hình|thu|ghi âm|trình ghi âm) )?"
    if not re.fullmatch(rf" {medium}{cue}\.?", turn[button.end():], re.I):
        return ""
    actor = normalized(pair[2])
    for stop in stops:
        locked = STOP_BUTTON.search(normalized(stop))
        if (locked and normalized(stop) in normalized(base)
                and normalized(stop)[:locked.start()].strip() == actor
                and re.search(rf"\b{cue}(?:[.,]| và |$)", stop, re.I)):
            # If the author already supplied the signal, reuse it so the existing duplicate check wins.
            prior = re.search(rf"\b{gesture}\.", base, re.I)
            return prior[0] if prior else pair[1] + "."
    return ""


def _outside(text, author):
    return (forbidden(text, author) or NUMBERED_SCENE.search(text) or CUT.search(text)
            or any(not any(contains(a, normalized(event[0])) and not re.search(
                r"\b(?:không|chưa|tránh|cấm)\b", a, re.I) for a in author)
                for event in EXPANSION.finditer(text)))


def _separate_response(turn, base, stops):
    # Preserve the performer's stop signal when a suggested beat would change its purpose.
    performer = re.search(r"\bsau khi ((ông|bà)(?: \w+){1,3}) đồng ý\.", base, re.I)
    if (performer and re.match(re.escape(performer[1]) + r"\b", turn, re.I)
            and any(normalized(stop) in normalized(base) and STOP_BUTTON.search(normalized(stop))
                    and re.search(rf"theo dấu tay của {performer[2]}(?:[.,]| và |$)", stop, re.I) for stop in stops)
            and not re.search(r"\b(?:bắt nhịp|chạm[^.!?]*(?:màn hình|điện thoại))\b", base, re.I)
            and re.search(r"\b(?:(?:ra (?:dấu|hiệu)|làm hiệu)\b[^.!?]*\b(?:bắt nhịp|bắt đầu)"
                          rf"|^{re.escape(performer[1])} chạm (?:vào )?(?:góc |mép )?điện thoại(?=[.]|$)"
                          r"|(?:đưa |giơ )?(?:bàn )?tay chạm\b[^.!?]*\bmàn hình)\b", turn, re.I)):
        name = performer[1]
        return f"{name[0].upper()}{name[1:]} ra hiệu dừng bằng tay."
    # A second description of the same gesture does not license a second take.
    if any(STOP_BUTTON.search(normalized(s)) for s in stops) and (button := STOP_BUTTON.search(turn)):
        if signal := _signal_before_stop(turn, base, stops, button):
            return signal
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
    # A lead-in explicitly tied to the one performance belongs after consent, before that act.
    act = re.search(r"\bsau khi ((ông|bà)(?: \w+){1,3}) đồng ý\. (\2 (\w+) một (?:lần|lượt)\.)$", prior, re.I)
    if act:
        who, _, _, verb = act.groups()
        lead = re.fullmatch(rf"({re.escape(who)} [\w -]+) trước khi (?:cất tiếng )?{verb}\.?", beat, re.I)
        if lead and not re.search(rf"\b(?:{verb}|nói|bảo|nhờ|muốn|không|chưa|sau|rồi|đã)\b", lead[1], re.I):
            return prior[:act.start(3)] + lead[1] + ". " + base[act.start(3):]
    if beat.startswith("để ") and prior.endswith("."):
        prior = prior[:-1]
    return " ".join(filter(None, [prior, beat, base[pos:]]))


# Count shared work, not names or generic scene vocabulary.
WORK = re.compile(r"\b(?:tháo|nới|gỡ|chà|khâu|xỏ|đặt|buộc|kéo|mở|đóng|trượt)\b")


def _after_placement(line, base):
    """Only collapse the seam between the last locked action and the first proposed response."""
    def placement(sentence):
        match = PLACEMENT.search(sentence)
        if (not match or sentence[match.end():].strip(" .!")
                or re.search(r"\b(?:lại|nữa|khác|lần|lượt|thứ hai)\b", sentence, re.I)):
            return None
        subject = sentence[:match.start()].strip()
        parts = subject.split()
        if not parts or not all(word.istitle() for word in parts[1:]):
            return None
        if normalized(parts[0]) in {"bà", "ông", "cô", "chú", "cậu"}:
            names = {m[1] for m in re.finditer(rf"\b{parts[0]} (\w+)", base, re.I) if m[1].istitle()}
            if len(names) > 1:
                return None
            if len(parts) == 1 and names:
                subject += " " + next(iter(names))
        item = OBJECT_CLASSIFIER.sub("", normalized(match[1])).removesuffix(" gọn gàng")
        surface = normalized(match[2]).removeprefix("mặt ")
        return normalized(subject), normalized(match[0].split()[0]), item, surface

    prior = sentences(base)
    if not prior or not (last := placement(prior[-1])):
        return line
    start, _, rest = line.partition(", ")
    step = re.split(r" (?:rồi|sau đó|và) ", start, maxsplit=1)
    next_step = placement(step[0])
    if not next_step or next_step[:3] != last[:3]:
        return line
    if next_step[3] != last[3]:
        recipient = re.fullmatch(re.escape(last[3]) + r" trước mặt (\w+)", next_step[3])
        if not recipient or not contains(base, recipient[1]):
            return line
    if len(step) == 2:
        rest = step[1] + (", " + rest if rest else "")
    if re.fullmatch(r"chuyển từ việc [\w ]+ sang (?:một )?lời [\w ]+[.!]?", rest):
        return ""
    if rest and rest[0].islower():
        if re.match(r"(?:cô|anh|chị|cậu|bà|ông|mẹ|ba|bố|cha|con|hai người)\b", rest):
            return rest[:1].upper() + rest[1:]
        if not re.match(r"(?:mỉm cười|cười|ngẩng|nhìn|thở|ngồi|đứng|đỡ|gật|lắc)\b", rest):
            return line
        actor = step[0][:PLACEMENT.search(step[0]).start()].strip()
        return actor + " " + rest
    return rest


def _repeat_work(line, base):
    def actions(text):
        body = re.sub(r"\b(?:xong|chiếc|cái|một) ", "", normalized(text))
        return [(m[0], body[m.end():].strip().split(" ")[0].rstrip(".,!?")) for m in WORK.finditer(body)]

    parts, prior = actions(line), actions(base)
    verbs = [verb for verb, _ in prior]
    # Require an object or complement in common too. The same verbs may act on different props.
    return any(a in verbs and b in verbs[verbs.index(a) + 1:] and ((a, x) in prior or (b, y) in prior)
               for (a, x), (b, y) in zip(parts, parts[1:]))


JOINT = re.compile(r"^(?:cả )?hai (?:cha con|bố con|mẹ con|người|anh em|chị em|ông cháu|bà cháu)\b")
HOLD = re.compile(
    r"^(?:sau khi được \w+ giúp(?: đỡ)?, )?(\w+(?: \w+){0,2}?) "
    r"(?:phối hợp (?:cùng|với) \w+ )?(?:chủ động |khẽ |nhẹ nhàng |dùng (?:hai )?tay )?"
    r"(?:giữ|ghì|nắm|đỡ|cầm) (.+)$"
)
LATER = re.compile(
    r"\b(?:khác|sau|xong|đã|rồi|lần|lượt|vừa|lại|chưa|không|định|nhưng|trả lời|im lặng|bỏ tay)\b"
)


def _same_joint_result(line, locked):
    def key(text):
        words = re.sub(r"\b(?:cùng|và|chiếc|cái)\b|[,.;!]", " ", normalized(text))
        return re.sub(r" một cách (?:trơn tru|suôn sẻ|nhẹ nhàng)$", "", normalized(words))

    return key(line) == key(locked)


def _support_item(turn, opening):
    hold = HOLD.fullmatch(normalized(turn).rstrip("."))
    if not hold:
        return None
    name, detail = hold.groups()
    if (LATER.search(name) or LATER.search(detail) or re.search(r"[,;]|\b(?:và|lên|xuống|về)\b", detail)
            or not any(re.match(rf"^{re.escape(name)}[ ,]", normalized(s)) for s in sentences(opening))):
        return None
    grip = re.split(r" (?:cho|để|sát|trên|bằng|giúp) ", detail, maxsplit=1)[0]
    return grip.split()[-1]


def _with_support(base, turn, opening, author):
    """Keep a contribution beside the work it enables. An empty result needs author review."""
    lines = sentences(base)
    if not lines or re.search(r'[“”"?!]', turn):
        return None
    if (response := concurrent_response(lines, turn, opening, author)) is not None:
        return response
    last = lines[-1]
    joint = JOINT.search(normalized(last))
    if joint:
        parts = re.split(r"(?:,? rồi |\.\s+)", turn, maxsplit=1)
        if len(parts) == 2 and _repeat_work(parts[1], last):
            if not _same_joint_result(parts[1], last):
                return ""
            lead = parts[0].strip()
            held = _support_item(lead, opening)
            if not held or not contains(opening, held) or _repeat_work(lead, base):
                return ""
            return " ".join([*lines[:-1], lead + ".", last])
    # No temporal inference from a second sentence, a completed task, or a
    # different person's grip. Never pull a response to placement backwards.
    held = _support_item(turn, opening)
    if not held or len(sentences(turn)) != 1 or " để " in normalized(turn):
        return None
    if joint and contains(opening, held):
        return " ".join([*lines[:-1], turn.rstrip(".") + ".", last])
    placed = PLACEMENT.search(last)
    if (placed and len(lines) > 1 and WORK.search(normalized(lines[-2]))
            and not last[placed.end():].strip(" .")
            and not re.search(r"\b(?:đã|xong|không|chưa|định|sẽ|ngừng|dừng)\b", normalized(lines[-2]))):
        item = OBJECT_CLASSIFIER.sub("", normalized(placed[1])).split()[0]
        if held == item:
            lines[-2] = lines[-2].rstrip(".") + " trong lúc " + turn.rstrip(".") + "."
            return " ".join(lines)
    return None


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
            before = trim_repeated_pull(before, prefix, text)
            break
    if (_outside(before, author) or re.search(r"\b(?:gật|lắc|đáp|trả lời|sau câu hỏi)\b", before, re.I)
            or normalized(before) in normalized(prefix)):
        before = ""
    if any(loc.assess(before) is False for loc in persistent_locations(author)):
        before = ""
    return " ".join(filter(None, (before, prefix + f"“{quote}”")))



def _possible_bare_line(turn, quote):
    """Flag a near-copy for review only. Never restore dialogue by similarity."""
    expected = re.findall(r"\w+", normalized(quote))
    # One common word is not evidence of speech in a narrative sentence.
    if len(expected) < 4:
        return False
    for sentence in re.split(r"[.!?;\n]", normalized(turn)):
        words = re.findall(r"\w+", sentence)
        for length in (len(expected), len(expected) - 1, len(expected) + 1):
            if len(words) < length:
                continue
            tail = words[-length:]
            # Skip one inserted, omitted or replaced word at the first difference.
            prefix = next((i for i, (a, b) in enumerate(zip(expected, tail)) if a != b),
                          min(length, len(expected)))
            if expected[prefix + (length <= len(expected)):] == tail[prefix + (length >= len(expected)):]:
                return True
    return False


def _transition_allowed(source, contents, base, author):
    # Validate the replacement as a unit before committing any of its sections.
    if source.beginning != contents["Beginning"] and _outside(source.beginning, author):
        return False
    if source.choice != base and _outside(source.choice, author):
        return False
    return not source.entry or (not _outside(source.entry, author)
                                and len(source.entry) + len(source.cue) < 10000)


def _entry_boundary(base, turn, rules):
    """Detect a proposed crossing, never use it as proof of the placement."""
    separate = turn and normalized(base) != normalized(turn)
    if separate:
        choice, bridge = base, turn
    else:
        prior, stop, bridge = base.rpartition(". ")
        if not stop:
            return base, ""
        choice = prior + "."
    text = normalized(bridge)
    if " cho đến khi vào " not in text or " đặt " not in text:
        return base, ""
    instructions = [normalized(t) for t in rules]
    if (any("chuyển biến từ " in t for t in instructions)
            and any(" trước khi " in t and " đặt " in t for t in instructions)):
        return choice, bridge
    return base, ""


def _entry_gap(base, turn, ending, rules):
    """A complete decision may hide a missing mandatory lead-in to the closing line."""
    instructions = [normalized(t) for t in rules]
    if (not re.search(r"\bquyết định .+ thay vì tiếp tục ", normalized(base))
            or contains(ending, "đặt")
            or not any("chuyển biến từ " in t for t in instructions)
            or not any(" trước khi " in t and " đặt " in t for t in instructions)):
        return None
    first, stop, rest = base.partition(". ")
    if stop and (not turn or normalized(turn) in (normalized(base), normalized(rest))):
        return first + ".", rest
    return base, turn


def story_sections(sections, plan, context, fixed, duration):
    return story_sections_with_reason(sections, plan, context, fixed, duration)[0]


def story_sections_with_reason(sections, plan, context, fixed, duration):
    """Keep the reason at the decision point, separate from the author's text."""
    reason = None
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
        mixed = "Beginning" in fixed and "Ending" not in fixed and bool(questions)
        opening, original_base = contents["Beginning"], base
        entry, cue = "", ""
        comparison_base = plan.middle.escalation
        raw_ending = contents["Ending"]
        if len(questions) == 1 and "Ending" not in fixed:
            contents["Ending"] = _closed_ending(plan.ending, next(iter(questions)), author, base if mixed else "")
        eligible = not fixed and not outside and not stops
        bridge = ""
        if eligible:
            base, bridge = _entry_boundary(base, turn, author[1:])
        gap = (_entry_gap(base, turn, contents["Ending"], author[1:])
               if eligible and not bridge and len(questions) == 1 else None)
        carries_quote = any(contains(turn, normalized(q).rstrip(".!?")) for q in questions)
        if gap:
            choice, outcome = gap
            source = authored_transition(context, opening, choice, contents["Ending"],
                                         raw_ending=raw_ending, outcome=outcome)
            if source and _transition_allowed(source, contents, base, author):
                opening, base, turn, entry, cue = source
                comparison_base = base
            else:
                turn = ""
        elif (eligible and not bridge and turn and len(questions) == 1
              and any("câu thoại duy nhất" in normalized(t) for t in author[1:])
              and (carries_quote or QUOTES.search(turn)
                   or _possible_bare_line(turn, next(iter(questions))))):
            source = authored_transition(context, opening, base, contents["Ending"],
                                         raw_ending=raw_ending, reserved_turn=turn)
            if source and _transition_allowed(source, contents, base, author):
                opening, base, turn, entry, cue = source
            elif not carries_quote:
                # A different line cannot replace the only permitted dialogue.
                turn = ""
        elif eligible and (bridge or not turn or normalized(turn) == normalized(base)):
            if bridge:
                turn = ""  # Require a verified split or leave the choice for author review.
            source = authored_transition(context, opening, base, contents["Ending"], raw_ending=raw_ending, bridge=bridge)
            if source and _transition_allowed(source, contents, base, author):
                opening, base, turn, entry, cue = source
                # The original escalation may now be the verified turn after a different choice.
                comparison_base = base
        if fixed:
            turn = _separate_response(turn, base, reserved)
        duplicate = bool(fixed and turn) and completed_setup(turn, base, fixed.get("Beginning", ""), author)
        supported = None
        if mixed and turn:
            if duration and len(base) + len(turn) + 12 <= 10000:
                supported = _with_support(base, turn, fixed["Beginning"], author)
                if supported and forbidden(supported, author, present=base):
                    supported = ""
            lines = sentences(turn)
            lines[0] = _after_placement(lines[0], base)
            fresh = [line for line in lines if line and not _repeat_work(line, base)]
            if fresh:
                turn = " ".join(fresh)
            else:
                duplicate = True
        duplicate = duplicate or (turn and contains(base, normalized(turn).rstrip(".!?")))
        if outside:
            reason = "outside_source"
        elif not turn:
            reason = "unverified" if (plan.middle.turning_point or "").strip() else "missing"
        elif supported == "":
            reason = "unverified"
        elif _outside(turn, author):
            reason = "outside_source"
        elif any(contains(turn, normalized(x).rstrip(".!?")) for x in questions):
            reason = "closing_quote"
        elif any(contains(turn, normalized(x).rstrip(".!?")) for group in stops.values() for x in group):
            reason = "reserved_cut"
        elif normalized(turn) == normalized(comparison_base):
            reason = "repeated"
        elif len(base) + len(turn) >= 10000:
            reason = "too_long"
        elif not fixed and conflicts_with_transition(author, turn):
            reason = "unverified"
        if reason:
            proposal = (f"{PENDING}. Giữ mốc đã chọn. Trước mốc đó, nhân vật nhận thấy gì "
                        "và đáp lại bằng hành động hay khoảng lặng nào? "
                        "Hãy thay câu hỏi này bằng lựa chọn của bạn hoặc rút ngắn thời lượng.")
            contents["Middle"] = _before_cut(original_base, proposal)
        else:
            contents["Beginning"] = opening
            contents["Middle"] = supported or (base if duplicate else _before_cut(base, turn))
            if entry:
                contents["Ending"] = entry + " " + cue
    return tuple(replace(s, content=contents[s.title]) for s in sections), reason
