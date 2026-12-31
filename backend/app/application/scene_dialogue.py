"""Bound optional dialogue to people and work already present in a Vietnamese scene."""
import re

from app.application.review_opposition import contains, normalized
from app.application.scene_count import NUMBER, WORDS
from app.application.screenplay_composition import SILENCE, dialogue_key, sentences


SCOPE = re.compile(rf"\bcảnh ({NUMBER})\b")
QUIET = re.compile(r"\b(?:không thêm (?:lời )?thoại|chỉ (?:(?:có|dùng) )?(?:hành động|âm thanh|khoảng lặng)|giữ im lặng)\b")
FAMILY = {"mẹ", "ba", "bố", "cha", "con"}
PARENT = re.compile(r"\b(?:ba|bố|cha|mẹ)\b")
LIFT_COUNT = re.compile(r"một, ?hai, ?ba, ?(nhấc|nâng|bưng)(?: lên)?[.!]", re.I)
# Only mask a complete count for voice checks. A separate "ba" can still be an address.
COUNTED_THREE = re.compile(r"\bđếm (?:một hai |một, ?hai, ?)ba(?=$|[,.!?…]| (?:rồi|thì|nhé|nha|xong|là)\b)")
SELF = re.compile(r"\b(?:để|phần|tới lượt) (ba|bố|cha|mẹ|con)\b")
REPLY = re.compile(
    r"^(?:(?:ừ|ừm|ờ|vâng|được|dạ|đúng rồi|nhất trí)(?:[,.!… ]|$)|"
    r"chắc chắn rồi(?:,? (?:thưa )?(?:ba|cha|bố|mẹ|con))?(?: ạ)?[.!…]?$)"
)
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
            scope = SCOPE.match(line)
            if (scope and re.fullmatch(r"[, :] *im lặng[.!]?", line[scope.end():])
                    and applies(line, scope.end(), position)):
                return True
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


def requires_agreement(texts, position):
    return any(applies(line, m.start(), position) for text in texts for line in sentences(normalized(text))
               if (m := re.search(r"\b(?:nói|bằng lời|trao đổi) .*?thống nhất .+? trước khi\b", line)))


TRANSFER = re.compile(r"\b(?:nhấc|nâng|bưng|đếm nhịp|đưa .+? qua|di chuyển)\b")


def proposed_lift(action):
    # A narrated request describes speech, not the physical lift that follows.
    lead, _, offer = normalized(action).partition(" đề nghị ")
    request = re.match(r"(?:mẹ|ba|bố|cha|con|cả hai|hai người) (?:cùng )?(?:nhấc|nâng|bưng)\b", offer)
    return bool(request and not TRANSFER.search(lead) and not TRANSFER.search(offer, request.end()))


def agreement_before_moving(texts, position, actions, available):
    if requires_agreement(texts, position):
        for i, action in enumerate(actions):
            if proposed_lift(action):
                continue
            if TRANSFER.search(normalized(action)):
                return {max((p for p in available if p <= i), default=-1)}
    return set()


def wrong_voice(text, voice, address):
    if voice not in FAMILY or address not in FAMILY:
        return False
    words = COUNTED_THREE.sub("đếm 3", normalized(text))
    if LIFT_COUNT.fullmatch(words):
        return False
    if any(w not in (voice, address) for w in PARENT.findall(words.replace("đến ba", "").replace("đếm ba", ""))):
        return True
    if re.search(r"\b(?:em|anh|tôi|mình tôi|tao|tớ|cháu)\b", words):
        return True
    if re.fullmatch(r"(mẹ|ba|bố|cha|con) (?:giữ|đỡ|nhấc|nâng|bưng) (?:.* )?(?:giúp|cùng) \1(?: nhé)?[.!?]?", words):
        return True
    if (who := SELF.search(words)) and who[1] != voice:
        return True
    call = re.search(r"(?:^|,\s*)(mẹ|ba|cha|bố|con)(?: ơi| ạ)?(?=[,!.?]|$)", words)
    return bool(call and call[1] != address)


