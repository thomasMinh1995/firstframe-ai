"""Resolve a named contribution inside one task. No new event, speech or actor."""
import re

from app.application.author_sequence import NON_EVENT
from app.application.outline_cuts import NUMBERED_SCENE, OBJECT_CLASSIFIER, PLACEMENT
from app.application.review_opposition import contains, normalized
from app.application.screenplay_composition import cast_names, sentences


ROLES = {"ông", "bà", "mẹ", "cha", "ba", "bố"}
GRIP = re.compile(
    r"(?P<name>\w+(?: \w+){0,2}?) (?:(?:đưa|dùng) (?:một |hai )?(?:ngón )?tay )?"
    r"(?:chủ động |khẽ |liền )?(?P<hold>giữ|ghì|nắm|đỡ|cầm)(?: chặt| lấy| nhẹ)? (?:phần )?"
    r"(?P<part>(?:mép|vạt|nẹp|mặt|đầu|quai) [\w-]+)", re.I
)
UNCERTAIN = re.compile(r"\b(?:chưa|sẽ|không|đã|xong|định|sắp|ngừng|dừng|lại lần|lần nữa)\b", re.I)


def forbidden(text, author, *, present=""):
    return any(contains(text, term) and not contains(present, term) for a in author for term in re.findall(
        r"\b(?:không (?:để |cho |thêm )?|cấm |tránh )([^.!?,;]+)", normalized(a)))


def _contact_forbidden(grip, author, *, qualifier=""):
    """A modifier or a reference to a part must not evade a ban on touching the object."""
    who = re.escape(normalized(grip["name"]))
    action = re.escape(normalized(grip["hold"]))
    part = normalized(grip["part"])
    item = re.escape(part.split()[-1])
    tail = rf"(?: {re.escape(qualifier)})?" if qualifier else ""
    veto = re.compile(
        rf"(?:(?:không|tránh|cấm) (?:(?:để|cho) )?(?:{who} )?|{who} không (?:được )?)"
        rf"(?:{action}(?: lấy| nhẹ| chặt)?|(?:đụng|chạm)(?: tay)?(?: vào)?) "
        rf"(?:phần |chiếc |cái )?(?:{re.escape(part)}|{item}){tail}[.!]?"
    )
    return any(veto.fullmatch(normalized(line)) for text in author for line in sentences(text))


def _recipient(name, opening):
    return (all(part.istitle() for part in name.split()) and
            any(re.match(rf"^{re.escape(normalized(name))}[ ,]", normalized(s)) for s in sentences(opening)))


def _helper(name, work):
    words = normalized(name).split()
    return (0 < len(words) <= 3 and words[0] in ROLES and not UNCERTAIN.search(name)
            and contains(work, normalized(name)))


def _same_work(description, work, base):
    """A conjunction such as 'while' must refer to this worker doing this task."""
    match = re.fullmatch(r"(\w+(?: \w+){0,2}?) ((?:chà|khâu|buộc|gỡ) .+)", normalized(description))
    if not match:
        return False
    actor, act = match.groups()
    if not _helper(actor, base):
        return False
    if not normalized(work).startswith(actor + " "):
        # A title alone can resume a single named helper, never a different one.
        title, _, name = actor.partition(" ")
        people = {normalized(m[0]) for m in re.finditer(rf"\b{title} \w+", base, re.I)
                  if m[0].split()[-1].istitle()}
        if not name or people != {actor} or not normalized(work).startswith(title + " "):
            return False
    simplified = re.sub(r"\b(?:một|chiếc|cái) ", "", normalized(work).rstrip("."))
    action = re.sub(r"\b(?:một|chiếc|cái) ", "", act)
    return simplified.endswith(" " + action) and not UNCERTAIN.search(work)


def _placed(line):
    match = PLACEMENT.search(line)
    if match and not line[match.end():].strip(" ."):
        description = re.sub(r" (?:phẳng phiu|(?:nằm )?ngay ngắn)$", "", normalized(match[1]))
        prop = OBJECT_CLASSIFIER.sub("", description).removesuffix(" đã sửa")
        return prop, normalized(match[2]).removeprefix("trên ").removeprefix("mặt ")


