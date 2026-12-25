"""Check explicit Vietnamese dependencies, without inferring events from goals or dialogue."""

import re

from app.application.review_opposition import contains, normalized
from app.application import author_sequence
from app.application.scene_count import WORDS
from app.application.screenplay_composition import cast_names, sentences
from app.application.short_film_beats import _family_roles, direct_permission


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
HAND_USE = r"dùng (?:hai tay|tay(?: kia| còn lại| trái| phải)?|(?:đầu |hai )?ngón tay(?: cái| trỏ)?)"
ADVERB = rf"(?:(?:chậm rãi|nhẹ nhàng|khẽ|bắt đầu|vừa|liền|đã|lại|thử|{HAND_USE}|nhẹ|mạnh) )*"

# A request in the opening and the following scene's explicit consent belong to different beats.
ASK = re.compile(r"^([\w ]+?)(?:, \d+ tuổi,)? (?:nhờ|đề nghị|xin(?: phép)?) (ba|bố|mẹ|cha) cho (\w+)\b")
RECORD = (r"(?:bắt đầu (?:thu|ghi)(?: âm)?|(?:bấm|nhấn|ấn|chạm)"
          r"(?: tay| ngón tay(?: trỏ| cái)?)?(?: vào| lên)? "
          r"nút (?:ghi âm|thu âm|ghi|thu))")
DIRECTIONS = {"sáng": r"(?:sáng|có nắng|(?:có )?ánh (?:sáng|nắng)|đầy nắng|nhiều nắng|được chiếu sáng)", "trái": "trái", "phải": "phải"}


def opening_request(idea, requirements):
    if ("1" not in requirements or not any("sau khi" in normalized(s) and "đồng ý" in normalized(s)
                                           for s in requirements.get("2", []))):
        return None
    asks = [s for s in sentences(idea) if (ask := ASK.match(normalized(s))) and not PENDING.search(ask[1])]
    if len(asks) == 1 and not any(re.search(r"\b(?:nhờ|đề nghị|xin phép)\b", normalized(s))
                                  for group in requirements.values() for s in group):
        return asks[0]


def request_task(ask):
    # A shared verb alone can describe a different job. Bind the start of its named object too.
    verb = ask[3]
    task = r"(?:thu|ghi)(?: âm)?" if verb == "thu" else re.escape(verb)
    source = ask.string[ask.end():].strip().rstrip(".!?")
    subject = re.sub(r"^(?:con |âm |lại |một |1 )*", "", source).split()[:2]
    if not subject:
        return task
    return task + r" (?:lại )?(?:(?:một|1) )?" + re.escape(" ".join(subject))


def asks_first(scene, ask):
    actor, recipient, _ = ask.groups()
    task = request_task(ask)
    cue = r"(?:(?:khẽ )?cất (?:lời|tiếng) )?(?:nhờ|đề nghị|xin(?: phép)?|hỏi)"
    job = rf"(?:cho (?:phép )?)?(?:con )?{task}"
    if next(events(scene.action, rf"{cue} {recipient} {job}", actor), None) is not None:
        return True
    cast = cast_names([scene])
    for line in sentences(scene.action):
        spoken = direct_permission(line, cast)
        if not spoken or normalized(spoken[1].speaker) != actor:
            continue
        request = re.fullmatch(
            rf"{recipient} cho (?:phép )?con {task}\b(.*?) (?:nhé|nha|ạ|được không)[.!?]",
            normalized(spoken[1].text),
        )
        if request and not re.search(r"\b(?:xong|rồi|hôm qua)\b", request[1]):
            return True
    # A pronoun is usable only after the named subject, looking at the one named parent.
    names = {normalized(n) for n in cast_names([scene])}
    title = "bà" if recipient == "mẹ" else "ông"
    other = next((n for n in names if n.startswith(title + " ")), "")
    if not other or names != {actor, other}:
        return False
    indirect = rf"(?:cô|anh|cậu) nhìn {re.escape(other)} (?:và|rồi) {cue} (?:{title}|{recipient}) {job}\b"
    lines = sentences(normalized(scene.action))
    return any(a.startswith(actor + " ") and re.match(indirect, b) for a, b in zip(lines, lines[1:]))


def performed_by(scene, actor, pattern):
    """Require the named subject or a unique title matching that same cast member."""
    names = [normalized(n) for n in cast_names([scene])]
    title = actor.split()[0]
    subjects = [actor]
    if actor in names and title in ("ông", "bà") and sum(n.split()[0] == title for n in names if n) == 1:
        subjects.append(title)
    return sorted({at for name in subjects for at in events(scene.action, pattern, name)})


