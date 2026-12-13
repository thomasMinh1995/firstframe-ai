"""Check explicit Vietnamese dependencies, without inferring events from goals or dialogue."""

import re

from app.application.review_opposition import contains, normalized
from app.application.scene_count import WORDS
from app.application.screenplay_composition import cast_names, sentences
from app.application.short_film_beats import _family_roles


MOVE = r"(?:di chuyển|dịch chuyển|chuyển|dời|dịch|xê|đẩy|kéo|đưa)"
OBJECT = r"(?:(?:chiếc|cái|cuốn|quyển|tấm|một) )*"
ACTOR = r"([\w]+(?: [\w]+){0,3}?)"
PAIR = re.compile(
    rf"^{ACTOR} (chuyển|di chuyển|dời|dịch|kéo|đẩy|đặt|mở|đóng) {OBJECT}(\w+)\b"
    rf"[^.!?;]*? rồi (kéo|đẩy|đặt|mở|đóng|chuyển|dời) {OBJECT}(\w+)\b"
)
STOP = re.compile(rf"(?:kết|cắt|dừng) (?:ngay )?khi {ACTOR} dừng {MOVE} {OBJECT}(\w+)\b")
AFTER = re.compile(r"^chỉ ([\w ]+?) sau khi ([\w ]+)")
PENDING = re.compile(r"\b(?:chưa|không|sắp|sẽ|định|chuẩn bị|muốn|nói|hỏi|chờ|dừng|để)\b")
ADVERB = r"(?:(?:chậm rãi|nhẹ nhàng|bắt đầu|vừa|liền|đã|lại|thử|dùng (?:hai )?tay|nhẹ|mạnh) )*"

# A request in the opening and the following scene's explicit consent belong to different beats.
ASK = re.compile(r"^([\w ]+?)(?:, \d+ tuổi,)? (?:nhờ|đề nghị|xin(?: phép)?) (ba|bố|mẹ|cha) cho (\w+)\b")
RECORD = (r"(?:bắt đầu (?:thu|ghi)(?: âm)?|(?:bấm|nhấn|ấn|chạm)(?: tay)?(?: vào)? "
          r"nút (?:ghi âm|thu âm|ghi|thu))")
DIRECTIONS = {"sáng": r"(?:sáng|có nắng|có ánh sáng|đầy nắng|nhiều nắng|được chiếu sáng)", "trái": "trái", "phải": "phải"}


def opening_request(idea, requirements):
    if ("1" not in requirements or not any("sau khi" in normalized(s) and "đồng ý" in normalized(s)
                                           for s in requirements.get("2", []))):
        return None
    asks = [s for s in sentences(idea) if (ask := ASK.match(normalized(s))) and not PENDING.search(ask[1])]
    if len(asks) == 1 and not any(re.search(r"\b(?:nhờ|đề nghị|xin phép)\b", normalized(s))
                                  for group in requirements.values() for s in group):
        return asks[0]


def direction_problem(rule, action, offset):
    requested = re.search(r"\bvề phía (sáng|trái|phải)\b", rule)
    if requested:
        segment = re.split(r"[,;]|\b(?:rồi|và|sau đó|để)\b", normalized(action)[offset:], maxsplit=1)[0]
        direction = DIRECTIONS[requested[1]]
        return not re.search(rf"\b(?:về|sang|tới|đến|ra) (?:(?:phía|bên|chỗ|vùng) )*{direction}\b", segment)
    return False


def pull_count(actions, actor):
    count = 0
    for action in actions:
        for person in {actor, "anh", "cậu", "cô"}:
            for _, pos in events(action, r"(?<!khóa )(?:kéo|giật)", person):
                tail = re.split(r"[,;]|\b(?:rồi|và|sau đó)\b", normalized(action)[pos:], maxsplit=1)[0]
                repeated = re.search(r"\b(\d+|hai|ba|bốn|năm|sáu) lần\b", tail)
                times = repeated[1] if repeated else "1"
                if times.isdecimal() and len(times) > 4:
                    return None
                count += int(times) if times.isdecimal() else WORDS[times]
    return count


def events(text, pattern, actor=None):
    """Offsets preserve order even when both actions occur in one sentence."""
    for index, sentence in enumerate(sentences(text)):
        line = re.sub(r'“[^”]*”|"[^"]*"', "", normalized(sentence))
        for match in re.finditer(rf"\b{pattern}\b", line):
            prefix = line[:match.start()]
            clause = re.split(r"\b(?:rồi|sau đó)\b|[,;]", prefix)[-1]
            if PENDING.search(clause):
                continue
            if actor:
                explicit = rf"{re.escape(actor)} {ADVERB}"
                inherited = rf"{explicit}.*\b(?:rồi|và) {ADVERB}"
                if not re.fullmatch(rf"(?:{explicit}|{inherited})", prefix):
                    continue
            yield index, match.start()