def _repeated_preparation(turn, work, opening, author):
    # Only a single, directly performed response can duplicate an explicit X-before-Y rule.
    action = re.fullmatch(r"(\w+(?: \w+){0,2}?),? (\w+ \w+)(?: (?:vào|qua) lỗ kim)?[.]?", turn)
    if not action or not _recipient(action[1], opening) or NON_EVENT.search(work):
        return False
    prep = normalized(action[2])
    if "lỗ kim" in turn and prep != "xỏ chỉ":
        return False
    key = re.escape(prep)
    again = rf"\b(?:{key}\b[^.!?]*\b(?:lần|khác)|{prep.split()[0]} (?:thêm |lại |lần )|{action[1]},? {key}\b)"
    if any(re.search(again, a, re.I) for a in author):
        return False
    for text in author:
        for line in sentences(text):
            rule = re.fullmatch(rf"{key} trước khi (\w+(?: \w+)*)[.]?", normalized(line))
            if rule and re.search(rf"\b{key},? (?:rồi|và) {re.escape(rule[1])}\b", normalized(work)):
                return True
    return False


def completed_setup(turn, base, opening, author):
    """Ignore only a generated setup that is already over in the fixed middle."""
    lines = sentences(base)
    if (len(lines) >= 2 and _placed(lines[-1]) and not NON_EVENT.search(lines[-1])
            and _repeated_preparation(turn, lines[-2], opening, author)):
        return True
    # Once both existing vessels are filled, the original empty one is no longer available.
    take = re.fullmatch(r"(\w+(?: \w+){0,2}?) (?:cầm(?: lấy)?|lấy|chỉnh(?: lại)?(?: vị trí)?) (?:một )?(?:chiếc )?(\w+) trống"
                        r"(?: (?:rồi|và) đặt nó xuống(?: sát)? cạnh \w+)?[.]?", turn)
    if not take or not _helper(take[1], base):
        return False
    item = normalized(take[2])
    extra = rf"\b(?:{item} (?:trống|thứ ba|khác)|thêm (?:một )?(?:chiếc )?{item})\b"
    pair = re.search(rf"\bmột {item} \w+ và một {item} trống\b", normalized(opening))
    if not pair:
        return False
    if not any(contains(a, f"hai {item} có sẵn") for a in author):
        return False
    if any(re.search(extra, normalized(a).replace(pair[0], "", 1)) for a in author):
        return False
    for line in reversed(lines):
        if not (NUMBERED_SCENE.match(line) and contains(line, f"hai {item} có sẵn")):
            divided = rf"\bchia \w+ vào hai {item}\b"
            return bool(not NON_EVENT.search(line) and re.search(divided, normalized(line)))
    return False


def _material_response(turn, opening, work, last):
    # When placement is mentioned again as a deadline, resolve 'fabric' only
    # against the garment explicitly touched in the very same sentence.
    if not re.search(r"\b(?:mũi khâu|mũi may)\b", turn, re.I) or " để " not in turn:
        return None
    prior = _placed(last)
    if not prior or not re.search(r"\b(?:khâu|may)\b", work, re.I):
        return None
    event, _, deadline = turn.rstrip(".").partition(" trước khi ")
    if deadline and (not normalized(deadline).startswith("đặt ") or _placed(deadline) != prior):
        return ""
    if UNCERTAIN.search(work):
        return ""
    match = re.fullmatch(
        r"([\w ]+) đặt tay (?:lên|ở) (?:cạnh )?((?:vạt|mép|nẹp) (?:áo|váy|quần)), "
        r"([\w ]+?) (?:liền |khẽ )?(đỡ|giữ|ghì)( lấy)? (?:phần |lớp )?vải(?: thưa| mỏng)? "
        r"để (\w+) (?:dễ dàng )?(?:hoàn thiện|hoàn thành|khâu|may) mũi (?:khâu|may)(?: cuối cùng)?", event, re.I)
    if not match:
        return ""
    helper, part, name, verb, take, role = match.groups()
    if (not _recipient(name, opening) or not contains(opening, normalized(part))
            or normalized(part).split()[-1] != prior[0] or not _helper(helper, work)
            or not _helper(role, work)):
        return ""
    return f"{name} {verb}{take or ''} {part}"