def recording_cue(body, actor):
    # Only bind a one-time performance explicitly assigned to this person.
    who = rf"(?:{re.escape(actor)}|{re.escape(actor.split()[0])})"
    if rule := re.search(rf"\. {who} ([\w ]+?) (?:một|1) lần\b", body):
        return rf"(?:cất (?:tiếng|giọng) )?{re.escape(rule[1])}"


def recording_problem(scene, actor, body, start, finding):
    if not (pattern := recording_cue(body, actor)):
        return None
    acts = performed_by(scene, actor, pattern)
    if not acts:
        return finding(f"Thiếu phần trình bày của {actor} trong khi thu.")
    if acts[0] <= start:
        return finding("Phải bắt đầu thu trước khi phát ra âm thanh.", position=acts[0][0])
    text = normalized(sentences(scene.action)[acts[0][0]])[acts[0][1]:]
    multiple = re.search(r"\b(?:(?:[2-9]|[1-9]\d+|hai|ba|bốn|nhiều) lần|lần nữa|lặp lại)\b", text)
    if len(acts) != 1 or multiple:
        return finding("Lặp phần trình bày trong cùng lượt thu.", position=acts[-1][0])
    if "theo dấu tay" in body:
        gesture = r"(?:(?:giơ|nâng|đưa|nhấc) (?:(?:bàn|dấu) )?tay\b[^.!?]*?(?:ra (?:dấu|hiệu)|làm hiệu)|ra (?:dấu|hiệu) (?:dừng )?bằng tay)"
        signals = performed_by(scene, actor, gesture)
        if not signals or signals[0] <= acts[0]:
            return finding(f"Thể hiện dấu tay của {actor} sau âm thanh, trước khi dừng.")
    return None


def direction_problem(rule, action, offset):
    requested = re.search(r"\bvề phía (sáng|trái|phải)\b", rule)
    if requested:
        segment = re.split(r"[,;]|\b(?:rồi|và|sau đó|để)\b", normalized(action)[offset:], maxsplit=1)[0]
        direction = DIRECTIONS[requested[1]]
        return not re.search(rf"\b(?:về|sang|tới|đến|ra) (?:(?:phía|bên|chỗ|vùng|nơi) )*{direction}\b", segment)
    return False


# A container, lid or hem can be held still without being the thing that is pulled.
WRONG_PULL = re.compile(
    rf"^(?:kéo|giật) (?:(?:khẽ|nhẹ|mạnh|lại|cả|nguyên|một bên) )*{OBJECT}"
    rf"(?:(?:(?:cạnh |mép )?(?:nắp|quai|thân|đáy|vỏ)(?: của)? )?{OBJECT}"
    r"(?:va[ -]?li|túi|ba[ -]?lô|cặp|hộp)|mép vải)\b"
)


def _pull_targets(actions, actor):
    for action in actions:
        line = re.sub(r'“[^”]*”|"[^"]*"', "", normalized(action))
        for person in {actor, "anh", "cậu", "cô"}:
            for _, start in events(line, r"(?<!khóa )(?:kéo|giật)", person):
                yield re.split(r"[,;]|\b(?:rồi|và|sau đó)\b", line[start:], maxsplit=1)[0]


def _requires_slider(actor, texts):
    attempts = rf"\b(?:{re.escape(actor)}|cô|anh|cậu) (?:{HAND_USE} )?(?:kéo|giật) "
    expected = re.compile(
        attempts + r"(?:(?:con trượt|thanh trượt|khóa kéo) (?:hai|2) lần\b|"
        r"(?:hai|2) lần\b[^.!?]{0,30}\b(?:khóa(?: kéo)?|con trượt|thanh trượt) "
        r"(?:(?:vẫn|bị) )*(?:mắc|kẹt|vướng)\b)"
    )
    if not any(expected.search(re.sub(r'“[^”]*”|"[^"]*"', "", normalized(text))) for text in texts):
        return False
    # An explicit instruction to move the container itself takes precedence over inference.
    source = [sentence for text in texts for sentence in sentences(text)]
    return not any(WRONG_PULL.match(t) for t in _pull_targets(source, actor))