def movement(verb, noun):
    action = MOVE if verb in ("chuyển", "di chuyển", "dời", "dịch") else verb
    if action == MOVE:
        action = rf"(?:{MOVE}|nhấc(?= {OBJECT}{noun}(?: \w+){{0,2}} (?:ra )?khỏi\b))"
    direct = rf"{action} {OBJECT}{noun}"
    if verb not in ("chuyển", "di chuyển", "dời", "dịch", "kéo", "đẩy"):
        return direct
    # The grip alone does not move anything. An omitted object after the verb
    # is only clear immediately before a direction, with the same explicit actor.
    grip = rf"(?:cầm|nắm) (?:(?:quai|mép|chân|đáy|cạnh) )?{OBJECT}{noun}"
    direction = r"(?= (?:ra|khỏi|về|tới|sang|qua|lên|xuống|đến)\b)"
    return rf"(?:{direct}|{grip} {ADVERB}{action}(?: {OBJECT}{noun}|{direction}))"


OBSTRUCTION = r"(?:chắn|chặn|che|vướng|cản|phủ|đổ bóng)"


def initial_movement(scene, lines, actor, noun):
    move = movement("dịch", noun)
    title, _, name = actor.partition(" ")
    cast = [normalized(x) for x in cast_names([scene])]
    abbreviated = (title in {"ông", "bà"} and name and actor in cast
                   and sum(person.split()[0] == title for person in cast if person) == 1)
    for i, line in enumerate(lines):
        subject = actor
        if (abbreviated and i and normalized(lines[i - 1]).startswith(actor + " ")
                and normalized(line).startswith(title + " ")):
            subject = title
        found = next(events(line, move, actor), None)
        if not found and subject != actor:
            found = next(events(line, move, subject), None)
        if found:
            return i, found[1]


def wrong_origin(rule, line, position):
    # If the named starting place is repeated, it cannot become the destination.
    origin = re.search(r"\bkhỏi (.+?) rồi ", rule)
    if not origin:
        return False
    action = re.split(r"[,;]|\b(?:rồi|và|sau đó|để)\b", normalized(line)[position:], maxsplit=1)[0]
    if not contains(action, origin[1]):
        return False
    return not re.search(rf"\b(?:khỏi|từ|rời|ra xa) {re.escape(origin[1])}\b", action)


def solo_to_joint(idea, actor, first, second):
    """Carry over adjacent author sentences only when both people and the shared prop match."""
    name = normalized(actor)
    if not re.fullmatch(r"\w+(?: \w+){0,2}", name) or contains(name, "và"):
        return
    solo = re.escape(name)
    approach = re.compile(
        rf"^{ACTOR}(?:, (?:mẹ|ba|bố|cha|con) {solo},)? "
        rf"(?:nhìn )?thấy (?:{solo}|con) (?:đang|vẫn|còn) (?:giữ|đỡ|nâng) {OBJECT}(\w+) "
        r"(?:và|rồi|liền) (?:bước |đi )?(?:đến|tới|sang|lại gần) (?:giúp|đỡ)\.$"
    )
    lines = sentences(idea)
    found = [(i, m) for i, line in enumerate(lines) if (m := approach.fullmatch(normalized(line)))]
    if len(found) != 1 or not found[0][0]:
        return
    index, match = found[0]
    other, prop = match.groups()
    held = rf"\b(?:vẫn|còn|đang) (?:giữ|đỡ|nâng) {OBJECT}{re.escape(prop)}\b"
    if (contains(other, name) or PENDING.search(other) or not contains(" ".join(second), other)
            or not any(re.search(held, normalized(rule)) and not re.search(
                r"\b(?:chưa|không|buông|thả|rời)\b", normalized(rule)) for rule in first)):
        return
    obstacle = lines[index - 1]
    failed = rf"^{OBJECT}{re.escape(prop)} {OBSTRUCTION} [\w ]{{1,48}} khi (?:{solo}|cô|anh) {MOVE} một mình\.$"
    if re.fullmatch(failed, normalized(obstacle)) and not PENDING.search(normalized(obstacle)):
        return obstacle, lines[index]


def attempted_movement(idea, rule):
    """Only infer ordering from adjacent authored sentences about a named person's attempt."""
    lines = sentences(idea)
    actor, noun = rule.groups()
    for start, obstacle in zip(lines, lines[1:]):
        attempted = rf"{re.escape(actor)} (?:thử {movement('dịch', noun)}|mang {OBJECT}{noun} [^.!?]{{0,35}}thử tìm)\b"
        if re.match(attempted, normalized(start)) and next(events(obstacle, OBSTRUCTION), None):
            return start + " " + obstacle


