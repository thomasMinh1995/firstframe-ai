"""Check explicit Vietnamese dependencies, without inferring events from goals or dialogue."""

import re
from dataclasses import dataclass
from itertools import pairwise
from typing import NamedTuple

from app.application.author_sequence import NON_EVENT, QUOTED, unquoted
from app.application.review_opposition import contains, normalized
from app.application import author_sequence
from app.application.scene_count import WORDS
from app.application.scene_sequence import TIME_SHIFT, SequenceDecision, actor_matcher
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
TOUCH_START = r"chạm(?: tay)? (?:vào|lên) màn hình để bắt đầu (?:thu|ghi)(?: âm)?(?=[.!?]|$)"
RECORD_PRESS = r"(?:bấm|nhấn|ấn|chạm)(?: tay| ngón tay(?: trỏ| cái)?)?(?: vào| lên)? "
RECORD = (rf"(?:{TOUCH_START}|(?:{RECORD_PRESS}nút |(?<!nút ))bắt đầu (?:thu|ghi)(?: âm)?|{RECORD_PRESS}"
          r"nút (?:ghi âm|thu âm|ghi|thu))")
LIT = r"(?:có nắng|có ánh (?:sáng|nắng)|đầy nắng|nhiều nắng|được chiếu sáng)"
LIGHT_SOURCE = rf"(?:(?:(?:khung )?cửa sổ|góc phòng|đầu bàn|mặt bàn) )?{LIT}"
DIRECTIONS = {"sáng": rf"(?:sáng|ánh (?:sáng|nắng)|{LIGHT_SOURCE})", "trái": "trái", "phải": "phải"}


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


def request_position(scene, ask):
    actor, recipient, _ = ask.groups()
    task = request_task(ask)
    cue = r"(?:(?:khẽ )?(?:cất (?:lời|tiếng)|mở lời) )?(?:nhờ|đề nghị|xin(?: phép)?|hỏi)"
    job = rf"(?:cho (?:phép )?)?(?:con )?{task}"
    if at := next(events(scene.action, rf"{cue} {recipient} {job}", actor), None):
        return at
    cast = cast_names([scene])
    for index, line in enumerate(sentences(scene.action)):
        spoken = direct_permission(line, cast)
        if not spoken or normalized(spoken[1].speaker) != actor:
            continue
        request = re.fullmatch(
            rf"{recipient} cho (?:phép )?con {task}\b(.*?) (?:nhé|nha|ạ|được không)[.!?]",
            normalized(spoken[1].text),
        )
        if request and not re.search(r"\b(?:xong|rồi|hôm qua)\b", request[1]):
            return index, 0
    # A pronoun is usable only after the named subject, looking at the one named parent.
    names = {normalized(n) for n in cast_names([scene])}
    title = "bà" if recipient == "mẹ" else "ông"
    other = next((n for n in names if n.startswith(title + " ")), "")
    if not other or names != {actor, other}:
        return None
    lead = rf"(?:nhìn (?:sang )?{re.escape(other)} (?:và|rồi)|nói với {recipient} để)"
    addressed = rf"{lead} {cue} (?:{title}|{recipient}) {job}\b"
    lines = sentences(normalized(scene.action))
    for i, line in enumerate(lines):
        subject = rf"(?:{re.escape(actor)}|cô|anh|cậu)" if i and lines[i - 1].startswith(actor + " ") else re.escape(actor)
        if re.match(rf"{subject} {addressed}", line):
            return i, 0


HAND_SUBJECT = r"^(?:bàn tay|(?:đầu )?ngón (?:tay(?: cái| trỏ)?|cái|trỏ))"


def preparation_problem(scene, idea, ask, rules, request, finding):
    app = r"(?:ứng dụng|trình|phần mềm) (?:thu|ghi)(?: âm)?"
    setup = re.search(rf"{re.escape(ask.string)} (?:cô|anh|cậu|{re.escape(ask[1])}) chuẩn bị ([\w ]+)[,.]", normalized(idea))
    if ask[3] not in {"thu", "ghi"} or not setup:
        return
    if not any(re.search(rf"\b{re.escape(setup[1])} đã mở {app}\b", normalized(r)) for r in rules):
        return
    tap = rf"(?:chạm|nhấn|bấm) (?:(?:vào |lên )?biểu tượng (?:của )?|vào ){app}"
    opened = performed_by(scene, ask[1], rf"(?:(?:mở|bật|khởi động|khởi chạy) (?:sẵn )?{app}|{tap})")
    # A named finger may operate the app. Its owner cannot be inferred from a nearby character.
    opened.extend(events(scene.action, rf"{HAND_SUBJECT} (?:của )?{re.escape(ask[1])} {tap}"))
    if not request or len(opened) != 1 or opened[0] <= request:
        return finding(f"Để {ask[1]} nhờ {ask[2]} trước, rồi mở ứng dụng ghi âm một lần trước khi đặt thiết bị.",
                       position=opened[-1][0] if opened else -1, code="preparation")


def performed_by(scene, actor, pattern, *, text=None):
    """Require the named subject or a unique title matching that same cast member."""
    names = [normalized(n) for n in cast_names([scene], joined=True)]
    title = actor.split()[0]
    subjects = [actor]
    if actor in names and title in ("ông", "bà") and sum(n.split()[0] == title for n in names if n) == 1:
        subjects.append(title)
    text = scene.action if text is None else text
    return sorted({at for name in subjects for at in events(text, pattern, name, cast=names)})


def recording_cue(body, actor):
    # Only bind a one-time performance explicitly assigned to this person.
    who = rf"(?:{re.escape(actor)}|{re.escape(actor.split()[0])})"
    if rule := re.search(rf"\. {who} ([\w ]+?) (?:một|1) lần\b", body):
        voice = r"(?:mở miệng )?" if re.match(r"(?:hát|rao|đọc|ngâm|nói)\b", rule[1]) else ""
        return rf"(?:{voice}cất (?:tiếng|giọng) )?{re.escape(rule[1])}"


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
    # A contiguous completion of the same act is not a second performance.
    lines = sentences(normalized(scene.action))
    finished = (len(acts) == 2 and acts[1][0] == acts[0][0] + 1 and not re.search(r"\bxong\b", text)
                and re.fullmatch(rf"{re.escape(actor)} {pattern} xong[.]", lines[acts[1][0]]))
    if (len(acts) != 1 and not finished) or multiple:
        return finding("Lặp phần trình bày trong cùng lượt thu.", position=acts[-1][0])
    if "theo dấu tay" in body:
        signal = r"(?:ra (?:dấu|hiệu)|làm (?:dấu )?hiệu)"
        stop = r"(?:(?:cho (?:(?!(?:chưa|không|đừng|khoan)\b)\w+ ){1,3})?(?:bấm )?(?:dừng|ngừng|kết thúc)|đã xong)"
        hand = r"(?:(?:(?:một|hai) )?(?:bàn )?|dấu )tay\b(?: còn lại)?"
        hand = rf"(?:{hand}|(?:một )?ngón tay(?: trỏ| cái)?)(?: trái| phải)?"
        # Keep the signal in the same clause as the gesture, with the same subject.
        boundary = r"và|rồi|nhưng|còn|đợi|chờ|bảo|nhờ|định|muốn|sẽ|sắp|không|chưa"
        raised = rf"(?:giơ|nâng|đưa|nhấc|vẫy) {hand}"
        link = rf"(?:(?!\b(?:{boundary})\b)[^.!?;,])*?(?:, (?:để )?|(?:và|rồi) )?"
        # Contact counts only when the same gesture explicitly signals the stop.
        contact = rf"(?:khẽ )?(?:đặt|gõ) {hand} (?:lên|vào) (?:mặt |mép )?[\w-]+ để {signal} {stop}"
        deliberate = rf"(?:{raised}{link}{signal}|{signal} bằng {hand}|dùng {hand} {signal})"
        gesture = rf"(?:{contact}|{deliberate} {stop}|{signal} {stop} bằng {hand}|ra dấu tay (?:ra hiệu )?{stop})"
        signals = [at for at in performed_by(scene, actor, gesture) if not lines[at[0]].endswith("?")]
        if not signals:
            # A separate stop cue needs the same speaker and an immediately preceding gesture.
            raised += r"(?: lên(?: cao)?)?"
            for at in performed_by(scene, actor, raised):
                i, pos = at
                arm, comma, tail = lines[i][pos:].partition(", ")
                if at <= acts[-1] or not re.fullmatch(raised + ("" if comma else r"\."), arm):
                    continue
                if not comma and i + 1 < len(lines):
                    tail = lines[i+1]
                if tail and not tail.endswith("?") and performed_by(scene, actor, rf"(?:dùng {hand} đó )?{signal} {stop}", text=tail):
                    signals.append(at)
        if not signals:
            # A named response can supply the meaning of a deliberate hand signal.
            # A bare point still requires a completed performance.
            tail = lines[acts[-1][0] + 1:]
            point = rf"{re.escape(actor)} đưa tay chỉ(?: nhẹ)? vào màn hình(?: điện thoại| máy)?[.]"
            who = rf"(?:{re.escape(actor)}|{re.escape(actor.split()[0])})"
            reply = rf"\b(?:bấm|nhấn) dừng theo dấu tay của {who}\b"
            if (len(tail) >= 2 and re.search(reply, tail[-1]) and tail[-1].rstrip(".") in body
                    and not NON_EVENT.search(tail[-1])):
                if (finished and len(tail) == 2 and re.fullmatch(point, tail[0])) or performed_by(
                        scene, actor, deliberate + r"(?=\.$)", text=tail[-2]):
                    return None
        if not signals or signals[0] <= acts[-1]:
            return finding(f"Thể hiện dấu tay của {actor} sau âm thanh, trước khi dừng.", code="signal")
    return None


