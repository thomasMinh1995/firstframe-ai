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


def check_generated(target: WritingLanguage, stage: str, fields: dict[str, Iterable[str]], *,
                    sources: Iterable[str] = (), scene: int | None = None) -> dict[str, Signal]:
    """Pass only new values grouped by role. Never pass serialized schemas or user fields."""
    if target not in {"vi", "en"}:
        raise ValueError("A resolved writing language is required.")
    sources = tuple(s for s in sources if s)
    locked = {m.group(m.lastindex) for source in sources for m in QUOTES.finditer(source)}

    def remove_quote(match):
        exact = match.group(match.lastindex)
        if any(exact in s for s in sources):
            return " "
        return match.group(0)

    results = {}
    for field, values in fields.items():
        if isinstance(values, str):
            raise TypeError("Group generated text by field before checking it.")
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
