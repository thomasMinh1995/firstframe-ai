"""Conservative evidence for newly written text. Never transform the author's data."""
import logging
import os
import re
import unicodedata
from collections.abc import Iterable
from typing import Literal

from app.application.ai_provider import MalformedProviderResponseError
from app.application.language import EN_WORDS, VI_WORDS, WritingLanguage
from app.application.revision_review import INLINE_QUOTE as QUOTES

Signal = Literal["vi", "en", "unknown"]
WORDS = re.compile(r"[^\W\d_]+")
VI = VI_WORDS | set("""
ai ở đã đang sẽ thể còn có cũng cho nên rồi đưa lại như lúc nếu hãy
đừng thì gì đây họ nói đặt bàn khi nhìn qua ra đi vào ngồi đứng cửa nhà
lấy tay mở đóng đến trước lên xuống bên nhau sao muốn xin lời thấy hiểu được biết
tới kéo trời phim cảnh giờ phải để gợi ý thêm khiến này cùng đoạn sau hành động
điều trong tại hỏi trả cuối thôi mà nhé cô ấy cậu chúng ta rất cần lựa chọn
dừng vẫn về gọi đáp im lặng quay phòng tiếp từ theo nhỏ hồi xa
""".split())
EN = (EN_WORDS - {"an", "son", "my"}) | set("""
am them sits puts next back looks down near out through about then there here their takes before
after came comes only both which ask asks says speaks keeps if should can could need does did
do will would again up still into table what why where how when make show scene dialogue action
silence read open let who might keep turns go together see like no left moves place put hand
hands watch little door think some over stand give returns leave end please off behind was room girl
home has until without last waits more
""".split())


def bilingual_ai_enabled() -> bool:
    """The prompt and its output checks form one opt-in trial."""
    return os.environ.get("FIRSTFRAME_BILINGUAL_AI") == "true"


MISMATCH = "generated_language_mismatch"
_CHECK_STAGES = {"reasoning", "planning", "evaluation", "scene_generation", "staging_generation",
                 "screenplay_generation", "screenplay_review", "outline_cut_review", "draft_run"}


def writing_check(stage: str, outcome: str, target: WritingLanguage | None = None):
    """One count per field group or provider failure. Never log content or identifiers."""
    if not bilingual_ai_enabled() or stage not in _CHECK_STAGES:
        return
    if outcome in {MISMATCH, "matched", "insufficient_evidence", "invalid_schema", "provider_error", "interrupted"}:
        logging.getLogger(__name__).info("writing_check stage=%s result=%s target=%s count=1",
                                         stage, outcome, target if target in ("vi", "en") else "-")


def classify(text: str) -> Signal:
    tokens = WORDS.findall(unicodedata.normalize("NFC", text).casefold())
    if len(tokens) < 4:
        return "unknown"
    vi = [w for w in tokens if w in VI]
    en = [w for w in tokens if w in EN]
    if len(set(vi)) >= 3 and len(vi) > 2 * len(en):
        marked = sum(bool(re.search(r"[ăđơưạ-ỹ]", w)) for w in tokens)
        if 3 * len(vi) >= len(tokens) or 2 * marked >= len(tokens):
            return "vi"
    if len(set(en)) >= 3 and len(en) > 2 * len(vi) and 3 * len(en) >= len(tokens):
        return "en"
    return "unknown"


class GeneratedLanguageMismatch(MalformedProviderResponseError):
    def __init__(self, stage: str, target: WritingLanguage, field: str, scene: int | None = None):
        self.scene = scene
        self.stage = stage
        self.target = target
        self.field = field
        super().__init__("Generated text does not match the requested language.")


# The third-language guard requires positive grammatical evidence in one sentence.
# It is deliberately incomplete. A lack of English or Vietnamese is not a mismatch.
FUNCTIONS = (
    frozenset(["la", "le", "les", "un", "une", "du", "des", "de", "dans", "qui", "que", "est", "sont",
               "elle", "il", "ils", "elles", "avec", "pour", "pas", "mais", "quand", "où", "pourquoi"]),
    frozenset(["la", "las", "el", "los", "un", "una", "de", "del", "en", "qué", "que", "está", "están",
               "por", "con", "su", "para", "pero", "dónde", "ella", "él", "cómo", "sin"]),
)
HAN = re.compile(r"[\u3400-\u9fff]")
TERM = re.compile(r"(?:term|thuật ngữ|tên riêng|proper name)\s*[:=]?\s*$", re.IGNORECASE)


def _foreign(text):
    han = HAN.findall(text)
    if (len(han) >= 8 and len(han) * 2 >= sum(c.isalpha() for c in text)
            and len(set(han).intersection("她他在了是的们这那还把吗为什么不有到")) >= 2):
        return True
    words = WORDS.findall(text.casefold())
    if len(words) < 4:
        return False
    for group in FUNCTIONS:
        hits = [w for w in words if w in group]
        if len(set(hits)) >= 3 and 3 * len(hits) >= len(words):
            return True
    return False