def direction_problem(rule, action, offset):
    requested = re.search(r"\bvề phía (sáng|trái|phải)\b", rule)
    if requested:
        segment = re.split(r"[,;]|\b(?:rồi|và|sau đó|để)\b", normalized(action)[offset:], maxsplit=1)[0]
        direction = DIRECTIONS[requested[1]]
        if requested[1] != "sáng":
            return not re.search(rf"\b(?:về|sang|tới|đến|ra) (?:(?:phía|bên|chỗ|vùng|nơi) )*{direction}\b", segment)
        destination = re.search(r"\b(?:về|sang|tới|đến|ra|vào) (.+)", segment)
        if not destination:
            return True
        # A landmark alone (e.g. a window) does not establish illumination.
        if re.search(r"\b(?:không|chưa|tránh|khuất|thiếu|khỏi|xa|tối|ngược|tắt|giả|sáng kiến)\b", destination[1]):
            return True
        light = r"(?:vệt |khoảng |dải |mảng )?(?:nắng|sáng)|ánh mặt trời|ánh đèn chiếu sáng|được nắng (?:chiếu|rọi)"
        lit_place = rf"(?:\w+ ){{0,3}}(?:(?:nơi|đang) )?(?:có|ngập) (?:ánh )?(?:{light})"
        direction = rf"(?:{direction}|{light}|{lit_place})"
        return not re.match(rf"(?:(?:phía|bên|chỗ|vùng|nơi) )*{direction}\b", destination[1])
    return False


SLIDER = r"(?:đầu khóa|con trượt|thanh trượt)"

# A container, lid or hem can be held still without being the thing that is pulled.
WRONG_PULL = re.compile(
    rf"^(?:kéo|giật) (?:(?:khẽ|nhẹ|mạnh|lại|cả|nguyên|một bên) )*{OBJECT}"
    rf"(?:(?:(?:cạnh |mép )?(?:nắp|quai|thân|đáy|vỏ)(?: của)? )?{OBJECT}"
    r"(?:va[ -]?li|túi|ba[ -]?lô|cặp|hộp)|mép vải)\b"
)


def _numbered_grips(actions, actor):
    """A purpose clause alone is not an attempt. Require both numbered grips and their outcomes."""
    name = re.escape(actor)
    grip = re.compile(
        rf"{name} (?:thả tay ra rồi )?(?:{HAND_USE} )?(?:cầm|nắm) "
        rf"(?:thanh|tay|cần) kéo của ({SLIDER}) để (kéo|giật) lần thứ (nhất|hai)\."
    )
    lines = [normalized(line) for line in actions]
    for i in range(len(lines) - 3):
        first, second = grip.fullmatch(lines[i]), grip.fullmatch(lines[i + 2])
        if not first or not second or first[1] != second[1] or (first[3], second[3]) != ("nhất", "hai"):
            continue
        state = (rf"{first[1]} (?:(?:đi|chạy)(?: dọc)? trên đường ray nhưng )?"
                 r"(?:(?:lại|vẫn|bị) )*(?:mắc|kẹt|vướng)(?: chặt| cứng)? vào (?:mép )?vải(?: bên trong)?")
        stop = rf" và {name} (?:chịu )?dừng tay(?: vì khóa (?:mắc|kẹt|vướng))?"
        if re.fullmatch(state + r"\.", lines[i + 1]) and re.fullmatch(state + rf"(?:{stop})?[.!]?", lines[i + 3]):
            yield i, f"{first[2]} {first[1]}"
            yield i + 2, f"{second[2]} {second[1]}"


def _pull_targets(actions, actor):
    grips = dict(_numbered_grips(actions, actor)) if len(actions) >= 4 else {}
    for i, action in enumerate(actions):
        if i in grips:
            yield grips[i]
            continue
        if action.rstrip().endswith("?"):
            continue
        line = re.sub(r'“[^”]*”|"[^"]*"', "", normalized(action))
        for person in {actor, "anh", "cậu", "cô"}:
            for _, start in events(line, r"(?:dùng (?:lực|sức) )?(?<!khóa )(?:kéo|giật)", person):
                tail = line[start:].removeprefix("dùng lực ").removeprefix("dùng sức ")
                yield re.split(r"[,;]|\b(?:rồi|và|sau đó)\b", tail, maxsplit=1)[0]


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


def pulls_container_in_trial(actions):
    # Only test the object of "kéo thử". Holding the bag steady is valid support.
    for _, match in _event_matches(" ".join(actions), r"kéo thử"):
        if WRONG_PULL.match("kéo " + match.string[match.end():].lstrip()):
            return True
    return False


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


def retry_slider(actions, actor, texts):
    if stopped_slider(actions, actor, texts):
        return True
    if len(actions) < 4 or not _requires_slider(actor, texts):
        return False
    # Two explicit grips must identify the same part, with a bind after each.
    pair = (rf"{re.escape(actor)} (?:nắm|cầm) ({SLIDER}(?: của khóa(?: [\w-]+)?)?) "
            r"(?:rồi|và) (?:kéo|giật) lần thứ {}\.?")
    grip = None
    for attempt, (line, state) in zip(("nhất", "hai"), (actions[-4:-2], actions[-2:]), strict=True):
        match = re.fullmatch(pair.format(attempt), normalized(line))
        if not match or (grip and grip != match[1]):
            return False
        grip = match[1]
        if not re.fullmatch(rf"{re.escape(grip)} (?:(?:vẫn|lại|bị) )*(?:kẹt|mắc|vướng)(?: chặt)?"
                            r"(?: (?:vào|trong|ở) (?:mép )?vải)?\.?", normalized(state)):
            return False
    return True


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


def events(text, pattern, actor=None, *, cast=()):
    """Offsets preserve order even when both actions occur in one sentence."""
    for index, match in _event_matches(text, pattern, actor, cast=cast):
        yield index, match.start()


def _event_matches(text, pattern, actor=None, *, cast=()):
    performs = actor_matcher(actor, cast) if actor and cast else None
    for index, sentence in enumerate(sentences(text)):
        # A bare title must not inherit a different named subject's later verb.
        if actor in ("ông", "bà") and (lead := sentence.split()) and len(lead) > 1 and lead[1][0].isupper():
            continue
        line = re.sub(r'“[^”]*”|"[^"]*"', "", normalized(sentence))
        for match in re.finditer(rf"\b{pattern}\b", line):
            prefix = line[:match.start()]
            clause = re.split(r"\b(?:rồi|sau đó)\b|[,;]", prefix)[-1]
            if PENDING.search(clause) or (pattern == RECORD and re.search(r"\b(?:nhờ|bảo|đề nghị)\b", clause)):
                continue
            if actor:
                explicit = rf"{re.escape(actor)} {ADVERB}"
                inherited = rf"{explicit}.*\b(?:rồi|và) {ADVERB}"
                if not re.fullmatch(rf"(?:{explicit}|{inherited})", prefix) or (performs and not performs(prefix)):
                    continue
            yield index, match


# Integral surfaces can identify a grip or the point of contact at a cut.
SURFACE = (r"(?:phần )?(?:(?:thân|đáy|đế|viền|mép|cạnh|góc) "
           r"(?:(?:bên |phía )?(?:trái|phải|ngoài|dưới|trên|trước|sau|bên) )?){1,2}(?:của )?")


def _held_pronoun(beat, words, offset, item, noun, rule):
    # A single detachable handle may itself be the target. Require a paired
    # grip or the body of the object and no intervening referent.
    if not words[offset:].startswith(f"{beat.verb} nó {beat.destination}"):
        return False
    paired = r"hai (?:bên )?(?:quai|mép|cạnh|bên|đầu|thành)(?: ngoài| dưới| trên)?"
    grip = rf"(?:(?:chặt|chắc|lấy|cả) )*(?:{paired} (?:của )?|{SURFACE})"
    if not (held := re.match(grip + item, beat.item)):
        return False
    qualifier = beat.item[held.end():]
    # A compound name must also be grounded in the rule, not a new list of objects.
    if len(qualifier.split()) > 1 and not contains(rule, noun + qualifier):
        return False
    return bool(re.search(re.escape(beat.item) + r",? (?:rồi|và) " + ADVERB + "$", words[:offset]))