def tasks(text):
    tools = r"(?:khóa|dây|đầu|cái|chiếc|cây) kéo|máy ghi âm|lấy (?:cây )?kim khâu(?= cho\b)"
    return set(WORK.findall(re.sub(rf"\b(?:{tools})\b", "", normalized(text))))


COORDINATION = re.compile(r"\b(?:giữ|cầm|đỡ|đếm|nhịp|nhấc|nâng|bưng|bên|phía)\b")


def upcoming(action):
    # A past modifier of a prop is not a second chance to promise the same work.
    modifiers = r"đã|được|mới" if re.search(r"\bvừa .+? vừa\b", action) else r"đã|được|mới|vừa"
    return tasks(re.sub(rf"\b(?:{modifiers}) {WORK.pattern}", "", action))


def addressed_request(words, speaker, voice, address, cast, action):
    request = re.search(
        r"\b(mẹ|ba|bố|cha|con) (?:cứ )?(?:(?:vào|sang|lại|đến|qua) (?:đây )?)?(ngồi|cầm (?:lấy|lên|đi)|thử \w+|\w+ thử)\b",
        words,
    )
    if not request or (words.endswith("?") and not re.search(r"\b(?:đi|nhé|giúp|được không)\b", words)):
        return True
    if request[1] not in {voice, address}:
        return False
    actor = speaker if request[1] == voice else next((n for n in cast if n != speaker), "")
    verb = request[2].removeprefix("thử ").split()[0]
    if request[2] == "cầm đi":
        verb = r"(?:cầm|nhận|đón lấy|đỡ lấy)"
    # The invited person may first approach the seat within the same action.
    approach = r"(?:(?:bước |đi )?(?:vào|tới|đến|lại|sang|qua) (?:và |rồi )?)?" if verb == "ngồi" else ""
    return bool(actor and re.match(
        rf"{re.escape(normalized(actor))} (?:(?:khẽ|từ từ|chậm rãi|đưa tay|cúi xuống) )?{approach}(?:thử )?{verb}\b", action))


def directs_lift(words, action, nod, address):
    cue = re.fullmatch(r"(mẹ|ba|bố|cha|con) (cứ )?(nhấc|nâng|bưng) đi[.!]?", words)
    if not cue or cue[1] != address or not (nod or cue[2]):
        return False
    motion = r"(?:nhấc|nâng)" if cue[3] in {"nhấc", "nâng"} else cue[3]
    return bool(re.match(
        rf"(?:cả hai|hai (?:người|mẹ con|ba con|bố con|cha con)|họ) (?:cùng )?{motion}\b",
        normalized(action)))


DIVIDED_LIFT = re.compile(
    r"(con|bố|ba|cha|mẹ) giữ (?:(?:mép|đầu|cạnh) )?bên (này|kia) để "
    r"(con|bố|ba|cha|mẹ) (?:nhấc|nâng|bưng) bên (này|kia)[.!]", re.I)


# A spoken assignment of both sides and a shared lift time is itself a confirmation.
TIMED_LIFT = re.compile(
    r"(con|bố|ba|cha|mẹ) (?:cứ )?(?:từ từ )?giữ (?:mép|đầu|cạnh|vành) bên (này|kia) để "
    r"(con|bố|ba|cha|mẹ) (?:nhấc|nâng|bưng) bên (này|kia) (?:lên )?cùng lúc[.!]", re.IGNORECASE)


