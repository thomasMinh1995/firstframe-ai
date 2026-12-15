"""Bound optional dialogue to people and work already present in a Vietnamese scene."""
import re

from app.application.review_opposition import contains, normalized
from app.application.scene_count import NUMBER, WORDS
from app.application.screenplay_composition import SILENCE, dialogue_key, sentences


SCOPE = re.compile(rf"\bcảnh ({NUMBER})\b")
QUIET = re.compile(r"\b(?:không thêm (?:lời )?thoại|chỉ (?:(?:có|dùng) )?(?:hành động|âm thanh|khoảng lặng)|giữ im lặng)\b")
FAMILY = {"mẹ", "ba", "bố", "cha", "con"}
PARENT = re.compile(r"\b(?:ba|bố|cha|mẹ)\b")
SELF = re.compile(r"\b(?:để|phần|tới lượt) (ba|bố|cha|mẹ|con)\b")
REPLY = re.compile(r"^(?:ừ|ừm|ờ|vâng|được|dạ|đúng rồi|nhất trí)(?:[,.!… ]|$)")
WORK = re.compile(
    r"\b(?:nhấc|nâng|ghì|giữ|kéo|gỡ|chà|mở|đóng|xỏ|luồn|khâu|chia|múc|đẩy|đặt|thả|buông|"
    r"bật|tắt|bấm|ấn|thu|ghi|trao|chuyển|dịch|dời|gập|bưng|rao|phát|nghe lại|dừng)\b"
)
ASIDE = re.compile(
    r'[:“”"()]|\b(?:điểm cắt|cắt|cảnh|máy quay|thời lượng|giây|trả lời|độc thoại|đứng dậy|'
    r'ra khỏi|bỏ đi|gọi về|lên đường|ngày mai|biết ơn|yêu thương|hy sinh)\b'
)


def applies(line, start, position):
    scope = list(SCOPE.finditer(line[:start]))
    if not scope:
        return True
    number = scope[-1][1]
    return (number.lstrip("0") == str(position + 1) if number.isdecimal() else WORDS[number] == position + 1)


def quiet_scene(texts, position, only_dialogue):
    for text in texts:
        for line in sentences(normalized(text)):
            rule = SILENCE.search(line) or QUIET.search(line) or only_dialogue.search(line)
            if (rule and applies(line, rule.start(), position)
                    and not re.search(r"\b(?:có thể|không cần|không bắt buộc) $", line[:rule.start()])):
                return True
    return False


def recording_windows(actions):
    recording = False
    for i, action in enumerate(actions, 1):
        text = normalized(action)
        if re.search(r"\b(?:bấm|nhấn|ấn) (?:nút )?dừng\b", text):
            recording = False
        elif re.search(r"\b(?<!chưa )(?<!không )(?:bắt đầu|bấm nút|nhấn nút) (?:thu|ghi)\b", text):
            recording = True
        if recording:
            yield i


def agreement_before_moving(texts, position, actions, available):
    for text in texts:
        for line in sentences(normalized(text)):
            match = re.search(r"\b(?:nói|bằng lời|trao đổi) .*?thống nhất .+? trước khi\b", line)
            if not match or not applies(line, match.start(), position):
                continue
            for i, action in enumerate(actions):
                if re.search(r"\b(?:nhấc|nâng|bưng|đếm nhịp|đưa .+? qua|di chuyển)\b", normalized(action)):
                    return {max((p for p in available if p <= i), default=-1)}
    return set()


def wrong_voice(text, voice, address):
    if voice not in FAMILY or address not in FAMILY:
        return False
    words = normalized(text)
    if any(w not in (voice, address) for w in PARENT.findall(words.replace("đến ba", "").replace("đếm ba", ""))):
        return True
    if re.search(r"\b(?:em|anh|tôi|mình tôi|tao|tớ|cháu)\b", words):
        return True
    if (who := SELF.search(words)) and who[1] != voice:
        return True
    call = re.search(r"(?:^|,\s*)(mẹ|ba|cha|bố|con)(?: ơi| ạ)?(?=[,!.?]|$)", words)
    return bool(call and call[1] != address)


def tasks(text):
    return set(WORK.findall(re.sub(r"\b(?:khóa kéo|dây kéo|đầu kéo|máy ghi âm)\b", "", normalized(text))))


COORDINATION = re.compile(r"\b(?:giữ|cầm|đỡ|đếm|nhịp|nhấc|nâng|bưng|bên|phía)\b")


def upcoming(action):
    # A past modifier of a prop is not a second chance to promise the same work.
    modifiers = r"đã|được|mới" if re.search(r"\bvừa .+? vừa\b", action) else r"đã|được|mới|vừa"
    return tasks(re.sub(rf"\b(?:{modifiers}) {WORK.pattern}", "", action))