@dataclass(frozen=True)
class ObjectReference(SequenceDecision):
    actor: str = ""
    noun: str = ""
    verb: str = ""


def _actual(beat, words):
    return (beat.source.polarity == "affirmative" and not beat.source.uncertain
            and not TIME_SHIFT.search(words) and not NON_EVENT.search(words)
            and not contains(words, "trong mơ"))


def _whole(item, noun):
    # Classifiers and total quantity can precede the head. A part or a
    # nearby prop does not establish movement of the required object.
    name = item.partition(" khỏi ")[0].removeprefix("nguyên ").removeprefix("toàn bộ ")
    parsed = author_sequence.NOUN.match(name)
    return (parsed and parsed[1] in (None, "một")
            and parsed[2].split()[0] == noun and "khác" not in name.split())


def _displacement(lift, place, actor, noun, words, rule, idea, directed):
    """Bind one lift to its placement. Never infer a move from a final state."""
    if (place.link != "then" or lift.link not in ("initial", "then")
            or lift.actors != (actor,) or place.actors != lift.actors
            or not lift.after or not place.after or lift.source != place.source
            or not _actual(lift, words)
            or "khác" in lift.item.split() or "khác" in place.item.split()
            or (not directed and len(place.destination.split()) < 2)):
        return
    name = re.split(r" (?:khỏi|từ) ", lift.item, maxsplit=1)[0]
    expected = rule.partition(" khỏi ")[2].partition(" rồi")[0].strip()
    start = len(normalized(lift.source.text[:lift.offset])) + 1
    end = len(normalized(place.source.text[:place.offset])) + 1
    between = words[start:end].split()
    if (not between or between[0] != lift.verb or not words[end:].startswith(place.verb + " ")
            or sum(word in ("và", "rồi") for word in between) != 1
            or between[-1] not in ("và", "rồi")):
        return
    source = re.search(r" (?:khỏi|từ) (.+)$", " ".join(between[:-1]))
    origin = source[1].rstrip(",") if source else ""
    if expected and (not contains(origin, expected) or contains(place.destination, expected)):
        return
    if "cũ" in place.destination.split() or contains(place.destination, "ban đầu"):
        return
    # Bind a compound name to the author's full phrase and explicit origin.
    # Mere mention of the noun in a nearby description cannot identify it.
    qualified = name.partition(noun)[2].strip()
    compound = qualified and expected and origin == expected and contains(idea, name)
    if not _whole(name, noun) and not compound:
        return
    if place.item != lift.item and not (
            (compound and place.item == name)
            or (_whole(place.item, noun) and (name == noun or place.item in (noun, name)))):
        return
    if words[end:].startswith(place.verb + " nó ") and name != noun:
        return "UNCERTAIN"
    return "PASS"


def pair_events(text, scene, actor, step, unresolved=None, *, idea="", early=False, completion=False):
    """Keep event offsets comparable when a qualified movement escapes the literal pattern."""
    from app.application.scene_observations import collect

    pattern, verb, noun, rule = step
    matches = list(events(text, pattern, actor))
    if not text or not getattr(scene, "characters", "") or verb not in ("chuyển", "di chuyển", "dời", "dịch"):
        return matches
    cast = tuple(normalized(n) for n in cast_names([scene], joined=True))
    side = r"\b(?:sang|về|tới|qua|đến) (?:(?:bên|phía) )?(trái|phải)\b"
    requested = re.search(side, rule)

    def wrong_destination(destination, *, directed=False):
        if requested:
            actual = re.match(side, destination)
            if (not actual and not directed) or (actual and actual[1] != requested[1]):
                return True
        return "khỏi chỗ nắng" in rule and re.search(LIT, destination)

    lines = sentences(text)
    item = rf"(?:(?:cả|nguyên) )?{OBJECT}(?:thân )?{noun}\b"
    for i, line in enumerate(lines):
        words = normalized(line)
        if not re.search(rf"\b{noun}\b", words):
            continue
        # Keep literal matches, including a grip and its verb, as a single action.
        spans = [m.span() for m in re.finditer(pattern, words) if (i, m.start()) in matches]
        beats = list(collect(line, i + 1, cast, "action", None))
        linked = set()
        for lift, place in pairwise(beats):
            if (lift.change != "lifted" or place.change != "placed" or noun not in lift.item.split()
                    or noun not in place.item.split() or lift.actors != place.actors):
                continue
            start = len(normalized(line[:lift.offset])) + 1
            # Prefer the entire change to a literal match on the lift alone.
            linked.add(start)
            matches = [m for m in matches if m != (i, start)]
            # Direction may already be established by a completed lift.
            direction = lift.destination.removeprefix("lên ")
            directed = requested and not wrong_destination(direction)
            verdict = _displacement(lift, place, actor, noun, words, rule, idea, directed)
            if not verdict or any(b.link in ("parallel", "after", "before") for b in beats):
                continue
            if contains(words[place.offset:], "nhưng"):
                continue
            if requested and not directed and not place.destination.endswith(requested[1]):
                continue
            if wrong_destination(place.destination, directed=directed):
                continue
            # A later transfer invalidates the final state. Do not drop the
            # first occurrence and silently count the last one as a success.
            if not early and any(b.after in ("placed", "moving", "lifted") and noun in b.item.split()
                                 for b in beats if b.offset > place.offset):
                return []
            if not early and any(b.after in ("placed", "moving", "lifted") and noun in b.item.split()
                                 for j, later in enumerate(lines[i+1:], i+2)
                                 for b in collect(later, j, cast, "action", None)):
                return []
            # Order and origin use the lift. The second step's direction
            # belongs to the destination on the placement.
            position = len(normalized(line[:place.offset])) + 1 if completion and not directed else start
            if verdict == "UNCERTAIN" and not early:
                if unresolved is not None:
                    unresolved.append((i, position, place.verb))
                continue
            matches.append((i, position))
        for beat in beats:
            if (beat.mode != "performed" or beat.actors != (actor,) or beat.verb in ("mang", "trao")
                    or beat.change not in ("moving", "lifted")
                    or beat.link in ("parallel", "after", "before") or "khác" in beat.item.split()):
                continue
            offset = len(normalized(line[:beat.offset])) + 1
            if offset in linked or any(start <= offset < end for start, end in spans):
                continue
            pending = False
            if not re.match(item, beat.item):
                # Distinguish an omitted object from an explicit pronoun.
                grip = r"(?:(?:hai|cả|phần|chặt|chắc|lấy|bên|dưới|ngoài|trong|trên|của|quai|mép|đáy|cạnh|chân|thân|đầu|đế|tay cầm) )+"
                omitted = re.match(grip + item, beat.item) and words[offset:].startswith(beat.verb + " " + beat.destination)
                if beat.before != "held":
                    continue
                if not (omitted or _held_pronoun(beat, words, offset, item, noun, rule)):
                    if (unresolved is None or noun not in beat.item.split()
                            or not words[offset:].startswith(f"{beat.verb} nó {beat.destination}")):
                        continue
                    pending = True
            if beat.before == "opened" and re.search(r"\bvà \w+ rồi\b", normalized(line[:beat.offset])):
                continue
            if not beat.destination or (beat.change == "lifted" and not re.search(
                    r"\b(?:sang|tới|về|đến|qua|ra|khỏi|vào) \w", beat.destination)):
                continue
            if wrong_destination(beat.destination):
                continue
            if pending:
                unresolved.append((i, offset, beat.verb))
            else:
                matches.append((i, offset))
    if requested:
        for i, start in matches:
            clause = re.split(r"[,;]|\b(?:và|rồi|để)\b", normalized(lines[i])[start:], maxsplit=1)[0]
            if (actual := re.search(side, clause)) and actual[1] != requested[1]:
                return []
    return sorted(matches)


