"""Extract evidence from a single author snapshot. No generated inference is persisted."""

import hashlib
import re
import unicodedata
from dataclasses import dataclass, replace

from app.api.schemas.provenance import TextProvenance
from app.application.generated_language import QUOTES
from app.application.outline_cuts import SCENE_HEADING, author_texts, scene_requirements
from app.application.provenance import draft_fields, scene_fields
from app.application.review_opposition import normalized
from app.application.scene_count import NUMBER, WORDS

HEADING = re.compile(
    rf"^(?:(?:ở|trong|sang|in)\s+)?(?:cảnh|scene)\s+(?!một\s+mình\b)({NUMBER})\b\s*[:,.-]?\s*",
    re.IGNORECASE,
)
HYPOTHETICAL = re.compile(
    r"\b(if|unless|maybe|perhaps|might|could|what if|for example|suppose|imagine|"
    r"nếu|giả sử|có thể|ví dụ|tưởng tượng|hay là|liệu|ước gì)\b"
)
OPEN = re.compile(
    r"\b(chưa (?:biết|chọn|quyết(?: định)?)|còn (?:phân vân|do dự)|undecided|"
    r"unsure|has yet to decide|hasn't decided|not decided|whether to)\b"
)
NEGATIVE = re.compile(
    r"\b(không(?: được)?|đừng|cấm|chưa|never|not|no|nobody|without|doesn't|"
    r"hasn't|haven't|don't|can't|cannot|mustn't|has yet to)\b"
)
ROLE = r"(?:the )?(?:mother|father|daughter|son|mom|dad|child|mẹ|má|bố|ba|cha|con(?: gái| trai)?|cô giáo)"
NAME = rf"(?:{ROLE}|(?:(?:ms|mr|cô|thầy|anh|chị) )?[\w-]+)"
# A title identifies an action participant. Resolving a speaker's family role needs the cast.
ACTION_NAME = rf"(?:(?:bà|ông) [\w-]+|{NAME})"
ACTION = re.compile(
    rf"^(?P<who>\w+|{ACTION_NAME}) (?:(?:does not|do not|must not|doesn't|never|không được|không|chưa|đừng|has yet to) )?"
    r"(?:tự )?(?P<verb>picks? up|hands?|gives?|invites?|puts?|places?|takes?|opens?|closes?|jumps?|"
    r"đưa|trao|mời|đặt|lấy|cầm|mở|khui|đóng|nhảy)\b(?: (?P<rest>.*))?$",
    re.IGNORECASE,
)
PRONOUN = {
    "he",
    "she",
    "they",
    "it",
    "we",
    "i",
    "you",
    "họ",
    "nó",
    "tôi",
    "anh",
    "chị",
    "cô",
    "em",
    "ai",
}
COUNT = re.compile(r"\b(once|twice|một lần|hai lần)\b")


def _digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


@dataclass(frozen=True)
class Passage:
    """Half-open Python offsets into one untouched field. Scene indices here are one-based."""

    source_ref: str
    source_hash: str
    start: int
    end: int
    text: str
    scene: int | None
    blocks: tuple[str, ...]
    uncertain: bool
    polarity: str
    quotes: tuple[str, ...]
    actor: str | None = None
    verb: str | None = None
    prop: str | None = None
    recipient: str | None = None
    count: int | None = None

    @property
    def key(self):
        return normalized(self.text)

    def original(self, source):
        if _digest(source) != self.source_hash or source[self.start : self.end] != self.text:
            raise ValueError("Source changed")
        return source[self.start : self.end]


def polarity(key):
    if OPEN.search(key):
        return "open"
    if re.search(r"\b(chưa|not yet|yet to|hasn't|haven't)\b", key):
        return "not_yet"
    return "forbidden" if NEGATIVE.search(key) else "affirmative"


def transfer_parts(words):
    if lead := re.fullmatch(rf"cho ({ACTION_NAME}) (.+)", words):
        return lead[2], lead[1]
    prop, _, recipient = words.partition(" cho ")
    return prop, recipient


def visible_action(key):
    """Describe explicit actions only. Exact details remain recoverable in the passage."""
    match = ACTION.match(key.rstrip(".!?;"))
    if (not match or match["who"] in PRONOUN or match["who"].isdecimal()
            or match["who"] in {"chỉ", "phải", "nên", "được", "khi", "rồi", "đang", "tự", "khẽ", "nhẹ"}):
        return {}
    verb, prop, recipient = match["verb"], match["rest"] or "", None
    if verb in {"mở", "khui"}:
        prop = prop.removesuffix(" ra")
    count = COUNT.search(prop)
    if count:
        prop = prop[: count.start()].strip()
    if verb in {"đưa", "trao"}:
        prop, recipient = transfer_parts(prop)
    elif verb in {"gives", "give", "hand", "hands"}:
        if " to " in prop:
            prop, recipient = prop.split(" to ", 1)
        elif pair := re.fullmatch(rf"({NAME}) ((?:a|an|the) .+)", prop):
            recipient, prop = pair.groups()
    elif verb in {"mời", "invite", "invites"}:
        peer = re.match(rf"({ACTION_NAME})\b", prop)
        recipient, prop = peer[1] if peer else None, ""
    return {
        "actor": match["who"],
        "verb": verb,
        "prop": prop or None,
        "recipient": recipient if recipient and recipient not in PRONOUN else None,
        "count": (2 if count[1] in {"twice", "hai lần"} else 1) if count else None,
    }


