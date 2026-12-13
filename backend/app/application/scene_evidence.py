"""Check explicit Vietnamese dependencies, without inferring events from goals or dialogue."""

import re

from app.application.review_opposition import normalized
from app.application.screenplay_composition import sentences


MOVE = r"(?:di chuyển|dịch chuyển|chuyển|dời|dịch|xê|đẩy|kéo|đưa)"
OBJECT = r"(?:(?:chiếc|cái|cuốn|quyển|tấm|một) )*"
ACTOR = r"([\w]+(?: [\w]+){0,3}?)"
PAIR = re.compile(
    rf"^{ACTOR} (chuyển|di chuyển|dời|dịch|kéo|đẩy|đặt|mở|đóng) {OBJECT}(\w+)\b"
    rf"[^.!?;]*? rồi (kéo|đẩy|đặt|mở|đóng|chuyển|dời) {OBJECT}(\w+)\b"
)
STOP = re.compile(rf"(?:kết|cắt|dừng) (?:ngay )?khi {ACTOR} dừng {MOVE} {OBJECT}(\w+)\b")
AFTER = re.compile(r"^chỉ ([\w ]+?) sau khi ([\w ]+)")
PENDING = re.compile(r"\b(?:chưa|không|sắp|sẽ|định|chuẩn bị|muốn|nói|hỏi|chờ|dừng)\b")
ADVERB = r"(?:(?:chậm rãi|nhẹ nhàng|bắt đầu|vừa|liền|đã|lại) )*"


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
    return rf"{action} {OBJECT}{noun}"


def dependency_problem(scenes, requirements, target=None, transitions=None):
    for number, scene in enumerate(scenes, 1):
        lines = sentences(scene.action)
        for requirement in requirements.get(str(number), []):
            rule = normalized(requirement)
            body = re.sub(r"^(?:(?:ở|trong|sang) )?cảnh \w+[:,]? ", "", rule)

            def finding(reason, at=None, position=-1, transition=None):
                at = at or number
                evidence = sentences(scenes[at - 1].action)
                quote = transition or (evidence[position] if evidence else "")
                field = "nhịp nối" if transition else f"câu {position + 1 if position >= 0 else len(evidence)}"
                return f"Cảnh {at}, {field} ‘{quote}’. {reason} Yêu cầu cảnh {number} ‘{requirement}’."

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
                    if a[0] >= b[0]:
                        return finding("Sai thứ tự hành động.", number, b[0][0])
                    if len(a) > 1 or len(b) > 1:
                        return finding("Hành động lặp.", number, (a[1:] or b[1:])[0][0])

            if target not in (None, number):
                continue
            if after := AFTER.match(body):
                action, prerequisite = after.groups()
                prerequisite = prerequisite.replace("đồng ý", "(?:đồng ý|gật đầu)")
                once = action.endswith(" một lần")
                action = action.removesuffix(" một lần")
                starts = list(events(scene.action, action))
                if once and len(starts) > 1:
                    return finding("Hành động lặp.", number, starts[1][0])
                start = starts[0] if starts else None
                ready = next(events(scene.action, prerequisite), None)
                if not start:
                    return finding(f"Thiếu hành động ‘{action}’.")
                if not ready or ready >= start:
                    return finding("Chưa có tiền đề trước hành động.", number, start[0])
            if stop := STOP.search(rule):
                actor, noun = stop.groups()
                if next(events(" ".join(lines[:-1]), movement("dịch", noun), actor), None) is None:
                    return finding(f"Thiếu chuyển động của {noun} trước khi dừng.")
    return None