def movement(verb, noun):
    action = MOVE if verb in ("chuyển", "di chuyển", "dời", "dịch") else verb
    if action == MOVE:
        action = rf"(?:{MOVE}|nhấc(?= {OBJECT}{noun}(?: tính xách tay|(?: \w+){{0,2}}) (?:ra )?khỏi\b))"
    direct = rf"{action} {OBJECT}{noun}"
    if verb in ("chuyển", "di chuyển", "dời", "dịch") and noun == "máy":
        # A lift must specify displacement of the machine, not just its screen.
        moved = (rf"(?:nhấc|nâng) {OBJECT}(?:thân )?máy (?:tính|in|may) (?:sang|tới) "
                 r"(?:đầu|phía) bàn (?:khuất nắng|trong bóng râm)")
        direct = rf"(?:{direct}|{moved})"
    if verb in ("kéo", "đẩy") and noun == "ghế":
        leg = rf"{verb} chân {OBJECT}ghế(?: gỗ| nhựa| kim loại)? (?:dịch )?(?:về|sang|tới)"
        direct = rf"(?:{direct}|{leg})"
    if verb not in ("chuyển", "di chuyển", "dời", "dịch", "kéo", "đẩy"):
        return direct
    # The grip alone does not move anything. An omitted object after the verb
    # is only clear immediately before a direction, with the same explicit actor.
    part = r"(?:(?:hai )?(?:quai|mép|chân|đáy|cạnh|thân) )?"
    grip = rf"(?:cầm|nắm|giữ) (?:lấy |chặt )?{part}{OBJECT}{noun}(?: bằng (?:cả )?hai tay)?"
    if verb not in ("kéo", "đẩy"):
        action = rf"(?:{action}|nhấc(?= (?:sang|tới|qua|khỏi)\b))"
    direction = r"(?= (?:ra|khỏi|về|tới|sang|qua|lên|xuống|đến)\b)"
    return rf"(?:{direct}|{grip} (?:(?:và|rồi) )?{ADVERB}{action}(?: {OBJECT}{noun}|{direction}))"


OBSTRUCTION = r"(?:chắn|chặn|che|vướng|cản|phủ|đổ bóng|đổ trùm lên)"


def motion_steps(lines):
    if lines:
        pair = re.split(r" (?:rồi|sau đó) ", normalized(lines[-1]), maxsplit=1)
        if len(pair) == 2 and (cut := STOP.match("kết khi " + pair[1])):
            actor, noun = cut.groups()
            if next(events(pair[0], movement("dịch", noun), actor), None):
                return [*lines[:-1], pair[0] + ".", pair[1]]
    return lines


def _description(item, noun, *, moving=False):
    # Keep object modifiers, excluding the setting in which it is handled.
    words = item.partition(noun)[2].partition(" để ")[0].split()
    end = next((i for i, w in enumerate(words) if w in {"trong", "ngoài", "ở", "tại", "gần", "từ"}), len(words))
    # A motion particle immediately before a location belongs to the path.
    path = moving and 0 < end < len(words) - 1 and words[end - 1] in {"đi", "lại"}
    return words[:end - 1] if path else words[:end], path


def initial_movement(scene, lines, actor, noun, trial=None):
    move = movement("dịch", noun)
    # Opening a page is not a move. Count the immediate displacement of the same
    # reading material, with an explicit direction and no intervening person or object.
    if noun in {"sách", "vở", "sổ", "báo"}:
        page = rf"(?:giở|mở|lật mở) (?:trang |{OBJECT}){noun}"
        towards = r"(?:ra|vào|sang|tới|về|qua|lên|xuống|đến)"
        # A small directed shift is an attempt, not proof of moving the object away.
        shift = rf"nhích {OBJECT}{re.escape(noun)} {towards}\b"
        move = rf"(?:{move}|{shift}|{page} (?:và|rồi) {ADVERB}{MOVE} nó {towards})"
    title, _, name = actor.partition(" ")
    cast = [normalized(x) for x in cast_names([scene])]
    abbreviated = (title in {"ông", "bà"} and name and actor in cast
                   and sum(person.split()[0] == title for person in cast if person) == 1)
    from app.application.scene_observations import collect

    held = None
    for i, line in enumerate(lines):
        subject = actor
        text = normalized(line)
        if (abbreviated and i and normalized(lines[i - 1]).startswith(actor + " ")
                and not text.startswith(actor + " ") and text.startswith(title + " ")):
            subject = title
        # Carrying an object into the scene is setup. A directed carry
        # immediately after a verified grip is an attempt with that prop.
        beats = tuple(collect(line, i + 1, tuple(cast), "action", None))
        prior, held = held, None
        for beat in beats:
            same = beat.after and beat.actors == (actor,) and _whole(beat.item, noun)
            if same and prior and beat.verb == "mang" and beat.link in ("initial", "then"):
                left, _ = _description(prior, noun)
                right, path = _description(beat.item, noun, moving=True)
                # A carry into the room alone is setup. An authored carry can
                # express the attempt, even if a purpose follows the move.
                description = " ".join([noun, *right])
                authored = (trial and contains(sentences(trial)[0], beat.verb)
                            and contains(sentences(trial)[0], description))
                directed = beat.destination.startswith(("sang ", "về ", "tới ", "ra "))
                same_prop = not left or not right or left == right
                action = text.partition(" để ")[0]
                if (same_prop and (authored or directed)
                        and (path or len(beat.destination.split()) > 1) and _actual(beat, action)):
                    return i, beat.offset
            prior = held = beat.item if same and beat.change == "held" and _actual(beat, text) else None
        found = pair_events(line, scene, subject, (move, "dịch", noun, ""))
        if found:
            return i, found[0][1]
        # "nó" refers to the object just lifted, with no change of subject or intervening action.
        lifted = rf"{re.escape(subject)} {ADVERB}(?:nhấc|nâng) {OBJECT}{re.escape(noun)}(?: lên)? "
        if match := re.match(rf"{lifted}(?:và|rồi) {ADVERB}({MOVE}) nó\b", text):
            return i, match.start(1)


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


def _shadow_after_move(lines, candidates, moved, noun, source, light):
    """Only a causal effect on the moved prop can disambiguate earlier lighting."""
    index, offset, _ = candidates[-1]
    if len(candidates) > 2 or index != moved[0] + 1 or not source:
        return None
    if not re.fullmatch(r"(?:ánh (?:đèn|nắng|sáng)|vệt (?:nắng|sáng))", light):
        return None

    block = r"(?:che(?: khuất)?|chắn|chặn(?: lại)?)(?: hoàn toàn)?"
    agent = re.escape(source)
    prior = [normalized(line) for line in lines[:index]]
    if len(candidates) == 2:
        early = candidates[0][0]
        if early >= moved[0] or contains(" ".join(prior[:early + 1]), noun):
            return None
        if not re.fullmatch(rf"{agent} {block} {light}\.", prior[early]):
            return None
        # The short form can only refer back to an unambiguous owner.
        short = source.partition(" của ")[0]
        name = re.sub("^" + OBJECT, "", short) or short
        if any(contains(line, name) for i, line in enumerate(prior) if i != early):
            return None
        agent = rf"(?:{agent}|{re.escape(short)})"

    shadow = r"(?:bóng râm|bóng tối|vùng tối)"
    if any(contains(line, noun) and re.search(rf"\b(?:{shadow}|{re.escape(noun)} khác)\b", line)
           for line in prior):
        return None
    prop = OBJECT + re.escape(noun)
    if noun in {"sách", "vở", "sổ", "báo"}:
        prop = rf"(?:{prop}|trang {re.escape(noun)})"
    obstruction = rf"(?:{agent} {block} {light}|{light} bị {agent} {block})"
    effect = rf"{prop} (?:nằm|chìm|rơi) trong {shadow}"
    if re.fullmatch(rf"{obstruction} (?:khiến|làm cho) {effect}\.", normalized(lines[index])):
        return index, offset
    return None


def first_obstacle(setup, trial, noun, moved):
    """A shaded destination is a location, not the subsequent obstacle experienced by the actor."""
    where = (r"\b(?:đặt|hạ) (?:\w+ ){1,4}(?:xuống|lên) (?:góc|mép|đầu) \w+ bị $")
    lines = sentences(setup)
    expected = normalized(sentences(trial)[-1]).rstrip(".!?")
    match = next(_event_matches(expected, OBSTRUCTION), None)
    if not match:
        return None
    _, relation = match
    before, after = expected[:relation.start()].strip(), expected[relation.end():].strip()
    from app.application.author_evidence import HYPOTHETICAL

    candidates = []
    for i, start in events(setup, OBSTRUCTION):
        line = normalized(lines[i])
        if line[start:].startswith("che khuất bởi ") and re.search(where, line[:start]):
            continue
        # A later reaction can be negative even when the obstruction is real.
        # Keep conditions on either side, but don't borrow the reaction's object.
        clause = re.split(r"[,;]|\b(?:khiến|làm cho|nên|để)\b", line[start:], maxsplit=1)[0]
        observed = line[:start] + clause
        absent = re.search(r"\b(?:đâu có|đã thôi|từng|có lẽ|tưởng|mơ thấy|trong (?:giấc )?mơ)\b", observed)
        if not (absent or HYPOTHETICAL.search(line) or NON_EVENT.search(observed) or "?" in line):
            candidates.append((i, start, observed))
    if not candidates:
        return None
    if (relation[0] in {"chắn", "chặn", "che"}
            and (impact := _shadow_after_move(lines, candidates, moved, noun, before, after))):
        return impact
    # A clearly authored obstacle after the attempt can disambiguate
    # unrelated scenery. Never discard an earlier effect on the same prop.
    for index, offset, line in candidates:
        if (index, offset) > moved:
            effect = line[offset:]
            # Keep the original single-cue reading for an explicit search
            # when the obstacle itself is named and the effect paraphrased.
            search = contains(sentences(trial)[0], "thử tìm")
            subject = line[:offset]
            # In a passive clause the affected object comes before the obstacle.
            if " bị " in subject:
                affected, _, agent = subject.partition(" bị ")
                if (after and re.fullmatch(OBJECT + re.escape(after), affected)
                        and re.fullmatch(OBJECT + re.escape(before), agent.strip())
                        and effect.rstrip(".! ") == relation[0]):
                    return index, offset
                continue
            same_source = contains(subject, before) or subject.split()[-1:] == before.split()[-1:]
            if same_source and (contains(effect, after) or contains(effect, noun)
                                or (search and len(candidates) == 1)):
                return index, offset
            continue
        subject = line[:offset]
        if (contains(line, noun) or contains(line, before)
                or contains(line[offset:], after)
                or (after and subject.split()[-1:] == after.split()[-1:])):
            return index, offset
    return None