_PARENT = r"(?:ba|cha|bố|mẹ)"
_JOINT_TEST = re.compile(
    rf"^hai ({_PARENT}) con (?:cùng )?kéo thử(?:,| và) (?:chiếc )?khóa (trượt qua (?:chỗ|đoạn) (?:mắc|kẹt))$"
)


def _same_parent(first, second):
    return (normalized(first) == "mẹ") == (normalized(second) == "mẹ")


def _identified_father(lines, child, author):
    """Bind bare ông locally, never as a general synonym for cha."""
    if len(lines) < 3:
        return False
    child = re.escape(normalized(child))
    intro, work = map(normalized, lines[-3:-1])
    father = re.fullmatch(
        rf"(?:cha|ba|bố) (?:của )?{child} là ông (\w+(?: \w+){{0,2}}?)(?: nhìn thấy| thấy)?[.]?", intro
    )
    if not father or not re.match(r"^ông (?:ngồi|gỡ|chà|cúi|đặt)\b", work):
        return False
    pair = re.compile(
        rf"(?:chỉ có )?hai nhân vật(?: xuất hiện)? là {child}(?: đã trưởng thành)? "
        rf"và (?:cha|ba|bố) (?:là )?ông {re.escape(father[1])}[.]?"
    )
    source = {normalized(s) for text in author for s in sentences(text)}
    if not {intro, work} <= source or not any(pair.fullmatch(s) for s in source):
        return False
    # Only the declared pair, the consecutive actions and address conventions
    # may refer to ông. Even a longer name sharing a prefix needs review.
    if re.search(r"\bông\b", work.removeprefix("ông ")):
        return False
    for sentence in source - {intro, work}:
        if not pair.fullmatch(sentence) and re.search(r"\bông\b(?! xưng\b)", sentence):
            return False
    return True


def _before_joint_test(lines, turn, opening, author):
    """A purpose clause can refer to an already scheduled test without performing it."""
    test = _JOINT_TEST.fullmatch(normalized(lines[-1]).rstrip("."))
    lead, _, aim = turn.rstrip(".").partition(" để ")
    if not test or not re.match(r"^(?:\w+ ){1,4}kéo thử\b", normalized(aim)):
        return None
    purpose = re.fullmatch(rf"({_PARENT}|ông) (?:cùng )?kéo thử(?: cho (.+))?", normalized(aim))
    grip = GRIP.fullmatch(lead)
    if (not purpose or not _same_parent(test[1], purpose[1]) or purpose[2] not in (None, test[2])
            or not grip or not _recipient(grip["name"], opening) or _contact_forbidden(grip, author)
            or not contains(opening, normalized(grip["part"]))
            or (purpose[1] == "ông" and not _identified_father(lines, grip["name"], author))):
        return ""
    return " ".join([*lines[:-1], lead + ".", lines[-1]])


def _stitch_contact(turn, work, last):
    """A hand resting on the table is distinct from placing the finished garment."""
    if not re.search(r"\btheo (?:nhịp|từng mũi) (?:khâu|may)\b", turn, re.I):
        return None
    event, _, deadline = turn.rstrip(".").partition(" trước khi ")
    timing = re.fullmatch(
        rf"(\w+(?: \w+){{0,2}}?) (?:nhịp|gõ|di) (?:nhẹ )?(?:đầu )?ngón tay "
        rf"theo (?:nhịp|từng mũi) (khâu|may) của ({_PARENT}) rồi (.+?)(?: cùng ({_PARENT}))?",
        event, re.I)
    prior = _placed(last)
    if not timing or not prior or UNCERTAIN.search(work):
        return ""
    name, task, role, movement, partner = timing.groups()
    if (not _helper(role, work) or not contains(work, normalized(task))
            or partner and not _same_parent(partner, role)):
        return ""
    if deadline:
        rest = re.fullmatch(r"đặt (?:hẳn )?tay xuống (?:mặt )?([\w ]+)", normalized(deadline))
        if not rest or rest[1] != prior[1]:
            return ""
    contact = f"{name} {movement}"
    grip = GRIP.fullmatch(contact)
    if not grip or grip["name"] != name or normalized(grip["part"]).split()[-1] != prior[0]:
        return ""
    return contact