def _raw_index(text, length):
    """Resolve an NFC prefix length without changing offsets of decomposed author text."""
    if unicodedata.is_normalized("NFC", text):
        return length
    # Scene prefixes end at a word boundary. Count decomposed code points once.
    prefix = unicodedata.normalize("NFC", text)[:length]
    remaining = len(unicodedata.normalize("NFD", prefix))
    for i, char in enumerate(text, 1):
        remaining -= len(unicodedata.normalize("NFD", char))
        if remaining == 0:
            return i
    raise ValueError("Invalid scene boundary")


SENTENCE = re.compile(r"[^.!?;\n]+[.!?;]*")


def _split_headings(sentence):
    """Check the entire sentence before interpreting a comma as a scene change."""
    text = sentence[0]
    if "," not in text or "?" in text:
        return text
    optional = HYPOTHETICAL.search(unicodedata.normalize("NFC", text).lower())
    if optional and optional.start() == 0:
        return text
    limit = _raw_index(text, optional.start()) if optional else len(text)

    def boundary(comma):
        if comma.start() >= limit:
            return ","
        tail = text[comma.end() : comma.end() + 80].lstrip()
        if re.match(r"(?:có thể|nếu muốn thì|ví dụ|maybe|for example)\b", normalized(tail)):
            return "\n"
        return "\n" if HEADING.match(unicodedata.normalize("NFC", tail)) else ","

    return re.sub(",", boundary, text)


def scene_mask(text):
    """Keep offsets stable for both passage extraction and numbered handoff."""
    return SENTENCE.sub(_split_headings, QUOTES.sub(lambda m: "·" * len(m[0]), text))


def passages(ref, text, *, scene=None, blocks=(), prose=None, reference=False):
    """Split outside quotations, keeping the same scope until the next heading."""
    digest = _digest(text)
    masked = (scene_mask(text) if scene is None and not reference
              else QUOTES.sub(lambda m: "·" * len(m[0]), text))
    active = scene
    for sentence in SENTENCE.finditer(masked):
        start, end = sentence.span()
        original = text[start:end]
        if not original.strip():
            continue
        if scene is None and not reference:
            nfc = unicodedata.normalize("NFC", original.lstrip())
            if heading := HEADING.match(nfc):
                value = normalized(heading[1])
                active = WORDS.get(value) or (int(value) if len(value) <= 2 else 0)
                start += (
                    len(original)
                    - len(original.lstrip())
                    + _raw_index(original.lstrip(), heading.end())
                )
            elif prose:
                options = [
                    int(k) for k, parts in prose.items() if any(nfc.strip() in v for v in parts)
                ]
                active = options[0] if len(options) == 1 else None
        raw = text[start:end]
        if not raw.strip(" \t.!?;"):
            continue
        start += len(raw) - len(raw.lstrip())
        end -= len(raw) - len(raw.rstrip())
        value = text[start:end]
        key = normalized(masked[start:end])
        uncertain = reference or active == 0 or "?" in key or bool(HYPOTHETICAL.search(key))
        yield Passage(
            ref,
            digest,
            start,
            end,
            value,
            active,
            tuple(blocks),
            uncertain,
            polarity(key),
            tuple(m[m.lastindex] for m in QUOTES.finditer(value)),
            **({} if uncertain else visible_action(key)),
        )


def _chosen(fields, provenance, *, reference=False, **scope):
    for ref, value in fields.items():
        if value and provenance.get(ref, TextProvenance()).is_author_choice:
            label = ref == "title" or ref.endswith((":title", ":speaker", ":heading"))
            yield from passages(ref, value, reference=label or reference, **scope)


def from_context(context, *, draft=None, provenance=None):
    refs = ["idea", *(f"constraint:{i}" for i in range(len(context.constraints)))]
    refs.extend(
        f"answer:{a.input_index}" if a.input_index is not None else f"clarification:{i}"
        for i, a in enumerate(context.clarifications)
    )
    texts = author_texts(context)
    # Prose boundaries only apply in the absence of numbered headings. Never turn
    # an unbounded author-supplied digit sequence into a Python int here.
    numbered = any(SCENE_HEADING.search(scene_mask(unicodedata.normalize("NFC", t))) for t in texts)
    prose = {} if numbered else scene_requirements(context, prose_only=True)
    rows = []
    for ref, text in zip(refs, texts, strict=True):
        if text.strip():
            rows.extend(passages(ref, text, prose=prose if ref == "idea" else None))
    rows.extend(_chosen(draft_fields(draft), provenance or {}))
    return tuple(rows)


def from_outline(outline):
    plan = outline.source
    rows = list(from_context(plan.context, draft=plan.draft, provenance=plan.draft_provenance))
    for number, scene in enumerate(outline.scenes, 1):
        rows.extend(_chosen(scene_fields([scene]), outline.provenance, scene=number))
    return tuple(rows)


def from_screenplay(script, *, instructions="", position=None, blocks=()):
    rows = list(from_outline(script.source_outline))
    for number, scene in enumerate(script.scenes, 1):
        spoken = {b.id for b in scene.blocks if b.kind == "dialogue"}
        for ref, value in scene_fields([scene], screenplay=True).items():
            selected = (ref.split(":")[1],) if ref.startswith("block:") else ()
            rows.extend(
                _chosen(
                    {ref: value},
                    script.provenance,
                    scene=number,
                    blocks=selected,
                    reference=bool(selected and selected[0] in spoken),
                )
            )
    if instructions.strip():
        for row in passages("instructions", instructions, blocks=blocks):
            if row.scene is None and position is not None:
                row = replace(row, scene=position + 1)
            rows.append(row)
    return tuple(rows)


def relevant(rows, position, blocks=()):
    """Callers pass a zero-based scene position and, optionally, a narrower edit."""
    return tuple(
        r
        for r in rows
        if r.scene in (None, position + 1)
        and (not blocks or not r.blocks or not set(blocks).isdisjoint(r.blocks))
    )