def agreement_words(words, offer, next_action, *, nod=False, address=None):
    if ASIDE.search(words) or re.search(r"\b(?:đi về|từ chối|thôi|đừng|một mình|để lúc khác)\b", words):
        return False
    if not tasks(words) <= tasks(next_action) | {"nhấc", "nâng", "bưng", "giữ"}:
        return False
    if offer:
        if words.endswith("?"):
            return False
        if nod and address and re.fullmatch(
                rf"{re.escape(address)} (?:cứ )?đếm đi để (?:mẹ|ba|bố|cha|con) (?:nhấc|nâng|bưng) cùng[.!]?", words):
            return True
        if nod and address and words.startswith(address + " ") and words.endswith((" cùng lúc.", " cùng lúc!")):
            left, _, right = words.partition(" để ")
            if not set(words.split()) & {"chưa", "không", "định", "đã", "vừa", "đang"}:
                return bool(COORDINATION.search(left) and tasks(right) & {"nhấc", "nâng", "bưng"})
        if timed := TIMED_LIFT.fullmatch(words):
            return timed[1] == address and timed[1] != timed[3] and timed[2] != timed[4]
        if split := DIVIDED_LIFT.fullmatch(words):
            return nod and split[1] == address and split[1] != split[3] and split[2] != split[4]
        if directs_lift(words, next_action, nod, address):
            return True
        if nod and address and re.fullmatch(
                rf"{re.escape(address)} (?:nhấc|nâng|bưng) cùng (?:mẹ|ba|bố|cha|con) nhé[.!]?", words):
            return True
        confirms = REPLY.match(words) or re.search(
            r"\b(?:sẵn sàng|đồng ý|nhất trí|chờ|đợi|cùng (?:nhấc|nâng|bưng|giữ)|theo nhịp|cứ đếm|"
            r"(?:nhấc|nâng|bưng) cùng (?:mẹ|ba|bố|cha|con) nhịp này)\b", words)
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


# A comment on a visible result needs more than a mention of the tool. An
# invitation to do the work, a question or a memory is not such a comment.
OBSERVATION = re.compile(
    r"^(?P<item>đường kim|đường may|mũi khâu|mũi may|nút thắt|nếp gấp)"
    r"(?: (?:của )?(?P<owner>mẹ|ba|bố|cha|con))?(?: này)?"
    r" (?:(?:vẫn|thật|đã|rất|còn|không|chưa) )*(?:đẹp|khéo|đều|chắc|chặt|lỏng|thẳng|lệch|gọn|ngay ngắn)\b"
)


def performed_by(verb, actor, beats, cast):
    title = actor.split()[0]
    names = [normalized(actor)]
    if title in ("Ông", "Bà") and sum(n.split()[0] == title for n in cast) == 1:
        names.append(normalized(title))
    work = re.compile(rf"(?:{'|'.join(map(re.escape, names))}) (?:khẽ |chậm rãi )?(?:{verb})\b")
    failed = re.compile(r"\b(?:không được|không thành|bất thành|chưa được|thất bại|nhưng không)\b")
    return any(work.match(text) and not failed.search(text)
               for beat in beats for s in sentences(beat["action"]) if (text := normalized(s)))


def _performed(item, actor, beats, cast):
    verb = {
        "nút thắt": r"(?:thắt|buộc) (?:một )?nút",
        "nếp gấp": r"gấp (?!gáp)",
    }.get(item, r"(?:khâu|may) (?!mắn)|(?:luồn|đưa|đâm) (?:mũi )?kim (?:qua lại )?(?:xuyên )?qua (?!lỗ kim)")
    return performed_by(verb, actor, beats, cast)


def observation_slot(turn, slot, source, turns):
    """Keep an optional observation or defer it over just its cause. Never cross another line."""
    words = normalized(turn["text"])
    match = OBSERVATION.match(words)
    if not match or "?" in words or re.search(r"\b(?:trước kia|ngày xưa|hồi đó|hôm qua|ngày trước)\b", words):
        return slot
    beats = source["approved_beats"]
    cast = source["allowed_cast"]
    voices = source["speaker_self_references"]
    actors = [n for n in cast if not match["owner"] or voices.get(n) == match["owner"]]
    if any(_performed(match["item"], n, beats[:slot], cast) for n in actors):
        return slot
    if (slot + 1 not in source["dialogue_after_action"] or source["required_coordination_after_action"]
            or any(str(i) in source["cooperation"] for i in (slot, slot + 1))
            or sum(t.after_action == slot for t in turns) != 1):
        return None
    adjacent = [t for t in turns if t.after_action == slot + 1]
    if len(adjacent) > 1 or any(t.speaker == turn["speaker"] or REPLY.match(normalized(t.text)) for t in adjacent):
        return None
    if any(_performed(match["item"], n, beats[slot:slot + 1], cast) for n in actors):
        return slot + 1
    return None