def _incompatible_time(grip, author, *, joint=False):
    who = re.escape(normalized(grip["name"]))
    part = normalized(grip["part"])
    contact = re.compile(
        rf"\b{who} (?:(?:chỉ|mới|được|có thể) )*(?:giữ|ghì|nắm|đỡ|cầm) "
        rf"(?:(?:lấy|chặt|nhẹ|phần|chiếc) )*(?:{re.escape(part)}|{re.escape(part.split()[-1])})\b"
    )
    # Holding before placement or before a joint test can be consistent with the plan.
    conflict = (r"\b(?:sau khi|khi [^.!?]*xong)\b" if joint else
                r"\b(?:sau khi|khi [^.!?]+ xong|trước khi [^,.;!?]*khâu)\b")
    return any(contact.search(s) and re.search(conflict, s)
               for choice in author for s in sentences(normalized(choice)))


def _continued_grip(turn, work, last, author, earlier):
    """Return None for other forms, False for an incompatible grip, else the verified match."""
    lead, _, contact = turn.rstrip(".").partition(" và ")
    grip = GRIP.fullmatch(lead)
    match = re.fullmatch(r"giữ (?:nhẹ )?(?:cạnh|sát|bên) (?:chiếc )?cúc(?: (\w+))?", contact, re.I)
    if not grip or not match:
        return None
    item = normalized(grip["part"]).split()[-1]
    held = {**grip.groupdict(), "hold": "giữ"}
    if ((match[1] and normalized(match[1]) != item)
            or not _single_stitch(grip, work, last, author, earlier) or _contact_forbidden(held, author)):
        return False
    return grip


def _single_stitch(grip, work, last, author, earlier):
    item = normalized(grip["part"]).split()[-1]
    prior = _placed(last)
    helper = re.match(r"^([\w ]+) (?:đặt|hạ) ", last, re.I)
    if not helper or not _only_helper(helper[1], work) or not prior or prior[0] != item:
        return False
    return (item in ("áo", "quần", "váy") and not UNCERTAIN.search(work)
            and normalized(work).split()[0] in ROLES
            and len(re.findall(r"\b(?<!kim )khâu\b", " ".join([*earlier, work]), re.I)) == 1
            and re.search(rf"\bkhâu (?:lại )?(?:chiếc )?cúc(?: {item})?(?: lại)?\.?$", work, re.I)
            and not _incompatible_time(grip, author) and not _contact_forbidden(grip, author))


def _introduced(opening, noun):
    """Only count objects introduced explicitly, keeping modifiers before the location."""
    if re.search(rf"\b(?:hai|ba|vài|nhiều|các|những|\d+) (?:chiếc |cái )?{re.escape(noun)}\b", opening, re.I):
        return []
    pattern = (rf"\b(?:xếp|cầm|mang|đặt|lấy|chiếc|cái) ({re.escape(noun)}(?: [\w-]+){{0,2}}?)"
               r"(?= (?:lên|xuống|trên|vào|ra|ở|từ)\b|[.,;!?]|$)")
    return [name for line in sentences(opening) if not UNCERTAIN.search(line)
            for name in re.findall(pattern, normalized(line))]


def _only_helper(name, work):
    title = normalized(name).split()[0]
    people = {normalized(m[0]) for m in re.finditer(rf"\b{re.escape(title)} \w+", work, re.I)
              if m[0].split()[-1].istitle()}
    return len(people) <= 1 and _helper(name, work)


def _partner_grip(turn, work, last, opening, author, earlier):
    """A partner or a side qualifies the grip on the same piece of work."""
    pair = re.fullmatch(rf"(.+) (cùng ({_PARENT})|đối diện|bên kia)", turn.rstrip("."), re.I)
    if not pair or not (grip := GRIP.fullmatch(pair[1])):
        return None
    name = grip["name"]
    role = re.match(rf"^({_PARENT}) {re.escape(name)} là (?:bà|ông) \w+ ", work, re.I)
    part = normalized(grip["part"])
    if (not role or (pair[3] and not _same_parent(pair[3], role[1])) or not _recipient(name, opening)
            or not contains(opening, part) or len(_introduced(opening, part.split()[-1])) != 1
            or re.search(r"\b(?:để|nhìn|xem|bảo|nhờ|hướng dẫn|dạy|chờ)\b", work, re.I)
            or not _single_stitch(grip, work, last, author, earlier)
            or _contact_forbidden(grip, author, qualifier=normalized(pair[2]))):
        return ""
    return pair[1] if pair[3] else turn.rstrip(".")


