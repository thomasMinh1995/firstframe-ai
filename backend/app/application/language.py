"""Conservative Vietnamese/English hints; the creator can always choose explicitly."""

import re
import unicodedata
from typing import Literal

WritingLanguage = Literal["vi", "en"]
ResponseLanguage = Literal["auto", "vi", "en"]

VI_WORDS = frozenset(
    ["một", "người", "của", "và", "muốn", "học", "hành", "trình", "hướng", "dẫn", "các", "bạn", "làm", "bài", "tập", "không", "được", "vẫn", "tiếp", "tục", "giúp", "khi", "tôi", "là", "có", "để", "với", "nhưng", "trong", "chưa", "đến", "từ", "sau", "về", "gia", "đình", "mẹ", "cha", "con", "trước", "rời", "câu", "chuyện", "phim", "nhân", "vật", "tên", "chờ", "đợi", "giữ", "kết", "mở", "chỉ", "quay", "hai", "căn", "bếp", "cảm", "giác", "im", "lặng", "thoại", "xin", "lỗi", "gái", "trai", "mình", "cô", "ấy", "ông", "anh", "em", "này", "những", "lựa", "chọn", "quyết", "định", "thấy", "biết", "cuộc", "sống"]
)
EN_WORDS = frozenset(
    ["a", "an", "the", "and", "or", "but", "of", "to", "for", "with", "without", "from", "in", "on", "at", "before", "after", "while", "who", "whose", "that", "this", "these", "those", "is", "are", "was", "were", "be", "has", "have", "her", "his", "their", "he", "she", "they", "we", "you", "i", "it", "my", "our", "not", "wants", "want", "helps", "help", "young", "named", "tutor", "learner", "student", "mother", "father", "daughter", "son", "story", "idea", "film", "short", "quiet", "kitchen", "waits", "waiting", "goodbye", "leaves", "meet", "must", "one", "last", "time", "learning", "exercise"]
)
EN_WORDS = EN_WORDS | {"stand", "stands", "whether", "leave"}


class LanguageSelectionRequired(ValueError):
    pass


def detect_response_language(text: str) -> str | None:
    # Whole words avoid `con` in `concert`; accents or names alone are not language evidence.
    words = re.findall(r"[^\W\d_]+", unicodedata.normalize("NFC", text).casefold())
    vi = [word for word in words if word in VI_WORDS]
    en = [word for word in words if word in EN_WORDS]
    # Sparse shared words (French `film`, `son`) cannot establish a language.
    # Place-name tokens `Việt`, `Nam` are deliberately not Vietnamese hints.
    if len(set(vi)) >= 2 and len(vi) > 2 * len(en):
        if 3 * len(vi) >= len(words):
            return "Vietnamese"
        # Narratives may use many words outside the dictionary. Count Vietnamese
        # spellings only with two distinct accented dictionary words as anchors.
        accented = {word for word in vi if not word.isascii()}
        marked = sum(1 for word in words if re.search(r"[ăđơưạ-ỹ]", word))
        if len(accented) >= 2 and 3 * marked >= len(words):
            return "Vietnamese"
    if len(set(en)) >= 2 and len(en) > 2 * len(vi) and 3 * len(en) >= len(words):
        return "English"
    return None


def resolve_writing_target(text: str, choice: ResponseLanguage = "auto") -> WritingLanguage:
    """Resolve a command once from the author's saved choice and its actual source."""
    if choice in ("vi", "en"):
        return choice
    if choice != "auto":
        raise ValueError("Unsupported response language.")
    detected = detect_response_language(text)
    if detected is None:
        raise LanguageSelectionRequired(
            "Chưa xác định chắc chắn ngôn ngữ. FirstFrame hiện hỗ trợ tiếng Việt và tiếng Anh; "
            "hãy chọn ngôn ngữ đầu ra trước khi tiếp tục. Nội dung đã lưu vẫn được giữ."
        )
    return "vi" if detected == "Vietnamese" else "en"


def writing_language_name(target: WritingLanguage) -> str:
    return {"vi": "Vietnamese", "en": "English"}[target]


def resolve_response_language(text: str, choice: ResponseLanguage = "auto") -> str:
    return writing_language_name(resolve_writing_target(text, choice))