def attempted_movement(idea, rule):
    """Only infer ordering from adjacent authored sentences about a named person's attempt."""
    lines = sentences(idea)
    actor, noun = rule.groups()
    for start, obstacle in pairwise(lines):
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
    cast = [normalized(n) for n in cast_names([scene], joined=True)]
    performs = actor_matcher(who, cast)
    holder = "(?:" + "|".join(map(re.escape, names)) + ")"
    hand = rf"\btay (?:của )?{holder}\b"
    link = r"\b(?:rồi|và|sau đó)\b"
    posture = (r"(?:(?:cúi|ngẩng|quay|nghiêng)(?: người| đầu| mặt)?(?: lên| xuống| lại)?"
               r"|(?:bước|nhích|tiến) lại gần|dừng bước|(?:ánh )?mắt)")
    observe = (rf"(?:^{re.escape(who)} |, | {link} ){ADVERB}(?:chợt |bất ngờ )?(?:(?P<posture>{posture}) )?"
               rf"(?P<verb>{OBSERVE}|quan sát|đưa mắt)\b")
    for i, line in enumerate(lines[:move[0] + 1]):
        text = QUOTED.sub("", normalized(line))
        if i == move[0]:
            text = text[:move[1]]
        if not text.startswith(who + " ") or "?" in text or "trong giấc mơ" in text:
            continue
        if re.search(r"\b(?:buông|thả|rời|không|chưa|nhờ|bảo|nhưng|tay mình|tay " + re.escape(who) + r")\b", text):
            continue
        for match in re.finditer(observe, text):
            prefix = text[:match.start("verb")]
            lead = prefix[len(who):]
            if not performs(prefix) or NON_EVENT.search(lead) or re.search(r"\b(?:sắp|tính|nhằm|ra hiệu cho)\b", lead):
                continue
            if match["posture"] and any(contains(lead, n) for n in cast if n != who):
                continue
            # Only the observed clause can identify the hand and the named object.
            seen = re.split(rf"[,;]|{link}", text[match.end():], maxsplit=1)[0].rstrip(".! ")
            grip = re.fullmatch(
                r" *(?:vào |xuống |sang |thấy |theo |phía |hướng |lên |trên |đến |rằng |ngay )?"
                r"(?:bàn |ngón )?tay (?:vẫn |còn |đang )*(?:giữ|cầm|nắm) "
                rf"(?:chặt |lấy )?(?:(?:ngón |bàn )?tay (?:trên|ở) )?({re.escape(obj)}(?: \w+)?) của {holder}",
                seen)
            if grip and (grip[1] == obj or any(
                    (m := STOP.search(normalized(s))) and m[2] == grip[1].split()[-1] for s in previous)):
                return True
            if re.search(hand + "$", seen):
                return True
            if contains(seen, obj) and (re.search(hand, seen) or re.search(
                    rf"\b{holder} (?:vẫn |còn |đang )*(?:giữ|cầm|nắm)\b", seen)):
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


THREAD_FIRST = re.compile(r"\bxỏ chỉ(?:,| rồi| và| trước khi) khâu\b")
PREPARE_OR_SEW = re.compile(
    r"\b(?P<prep>xỏ (?:sợi )?chỉ|(?:kéo|luồn|đưa) (?:sợi )?chỉ (?:xuyên )?qua (?:lỗ )?kim)\b"
    r"|\b(?:dùng (?:cây )?kim |(?<!kim ))khâu (?:lại )?(?:chiếc )?cúc\b"
)


def unprepared_stitch(body, lines):
    """A purpose stated while picking up a tool is not evidence of doing the work."""
    order = THREAD_FIRST.search(unquoted(body))
    if not order or NON_EVENT.search(body[:order.start()]):
        return None
    for i, line in enumerate(lines):
        visible = QUOTED.sub("; ", normalized(line))
        for event in PREPARE_OR_SEW.finditer(visible):
            prefix = re.split(r"[,;] | rồi | sau đó ", visible[:event.start()])[-1]
            if NON_EVENT.search(prefix) or PENDING.search(prefix):
                continue
            return None if event["prep"] else i


# Infer a total only when the author explicitly allocates existing containers.
AMOUNT = r"(?:[1-9]\d?|một|hai|ba|bốn|năm|sáu)"
CLASSIFIER = r"(?:(?:chiếc|cái) )?"
INVENTORY = re.compile(rf"\b(?:bằng|với|dùng) ({AMOUNT}) {CLASSIFIER}(\w+) có sẵn\b")
TRANSFER = re.compile(
    rf"\b(?:san|rót|chia|đổ|múc|chuyển)\b[^,.;:!?]{{0,60}}?\btừ (?:một |1 )?"
    rf"{CLASSIFIER}(?P<unit>\w+) (?:\w+ ){{0,3}}(?:sang|vào|ra|qua) "
    rf"(?P<count>{AMOUNT}) {CLASSIFIER}(?P=unit)\b"
)


UNAVAILABLE = re.compile(
    rf"\b(?:san|rót|chia|đổ|múc|chuyển)\b[^,.;:!?]{{0,60}}?\b(?:sang|vào|ra|qua) "
    rf"({AMOUNT}) {CLASSIFIER}(\w+) không có sẵn(?=$|[,.!?;]| (?:trên|trong|ở|tại)\b)"
)


def extra_container(rule, lines):
    """A pour from one container into N others needs at least N + 1 containers."""
    def amount(word):
        return int(word) if word.isdecimal() else WORDS[word]

    for stock in INVENTORY.finditer(rule):
        if re.search(r"\b(?:không|chưa|đừng|tránh) $", rule[:stock.start()]):
            continue
        total, unit = stock.groups()
        first_empty = False
        for i, line in enumerate(lines):
            action = normalized(line)
            visible = QUOTED.sub("; ", action)
            if amount(total) == 2:
                # One filled source plus two explicitly numbered empty destinations.
                pour = re.search(r"\b(?:san|rót|chia|đổ|múc|chuyển)\b", visible)
                ordinal = re.search(rf"\b(?:vào|sang) {unit} trống thứ (nhất|hai)\b", visible)
                actual = (pour and ordinal and pour.end() < ordinal.start() and "?" not in visible
                          and not NON_EVENT.search(visible[:ordinal.start()]))
                if first_empty and actual and ordinal[1] == "hai" and contains(visible, "tiếp"):
                    return i, f"Chỉ có {total} {unit}. Hãy tính cả {unit} nguồn và giữ đúng số vật có sẵn."
                first_empty = (actual and ordinal[1] == "nhất"
                               and contains(visible[pour.end():ordinal.start()], f"từ {unit}"))
            for new in UNAVAILABLE.finditer(visible):
                prefix = visible[:new.start()].rsplit(";", 1)[-1]
                if (new[2] == unit and amount(new[1]) == amount(total)
                        and not NON_EVENT.search(prefix) and not PENDING.search(prefix)):
                    return i, f"Hãy dùng đúng {total} {unit} có sẵn khi chia phần."
            for motion in TRANSFER.finditer(action):
                if unit != motion["unit"] or PENDING.search(action[:motion.start()]):
                    continue
                if amount(motion["count"]) >= amount(total):
                    return i, f"Chỉ có {total} {unit}. Hãy tính cả {unit} nguồn và giữ đúng số vật có sẵn."
    return None