SLIDER = r"(?:đầu khóa|con trượt|thanh trượt)"
INDEXED = re.compile(
    rf"\b{SLIDER}(?: khóa)? (?:thứ (nhất|hai|ba|[123])|số ([123])|(khác|còn lại))\b"
)
SHARED_PULL = re.compile(
    r"^(?:hai (?:cha|bố|ba|mẹ) con|cả hai) (?:cùng )?kéo thử[, ]+"
    r"(?:chiếc )?khóa(?: kéo)? trượt qua (?:chỗ|đoạn) (?:mắc|kẹt)[.!]?$"
)
HAND_LOCK = re.compile(
    rf"{ACTOR} (?:chịu )?((?:dừng|ngừng) tay) "
    r"(?:vì|do) (?:khóa(?: kéo)?|con trượt|thanh trượt) (?:bị )?(?:mắc|kẹt|vướng)", re.I
)


def _identified_parts(texts):
    return any(INDEXED.search(normalized(text)) or re.search(rf"\b(?:hai|2) {SLIDER}\b", normalized(text))
               for text in texts)


def _switches_slider(targets, texts):
    if _identified_parts(texts):
        return False
    previous = None
    for i, target in enumerate(targets):
        if match := INDEXED.search(target):
            number = match[1] or match[2]
            key = {"nhất": "1", "hai": "2", "ba": "3"}.get(number, number)
            if match[3] or (i and key != previous):
                return True
            previous = key
    return False


def shared_pull(idea, requirements):
    """Scope a joint trial to its explicitly assigned scene, never to an earlier solo attempt."""
    rules = requirements.get("2", [])
    if not any(re.search(r"\b(?:rồi|và|cùng) kéo thử\b", normalized(rule))
               and not PENDING.search(normalized(rule)) for rule in rules):
        return None
    candidates = [s for s in sentences(idea) if SHARED_PULL.fullmatch(normalized(s))]
    return candidates[0] if len(candidates) == 1 else None


def pushes_instead(actions):
    line = " ".join(actions)
    return (any(events(line, rf"đẩy (?:(?:nhẹ|mạnh|phần) )*{OBJECT}{SLIDER}"))
            and not any(events(line, rf"(?<!khóa )kéo (?:thử|{OBJECT}{SLIDER})")))


def attempt_order(texts, requirements, stops, sections):
    """Only expand a named stop when the approved opening agrees with the instructions."""
    if len(stops) != 1 or not (match := HAND_LOCK.fullmatch(stops[0])):
        return []
    actor, stop = match.groups()
    opening = [s.content for s in sections if s.title == "Beginning"]
    if len(opening) != 1 or not all(_requires_slider(normalized(actor), source) for source in (texts, opening)):
        return []
    if _identified_parts([*texts, *opening]):
        return []
    event = re.compile(
        rf"^(?:{re.escape(normalized(actor))}|cô|anh|cậu) kéo (?:hai|2) lần(?:,| nhưng) "
        r"(khóa(?: kéo)? (?:bị )?(?:mắc|kẹt|vướng) (?:vào|ở) (?:mép )?vải)\b"
    )
    matches = [[m[1] for line in sentences(text) if (m := event.match(normalized(line)))]
               for text in (texts[0], opening[0])]
    if len(matches[0]) != 1 or matches[0] != matches[1]:
        return []
    order = [dict(scene=1, actor=actor,
                  attempts=[f"{actor} kéo con trượt. {matches[0][0].capitalize()}.",
                            f"{actor} kéo lại cùng con trượt. Khóa vẫn mắc."],
                  last=f"{actor} {stop}.")]
    if joint := shared_pull(texts[0], requirements):
        middle = [s.content for s in sections if s.title == "Middle"]
        if len(middle) == 1 and joint in sentences(middle[0]):
            order.append(dict(scene=2, joint_test=joint))
    return order


def zipper_pull_problem(actions, actor, texts):
    return _requires_slider(actor, texts) and (
        pull_count(actions, actor) != 2 or any(WRONG_PULL.match(t) for t in _pull_targets(actions, actor))
        or _switches_slider(_pull_targets(actions, actor), texts)
    )