NOTICE = re.compile(
    rf"^{ACTOR} (?:thấy|nhìn thấy|để ý|nhận ra) {ACTOR} (?:vẫn|còn|đang) "
    r"giữ (?:ngón |bàn )?tay (?:ở|trên) (\w+)(?: đang \w+)?\.?$"
)
SCENE_PREFIX = re.compile(r"^(?:(?:ở|trong|sang) )?cảnh \w+[:,]? ")
FATHER_TERMS = {"ba", "bố", "cha"}
OBSERVE = r"(?:nhìn|thấy|để ý|nhận ra|liếc|dõi|ngó|hướng mắt)"


def author_observation(idea, first, second, texts):
    """Keep a visible reason immediately preceding the same ordered pair in the brief."""
    pairs = [p.groups() for s in second if (p := PAIR.match(SCENE_PREFIX.sub("", normalized(s))))]
    if len(pairs) != 1:
        return
    actor = pairs[0][0]
    found = []
    for line in sentences(idea):
        lead, _, rest = line.partition(",")
        notice = NOTICE.fullmatch(normalized(lead))
        if not notice or notice[1] != actor or PENDING.search(notice[2]):
            continue
        match = PAIR.match(actor + " " + normalized(rest))
        if not match or match.groups() != pairs[0] or PENDING.search(match[0]):
            continue
        # Check the hand and the named object against the state at the preceding cut.
        for rule in map(normalized, first):
            end = STOP.search(rule)
            if not end or end[1] == actor:
                continue
            _, addresses = _family_roles([actor, end[1]], texts, {}, {})
            role = addresses.get(actor)
            if notice[2] not in (end[1], role) and not {notice[2], role} <= FATHER_TERMS:
                continue
            state = rule[end.end():].split(".")[0]
            if contains(state, notice[3]) and re.search(r"\bgiữ (?:bàn |ngón )?tay\b", state) and not PENDING.search(state):
                found.append(lead.strip() + ".")
                break
    if len(found) == 1 and not any(contains(line, normalized(found[0]).rstrip(".")) for line in second):
        return found[0]


def shared_cast(scene, notice, previous):
    held = {end[1] for rule in previous if (end := STOP.search(normalized(rule)))}
    cast = {normalized(name) for name in cast_names([scene])}
    return len(held) == 1 and held <= cast and notice[1] in cast


def noticed_before(lines, notice, move, previous, scene):
    if not shared_cast(scene, notice, previous):
        return False
    who, whom, obj = notice.groups()
    names = {whom, *(match[1] for s in previous if (match := STOP.search(normalized(s))))}
    if whom in FATHER_TERMS:
        names.update(FATHER_TERMS)
    observe = rf"^{re.escape(who)} {ADVERB}{OBSERVE}\b"
    for i, line in enumerate(lines[:move[0] + 1]):
        text = normalized(line)
        if i == move[0]:
            text = text[:move[1]]
        if not re.match(observe, text):
            continue
        if re.search(r"\b(?:buông|thả|rời|không|chưa|nhờ|bảo|nhưng|tay mình|tay " + re.escape(who) + r")\b", text):
            continue
        if (contains(text, obj) or contains(text, "tay")) and any(contains(text, person) for person in names):
            return True
    return False


def restore_observation(scene, requirements, previous):
    """Only complete a freshly generated outline starting directly on the confirmed movement."""
    lead, *rest = requirements
    notice = NOTICE.fullmatch(normalized(lead))
    if not notice or not shared_cast(scene, notice, previous):
        return
    pairs = [p for s in rest if (p := PAIR.match(SCENE_PREFIX.sub("", normalized(s))))]
    if len(pairs) != 1 or pairs[0][1] != notice[1] or re.search(rf"\b{OBSERVE}\b", normalized(scene.action)):
        return
    actor, verb, obj, _, _ = pairs[0].groups()
    if (len(lead) + 1 + len(scene.action) <= 10000
            and re.match(rf"{re.escape(actor)} {ADVERB}{movement(verb, obj)}\b", normalized(scene.action))):
        scene.action = lead + " " + scene.action