def _named_grip(turn, work, last, opening, author):
    """Resolve a longer object name only from a unique introduction in the opening."""
    action = turn.rstrip(".")
    grip = GRIP.match(action)
    prior = _placed(last)
    if not grip or not prior:
        return None
    suffix = normalized(action[grip.end():])
    if not re.fullmatch(r"[\w-]+(?: [\w-]+)?", suffix):
        return None
    item = normalized(grip["part"]).split()[-1]
    full = f"{item} {suffix}"
    if prior[0] not in (item, full) or not contains(opening, full):
        return None
    if UNCERTAIN.search(suffix) or re.search(r"\b(?:và|rồi|sau|trước|khi|khác|nữa)\b", suffix):
        return False
    helper = re.match(r"^([\w ]+) (?:đặt|hạ) ", last, re.I)
    stitch = (item in {"áo", "váy", "quần"}
              and re.search(rf"\bkhâu (?:lại )?(?:chiếc )?cúc(?: {item})?(?: lại)?\.?$", work, re.I))
    same_task = ((stitch and not contains(work, item)) or contains(work, full)
                 or normalized(work).rstrip(".").endswith(" " + item))
    if (not same_task or not contains(opening, normalized(grip["part"]))
            or _introduced(opening, item) != [full] or not helper or not _only_helper(helper[1], work)
            or len(re.findall(r"\b(?:buộc|vá|gỡ|(?<!kim )khâu)\b", work, re.I)) != 1
            or not _recipient(grip["name"], opening) or UNCERTAIN.search(work)
            or _contact_forbidden(grip, author, qualifier=suffix) or _incompatible_time(grip, author)):
        return False
    return grip


def _shared_pull(lines, turn, opening, author):
    """A named partner already participates in the one approved joint test."""
    test = _JOINT_TEST.fullmatch(normalized(lines[-1]).rstrip("."))
    if not test:
        return None
    lead, link, name = turn.rstrip(".").partition(" và kéo cùng ")
    work = " ".join(lines[:-1])
    # A named partner can describe exactly the joint result already in the plan.
    if not link and contains(opening, "khóa"):
        goal = re.escape(test[2].removeprefix("trượt "))
        shared = rf"(.+?) trong (?:lúc|khi) (\w+ \w+(?: \w+)?) cùng kéo trượt (?:chiếc )?khóa {goal}"
        if same := re.fullmatch(shared, lead, re.I):
            lead, name = same.groups()
    if name:
        grip = GRIP.fullmatch(lead)
        if not grip:
            return None
    else:
        pair = re.split(r" trong (?:khi|lúc) ", lead, maxsplit=1)
        if len(pair) != 2 or not contains(pair[1], "kéo"):
            return None
        lead, action = pair
        grip = GRIP.fullmatch(re.sub(r" căng(?: nhẹ)?$", "", lead))
        if not grip:
            return None
        pull = re.fullmatch(r"(\w+ \w+(?: \w+)?) kéo (?:lại )?khóa ([\w-]+)", action, re.I)
        part = normalized(grip["part"])
        if (not pull or not contains(opening, "khóa") or not contains(opening, part)
                or not contains(work, part) or _introduced(opening, normalized(pull[2])) != [normalized(pull[2])]
                or any(re.search(r"\bkéo (?:lại )?khóa\b[^.!?]*(?:lần nữa|lần hai|sau khi thử)", a, re.I)
                       for a in author)):
            return ""
        name = pull[1]
    parent = "mẹ|bà" if test[1] == "mẹ" else "ba|cha|bố|ông"
    if (not re.fullmatch(rf"(?:{parent}) \w+(?: \w+)?", name, re.I)
            or not _only_helper(name, work) or not _recipient(grip["name"], opening)
            or not contains(opening, normalized(grip["part"]).split()[-1])
            or _contact_forbidden(grip, author) or _incompatible_time(grip, author, joint=True)):
        return ""
    return " ".join([*lines[:-1], lead + ".", lines[-1]])