LISTEN = re.compile(rf"^{ACTOR} (?:đưa|trao) ([^.]+?) cho (?:ba|bố|mẹ|ông|bà)[.] (ông|bà) (tự chọn nghe\b[^.!?]*)")
PRESS = (r"(?:(?:bấm|nhấn|ấn|chạm)(?: (?:đầu )?ngón tay(?: cái| trỏ)?)?(?: vào| lên)? "
        r"(?:nút|biểu tượng) (?:nghe|phát)|(?:nhấn|bấm|ấn) chọn mục phát lại\b|bật (?:lại )?đoạn (?:thu|ghi))")
TOUCH = r"chạm(?: ngón tay)? (?:vào|lên) màn hình"
# Match one whole choice and its gesture so a second tap cannot hide in the first choice.
PLAY = (rf"(?:{PRESS}|(?:tự )?chọn nghe (?:(?!(?:nhờ|để|chờ|nhưng|bảo|chưa|không)\b)\w+ ){{0,12}}"
        rf"bằng cách (?:{TOUCH}|{PRESS}))")


def listening_problem(match, scenes, index, finding, target, transitions, requirements):
    scene = scenes[index]
    giver, device, title, selection = match.groups()
    item = rf"{OBJECT}{re.escape(device)}(?: di động)?"
    playback_tap = rf"{TOUCH}(?: (?:của )?{item})? (?:để phát lại|(?:và|rồi) {re.escape(selection)})(?=[.!?]|$)"
    play = rf"(?:{PLAY}|{playback_tap})"
    for j, prior in enumerate(scenes[:index]):
        if target not in (None, j + 1):
            continue
        link = (transitions or {}).get(prior.id, "")
        if next(events(link, play), None):
            return finding("Nhịp nối đã phát trước khi trao thiết bị.", j + 1, transition=link)
        if early := next(events(prior.action, play), None):
            return finding("Chỉ phát sau khi nhận thiết bị ở cảnh sau.", j + 1, early[0])
    if target not in (None, index + 1):
        return
    people = {normalized(n) for n in cast_names([scene], joined=True) if normalized(n).startswith(title + " ")}
    people.update(m[1] for rule in requirements.get(str(index), [])
                  if (m := re.search(rf"\b(?:thu|ghi)(?: âm)? sau khi ({title} [\w ]+?) đồng ý\b", normalized(rule))))
    if len(people) > 1:
        return finding(f"Cần xác định rõ {title} nào nhận thiết bị và tự phát.")
    actor = next(iter(people), title)
    recipient = rf"(?:{re.escape(actor)}|{title}|{'mẹ' if title == 'bà' else 'ba|bố'})"
    # An omitted object is only licensed by the same giver carrying that device.
    picked = (rf"(?:cầm|nhấc|lấy) {item} (?:(?:lên )?từ (?:trên |mặt )?bàn"
              rf"(?: (?:gỗ|đá|kính))? )?(?:lên )?")
    pass_item = (rf"(?:(?:đưa|trao) {item}|{picked}(?:rồi|và) (?:đưa|trao)) "
                 rf"cho {recipient}(?=$|[.,;!?]| (?:bằng|rồi|và|để|khi)\b)")
    transfers = performed_by(scene, giver, pass_item)
    # Reaching toward someone is not a handoff until they take the same device.
    owner = rf"(?: (?:run run|gầy(?: guộc)?|chai sạn|chai sần|nhăn nheo))? của (?:{re.escape(actor)}|{title})"
    hands = rf"ra phía trước và trao nó vào (?:đôi|hai) (?:bàn )?tay{owner}"
    waiting = rf"(?:cho|về phía) {recipient} đang (?:ngồi|đứng)(?: (?:chờ|đợi))?(?: sẵn)?"
    held = rf"{picked}(?:rồi|và) đưa (?:cả )?hai tay (?:cầm|đỡ) {item} (?:hướng )?về phía {recipient}"
    reach = (rf"(?:{held}|(?:{picked}(?:(?:rồi|và) )?đưa|(?:đưa|giơ) {item}) "
             rf"(?:về phía (?:{recipient}|trước)|{hands}|{waiting}))(?=[.]|$)")
    offered = performed_by(scene, giver, reach)
    # “Cầm” by itself describes possession. “Cầm ... từ tay” also claims a handoff.
    take = (r"(?:đưa tay (?:ra )?)?(?:(?:đón )?nhận(?: lấy)?|(?:cầm|đón|đỡ|tiếp) lấy|"
            r"cầm(?= [^,;.!?]+ từ tay\b)) ")
    devices = rf"{OBJECT}(?:điện thoại|máy|loa|radio|thiết bị)\b"
    received = rf"(?:{item}|{OBJECT}thiết bị)" if re.match(devices, device) else item
    receipt = (rf"{take}{received}(?: (?:vừa được trao )?từ tay (?:con(?: gái| trai)?|{re.escape(giver)})(?: sang)?)?"
               rf"(?=[.]|$| (?:với|bằng) (?:đôi|(?:cả )?hai) (?:bàn )?tay\b"
               rf"| và (?:đỡ|giữ)(?: lấy)? thân máy bằng (?:cả )?hai (?:bàn )?tay(?: chai sần| nhăn nheo)?(?=[.]|$)"
               rf"| và (?:(?:cầm|giữ) (?:thiết bị|{item}) trong (?:lòng )?(?:bàn )?|đặt (?:xuống|lên) lòng bàn )"
               rf"tay(?:{owner}| (?:trái|phải|chai sần|chai sạn|nhăn nheo|gầy))?(?=[.]|$))")
    given = transfers + offered
    lines = sentences(scene.action)
    claims = [n for n, line in enumerate(lines) if given and n > given[0][0]
              and re.search(rf"\b{take}(?:{received}\b|{devices}|[^.!?]* từ tay\b)", normalized(line))]
    if offered or claims:
        transfers = performed_by(scene, actor, receipt)
        gaze = rf"(?:{re.escape(giver)}|{recipient}) (?:{OBSERVE}|quan sát|hạ tầm mắt)(?: xuống| vào)? {item}[.]?"
        gap = lines[given[0][0] + 1:claims[0]] if claims else []
        if (len(given) != 1 or len(claims) != 1 or [n for n, _ in transfers] != claims
                or any(not re.fullmatch(gaze, normalized(s)) for s in gap)):
            return finding(f"Cần {actor} nhận đúng thiết bị vừa được trao trước khi tự phát.")
    played = performed_by(scene, actor, rf"(?:tự {ADVERB})?{play}")
    named = rf"| {re.escape(actor)}" if actor != title else ""
    hand = rf"{HAND_SUBJECT}(?:{owner}{named}) "
    played.extend(events(scene.action, hand + rf"(?:chủ động |tự )?(?:{PRESS}|{playback_tap})"))
    if not played:
        choice = performed_by(scene, actor, r"(?:tự )?chọn nghe")
        taps = performed_by(scene, actor, TOUCH)
        played = [tap for tap in taps if choice and tap > choice[0]]
    sound = match.string.partition(". cắt ở ")[2].rstrip(".!?")
    if sound and normalized(scene.action).count(sound) > 1:
        return finding("Chỉ phát âm thanh đã chốt một lần.")
    if len(transfers) != 1 or not played or played[0] <= transfers[0] or played[0][0] >= len(lines) - 1:
        return finding(f"Cần trao thiết bị rồi để {actor} tự phát trước âm thanh, không chỉ chuẩn bị.",
                       code="handoff")
    if next(events(scene.action, playback_tap), None) and played[0][0] != len(lines) - 2:
        return finding("Cần nghe ngay kết quả sau khi chạm để phát lại.")
    line = normalized(lines[played[0][0]])[played[0][1]:]
    surface = r"\b(?:(?:phát|nghe)(?: lại)? (?:ở|trên|của)|màn hình(?: cảm ứng)?(?: của)?) "
    if re.search(surface + rf"(?!{received}\b(?! (?:khác|thứ|di động khác)\b)){devices}", line):
        return finding("Cần phát trên chính thiết bị vừa nhận.", position=played[0][0])
    repeat = r"(?:bấm|nhấn|ấn|chạm) lại (?:vào )?(?:nút|biểu tượng) (?:nghe|phát)"
    many = r"(?:hai|ba|bốn|năm|sáu|bảy|tám|chín|mười|[2-9]|\d{2,})"
    times = rf"(?:liên tiếp )?(?:{many} lần|nhiều lần|lần (?:nữa|thứ {many}))"
    tap = rf"(?:{PRESS}|{TOUCH})(?: lại)?(?: (?:trên|ở|của) (?:màn hình(?: (?:của )?{received})?|{received}))?"
    if (len(played) != 1 or len(list(events(scene.action, play))) > 1
            or next(events(scene.action, rf"(?:{repeat}|{tap} {times})"), None)):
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