def dependency_problem(scenes, requirements, target=None, transitions=None):
    for number, scene in enumerate(scenes, 1):
        lines = sentences(scene.action)
        for requirement in requirements.get(str(number), []):
            rule = normalized(requirement)
            body = SCENE_PREFIX.sub("", rule)

            def finding(reason, at=None, position=-1, transition=None):
                at = at or number
                evidence = sentences(scenes[at - 1].action)
                quote = transition or (evidence[position] if evidence else "")
                field = "nhịp nối" if transition else f"câu {position + 1 if position >= 0 else len(evidence)}"
                return f"Cảnh {at}, {field} ‘{quote}’. {reason} Yêu cầu cảnh {number} ‘{requirement}’."

            if number == 1 and target in (None, number) and (ask := ASK.match(rule)):
                actor, recipient, verb = ask.groups()
                task = r"(?:thu|ghi)(?: âm)?" if verb == "thu" else verb
                request = rf"(?:nhờ|đề nghị|xin(?: phép)?|hỏi) {recipient} (?:cho (?:phép )?)?(?:con )?{task}"
                if next(events(scene.action, request, actor), None) is None:
                    return finding(f"Thiếu lời đề nghị của {actor} với {recipient} trước khi chờ đồng ý.")
            pair = PAIR.match(body)
            if pair:
                actor, first, obj, second, other = pair.groups()
                patterns = movement(first, obj), movement(second, other)
                if patterns[0] == patterns[1] or PENDING.search(actor):
                    continue
                for earlier, previous in enumerate(scenes[:number - 1], 1):
                    if target not in (None, earlier, number):
                        continue
                    link = transitions.get(previous.id, "") if transitions else ""
                    for pattern in patterns:
                        early = next(events(previous.action, pattern, actor), None)
                        if early:
                            return finding("Hành động diễn ra sớm.", earlier, early[0])
                        if next(events(link, pattern, actor), None):
                            return finding("Nhịp nối thực hiện sớm hành động.", earlier, transition=link)
                if target in (None, number):
                    a, b = [list(events(scene.action, p, actor)) for p in patterns]
                    if not a or not b:
                        return finding(f"Thiếu hành động của {actor}: {first + ' ' + obj if not a else second + ' ' + other}.")
                    for lead in requirements[str(number)]:
                        if ((notice := NOTICE.fullmatch(normalized(lead))) and notice[1] == actor
                                and not noticed_before(lines, notice, a[0], requirements.get(str(number - 1), []), scene)):
                            return finding(f"Thiếu nhịp nhận ra trước hành động. Yêu cầu ‘{lead}’.", number, a[0][0])
                    if a[0] >= b[0]:
                        return finding("Sai thứ tự hành động.", number, b[0][0])
                    if wrong_origin(pair[0], lines[a[0][0]], a[0][1]):
                        return finding("Kiểm tra nơi xuất phát của " + obj + ".", number, a[0][0])
                    if direction_problem(body[pair.start(4):].split(".")[0], lines[b[0][0]], b[0][1]):
                        return finding("Kiểm tra hướng chuyển động của " + other + ".", number, b[0][0])
                    if len(a) > 1 or len(b) > 1:
                        return finding("Hành động lặp.", number, (a[1:] or b[1:])[0][0])

            if after := AFTER.match(body):
                action, prerequisite = after.groups()
                actor = None
                if prerequisite.endswith(" đồng ý"):
                    actor = prerequisite.removesuffix(" đồng ý")
                    prerequisite = "(?:đồng ý|gật đầu)"
                once = action.endswith(" một lần")
                action = action.removesuffix(" một lần")
                pattern = RECORD if action in {"bắt đầu thu", "bắt đầu ghi", "bắt đầu ghi âm"} else action
                for earlier, previous in enumerate(scenes[:number - 1], 1):
                    if target not in (None, earlier, number):
                        continue
                    early = next(events(previous.action, pattern), None)
                    if early:
                        return finding("Hành động diễn ra trước cảnh đã chỉ định.", earlier, early[0])
                    link = transitions.get(previous.id, "") if transitions else ""
                    if next(events(link, pattern), None):
                        return finding("Nhịp nối thực hiện sớm hành động.", earlier, transition=link)
                if target not in (None, number):
                    continue
                starts = list(events(scene.action, pattern))
                if once and len(starts) > 1:
                    return finding("Hành động lặp.", number, starts[1][0])
                start = starts[0] if starts else None
                ready = next(events(scene.action, prerequisite, actor), None)
                if not start:
                    return finding(f"Thiếu hành động ‘{action}’.")
                if not ready or ready >= start:
                    return finding("Chưa có tiền đề trước hành động.", number, start[0])
            if target in (None, number) and (stop := STOP.search(rule)):
                actor, noun = stop.groups()
                setup = " ".join(lines[:-1])
                moved = initial_movement(scene, lines[:-1], actor, noun)
                if moved is None:
                    return finding(f"Thiếu chuyển động của {noun} trước khi dừng.")
                if any(attempted_movement(s, stop) for s in requirements[str(number)]):
                    blocked = next(events(setup, OBSTRUCTION), None)
                    if not blocked or blocked <= moved:
                        return finding("Thể hiện lần thử trước khi cho thấy trở ngại làm nhân vật dừng.")
    return None