# A listener can be told that their current grip is right. The same words
# before the grip must not pass the ordinary check for upcoming work.
CONFIRM_GRIP = re.compile(
    r"(?P<who>mẹ|ba|bố|cha|con) (?P<work>giữ|ghì) (?:(?:chặt(?: tay)?|chắc(?: tay)?|nhẹ) )?"
    r"(?:thế(?: này)?|như (?:thế|vậy|vầy)|vậy) là (?:ổn|vừa|được|đúng)(?: rồi)?[.!…]?"
)
GRIP_OBJECT = re.compile(
    r"(?:(?:chặt|chắc|nhẹ|nguyên) )?(?:(?:một|hai|cả hai|cái|chiếc) )?"
    r"(?:đầu|mép|góc|bên|vạt|tà|nắp|miệng|quai|cán|viền|vành|thân|đáy|dây|nan|"
    r"tấm|miếng|áo|vải|khung|chậu|bát|tô|đĩa|khay|hộp)\b(?: [\w-]+){0,7}"
)
RELEASE = re.compile(
    r"\b(?:chưa|chẳng|đừng|không|rồi|nhưng|xong|thôi|và|sau|vừa|đã|thả|buông|nhả|rời|"
    r"rút|lùi|bỏ|tuột|trượt|đổi|lại|thất bại|ngừng|được|nhớ|tưởng|đến|tới|chốc lát|một lúc)\b"
)


def current_grip(match, slot, source, speaker):
    """Use only the immediately preceding approved action. Do not infer from earlier dialogue."""
    cast = source["allowed_cast"]
    if (len(cast) != 2 or speaker not in cast or slot not in source["dialogue_after_action"]
            or slot <= 0 or slot >= len(source["approved_beats"]) or str(slot) in source["cooperation"]
            or slot in source["required_coordination_after_action"]):
        return False
    listener = next(n for n in cast if n != speaker)
    voices, addresses = source["speaker_self_references"], source["speaker_addresses"]
    if (addresses.get(speaker) != match["who"] or voices.get(listener) != match["who"]
            or voices.get(speaker) not in FAMILY - {match["who"]}):
        return False
    action = normalized(source["approved_beats"][slot - 1]["action"]).removesuffix(".")
    actor, work = re.escape(normalized(listener)), match["work"]
    grip = re.fullmatch(rf"{actor} (?:(?:đang|vẫn|vẫn đang) )?{work} (.+)", action)
    if not grip or RELEASE.search(action):
        return False
    obj, purpose, partner = grip[1].partition(" để ")
    if (not GRIP_OBJECT.fullmatch(obj) or tasks(obj)
            or re.search(r"\b(?:tay|gối|chân|mắt|cằm|ngón|vai|tai|hàng)\b", obj)):
        return False
    # The listener may be holding an edge for the speaker to work on it.
    return not purpose or bool(re.fullmatch(
        rf"{re.escape(normalized(speaker))} (?:luồn|khâu|xỏ|may|gỡ|kéo|gập|chỉnh|đặt)(?: [\w-]+){{1,10}}",
        partner))


MOVE = r"(?:dịch|dời|chuyển)"
SELF_MOVE = re.compile(rf"^(?:(?:mẹ|ba|bố|cha|con),? )?để (?:mẹ|ba|bố|cha|con) {MOVE}\b")