def _pulled_by_handle(actions, actor):
    """An indirect grip is evidence only while both pulls refer to the same slider."""
    if len(actions) < 3:
        return False
    lines = [normalized(line).rstrip(".") for line in actions[-4:]]
    handle = r"(?:cần|tay) kéo"
    slider = r"(?:con trượt|thanh trượt|đầu khóa)(?: khóa)?"
    # A separate observation of the jam may sit between attempts. No other
    # intervening sentence can carry the first grip across to the second.
    first_index = -3
    if len(lines) == 4 and re.fullmatch(
            rf"{slider} (?:khựng lại|kẹt|mắc)(?: ngay)?(?: (?:ở |tại )?đoạn vải(?: gấp khúc)?)?", lines[-3]):
        first_index = -4
    first = re.fullmatch(
        rf"{re.escape(actor)} (?:nắm|cầm) ({handle}) của {slider} (?:và|rồi) "
        r"(?:kéo|giật)(?: mạnh| nhẹ)?(?: lên| xuống)?(?: phía (?:trên|dưới) mép vải)?", lines[first_index])
    if not first:
        return False
    grip = first[1]
    attempt = rf"{re.escape(actor)} (?:{HAND_USE} )?(?:kéo|giật) (?:mạnh |nhẹ )?{grip}"
    return bool(re.fullmatch(attempt + r"(?: (?:lần (?:thứ )?(?:hai|2)|thêm một lần nữa))?", lines[-2])
                and re.fullmatch(rf"{grip} (?:vẫn |bị )?(?:kẹt|mắc|vướng)(?: chặt)?"
                                 r"(?: (?:vào|trong) (?:lớp |mép )?vải(?: dày)?"
                                 r"(?: của (?:mép )?(?:va[ -]?li|túi|ba[ -]?lô))?)?", lines[-1]))


def stopped_slider(actions, actor, texts, part=None):
    """Stronger evidence than the general cut gate, required to align a fresh proposal."""
    if not _requires_slider(actor, texts) or pull_count(actions, actor) != 2:
        return False
    pulls = list(_pull_targets(actions, actor))
    if part is None:
        if _pulled_by_handle(actions, actor):
            return True
        part = next((p for p in ("con trượt", "thanh trượt", "đầu khóa")
                     if any(contains(t, p) for t in pulls)), None)
        if not part:
            return False
    same_part = rf"^(?:kéo|giật) (?:(?:mạnh|nhẹ|lại|khẽ) )*{OBJECT}{re.escape(part)}\b"
    if not pulls or not all(re.match(same_part, target) for target in pulls):
        return False
    # The bind must still be visible after the last attempt. Do not project a
    # previous jam onto an unrelated last beat or a subsequent successful pull.
    line = normalized(actions[-1]).rstrip(".")
    jam = r"(?:(?:vẫn|càng|bị) )*(?:kẹt|mắc|kẹp|vướng|dính)(?: chặt)?"
    cloth = r"(?:mép |lớp |mảnh )?vải"
    slider = rf"(?:{re.escape(part)}|khóa(?: kéo)?)"
    return bool(re.fullmatch(
        rf"(?:{slider} {jam}(?: (?:vào|trong|ở) {cloth})?|"
        rf"{cloth} {jam} (?:vào|trong|ở) (?:rãnh (?:của )?)?{slider})"
        r"(?: và không (?:di chuyển|nhúc nhích))?", line))


def pull_count(actions, actor):
    count = 0
    for tail in _pull_targets(actions, actor):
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
        action = rf"(?:{MOVE}|nhấc(?= {OBJECT}{noun}(?: tính xách tay|(?: \w+){{0,2}}) (?:ra )?khỏi\b))"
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


# Infer a total only when the author explicitly allocates existing containers.
AMOUNT = r"(?:[1-9]\d?|một|hai|ba|bốn|năm|sáu)"
CLASSIFIER = r"(?:(?:chiếc|cái) )?"
INVENTORY = re.compile(rf"\b(?:bằng|với|dùng) ({AMOUNT}) {CLASSIFIER}(\w+) có sẵn\b")
TRANSFER = re.compile(
    rf"\b(?:san|rót|chia|đổ|múc|chuyển)\b[^,.;:!?]{{0,60}}?\btừ (?:một |1 )?"
    rf"{CLASSIFIER}(?P<unit>\w+) (?:\w+ ){{0,3}}(?:sang|vào|ra|qua) "
    rf"(?P<count>{AMOUNT}) {CLASSIFIER}(?P=unit)\b"
)


