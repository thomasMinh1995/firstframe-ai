"""A single optional plan schema chosen before sending the first byte."""
import json
import logging
import re
import unicodedata

from pydantic import BaseModel, ConfigDict, Field

from app.application.bilingual_story import source_texts
from app.core.artifacts import PlanSection


class MomentPlan(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    logline: str = Field(min_length=1, max_length=2000)
    beginning: str = Field(min_length=1, max_length=10000)
    middle: str = Field(min_length=1, max_length=10000)
    last_visible_beat: str = Field(min_length=1, max_length=10000)

    def sections(self):
        return (
            PlanSection("section-1", "Beginning", "Show the first action.", self.beginning),
            PlanSection("section-2", "Middle", "Follow the change.", self.middle),
            PlanSection("section-3", "Ending", "Hold the last visible beat.", self.last_visible_beat),
        )


GUIDE = {
    "English": (
        "Write title, logline and three short beats of one moment. In beginning and middle, show who "
        "does what, to whom, with which object, in the author's order. In last_visible_beat stop at the "
        "last visible action. Leave open decisions unanswered. Keep the author's silence or exact speech."
        " Let a gesture, sound or pause suggest feeling. Connect speech to a goal. Overlap gestures"
        " only where order allows. Omit filler."
    ),
    "Vietnamese": (
        "Viết title, logline và ba mốc ngắn của cùng một khoảnh khắc. Ở beginning và middle, cho thấy "
        "ai làm gì, cho ai, với vật nào, đúng thứ tự tác giả chọn. Dừng last_visible_beat ngay tại "
        "hành động nhìn thấy cuối cùng. Để ngỏ lựa chọn chưa chốt. Giữ im lặng hoặc đúng lời đã khóa."
        " Gợi cảm xúc bằng cử chỉ, âm thanh hoặc khoảng lặng. Gắn lời nói với mục đích."
        " Chỉ kết hợp cử chỉ đồng thời khi đúng trình tự tác giả chọn. Lược chi tiết thừa."
    ),
}
EXCLUDE = {
    "duration": r"\b(?:duration|thời lượng|giây|phút|minutes?|seconds?|mins?|secs?)\b|\b\d+\s*(?:s|m)\b|\d+:\d+",
    "structure": r"\b(?:scenes|chuyển sang|sang cảnh|chia cảnh|hết cảnh|hết đoạn|phân cảnh|màn|montage|"
                 r"acts?|intercut|cuts?|fade|cắt|chuyển cảnh|flashback|"
                 r"hồi tưởng|ngày hôm sau|next day|later that|years? later|ngày sau|năm sau|"
                 r"(?:nhiều|các|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười|\d+)\s+(?:\w+\s+)?cảnh)\b|"
                 r"\b(?:scene|cảnh)\s+(?:\d+|[a-z]|một|hai|ba|đầu|cuối|one|two|three)\b|\b(?:int|ext)\.",
    "details": r"\b(?:theme|style|production|notes|cast|tone|characters|conflict|motifs?|visuals?|"
               r"full plan|full outline|locations|settings|transitions|sequences|character list|"
               r"chủ đề|phong cách|sản xuất|diễn viên|tông|xung đột|hồ sơ nhân vật|"
               r"danh sách|toàn bộ|đầy đủ|địa điểm|bối cảnh)\b",
    "places": r"\b(?:multiple places|two places|nhiều nơi|hai nơi)\b|\b(?:from|từ)\b.{1,65}\b(?:to|đến|sang|tới)\b|"
              r"\b(?:rồi|sau đó|then) (?:đến|sang|tới|moves to)\b",
}
PLACE = r"\b(?:at|in|inside|outside|ở|trong|ngoài|tại)\s+\w+"
SINGLE = r"\b(?:(?:a|one|single) (?:brief |single )?(?:moment|scene)|một (?:khoảnh khắc|cảnh)|thoáng chốc)\b"


def _reason(creator):
    from app.application.author_evidence import ACTION, COUNT, HYPOTHETICAL
    from app.application.scene_count import SCENE_QUESTION

    # Only bound the normalized copy. Send the original source, including exact quotes.
    def norm(value):
        return unicodedata.normalize("NFC", value)

    idea, *rest = map(norm, source_texts(creator))
    if len(idea) > 600 or sum(map(len, rest)) > 400 or len(rest) > 6:
        return "length"
    text = " ".join([idea, *rest]).casefold()
    for reason, pattern in EXCLUDE.items():
        if re.search(pattern, text):
            return reason
    if len(re.findall(PLACE, text)) > 1:
        return "places"
    for answer in json.loads(creator)["clarifications"]:
        question = norm(answer["question"]).casefold()
        if answer["answer"].strip() and (SCENE_QUESTION.search(question) or re.search(EXCLUDE["duration"], question)):
            return "requirements"
    parts = re.split(r"[.!?;\n]+", idea.casefold().strip(".!?;"))
    if len(idea.split()) < 4 or len(parts) > 6 or HYPOTHETICAL.search(idea.casefold()):
        return "ambiguous"
    if re.search(SINGLE, idea.casefold()):
        return "single"
    visible = [p for p in parts if ACTION.match(p.strip())]
    if len(visible) == 1 and len(parts) == 1 and not COUNT.search(idea.casefold()):
        return "single"
    if visible and (len(visible) > 1 or re.search(r"\b(?:then|rồi|sau đó|before|trước khi)\b", idea.casefold())):
        return "single"
    return "ambiguous"


def choose(creator, *, fixed, override):
    reason = "override" if override else "fixed" if fixed else _reason(creator)
    selected = reason == "single"
    logging.getLogger(__name__).info("planning route=%s reason=%s", "moment" if selected else "full", reason)
    return selected
