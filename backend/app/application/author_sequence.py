"""Recover only the scene boundary and the ordered actions explicitly given in a Vietnamese brief."""
import re
import unicodedata
from dataclasses import dataclass

from app.application.ai_provider import MalformedProviderResponseError
from app.application.generated_language import QUOTES as QUOTED
from app.application.review_opposition import normalized
from app.application.scene_count import SceneCountConflict, scene_count_bounds

PLACE = re.compile(
    r"(?:^|[.!?,;\n]|\bvà)\s*cảnh (đầu(?: tiên)?|sau|cuối) (?:ở|tại|trong|ngoài) "
    r"([^.!?,;\n]{1,64}?)(?=\s+và cảnh |[.!?,;\n]|$)", re.I)
ENTRY = r"(?:bước|đi|tiến) vào"
ORDER = re.compile(
    r"(?:^|(?<=[.!?,;\n]))\s*(?P<actor>\w+(?: \w+){0,2}?) (?P<entry>" + ENTRY + r")"
    r"(?:,| rồi| và) +(?P<verb>\w+) (?P<object>[^,.!?;\n]{1,48}?)"
    r",? (?:rồi|sau đó) (?P<after>[^.!?;\n]{2,120})(?=[.!?;\n]|$)", re.I)
NON_EVENT = re.compile(
    r"\b(?:không(?! gian\b)|chưa|chẳng|đừng|sẽ|muốn|định|mong|ước|nếu|chờ|đợi|để|chuẩn bị|"
    r"kể|nhớ|nhắc|nói|hỏi|dặn|nhờ|\w+ bảo|giả vờ|suýt|toan|tưởng tượng|hình dung|yêu cầu|đề nghị|trước khi)\b", re.I)


def unquoted(text):
    return QUOTED.sub(lambda m: " " * len(m[0]), text)


def prose_requirements(context, sources):
    """A location list cannot alone partition a story. Require a single corresponding scene change."""
    places = {"1": set(), "2": set()}
    for text in sources:
        text = normalized(text)
        if "cảnh" not in text:
            continue
        for name, place in PLACE.findall(unquoted(text)):
            places["1" if name.startswith("đầu") else "2"].add(place.strip())
    if any(len(items) != 1 for items in places.values()):
        return {}
    first, last = (next(iter(items)) for items in places.values())
    if not first or not last or first == last:
        return {}
    try:
        if scene_count_bounds(context) != (2, 2):
            return {}
    except SceneCountConflict:
        return {}  # The scene-count boundary owns the error.
    idea = unicodedata.normalize("NFC", context.idea)
    text = unquoted(idea)
    markers = list(re.finditer(rf"(?:^|(?<=[.!?;\n]))\s*(?:ở|trong|tại|ngoài) +{re.escape(last)}\b", text, re.I))
    if len(markers) != 1:
        return {}
    cut = markers[0].start()
    if not re.search(rf"\b{re.escape(first)}\b", text[:cut], re.I):
        return {}
    requirements = {"1": [idea[:cut].strip()], "2": [idea[cut:].strip()]}
    if order := author_order(requirements):
        earlier = re.compile(rf"\b(?:trước khi|cảnh đầu|ở {re.escape(first.split()[0])}|tại {re.escape(first)})\b")
        for i, other in enumerate([idea[:cut], *sources[1:]]):
            for line in re.split(r"[.!?;]", normalized(other)):
                if (i == 0 or earlier.search(line)) and any(
                    kind == "action" for kind, _, _ in performances(order, line)
                ):
                    return {}  # Two assignments for the same action. Keep all author data, infer neither.
    return requirements


@dataclass(frozen=True)
class ActionOrder:
    source: str
    actor: str
    entry: str
    verb: str
    object: str
    after: str
    scene: int = 2


def author_order(requirements):
    """Prefer the verbatim passage over an inferred relation when syntax or agency is unclear."""
    found = []
    for text in requirements.get("2", []):
        for m in ORDER.finditer(unquoted(text)):
            source = text[m.start():m.end()].strip()
            if not m["object"].strip() or not m["after"].strip() or QUOTED.search(source):
                continue
            if (NON_EVENT.search(source) or " và " in m["actor"] or m["after"][0].isupper()
                    or m["verb"][0].isupper()
                    or re.search(r"\b(?:hoặc|hay|nhưng|thay vì|có thể|có lẽ|phải)\b", source, re.I)):
                continue
            found.append(ActionOrder(source=source, **m.groupdict()))
    return found[0] if len(found) == 1 else None


QUANTITY = r"(?:một|hai|ba|bốn|năm|sáu|\d+)"
CLASSIFIER = r"(?:tấm|chiếc|cái|tờ|cuốn|quyển|bức|lá)"
NOUN = re.compile(rf"^(?:cả )?(?:({QUANTITY}) )?(?:{CLASSIFIER} )?(.+)$")
PUNCH = r"(?:(?:bấm|dập)(?: lỗ)?|đục lỗ)"
VERBS = {"bấm": PUNCH, "dập": PUNCH, "mở": r"(?:mở|khui|bật nắp)"}
TOOL = re.compile(r"\b(?:kìm|kẹp|máy|dụng cụ|cái|nút|tiếng|âm thanh|việc|động tác|định|chưa) $")

INSTRUMENT = re.compile(r"\b(?P<use>dùng|cầm) (?:kìm|kẹp|máy|dụng cụ) $")