def extra_container(rule, lines):
    """A pour from one container into N others needs at least N + 1 containers."""
    def amount(word):
        return int(word) if word.isdecimal() else WORDS[word]

    for stock in INVENTORY.finditer(rule):
        if re.search(r"\b(?:không|chưa|đừng|tránh) $", rule[:stock.start()]):
            continue
        total, unit = stock.groups()
        for i, line in enumerate(lines):
            action = normalized(line)
            for motion in TRANSFER.finditer(action):
                if unit != motion["unit"] or PENDING.search(action[:motion.start()]):
                    continue
                if amount(motion["count"]) >= amount(total):
                    return i, f"Chỉ có {total} {unit}. Hãy tính cả {unit} nguồn và giữ đúng số vật có sẵn."
    return None


LISTEN = re.compile(rf"^{ACTOR} (?:đưa|trao) ([^.]+?) cho (?:ba|bố|mẹ|ông|bà)[.] (ông|bà) tự chọn nghe\b")
PLAY = r"(?:(?:bấm|nhấn|ấn|chạm)(?: vào| lên)? (?:nút|biểu tượng) (?:nghe|phát)|bật (?:lại )?đoạn (?:thu|ghi))"
TOUCH = r"chạm(?: ngón tay)? (?:vào|lên) màn hình"


def listening_problem(match, scenes, index, finding, target, transitions):
    scene = scenes[index]
    giver, device, title = match.groups()
    people = [normalized(n) for n in cast_names([scene]) if normalized(n).split()[0] == title]
    actor = people[0] if len(people) == 1 else title
    for j, prior in enumerate(scenes[:index]):
        if target not in (None, j + 1):
            continue
        link = (transitions or {}).get(prior.id, "")
        if next(events(link, PLAY), None):
            return finding("Nhịp nối đã phát trước khi trao thiết bị.", j + 1, transition=link)
        if early := next(events(prior.action, PLAY), None):
            return finding("Chỉ phát sau khi nhận thiết bị ở cảnh sau.", j + 1, early[0])
    if target not in (None, index + 1):
        return
    transfer = next(events(scene.action, rf"(?:đưa|trao) {OBJECT}{re.escape(device)}(?: di động)? cho "
                           rf"(?:{re.escape(actor)}|{title}|{'mẹ' if title == 'bà' else 'ba|bố'})", giver), None)
    played = performed_by(scene, actor, rf"(?:tự )?{PLAY}")
    if not played:
        choice = performed_by(scene, actor, r"(?:tự )?chọn nghe")
        taps = performed_by(scene, actor, TOUCH)
        if choice:
            # An explicit choice may be enacted in the same clause.
            if performed_by(scene, actor, rf"(?:tự )?chọn nghe [^,;]+? bằng cách {TOUCH}"):
                played = [choice[0]]
            else:
                played = [tap for tap in taps if tap > choice[0]]
    if not transfer or not played or played[0] <= transfer or played[0][0] >= len(sentences(scene.action)) - 1:
        return finding(f"Cần trao thiết bị rồi để {actor} tự phát trước âm thanh, không chỉ chuẩn bị.")
    if len(played) != 1 or len(list(events(scene.action, PLAY))) > 1:
        return finding("Chỉ thực hiện thao tác phát một lần.", position=played[-1][0])