def addressed_request(words, speaker, voice, address, cast, action):
    request = re.search(
        r"\b(mẹ|ba|bố|cha|con) (?:cứ )?(?:(?:vào|sang|lại|đến|qua) (?:đây )?)?(ngồi|cầm (?:lấy|lên)|thử \w+|\w+ thử)\b",
        words,
    )
    if not request or (words.endswith("?") and not re.search(r"\b(?:đi|nhé|giúp|được không)\b", words)):
        return True
    if request[1] not in {voice, address}:
        return False
    actor = speaker if request[1] == voice else next((n for n in cast if n != speaker), "")
    verb = request[2].removeprefix("thử ").split()[0]
    # The invited person may first approach the seat within the same action.
    approach = r"(?:(?:bước |đi )?(?:vào|tới|đến|lại|sang|qua) (?:và |rồi )?)?" if verb == "ngồi" else ""
    return bool(actor and re.match(
        rf"{re.escape(normalized(actor))} (?:(?:khẽ|từ từ|chậm rãi|đưa tay|cúi xuống) )?{approach}(?:thử )?{verb}\b", action))


def directs_lift(words, action, nod, address):
    cue = re.fullmatch(r"(mẹ|ba|bố|cha|con) (cứ )?(nhấc|nâng|bưng) đi[.!]?", words)
    if not cue or cue[1] != address or not (nod or cue[2]):
        return False
    return bool(re.match(
        rf"(?:cả hai|hai (?:người|mẹ con|ba con|bố con|cha con)|họ) (?:cùng )?{cue[3]}\b",
        normalized(action)))


def agreement_words(words, offer, next_action, *, nod=False, address=None):
    if ASIDE.search(words) or re.search(r"\b(?:đi về|từ chối|thôi|đừng|một mình|để lúc khác)\b", words):
        return False
    if not tasks(words) <= tasks(next_action) | {"nhấc", "nâng", "bưng", "giữ"}:
        return False
    if offer:
        if words.endswith("?"):
            return False
        if directs_lift(words, next_action, nod, address):
            return True
        confirms = REPLY.match(words) or re.search(
            r"\b(?:sẵn sàng|đồng ý|nhất trí|chờ|đợi|cùng (?:nhấc|nâng|bưng|giữ)|theo nhịp|cứ đếm)\b", words)
        return bool(confirms and not re.search(r"\b(?:chưa|không)\b", words)
                    and COORDINATION.search(offer + " " + words))
    if re.search(r"\b(?:chưa|không) (?:giữ|đỡ|nhấc|nâng|bưng|cùng)\b", words):
        return False
    return bool(not REPLY.match(words) and "cứ đếm đi" not in words
                and (COORDINATION.search(words) or re.search(r"\b(?:giúp|phụ)\b", words)))


def narrates(words, voice, next_action):
    for move in re.findall(r"\b(?:ngồi xuống|bước vào|bước ra|sẽ vào|sẽ ra)\b", words):
        if not contains(next_action, move.removeprefix("sẽ ")):
            return True
    if re.search(r"\b(?:để chuẩn bị|làm vậy là vì|vì (?:thương|yêu)|bước tiếp theo)\b", words):
        return True
    if words.endswith("?") or re.search(r"\b(?:nhé|nha|giùm|được không)\b", words):
        return False
    if not voice or not words.startswith(voice + " ") or not tasks(words):
        return False
    job = words[len(voice) + 1:].strip(".! ")
    if re.match(r"(?:sẽ|vừa|đang) ", job):
        return True
    # A short offer, question or request can precede the work. Repeating its wording adds no turn.
    return len(job.split()) >= 3 and contains(next_action, job)


def spoken_offer(text, speaker, source, slot):
    """Remove a copied label only on a self-offer in the assigned voice. Keep validation downstream."""
    voice = source["speaker_self_references"].get(speaker)
    if voice not in FAMILY or normalized(speaker) in FAMILY:
        return text
    echo = re.fullmatch(
        rf"{re.escape(speaker)} ((?:Đ|đ)ể {voice} ([^.,:;!?]+?) (?:ạ|nha|nhé|được không)[.!?])", text)
    if not echo:
        return text
    job = normalized(echo[2])
    if re.search(r"\b(?:rồi|và|sau đó|xong)\b", job):
        return text
    # A non-specific offer must refer to an object already seen, not a new event.
    if not WORK.match(job):
        offer = re.fullmatch(r"(?:tự )?lo (?:(?:chiếc|cái) )?(.+?) này", job)
        seen = [source["entry_state"], *(b["action"] for b in source["approved_beats"][:slot])]
        if not offer or not any(contains(s, offer[1]) for s in seen):
            return text
    return "Đ" + echo[1][1:]