def offers_move(words, speaker, voice, address, slot, source, action):
    """In 'Mẹ để con ...', the first word addresses the listener, not the actor."""
    cast = source["allowed_cast"]
    if (voice not in FAMILY or address not in FAMILY - {voice} or len(cast) != 2 or speaker not in cast
            or slot not in source["dialogue_after_action"] or str(slot) in source["cooperation"]):
        return False
    listener = next(n for n in cast if n != speaker)
    if source["speaker_self_references"].get(listener) != address:
        return False
    # Bind the whole prop phrase to the immediate move. The speaker may point,
    # but cannot add a destination, another task or a second attempt.
    offer = re.fullmatch(
        rf"(?:{address},? )?để {voice} {MOVE} (?:(?:cái|chiếc) )?([\w-]+(?: [\w-]+){{0,3}}?)"
        r"(?: sang (?:đây|kia|(?:bên|phía) (?:này|kia)))?(?: cho (?:sáng|rộng|thoáng|tiện|gọn))?"
        r"(?: nhé| nha| ạ)?[.?!]?", words)
    if (not offer or tasks(offer[1]) or re.search(r"\b(?:không|chưa|lại|lần nữa|định)\b", action)
            or len(re.findall(rf"\b{MOVE}\b", action)) != 1):
        return False
    return bool(re.match(
        rf"{re.escape(normalized(speaker))} {MOVE} (?:(?:cái|chiếc) )?{re.escape(offer[1])} "
        r"(?:khỏi|sang|về|đến|tới|ra|vào) (?:vị trí|lối|chỗ|cạnh|góc|đầu|cuối|phía|mép|sát|đây|kia|"
        r"trái|phải|bên|trên|dưới|gần|xa|trước|sau|bàn|kệ|tủ|phòng|bếp)\b", action))


def agreed_grip(words, speaker, voice, slot, source, action):
    # The cooperation cue itself calls "ghì" a hold. Match the entire cue and
    # its action, not another participant or a prop sharing its first word.
    cue = source["cooperation"].get(str(slot))
    part = re.match(rf"{re.escape(normalized(speaker))} ghì ([\w -]+?) để ", action)
    return bool(part and isinstance(cue, dict) and voice in FAMILY and cue.get("speaker") == speaker
                and cue.get("verb") == "giữ" and cue.get("prop") == part[1].split()[0]
                and words == normalized(cue.get("line", "")) == f"{voice} giữ {part[1]} nhé.")


def unsupported_handover(words, speaker, voice, address, before, after, cast):
    if len(cast) != 2 or speaker not in cast or voice not in FAMILY or address not in FAMILY - {voice}:
        return False
    listener = next(name for name in cast if name != speaker)
    other, actor = re.escape(normalized(listener)), re.escape(normalized(speaker))
    # An offer to fetch the very item just picked up is too late.
    unit = r"(?:cái |chiếc |cây )?"
    fetch = re.fullmatch(rf"để {voice} lấy {unit}([\w ]+?) cho {address}(?: nhé| nha| ạ)?[.!…]?", words)
    if fetch:
        held = rf"{other} (?:đang |vừa )?(?:cầm|nắm|giữ) "
        pair = r"(?:(?:[\w-]+ ){1,4}và )?"
        held_item = re.match(held + pair + unit + re.escape(fetch[1]) + r"\b(?! khác\b)", before)
        if held_item and not re.search(r"\b(?:trao|đưa|đặt|thả|trả|buông|bỏ)\b", before[held_item.end():]):
            return True
    take = r"(?:nhận(?! (?:ra|thấy|xét|lời|định|biết)\b)|đón lấy|đỡ lấy)"
    if re.fullmatch(
        rf"{address} (?:cứ )?cầm (?:hộ|giùm|giúp)(?: {voice})?(?: nhé| nha| với| ạ| được không)?[.!?…]?", words
    ):
        return not re.match(rf"{other} (?:đưa tay )?(?:cầm|giữ|{take})\b", after)
    # The giver's offer and the recipient's request share a single transfer.
    if re.fullmatch(rf"(?:để )?{voice} (?:đưa|trao)(?: cho)? {address}(?: nhé| nha| ạ)?[.!…]?", words):
        actor, other = other, actor
    elif not re.fullmatch(
        rf"(?:{address} )?đưa (?:cho )?{voice} xem(?: nào| với| nhé| nha| ạ)?[.!…]?", words
    ):
        return False
    receive = rf"{actor} (?:đưa tay )?(?:cầm lấy|{take})\b"
    return bool(re.match(receive, before) and not re.match(rf"(?:{other} (?:đưa|trao)\b|{receive})", after))