def repeated_entry(link, following):
    """Attribute a copied entrance to its transition, leaving the next action intact."""
    if not link or not getattr(following, "characters", "") or not following.action.strip():
        return None
    first = normalized(sentences(following.action)[0]).rstrip(".!?")
    lines = {normalized(line).rstrip(".!?") for line in sentences(link)}
    for actor in cast_names([following]):
        name = re.escape(normalized(actor))
        if first in lines and re.match(rf"^{name} (?:{MOVE}|đặt|nhấc|trao|gỡ|chà|bấm|thả|buông)\b", first):
            return actor
        # Bound the approach to an unnamed destination. Two named destinations
        # or a planned movement are not evidence of the same arrival.
        approach = rf"^{name} (?:bước|đi) (?:tới|đến|lại)(?: gần)?(?=$|[,.!?]| (?:và|rồi|nhìn|quan sát|để)\b)"
        if not re.match(approach, first):
            continue
        if any(re.match(approach, line) for line in lines):
            return actor
    return None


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

            if listen := LISTEN.match(body):
                if issue := listening_problem(listen, scenes, number - 1, finding, target, transitions):
                    return issue
            if target in (None, number) and (extra := extra_container(rule, lines)):
                return finding(extra[1], number, extra[0])
            if number == 1 and target in (None, number) and (ask := ASK.match(rule)):
                if not asks_first(scene, ask):
                    return finding(f"Thiếu lời đề nghị của {ask[1]} với {ask[2]} trước khi chờ đồng ý.")
            pair = PAIR.match(body)
            if pair:
                actor, first, obj, second, other = pair.groups()
                patterns = movement(first, obj), movement(second, other)
                if patterns[0] == patterns[1] or PENDING.search(actor):
                    continue
                for earlier, previous in enumerate(scenes[:number - 1], 1):
                    # Attribute a premature move to the scene that performed it.
                    # A targeted recheck of the later scene must still inspect its own order.
                    if target not in (None, earlier):
                        continue
                    link = transitions.get(previous.id, "") if transitions else ""
                    for pattern in patterns:
                        early = next(events(previous.action, pattern, actor), None)
                        if early or next(events(link, pattern, actor), None):
                            reason = "Hành động diễn ra sớm." if early else "Nhịp nối thực hiện sớm hành động."
                            if later := next(events(scene.action, pattern, actor), None):
                                reason += f" Thao tác lặp ở cảnh {number}, câu {later[0] + 1}. Sửa phần làm sớm."
                            return finding(reason, earlier, early[0] if early else -1, None if early else link)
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
                consent_scene = None
                if actor and pattern == RECORD:
                    consent = rf"{re.escape(actor)} {prerequisite}\b"
                    consent_scene = next((n for n in range(1, number) if any(
                        re.match(consent, SCENE_PREFIX.sub("", normalized(r))) for r in requirements.get(str(n), [])
                    )), None)
                for earlier, previous in enumerate(scenes[:number - 1], 1):
                    # Local preservation checks judge only the offending scene. The assembled
                    # list is checked across every scene before handing it to the writer.
                    if target not in (None, earlier):
                        continue
                    early = next(events(previous.action, pattern), None)
                    if early:
                        return finding("Hành động diễn ra trước cảnh đã chỉ định.", earlier, early[0])
                    link = transitions.get(previous.id, "") if transitions else ""
                    if next(events(link, pattern), None):
                        return finding("Nhịp nối thực hiện sớm hành động.", earlier, transition=link)
                    if actor and pattern == RECORD:
                        # Keep explicit earlier consent in the brief. Otherwise the setup cannot
                        # already perform the permission or sound assigned to this recording.
                        if earlier == consent_scene:
                            if not performed_by(previous, actor, prerequisite):
                                return finding(f"Thiếu sự đồng ý của {actor} trong cảnh đã chỉ định.", earlier)
                        else:
                            if ready := performed_by(previous, actor, prerequisite):
                                return finding("Đồng ý quá sớm. Để lời đáp trong cảnh bắt đầu thu.", earlier, ready[0][0])
                            if next(events(link, prerequisite, actor), None):
                                return finding("Nhịp nối cho đồng ý quá sớm.", earlier, transition=link)
                        if cue := recording_cue(body, actor):
                            if sound := performed_by(previous, actor, cue):
                                return finding("Âm thanh diễn ra trước cảnh bắt đầu thu.", earlier, sound[0][0])
                            if next(events(link, cue, actor), None):
                                return finding("Nhịp nối phát âm thanh quá sớm.", earlier, transition=link)
                if target not in (None, number):
                    continue
                starts = list(events(scene.action, pattern))
                if (once or pattern == RECORD) and len(starts) > 1:
                    return finding("Hành động lặp.", number, starts[1][0])
                start = starts[0] if starts else None
                ready = next(events(scene.action, prerequisite, actor), None)
                if not start:
                    return finding(f"Thiếu hành động ‘{action}’.")
                if actor and pattern == RECORD:
                    ready = next(iter(performed_by(scene, actor, prerequisite)), None)
                if consent_scene is None and (not ready or ready >= start):
                    return finding("Chưa có tiền đề trước hành động.", number, start[0])
                if actor and pattern == RECORD:
                    if issue := recording_problem(scene, actor, body, start, finding):
                        return issue
            if target in (None, number) and (stop := STOP.search(rule)):
                actor, noun = stop.groups()
                setup = " ".join(lines[:-1])
                moved = initial_movement(scene, lines[:-1], actor, noun)
                if moved is None:
                    return finding(f"Thiếu chuyển động của {noun} trước khi dừng.")
                if any(attempted_movement(s, stop) for s in requirements[str(number)]):
                    blocked = next(events(setup, OBSTRUCTION), None)
                    if not blocked:
                        return finding("Thể hiện lần thử trước khi cho thấy trở ngại làm nhân vật dừng.")
                    if blocked <= moved:
                        return finding(f"Cho thấy lần thử ở câu {moved[0] + 1} trước trở ngại này. "
                                       "Giữ nguyên điểm dừng ở cuối.", position=blocked[0])
    return None