def across_gesture(prior, speaker, slot, source):
    # A required exchange is validated as a pair. Cooperation can replace its own lead later.
    if len(prior) != 1 or source["required_coordination_after_action"]:
        return False
    if any(str(i) in source["cooperation"] for i in (slot - 1, slot)):
        return False
    return prior[0]["speaker"] != speaker and not REPLY.match(normalized(prior[0]["text"]))


OBSTRUCTION = re.compile(r"^([\w -]+?) (?:vẫn )?(?:bị )?(?:kẹt|mắc)\b")


def failed_attempt(words, speaker, voice, previous_actions):
    """A first-person complaint about a visible failure, never an offer to repeat it."""
    if voice not in FAMILY or not previous_actions:
        return False
    line = re.fullmatch(
        rf"(?:(?:cái|chiếc) ([\w -]+) này (?:cứng|chặt) quá nên )?{voice} "
        rf"({WORK.pattern}) (?:mãi|hoài|mấy lần) (?:mà )?không được[.!]?", words)
    if not line or tasks(words) != {line[2]}:
        return False
    # Bind the attempt to its subject and the obstruction to the same object.
    attempt = re.compile(
        rf"^{re.escape(normalized(speaker))} (?:(?:thở dài|hít sâu|cúi xuống) (?:và|rồi) )?"
        rf"(?:thử |dùng tay )?{line[2]} (.+)")
    prior = [normalized(s) for block in previous_actions for s in sentences(block)]
    for action, result in zip(prior, prior[1:]):
        performed = attempt.match(action)
        obstruction = OBSTRUCTION.match(result)
        if not performed or not obstruction or re.search(r"\b(?:không|chưa|sẽ|sắp|định)\b", obstruction[1]):
            continue
        target = re.split(r" (?:thêm |một )?lần\b", performed[1])[0].rstrip(".")
        subject = obstruction[1]
        if not (contains(target, subject) or (len(target.split()) >= 2 and contains(subject, target))):
            continue
        if not line[1] or (contains(subject, line[1]) and contains(target, line[1])):
            return True
    return False


def in_sequence(turn, slot, previous, source, reserved, *, coordinating=False, prior=(), previous_actions=()):
    speaker, text = turn["speaker"], turn["text"]
    words = normalized(text)
    voice = source["speaker_self_references"].get(speaker)
    address = source["speaker_addresses"].get(speaker)
    if wrong_voice(text, voice, address) or ASIDE.search(words):
        return False
    if any(contains(words, dialogue_key("", line)) for line in reserved):
        return False
    if any(contains(words, normalized(name)) for name in source["allowed_cast"] if " " in name or normalized(name) not in FAMILY):
        return False
    if not previous and REPLY.match(words):
        if not across_gesture(prior, speaker, slot, source):
            return False
        if voice in {"ba", "bố", "cha", "mẹ"} and re.match(r"^(?:dạ|vâng),? con\b", words):
            return False
    if previous and (previous[-1]["speaker"] == speaker or REPLY.match(normalized(previous[0]["text"]))):
        return False
    if len(previous) >= 2:
        return False
    beats = source["approved_beats"]
    next_action = normalized(beats[slot]["action"])
    work = tasks(words)
    required = slot in source["required_coordination_after_action"]
    if required:
        action = beats[slot + 1]["action"] if coordinating else next_action
        offer = normalized(previous[0]['text']) if previous else None
        if not agreement_words(words, offer, action, address=address):
            return False
    elif not addressed_request(words, speaker, voice, address, source["allowed_cast"], next_action):
        return False
    if not required:
        words = REPLY.sub("", words).lstrip(",.!… ")
    if not required and narrates(words, voice, next_action):
        return False
    if work and not required and re.search(r"\b(?:mãi|hoài|mấy lần) (?:mà )?không được\b", words):
        return failed_attempt(words, speaker, voice, previous_actions)
    if work and not required and not work <= upcoming(next_action):
        return False
    if work and re.search(r"\b(?:đã|xong|rồi đấy)\b", words):
        return False
    if work and not required:
        if SELF.search(words) and not next_action.startswith(normalized(speaker) + " "):
            return False
        if re.match(r"^(?:mẹ|ba|cha|bố|con) ", words):
            other = next((v for v in source["allowed_cast"] if v != speaker), "")
            actor = speaker if words.split()[0] == voice else other
            if not contains(next_action, normalized(actor)) and not re.search(r"\b(?:hai|cùng)\b", next_action):
                return False
    return True