def concurrent_response(lines, turn, opening, author):
    """None leaves the existing assembly alone. Empty means an unresolved conflict."""
    if len(lines) < 2 or len(sentences(turn)) != 1:
        return None
    work, last = lines[-2:]
    if (hold := _partner_grip(turn, work, last, opening, author, lines[:-2])) is not None:
        return " ".join([*lines[:-2], work.rstrip(".") + " trong lúc " + hold + ".", last]) if hold else ""
    if (grip := _continued_grip(turn, work, last, author, lines[:-2])) is not None:
        if (not grip or not _recipient(grip["name"], opening)
                or not contains(opening, normalized(grip["part"])) or not contains(opening, "cúc")):
            return ""
        return " ".join([*lines[:-2], work.rstrip(".") + " trong lúc " + turn.rstrip(".") + ".", last])
    if (grip := _named_grip(turn, work, last, opening, author)) is not None:
        if not grip:
            return ""
        return " ".join([*lines[:-2], work.rstrip(".") + " trong lúc " + turn.rstrip(".") + ".", last])
    if (pulled := _shared_pull(lines, turn, opening, author)) is not None:
        return pulled
    direct = GRIP.fullmatch(turn.rstrip("."))
    if direct and _contact_forbidden(direct, author):
        return ""
    if (prepared := _before_joint_test(lines, turn, opening, author)) is not None:
        return prepared
    if (contact := _stitch_contact(turn, work, last)) is not None:
        grip = GRIP.fullmatch(contact)
        if (not grip or not _recipient(grip["name"], opening) or _contact_forbidden(grip, author)
                or not contains(opening, normalized(grip["part"]).split()[-1])):
            return ""
        return " ".join([*lines[:-2], work.rstrip(".") + " trong lúc " + turn.rstrip(".") + ".", last])
    pair = re.split(r" trong (?:khi|lúc) ", turn.rstrip("."), maxsplit=1)
    if len(pair) == 2 and (grip := GRIP.fullmatch(pair[0])):
        response, description = pair
        if (not _recipient(grip["name"], opening) or _contact_forbidden(grip, author)
                or not contains(opening + " " + work, normalized(grip["part"]))
                or not _same_work(description, work, " ".join(lines))):
            return ""
    else:
        response = _material_response(turn, opening, work, last)
        if not response:
            return response
        if (grip := GRIP.fullmatch(response)) and _contact_forbidden(grip, author):
            return ""
    return " ".join([*lines[:-2], work.rstrip(".") + " trong lúc " + response + ".", last])


def _same_setup(beats, previous, scene, subject, garment, author):
    """Both the earlier scene and the brief must put the same item on this table."""
    if not previous or normalized(previous.location) != normalized(scene.location):
        return False
    line = beats[-1]
    placed = _placed(line)
    if not placed or not re.fullmatch(
            rf"{subject} đặt (?:chiếc )?{garment}(?: sơ mi)? lên (?:mặt )?bàn(?: ăn)?\.", line, re.I):
        return False
    item, table = map(re.escape, placed)
    if not contains(scene.location, placed[1]) or any(contains(a, normalized(line)[:-1]) for a in author):
        return False
    if not any(re.search(rf"\b(?:xếp|đặt) (?:chiếc )?{item} lên (?:mặt )?{table}\b", normalized(a))
               for a in author):
        return False
    if any(re.search(rf"\bđặt (?:chiếc )?{garment}\b[^.!?]*(?:trước khi|lần|lại lần nữa)", normalized(a))
           for a in author):
        return False
    earlier = normalized(previous.action)
    start = re.search(rf"\bđặt (?:chiếc )?{item} lên (?:mặt {table}|{table}|mặt gỗ)\b", earlier)
    if not start or re.search(r"\b(?:không|chưa|định|sẽ|tránh)\b", earlier[:start.start()]):
        return False
    # Taking hold of the fastener is not taking the garment off its support.
    follow = earlier[start.end():] + " " + normalized(" ".join(beats[:-1]))
    return not re.search(
        r"\b(?:nhấc|nâng|dời|chuyển|đặt|trao|rút|mang|bưng|xách|cất|bỏ|(?<!giữ )lấy|"
        rf"(?:đưa|cầm) (?:chiếc |cái |vạt |mép )?{garment})\b", follow)