def _release_target(scene, actor, recipient, texts):
    # Use a name for a parent only when the author identifies the relation.
    cast = {normalized(name) for name in cast_names([scene], joined=True)}
    target = re.escape(recipient)
    if recipient not in {"mẹ", "ba", "bố", "cha"}:
        return target
    child = re.escape(actor)
    if not cast:
        # An empty cast can still have a single relationship named in the source.
        apposition = re.compile(rf"\b((?:ông|bà) \w+(?: \w+)?), {target} (?:của )?{child}(?=[,.;]|$)")
        cast = {actor} | {name for text in texts for name in apposition.findall(text)}
    if len(cast) != 2 or actor not in cast:
        return target
    other = re.escape((cast - {actor}).pop())
    relation = re.compile(
        rf"\b(?:{child} gọi {other} là {target}|{other},? (?:là )?{target} (?:của )?{child})\b"
    )
    if any(relation.search(text) for text in texts):
        return rf"(?:{target}|{other})"
    return target


ADJACENT = r"(?:(?:xuống|sang) )?(?:(?:bên|sát) )?cạnh"


def repeated_lift(scene, stop):
    """The prop at a solo placement cut cannot leave the same support twice without a reset."""
    names = cast_names([scene])
    if len(names) != 1:
        return False
    actor = normalized(names[0])
    mark = re.match(rf"{re.escape(actor)} (?:đặt|hạ) {OBJECT}([\w ]+?) "
                    rf"{ADJACENT}\b", normalized(stop))
    if not mark:
        return False
    prop = rf"{OBJECT}{re.escape(mark[1])}(?: nhựa| gỗ| kim loại)?"
    grip = rf"cầm(?: lấy)? (?:quai|tay cầm|mép) {prop} (?:rồi|và) "
    verb = r"(?:nhấc|nâng)"
    lift = rf"(?:(?:đưa tay )?{verb} {prop}|{grip}{verb} nó) (?:lên )?khỏi (?:mặt )?"
    surface = r"([\w -]+?)(?=[.,;!]|$| (?:rồi|và) )"
    departures = {}
    lines = sentences(scene.action)
    for i, start in performed_by(scene, actor, lift + surface):
        match = re.match(lift + surface, normalized(lines[i])[start:])
        if not match:
            continue
        origin = match[1]
        if origin in departures:
            back = (rf"(?:đặt|hạ) (?:lại )?{prop} (?:(?:trở )?lại )?(?:(?:lên|xuống)(?: trên)?|trên) "
                    rf"(?:mặt )?{re.escape(origin)}(?=[.,;!]|$| (?:rồi|và) )")
            if not any(departures[origin] < pos < (i, start) for pos in performed_by(scene, actor, back)):
                return True
        departures[origin] = i, start
    return False


def _portion_moves(scene, actor, item, target):
    # Resolve a portion only after this actor divided the named contents between the named containers.
    vessel, _, contents = item.partition(" ")
    if not contents:
        return []
    divide = rf"chia {re.escape(contents)} (?:vào|ra) (?:hai|2) {re.escape(vessel)}(?= có sẵn\b|[.,;!]|$)"
    divided = performed_by(scene, actor, divide)
    if not divided:
        return []
    move = rf"đưa một phần (?:về phía|tới|đến) {target}(?=[.,;!]|$| (?:và|rồi) )"
    moves = performed_by(scene, actor, move)
    # A simultaneous action can have its own named subject after "khi".
    lead = "khi " + actor + " "
    moves.extend((i, start + len(lead)) for i, start in events(scene.action, re.escape(lead) + move))
    return [position for position in moves if position > divided[-1]]