def dependency_problem(scenes, requirements, target=None, transitions=None, *, idea="", references=None, hints=None):
    for number, scene in enumerate(scenes, 1):
        lines = sentences(scene.action)
        for requirement in requirements.get(str(number), []):
            rule = normalized(requirement)
            body = SCENE_PREFIX.sub("", rule)

            def finding(reason, at=None, position=-1, transition=None, *, code=None,
                        number=number, requirement=requirement):
                at = at or number
                # An absent prerequisite has no offending sentence. Never blame the last beat.
                quote = transition or (sentences(scenes[at - 1].action)[position] if position >= 0 else "")
                field = "nhịp nối" if transition else f"câu {position + 1}"
                where = f", {field} ‘{quote}’" if quote else ""
                message = f"Cảnh {at}{where}. {reason} Yêu cầu cảnh {number} ‘{requirement}’."
                if hints is not None and code and at == target:
                    hints.append((code, requirement, quote, message))
                return message

            if target in (None, number) and (position := unprepared_stitch(body, lines)) is not None:
                return finding("Chưa thấy thao tác xỏ chỉ trước khi khâu cúc.", number, position)
            if listen := LISTEN.match(body):
                if issue := listening_problem(listen, scenes, number - 1, finding, target, transitions, requirements):
                    return issue
            if target in (None, number) and (extra := extra_container(rule, lines)):
                return finding(extra[1], number, extra[0])
            if number == 1 and target in (None, number) and (ask := ASK.match(rule)):
                request = request_position(scene, ask)
                if issue := preparation_problem(scene, idea, ask, requirements["1"], request, finding):
                    return issue
                if not request:
                    return finding(f"Thiếu lời đề nghị của {ask[1]} với {ask[2]} trước khi chờ đồng ý.")
            pair = PAIR.match(body)
            if pair:
                actor, first, obj, second, other = pair.groups()
                patterns = movement(first, obj), movement(second, other)
                if patterns[0] == patterns[1] or PENDING.search(actor):
                    continue
                steps = ((patterns[0], first, obj, body[:pair.start(4)]),
                         (patterns[1], second, other, body[pair.start(4):].split(".")[0]))

                for earlier, previous in enumerate(scenes[:number - 1], 1):
                    # Attribute a premature move to the scene that performed it.
                    # A targeted recheck of the later scene must still inspect its own order.
                    if target not in (None, earlier):
                        continue
                    link = transitions.get(previous.id, "") if transitions else ""
                    for step in steps:
                        early = pair_events(previous.action, previous, actor, step, idea=idea, early=True)
                        if early or pair_events(link, previous, actor, step, idea=idea, early=True):
                            reason = "Hành động diễn ra sớm." if early else "Nhịp nối thực hiện sớm hành động."
                            if later := pair_events(scene.action, scene, actor, step):
                                reason += f" Thao tác lặp ở cảnh {number}, câu {later[0][0] + 1}. Sửa phần làm sớm."
                            return finding(reason, earlier, early[0][0] if early else -1, None if early else link)
                if target in (None, number):
                    unresolved = []
                    a = pair_events(scene.action, scene, actor, steps[0], unresolved, idea=idea)
                    pending = []
                    b = pair_events(scene.action, scene, actor, steps[1], pending, idea=idea, completion=True)
                    if (unresolved and a) or (pending and b) or len(unresolved) + len(pending) > 1:
                        return finding("Kiểm tra thao tác lặp trước điểm dừng.", number, (unresolved or pending)[0][0])
                    if (unresolved and b) or (pending and a):
                        line, offset, verb = (unresolved or pending)[0]
                        referent = obj if unresolved else other
                        message = finding(f"Chưa rõ vật. Chỉ thay đại từ bằng tên vật được {actor} "
                                          f"{verb}, giữ nguyên hành động và hướng.", number, line)
                        if references is None:
                            return message
                        references.append(ObjectReference("UNCERTAIN", "object_reference", number,
                            requirement, lines[line], "action", message=message, actor=actor, noun=referent, verb=verb))
                        # Test order, origin and cut even under the most favorable reading.
                        (a if unresolved else b).append((line, offset))
                    # A missed first match can mask a direction error in the second.
                    # Report it for repair without changing the gate or resolving a pronoun.
                    bad_direction = b and direction_problem(steps[1][3], lines[b[0][0]], b[0][1])
                    direction_note = "Kiểm tra hướng chuyển động của " + other + "."
                    if hints is not None and bad_direction and len(b) == 1 and not (pending or unresolved):
                        finding(direction_note, number, b[0][0], code="movement_direction")
                    if not a or not b:
                        missing = first + " " + obj if not a else second + " " + other
                        return finding(f"Thiếu hành động của {actor}: {missing}.", code="action_sequence")
                    for lead in requirements[str(number)]:
                        if ((notice := NOTICE.fullmatch(normalized(lead))) and notice[1] == actor
                                and not noticed_before(lines, notice, a[0], requirements.get(str(number - 1), []), scene)):
                            return finding(f"Thiếu nhịp nhận ra trước hành động. Yêu cầu ‘{lead}’.", number, a[0][0])
                    if a[0] >= b[0]:
                        return finding("Sai thứ tự hành động.", number, b[0][0], code="order")
                    if wrong_origin(pair[0], lines[a[0][0]], a[0][1]):
                        return finding("Kiểm tra nơi xuất phát của " + obj + ".", number, a[0][0])
                    if bad_direction:
                        return finding(direction_note, number, b[0][0])
                    if len(a) > 1 or len(b) > 1:
                        return finding("Hành động lặp.", number, (a[1:] or b[1:])[0][0])

            if after := AFTER.match(body):
                action, prerequisite = after.groups()
                actor = None
                if prerequisite.endswith(" đồng ý"):
                    actor = prerequisite.removesuffix(" đồng ý")
                    prerequisite = "(?:(?:nói lời )?đồng ý|gật (?:đầu|đồng ý))"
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
                    detail = " Viết rõ ai bấm nút ghi âm sau khi được đồng ý." if actor and pattern == RECORD else ""
                    return finding(f"Thiếu hành động ‘{action}’." + detail)
                if actor and pattern == RECORD:
                    ready = next(iter(performed_by(scene, actor, prerequisite)), None)
                    recorder = next((m[1] for r in requirements.get("1", [])
                                     if (m := ASK.match(normalized(r))) and m[3] in ("thu", "ghi")), None)
                    if recorder and start not in performed_by(scene, recorder, RECORD):
                        return finding(f"Cần chính {recorder} bắt đầu thu.", number, start[0])
                    repeat = r"(?:bấm|nhấn|ấn|chạm) lại (?:vào )?nút (?:bắt đầu )?(?:thu|ghi)"
                    many = r"(?:hai|ba|bốn|năm|sáu|bảy|tám|chín|mười|[2-9]|\d{2,})"
                    times = rf"(?:liên tiếp )?(?:{many} lần|nhiều lần|lần (?:nữa|thứ {many}))"
                    if again := next(events(scene.action, rf"(?:{repeat}|{RECORD}(?: trên màn hình)? {times})"), None):
                        return finding("Chỉ bắt đầu thu một lần.", number, again[0])
                    if next(events(scene.action, TOUCH_START), None) and not recording_cue(body, actor):
                        return finding("Cần thấy thao tác bắt đầu thu hoặc kết quả cụ thể sau khi chạm.", number, start[0])
                if consent_scene is None and (not ready or ready >= start):
                    return finding("Chưa có tiền đề trước hành động.", number, start[0], code="order")
                if actor and pattern == RECORD:
                    if issue := recording_problem(scene, actor, body, start, finding):
                        return issue
            if target in (None, number) and (stop := STOP.search(rule)):
                actor, noun = stop.groups()
                before = motion_steps(lines)[:-1]
                setup = " ".join(before)
                trials = (attempted_movement(s, stop) for s in requirements[str(number)])
                trial = next(filter(None, trials), None)
                moved = initial_movement(scene, before, actor, noun, trial)

                evidence = ""
                if moved is None:
                    message = finding(f"Thiếu chuyển động của {noun} trước khi dừng.")
                elif not trial:
                    continue
                elif not (blocked := first_obstacle(setup, trial, noun, moved)):
                    message = finding("Thể hiện lần thử trước khi cho thấy trở ngại làm nhân vật dừng.")
                elif blocked <= moved:
                    evidence = lines[blocked[0]]
                    message = finding(f"Cho thấy lần thử ở câu {moved[0] + 1} trước trở ngại này. "
                                      "Giữ nguyên điểm dừng ở cuối.", position=blocked[0])
                else:
                    continue
                if trial and hints is not None and target == number:
                    # A stop alone does not tell the repair pass which earlier beats to restore.
                    detail = (f"Cảnh {number}. {trial} Viết rõ ai thử di chuyển {noun}. "
                              f"Ngay sau lần thử, cho thấy tác động của trở ngại lên chính {noun} "
                              "trước khi nhân vật dừng. Giữ nguyên điểm dừng của tác giả.")
                    hints.append(("order", trial, evidence, detail))
                return message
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