def resolved_obstruction(words, action, cast):
    if (words.endswith("?") or re.search(r"\b(?:vừa nãy|lúc nãy|khi nãy|hôm qua|lúc trước|hồi trước)\b", words)
            or not re.match(r"nó (?:bị |(?:vẫn|còn) (?:bị )?)(?:kẹt|mắc)(?: hẳn)?(?: ở | vào | rồi|[.!]|$)", words)):
        return False
    if re.search(r"\b(?:chưa|không|đừng|thử|định|nhưng|muốn|lại|chẳng|sẽ|vẫn|hỏi|nhờ|bảo)\b", action):
        return False
    return any(re.fullmatch(
        rf"{re.escape(normalized(person))} (?:[\w -]+ (?:và|rồi) )?gỡ [\w -]+ khỏi [\w -]+\.", action)
        for person in cast)


# Only a claimed result needs an earlier demonstration. A question, memory or
# offer must remain possible while the characters are preparing the prop.
_MOVING_PROP = r"khóa(?: kéo)?|dây kéo|con trượt|ngăn kéo|cánh cửa|bánh xe|bánh răng|ròng rọc"
_MOTION = r"trượt|chạy|lăn|quay"
_OUTCOME = re.compile(
    rf"(?:(?:bây )?giờ(?: thì)? )?(?:(?:cái |chiếc )?(?P<prop>{_MOVING_PROP}|nó) )?"
    rf"(?:đã )?(?P<verb>{_MOTION}|qua(?= được ))(?: qua)?"
    r"(?: (?:rất )?(?:được|mượt(?: mà)?|nhẹ(?: nhàng)?|êm(?: ru)?|trơn(?: tru)?|dễ dàng)(?: lắm)?)? rồi"
    r"(?: (?:đấy|đó|đây|này|nhé|con|mẹ|ba|bố|ạ))*[.!…]*"
)
_TRIAL = re.compile(
    rf"(?:cái |chiếc )?(?P<prop>{_MOVING_PROP}) (?:đã |vừa |lại |vẫn |không |chưa )*"
    rf"(?P<verb>{_MOTION})\b"
)
_SETBACK = (rf"(?:(?:rồi )?(?:lại )?(?:bị )?(?:kẹt|mắc)|(?:rồi |lại )dừng"
            rf"|(?:rồi )?(?:không|chưa) (?:{_MOTION}))")


def _trials(beats, claim):
    named = (claim["prop"] or "").replace("khóa kéo", "khóa")
    split = rf"(?<=[.!?,;]) | (?:và|rồi) (?=(?:chiếc |cái )?(?:{_MOVING_PROP}) )"
    for beat in beats:
        # A comma before a setback still belongs to the trial it qualifies.
        action = re.sub(rf"[,;] (?=(?:nhưng|{_SETBACK})\b)", " ", normalized(beat["action"]))
        for clause in re.split(split, action):
            trial = _TRIAL.match(clause)
            if not trial or "?" in clause:
                continue
            prop = trial["prop"].replace("khóa kéo", "khóa")
            if named not in ("", "nó", prop):
                continue
            if claim["verb"] == "qua":
                if not re.match(r" qua\b", clause[trial.end():]):
                    continue
            elif trial["verb"] != claim["verb"]:
                continue
            outcome = re.sub(r"\bqua (?:chỗ|đoạn|điểm) (?:kẹt|mắc)\b", "qua", clause)
            yield prop, not re.search(rf"\b(?:không|chưa|nhưng|thì|chăng|{_SETBACK})\b", outcome)


def premature_result(words, beats, slot):
    claim = _OUTCOME.fullmatch(words)
    if not claim:
        return False
    # Look across preparatory beats. A demonstrated result may be mentioned
    # before the same test is repeated, but an earlier failed attempt cannot.
    trial = next(_trials(beats[slot:], claim), None)
    previous = list(_trials(beats[:slot], claim))
    if trial:
        return not dict(previous).get(trial[0], False)
    # A final failed attempt still contradicts success. Leave unrelated lines alone.
    return bool(previous) and not previous[-1][1]