def missing_placement(scene, stop, texts):
    """A lifted object must come back to rest before the actor releases it."""
    shared = re.match(r"([\w -]+?) (?:đã )?đứng vững\b.+ và (?:cả hai|hai người|họ) (?:cùng )?buông tay\b",
                      normalized(stop))
    if shared:
        prop = OBJECT + re.escape(shared[1])
        lift = rf"(?:nhấc|nâng) (?:bổng )?{prop}"
        lifts = list(events(scene.action, lift))
        # Lowering only part of the way leaves the object in the air, even with an implied object.
        complete = r"(?! (?:xuống )?(?:được )?(?:một (?:chút|ít|đoạn|phần)|nửa (?:chừng|đường))\b)"
        placed = rf"(?:(?:đặt|hạ) {prop}(?! khác\b)|đặt đáy {prop}(?! khác\b)(?: \w+)? xuống){complete}"
        if not lifts or any(at > lifts[-1] for at in events(scene.action, placed)):
            return False
        # A dropped object name refers to the final lift only within the same movement.
        path = r"(?: lên|(?: \w+)? qua(?: (?!(?:và|rồi|để|nhưng)\b)\w+){1,6})?"
        implied = r" (?:rồi|và) (?:mang (?:vào|ra) )?(?:đặt|hạ) xuống"
        return lifts[-1] not in events(scene.action, lift + path + implied + complete)
    release = re.fullmatch(rf"{ACTOR} (?:thả|buông) tay khỏi {OBJECT}([\w ]+?) (?:đã|vừa) đặt "
                           r"trước (?:mặt )?([\w ]+)", normalized(stop))
    if not release:
        return False
    actor, item, recipient = release.groups()
    prop = OBJECT + re.escape(item).replace(r"\ ", "(?: đầy)? ", 1)
    # A release of the specified object must identify it even after a valid placement.
    texts = [author_sequence.unquoted(normalized(text)) for text in texts]
    target = _release_target(scene, actor, recipient, texts)
    end_action = normalized(sentences(scene.action)[-1])
    # A shortened object name needs the original destination to disambiguate it.
    state = rf" (?:(?:đã|vừa) )?đặt trước (?:mặt )?{target}"
    item_at_cut = rf"(?:{prop}(?:{state})?|{OBJECT}{re.escape(item.split()[0])}{state})"
    released = rf"(?:thả|rời|buông) (?:nhẹ )?tay (?:ra )?khỏi (?:mép |thành |miệng |quai )?{item_at_cut}[.!]?$"
    if not re.search(released, end_action):
        return True
    end = rf"(?=[.!;,]|$| (?:rồi|và) | trước khi {released}| (?:thật |một cách )?(?:nhẹ nhàng|chậm rãi))"
    destination = rf"(?:(?:xuống|(?:xuống|vào) (?:đúng )?vị trí) )?trước (?:mặt )?{target}{end}"
    put = rf"(?:đặt|hạ) {prop}(?: đó| vừa \w+)? "
    # Bind a surface only to a state asserted immediately after this cut.
    group = r"(?:(?:cả )?(?:các|hai|ba|bốn|\d+) )?"
    surface = re.compile(rf"\b{re.escape(normalized(stop))}\. {group}{OBJECT}(?:{re.escape(item)}|{item.split()[0]}) "
                         r"(?:vẫn(?: còn)?|còn) (?:ở )?trên (?:mặt )?([\w -]+?)(?: và |[.!;]|$)")
    if lock := next((m for text in texts if (m := surface.search(text))), None):
        onto = r"(?:(?:xuống|lên)(?: trên)?|trên) (?:mặt )?"
        explicit = performed_by(scene, actor, put + onto + r"(?!(?:nhẹ|chậm|trước)\b)\w+")
        destination = rf"(?:{destination}|{onto}{re.escape(lock[1])} trước (?:mặt )?{target}{end})"
        if explicit and explicit[-1] not in performed_by(scene, actor, put + destination):
            return True
    carry = rf"cầm(?: lấy)? {prop}(?: đầy| vừa \w+)? (?:(?:rồi|và) )?đưa (?:một phần )?(?:tới|đến|qua|về phía)"
    lift = rf"(?:(?:nhấc|nâng) {prop}|{carry}(?: {target})?)"
    lifts = sorted(performed_by(scene, actor, lift) + _portion_moves(scene, actor, item, target))
    if not lifts:
        return False
    places = performed_by(scene, actor, put + destination)
    if places and places[-1] > lifts[-1]:
        return False
    # Resolve “nó” only in the same lift or immediately following sentence.
    i, start = lifts[-1]
    lines = sentences(normalized(scene.action))
    link = rf"(?:[.] {re.escape(actor)}| (?:rồi|và))"
    return not re.match(rf"{lift}{link} (?:đặt|hạ) nó {destination}\b",
                        " ".join(lines[i:i + 2])[start:])