def handled_item(item):
    return rf"{re.escape(item)}(?: nhựa| gỗ| kim loại)?"


def repeated_lift(scene, stop) -> str | None:
    """Return the sentence that lifts the same prop again without a reset."""
    names = cast_names([scene])
    if len(names) != 1:
        return None
    actor = normalized(names[0])
    mark = re.match(rf"{re.escape(actor)} (?:đặt|hạ) {OBJECT}([\w ]+?) "
                    rf"{ADJACENT}\b", normalized(stop))
    if not mark:
        return None
    prop = OBJECT + handled_item(mark[1])
    grip = rf"cầm(?: lấy)? (?:quai|tay cầm|mép) {prop} (?:rồi|và) "
    verb = r"(?:nhấc|nâng)(?: lại)?"
    handling = rf"(?:(?:đưa tay )?{verb} {prop}|{grip}{verb} nó)"
    end = r"(?=[.,;!]|$| (?:rồi|và) )"
    lift = rf"{handling} (?:lên )?khỏi (?:mặt )?"
    surface = rf"([\w -]+?){end}"
    explicit = performed_by(scene, actor, lift + surface)
    # A bare lift still changes the state. Raising it higher is a continuation.
    # "On the table" names the current support without saying "off the table".
    implied = (rf"{handling}(?: trên (?:mặt )?{surface}| sang (?:một )?bên\b"
               rf"|(?: lên)?(?: lần nữa| lần thứ hai)?{end})")
    bare = set(performed_by(scene, actor, implied))
    lines = sentences(scene.action)
    repeated_at = None
    if bare:
        lowered = rf"(?:đặt|hạ) (?:lại )?{prop}(?: (?:trở )?lại)?"
        support = rf"(?!(?:một (?:chút|ít|phần|đoạn)|nửa)\b){surface}"
        rest = rf"(?: (?:lên|trên|vào|{ADJACENT}|xuống(?: trên)?) {support}| xuống{end})"
        resets = performed_by(scene, actor, lowered + rest)
        positions = sorted(bare.union(explicit))
        for left, right in zip(positions, positions[1:]):
            if (left in bare or right in bare) and not any(left < p < right for p in resets):
                repeated_at = right[0]
                break
    departures = {}
    for i, start in explicit:
        if repeated_at is not None and i >= repeated_at:
            break
        match = re.match(lift + surface, normalized(lines[i])[start:])
        if not match:
            continue
        origin = match[1]
        if origin in departures:
            back = (rf"(?:đặt|hạ) (?:lại )?{prop} (?:(?:trở )?lại )?(?:(?:lên|xuống)(?: trên)?|trên) "
                    rf"(?:mặt )?{re.escape(origin)}(?=[.,;!]|$| (?:rồi|và) )")
            if not any(departures[origin] < pos < (i, start) for pos in performed_by(scene, actor, back)):
                return lines[i]
        departures[origin] = i, start
    return lines[repeated_at] if repeated_at is not None else None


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


def named_release(stop):
    return re.fullmatch(rf"{ACTOR} (?:thả|buông) tay khỏi {OBJECT}([\w ]+?) (?:đã|vừa) đặt "
                        r"trước (?:mặt )?([\w ]+)", normalized(stop))


class PlacementIssue(NamedTuple):
    code: str
    line: int
    message: str


def missing_placement(scene, stop, texts):
    return placement_issue(scene, stop, texts) is not None


def placement_issue(scene, stop, texts) -> PlacementIssue | None:
    """A lifted object must come back to rest before the actor releases it."""
    def missing(line):
        return PlacementIssue("missing_action", line,
                              "Sau khi nhấc, viết rõ người đặt vật xuống đúng chỗ thành một hành động trước khi buông tay.")

    shared = re.match(r"([\w -]+?) (?:đã )?đứng vững\b.+ và (?:cả hai|hai người|họ) (?:cùng )?buông tay\b",
                      normalized(stop))
    if shared:
        prop = OBJECT + re.escape(shared[1])
        lift = rf"(?:nhấc|nâng) (?:bổng )?{prop}"
        lifts = list(events(scene.action, lift))
        # Lowering only part of the way leaves the object in the air, even with an implied object.
        complete = r"(?! (?:xuống )?(?:được )?(?:một (?:chút|ít|đoạn|phần)|nửa (?:chừng|đường))\b)"
        # Short references are unambiguous only when followed immediately by a landing surface.
        head, _, modifier = shared[1].partition(" ")
        if modifier and head in {"chậu", "khay", "kệ"} and not re.search(
                rf"\b{head} (?!{re.escape(modifier)}\b|xuống\b)", normalized(scene.action)):
            prop = rf"(?:{prop}|{OBJECT}{head}(?= xuống (?:sàn|nền|đất)\b))"
        placed = rf"(?:(?:đặt|hạ) {prop}(?! khác\b)|đặt đáy {prop}(?! khác\b)(?: \w+)? xuống){complete}"
        if lifts and not any(at > lifts[-1] for at in events(scene.action, placed)):
            # A dropped object name refers to the final lift only within the same movement.
            path = r"(?: lên|(?: \w+)? qua(?: (?!(?:và|rồi|để|nhưng)\b)\w+){1,6})?"
            implied = r" (?:rồi|và) (?:mang (?:vào|ra) )?(?:đặt|hạ) xuống"
            if lifts[-1] not in events(scene.action, lift + path + implied + complete):
                return missing(lifts[-1][0])

        # The author requires stability after the last move, even for an implicit placement.
        lines = sentences(scene.action)
        if normalized(scene.action).rstrip(".! ").endswith("dừng khi " + normalized(stop)):
            return None  # The cut-direction check already targets this instruction.
        stable = rf"(?:{prop} (?:đã )?đứng vững|(?:đặt|hạ) {prop} (?:đứng )?vững)"
        moves = events(scene.action, rf"(?:{MOVE} {prop}|{placed})")
        last = max([*lifts, *moves], default=(-1, -1))
        if not any(at >= last and not lines[at[0]].endswith("?") for at in events(scene.action, stable)):
            return PlacementIssue("closing_cue", -1, f"Thể hiện rõ {shared[1]} đứng vững trước khi buông tay.")
        return None
    release = named_release(stop)
    if not release:
        return None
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
        return PlacementIssue("release", -1, "Giữ đúng vật trong hành động buông tay ở cuối cảnh.")
    end = rf"(?=[.!;,]|$| (?:rồi|và) | trước khi {released}| (?:thật |một cách )?(?:nhẹ nhàng|chậm rãi|cẩn thận)\b)"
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
            return PlacementIssue("destination", explicit[-1][0],
                                  f"Sửa vị trí đặt {item} trên {lock[1]} trước {recipient} rồi mới buông tay.")
    carry = rf"cầm(?: lấy)? {prop}(?: đầy| vừa \w+)? (?:(?:rồi|và) )?đưa (?:một phần )?(?:tới|đến|qua|về phía)"
    lift = rf"(?:(?:nhấc|nâng) {prop}|{carry}(?: {target})?)"
    lifts = sorted(performed_by(scene, actor, lift) + _portion_moves(scene, actor, item, target))
    if not lifts:
        return None
    places = performed_by(scene, actor, put + destination)
    if places and places[-1] > lifts[-1]:
        return None
    # Resolve “nó” only in the same lift or immediately following sentence.
    i, start = lifts[-1]
    lines = sentences(normalized(scene.action))
    # A modifier of the lifted item can include a verb. Check the last
    # lift and its coordinated placement without borrowing a later state.
    if re.search(r"\b(?:đã|vừa|được)\b", lines[i][start:]):
        from app.application.scene_observations import collect

        cast = tuple(map(normalized, cast_names([scene], joined=True)))
        beats = [b for b in collect(lines[i], 1, cast, "action", None) if b.offset >= start and b.mode != "state"]
        if beats and beats[0].offset == start and beats[0].after == "lifted":
            for beat in beats:
                if beat.actors != (actor,) or beat.item != item or beat.link not in {"initial", "then"}:
                    break
                if beat.after == "placed" and re.fullmatch(destination, beat.destination):
                    return None
                if beat.after not in {"lifted", "moving"}:
                    break
    link = rf"(?: lên)?(?:[.] {re.escape(actor)}| (?:rồi|và))"
    if not re.match(rf"{lift}{link} (?:đặt|hạ) nó {destination}\b", " ".join(lines[i:i + 2])[start:]):
        return missing(i)


def observations(scene, number, *, field="action", block=None):
    """Analyze only the supplied field. A transition may flag leakage but never prove an action."""
    from app.application.scene_observations import collect

    if field not in {"action", "transition"}:
        return ()
    cast = tuple(map(normalized, cast_names([scene], joined=True)))
    text = getattr(scene, field, "")
    return tuple(collect(text, number, cast, field, block))