def pending_result(turn, slot, source):
    """An optional result needs a demonstration, not just a planned trial or a question."""
    claim = _OUTCOME.fullmatch(normalized(turn["text"]))
    if not claim:
        return False
    beats = source["approved_beats"]
    if any(_trials(beats, claim)):
        return False  # in_sequence handles the relative order and failed trials.
    action = normalized(beats[slot]["action"])
    if claim["prop"] not in (None, "nó") and not contains(action, claim["prop"]):
        return False
    words = set(action.rstrip(".!?").split())
    return (("?" in action and claim["verb"] in words)
            or ("thử" in words and bool(words & {"định", "muốn", "sẽ", "chưa"})))


def evidence_slot(turn, slot, source):
    """Use only the action just performed or the first demonstration still to come."""
    words = normalized(turn["text"])
    beats = source["approved_beats"]
    if not 0 < slot < len(beats) or REPLY.match(words):
        return None
    if claim := _OUTCOME.fullmatch(words):
        if not premature_result(words, beats, slot):
            return None
        for index in range(slot, len(beats)):
            trials = list(_trials(beats[index:index + 1], claim))
            if trials:
                return index + 1 if len(trials) == 1 and trials[0][1] else None
        return None

    speaker = turn["speaker"]
    voice = source["speaker_self_references"].get(speaker)
    if voice not in FAMILY or not words.startswith(voice + " "):
        return None
    # A short request in the speaker's own voice. Never strip a different object,
    # negation, or another instruction to make an offer fit.
    job = words[len(voice) + 1:].rstrip(".!?…")
    if job.endswith(" ạ"):
        job = job[:-2]
    task, _, ending = job.rpartition(" ")
    work = WORK.match(task)
    if not work or ending not in ("nhé", "nha") or len(WORK.findall(task)) != 1:
        return None
    from app.application.scene_evidence import events

    action = beats[slot - 1]["action"]
    if "?" in action or work[0] in upcoming(normalized(beats[slot]["action"])):
        return None
    # If an object is named, require the complete acted phrase, not a prefix of another object.
    job = re.escape(task) + (r"(?=[.,;!]|$)" if task != work[0] else "")
    cast = tuple(map(normalized, source["allowed_cast"]))
    positions = list(events(action, job, normalized(speaker), cast=cast))
    return slot - 1 if len(positions) == 1 else None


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
    if (slot and re.search(r"\b(?:ra (?:dấu|hiệu)|làm (?:dấu )?hiệu) dừng\b", normalized(beats[slot - 1]["action"]))
            and re.search(r"\bdừng\b.*\btheo (?:đúng )?dấu tay\b", normalized(beats[slot]["action"]))):
        return False
    if grip := CONFIRM_GRIP.fullmatch(REPLY.sub("", words).lstrip(",.!… ")):
        return current_grip(grip, slot, source, speaker)
    next_action = normalized(beats[slot]["action"])
    work = tasks(words.removeprefix("mũi khâu ") if OBSERVATION.match(words) else words)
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
    if not required and (narrates(words, voice, next_action) or premature_result(words, beats, slot)):
        return False
    if work and not required and re.search(r"\b(?:mãi|hoài|mấy lần) (?:mà )?không được\b", words):
        return failed_attempt(words, speaker, voice, previous_actions)
    if not required and SELF_MOVE.match(words):
        return offers_move(words, speaker, voice, address, slot, source, next_action)
    if not required and slot > 0:
        before, cast = normalized(beats[slot - 1]["action"]), source["allowed_cast"]
        if (beats[slot].get("phase") == "end" and beats[slot].get("reaction_slots") == 0
                and re.match(r"(?:tiếng|âm thanh|âm đầu)\b", next_action)
                and re.search(r"\b(?:bật|chạm|ấn|bấm|nhấn|gõ|đánh)\b", before)
                and not re.search(r"\b(?:định|chưa|không|sẽ|muốn)\b", before)):
            return False
        if (resolved_obstruction(words, before, cast)
                or unsupported_handover(words, speaker, voice, address, before, next_action, cast)):
            return False
    if work and not required and not work <= upcoming(next_action):
        return work == {"giữ"} and agreed_grip(normalized(text), speaker, voice, slot, source, next_action)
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