def _threaded_twice(beats, i, subject, author):
    again = re.compile(r"\b(?:(?:xỏ|luồn)(?: chỉ)? lại|(?:xỏ|luồn|kim|chỉ)\b[^.!?]*\b(?:lần|hai|khác))\b")
    if any(again.search(normalized(a)) for a in author):
        return False
    return (i >= 2 and re.fullmatch(
        rf"{subject} (?:cầm ống chỉ và )?(?:đưa|kéo) (?:sợi )?chỉ qua lỗ kim\.", beats[i - 2], re.I)
        and re.fullmatch(rf"{subject} xỏ chỉ qua (?:cây )?kim(?: khâu)?\.", beats[i - 1], re.I))


def carry_support(scene, middle, ending, author, *, previous=None):
    """Restore a missing participant only at a unique, already staged stitch."""
    names = cast_names([scene])
    lines = sentences(middle)
    if len(names) != 2 or len(lines) < 2 or middle.count(" trong lúc ") != 1:
        return
    work, _, action = lines[-2].rstrip(".").partition(" trong lúc ")
    # The draft keeps the full reaction. Only restore its verified contact at
    # the matching stitch when the second actor is absent from a proposal.
    if (contact := _stitch_contact(action, work, lines[-1])) is not None:
        action = contact
    grip = GRIP.fullmatch(action) or _continued_grip(action, work, lines[-1], author, lines[:-2])
    if not grip and previous and _partner_grip(action, work, lines[-1], previous.action, author, lines[:-2]):
        grip = GRIP.match(action)
    qualified = grip is None and previous is not None
    if qualified:
        grip = _named_grip(action, work, lines[-1], previous.action, author)
    if (not grip or not re.search(r"\bkhâu (?:lại )?(?:chiếc )?cúc\b", work, re.I) or UNCERTAIN.search(work)
            or forbidden(action, author) or _contact_forbidden(grip, author)):
        return
    placement = _placed(lines[-1])
    if not placement or (not qualified and normalized(grip["part"]).split()[-1] != placement[0]):
        return
    recipient = next((name for name in names if normalized(name) == normalized(grip["name"])), None)
    # A proposal may already refer to the second actor by role or pronoun.
    staged = scene.action
    if ending and staged.endswith((ending + "”.", ending + '".')):
        staged = staged.rsplit(ending, 1)[0]
    if not recipient:
        return
    partner = next(n for n in names if n != recipient)
    # A single location reference is not a response. Keep the entire sentence in the outline.
    seated = rf"(?:^|(?<=\. )){re.escape(partner)} ngồi(?: xuống| trên)? (?:chiếc )?ghế(?: bên bàn(?: ăn)?)? cạnh "
    staged = re.sub(rf"({seated}){re.escape(recipient)}(?=\.)", r"\1", staged, count=1, flags=re.I)
    # Looking at someone after putting the garment down does not describe their work.
    # Exclude only that passive reference from this check. Keep the shot in scene.action.
    if qualified:
        gaze = rf"{re.escape(partner)} nhìn(?: sang)? {re.escape(recipient)}\."
        staged_lines = sentences(staged)
        for before, line in zip(staged_lines, staged_lines[1:]):
            if _placed(before) and re.fullmatch(gaze, line, re.I):
                staged = staged.replace(line, "", 1)
                break
    if (contains(staged, normalized(recipient))
            or re.search(r"\b(?:cậu|anh|cô|con|em|hai người|cả hai|cùng nhau)\b", staged, re.I)):
        return
    if not _helper(partner, work):
        return
    roles = [partner]
    title = partner.split()[0]
    if normalized(title) in ("ông", "bà") and normalized(recipient.split()[0]) != normalized(title):
        roles.append(title)
    subject = "(?:" + "|".join(re.escape(s) for s in roles) + ")"
    garment = re.escape(placement[0])
    part = re.escape(grip["part"])
    # The missing hand cannot be reconstructed by giving a second actor the same grip.
    held = (rf"{subject} (?:đặt (?:chiếc )?{garment}(?: sơ mi)? lên (?:mặt )?bàn(?: ăn)? và )?"
            rf"(?:dùng tay )?(?:giữ|ghì|nắm|đỡ)(?: chặt| nhẹ| lấy)? (?:phần )?{part}[.]")
    if any(re.fullmatch(held, line, re.I) for line in sentences(staged)):
        return f"Giữ phần việc của {recipient} trong lúc khâu. Đừng giao động tác giữ {grip['part']} cho {partner}."
    act = re.compile(
        rf"{subject} (?:(?:(?:cầm|nhấc) (?:chiếc )?{garment}(?: sơ mi)? lên (?:và|rồi) )?"
        rf"khâu (?:lại )?(?:chiếc )?cúc(?: {garment})?(?: lỏng| lại)?"
        rf"(?: bằng (?:các |những )?mũi kim(?: đều đặn)?)?"
        rf"|cầm kim(?: khâu)? và đâm (?:kim )?qua {part} để khâu (?:lại )?(?:chiếc )?cúc(?: {garment})?(?: lại)?"
        rf"|luồn (?:mũi )?kim (?:qua lại )?(?:xuyên )?qua (?:vạt|mép|nẹp) {garment}"
        rf" và lỗ (?:chiếc )?cúc(?: {garment})?)\.", re.I)
    beats = sentences(scene.action)
    stitch = re.compile(r"\b(?:(?<!kim )khâu\b|luồn (?:mũi )?kim\b)", re.I)
    work_indices = [i for i, line in enumerate(beats) if stitch.search(line)]
    if len(work_indices) != 1:
        return
    i = work_indices[0]
    # A needle through the fabric followed by tightening the same stitch forms a single action.
    pierce = (rf"{subject} giữ (?:chiếc )?cúc {garment} bằng một tay và đâm (?:mũi )?kim qua vải\.")
    tighten = rf"{subject} kéo (?:sợi )?chỉ cho đến khi mũi khâu siết chặt (?:chiếc )?cúc vào {part}\."
    if i and re.fullmatch(pierce, beats[i - 1], re.I) and re.fullmatch(tighten, beats[i], re.I):
        act = re.compile(tighten, re.I)
        if any(PLACEMENT.search(line) and not re.match(rf"{subject} (?:đặt|hạ) ", line, re.I) for line in beats):
            return
    placements = [(j, _placed(re.sub(r" gọn gàng(?= lên (?:mặt )?bàn\b)", "", line)))
                  for j, line in enumerate(beats) if PLACEMENT.search(line)]
    if (len(placements) == 2 and placements[0][0] == i - 1 and placements[1][0] > i
            and _same_setup(beats[:i], previous, scene, subject, garment, author)):
        beats.pop(i - 1)
        i -= 1
        placements = placements[1:]
    with_thread = (rf"{subject} (?:cầm|nhấc) (?:chiếc )?{garment}(?: sơ mi)? lên "
                   rf"(?:rồi dùng kim chỉ|và đưa mũi kim xuyên qua lớp vải để) "
                   rf"khâu (?:lại )?(?:chiếc )?cúc(?: {garment})?(?: đang lỏng)?\.")
    at_grip = rf"{subject} khâu (?:lại )?(?:chiếc )?cúc(?: {garment})?(?: lại)? vào {part}\."
    if not act.fullmatch(beats[i]) and not re.fullmatch(f"{with_thread}|{at_grip}", beats[i], re.I):
        if not qualified:
            return
        # _named_grip already matched the full name to one item in the opening.
        noun = normalized(grip["part"]).split()[-1]
        item = re.escape(f"{noun} {normalized(action[grip.end():])}")
        attached = (rf"{subject} khâu (?:lại )?(?:chiếc )?cúc(?: {re.escape(noun)})?(?: lỏng)? "
                    rf"trên (?:chiếc )?{item}\.")
        if not re.fullmatch(attached, beats[i], re.I):
            return
    if len(placements) != 1 or placements[0][0] <= i:
        return
    item = placements[0][1]
    same_table = placement[1] == "bàn" and item == (placement[0], "bàn ăn")
    if item != placement and not same_table:
        return
    beats[i] = beats[i][:-1] + " trong lúc " + action + "."
    if _threaded_twice(beats, i, subject, author):
        beats.pop(i - 1)
    restored = " ".join(beats)
    if len(restored) <= 10000:
        scene.action = restored