SHARED_ENTRY = re.compile(
    rf"\s*(?P<subject>\w+(?: \w+){{0,2}}) (?:{ENTRY}|bước qua cửa)(?:,|,? (?:rồi|và|sau đó))\s+"
)


def _instrument_action(prefix, clause, match):
    # Only a counted, explicit object makes the verb distinct from a tool
    # name. Leave wrong numbers and subjects visible to the sequence checks.
    tool = INSTRUMENT.search(clause)
    if not tool or not match["count"]:
        return False
    if tool["use"] == "cầm":
        # Holding a tool can introduce an inventory rather than an action.
        subject = clause[:tool.start()].strip()
        if not subject:
            # Only share the subject of the immediately preceding entry.
            # Keep the original prefix for cast and quantity checks.
            before = prefix.removesuffix(tool[0])
            entry = SHARED_ENTRY.fullmatch(before)
            if not entry or NON_EVENT.search(before):
                return False
            subject = entry["subject"]
        if not re.fullmatch(r"\w+(?: \w+){0,2}", subject) or subject.split()[-1] == "tay":
            return False
        tail = match.string[match.end():]
        if re.match(rf"(?: giấy)?(?: trên tay)?(?:,| và) (?:{QUANTITY}|{CLASSIFIER})\b", tail):
            return False
    return True


def event_pattern(order):
    verb = normalized(order.verb)
    predicate = VERBS.get(verb, re.escape(verb))
    action = rf"{predicate}(?: nhẹ(?: nhàng)?| khẽ| dứt khoát)?"
    noun = re.escape(NOUN.match(normalized(order.object))[2])
    final = re.escape(normalized(order.after).split()[0])
    item = rf"(?:{CLASSIFIER} )?{noun}"
    # Both parts must be explicit. A sound alone never establishes the first object.
    first = (rf"(?:{action} (?:một {item}|{item} thứ nhất)"
             rf"|đưa (?:một {item}|{item} thứ nhất) lên, {action} một tiếng(?: tách)?(?: dứt khoát)?)")
    pair = rf"{first},? (?:rồi|sau đó|và) (?:tiếp tục )?{action} {item} thứ hai"
    hole = r"(?:một lỗ(?: tròn)?(?: nhỏ)? )?" if predicate == PUNCH else ""
    # A bare classifier must end the phrase. Never consume the start of "từng tấm ảnh".
    short = rf"(?P<bare>{CLASSIFIER})(?=\s*(?:$|,|(?:rồi|và|sau đó)\b))"
    each = rf"{action} {hole}(?:trên |vào )?(?:từng|mỗi) (?:{item}|{short})"
    return re.compile(
        rf"\b(?:(?P<entry>{ENTRY}|bước qua cửa)|(?P<after>{final})|"
        rf"(?P<action>(?P<pair>{pair})|(?P<each>{each})|{action} (?:vào |trên |cho |lại )?(?:cả )?(?:(?P<count>{QUANTITY}) )?"
        rf"{item}(?P<ordinal> thứ (?:nhất|{QUANTITY}))?)|(?P<implied>{action} (?:cả hai|một tiếng|chúng)))\b")


def performances(order, text):
    """Yield affirmative on-screen verbs and the local context needed to resolve their subjects."""
    pattern = event_pattern(order)
    previous = ""
    for sentence in re.split(r"[.!?;]", normalized(unquoted(text))):
        if not sentence.strip():
            continue
        for match in pattern.finditer(sentence):
            prefix = sentence[:match.start()]
            clause = re.split(r",| rồi | nhưng | và | sau đó ", prefix)[-1]
            if NON_EVENT.search(clause) or (TOOL.search(prefix) and not _instrument_action(prefix, clause, match)):
                continue
            if re.match(r"\s+(?:trong ký ức|trong hồi tưởng|trong giấc mơ|ngày trước)\b", sentence[match.end():]):
                continue
            if prefix.endswith("cầm ") and match["action"] and not match["count"]:
                continue
            if match["bare"]:
                count, noun = NOUN.match(normalized(order.object)).groups()
                context = (previous + ". " + prefix)[-180:]
                # A single explicit group with the same classifier must be in reach.
                group = rf"\b{QUANTITY} {match['bare']} "
                if (not count or len(re.findall(rf"\b{match['bare']}\b", context)) != 1
                        or not re.search(group + re.escape(noun) + r"\b", context)):
                    continue
            if match["implied"]:
                noun = NOUN.match(normalized(order.object))[2]
                if re.search(rf"\b{re.escape(noun)}\b", (previous + " " + prefix)[-160:]):
                    yield "action", prefix, match
            else:
                yield match.lastgroup, prefix, match
        previous = sentence


def plan_order_problem(order, sections):
    """Reject an explicit reversal. A summary may omit details restored from the source."""
    if not order:
        return False
    text = ". ".join(s.content for s in sections if s.title in {"Beginning", "Middle", "Ending"})
    actor = re.compile(rf"\b{re.escape(normalized(order.actor))}\b")
    events = [kind for kind, prefix, _ in performances(order, text) if actor.search(prefix)]
    if "action" not in events:
        return False
    index = events.index("action")
    return events.count("action") > 1 or "entry" in events[index:] or "after" in events[:index]


class PlanActionConflict(MalformedProviderResponseError):
    """The generated plan changes an author's explicit order."""