def _names(text, sources):
    # Only consecutive capitalized words also present verbatim in the supplied material.
    words = list(WORDS.finditer(text))
    spans = []
    start = None
    for i, match in enumerate(words):
        if match[0][0].isupper():
            if start is None or not text[words[i - 1].end():match.start()].isspace():
                start = i
            end = match.end()
            for j in range(max(start, i - 8), i):
                left = words[j].start()
                if any(text[left:end] in src for src in sources):
                    if spans and spans[-1][1] >= left:
                        left = min(spans.pop()[0], left)
                    spans.append((left, end))
                    break
        else:
            start = None
    for a, b in reversed(spans):
        text = text[:a] + " " + text[b:]
    return text


def _sentences(values, field, stage, sources):
    sources = tuple(unicodedata.normalize("NFC", s) for s in sources)
    locked, terms = set(), set()
    for src in sources:
        for q in QUOTES.finditer(src):
            phrase = q[q.lastindex]
            locked.add(phrase)
            if TERM.search(src[:q.start()]):
                terms.add(phrase)
    for value in values:
        if not value:
            continue
        text = unicodedata.normalize("NFC", value)
        if field == "dialogue" and text.strip() in locked:
            continue

        def quotation(match):
            words = match[match.lastindex]
            if words in locked or (stage in {"evaluation", "staging_generation"} and any(words in s for s in sources)):
                return " "
            return "\n" + words + "\n"

        text = QUOTES.sub(quotation, text)
        for term in sorted(terms, key=len, reverse=True):
            text = re.sub(r"(?<!\w)" + re.escape(term) + r"(?!\w)", " ", text)
        for part in re.split(r"[\n.!?;。！？]+", _names(text, sources)):
            if WORDS.search(part):
                yield part


def _evidence(parts, target):
    short, other = [], []
    for part in parts:
        if _foreign(part):
            return "mismatch"
        if len(WORDS.findall(part)) < 4:
            short.append(part)
        else:
            other.append(part)
    if short:
        other.append(" ".join(short))
    signals = [classify(t) for t in other]
    # Keep the original VI/EN whole-field guard even for fragmented prose.
    if any(s not in {target, "unknown"} for s in [*signals, classify(" ".join(parts))]):
        return "mismatch"
    return target if signals and "unknown" not in signals else "unknown"


def check_generated(target: WritingLanguage, stage: str, fields: dict[str, Iterable[str]], *,
                    sources: Iterable[str] = (), scene: int | None = None, v2=False) -> dict[str, Signal]:
    """Pass only new values grouped by role. Never pass serialized schemas or user fields."""
    if target not in {"vi", "en"}:
        raise ValueError("A resolved writing language is required.")
    sources = tuple(s for s in sources if s)
    locked = set() if v2 else {m.group(m.lastindex) for source in sources for m in QUOTES.finditer(source)}

    def remove_quote(match):
        exact = match.group(match.lastindex)
        if any(exact in s for s in sources):
            return " "
        return match.group(0)

    results = {}
    for field, values in fields.items():
        if isinstance(values, str):
            raise TypeError("Group generated text by field before checking it.")
        if v2:
            parts = list(_sentences(values, field, stage, sources))
            signal = _evidence(parts, target)
            if signal == "mismatch":
                writing_check(stage, MISMATCH, target)
                raise GeneratedLanguageMismatch(stage, target, field, scene)
            if parts:
                writing_check(stage, "matched" if signal == target else "insufficient_evidence", target)
                results[field] = signal
            continue
        parts = []
        for value in values:
            if not value or (field == "dialogue" and value.strip() in locked):
                continue
            text = QUOTES.sub(remove_quote, value)
            if stage in {"scene_generation", "screenplay_generation"} and field == "action":
                # Check beats separately only after excluding complete, verified quotations.
                text = re.sub(r"(?<=[.!?])\s+", "\n", text)
            parts.extend(line for line in text.splitlines() if line.strip())
        signals = [classify(t) for t in parts]
        if len(parts) > 1:
            signals.append(classify(" ".join(parts)))
            # Check brief cues separately so longer prose cannot drown them out.
            short = [t for t in parts if len(WORDS.findall(unicodedata.normalize("NFC", t))) < 4]
            if 1 < len(short) < len(parts):
                signals.append(classify(" ".join(short)))
        if any(s not in {"unknown", target} for s in signals):
            writing_check(stage, MISMATCH, target)
            raise GeneratedLanguageMismatch(stage, target, field, scene)
        results[field] = target if target in signals else "unknown"
        if parts:
            writing_check(stage, "matched" if target in signals else "insufficient_evidence", target)
    return results


def check_fields(target, stage, fields, *, v2=False, **options):
    signals = check_generated(target, stage, fields, v2=v2, **options)
    if v2:
        return language_warning(signals)


def language_warning(signals):
    from app.application.intent_validation import WARNING

    labels = {"title", "note_labels", "heading", "location", "time", "section_fields"}
    if any(s == "unknown" for k, s in signals.items() if k not in labels):
        return WARNING
