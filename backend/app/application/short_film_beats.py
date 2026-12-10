"""Expand a timed Vietnamese scene around its saved actions and authored cut."""
import json
import re
from dataclasses import dataclass
from typing import Annotated

from pydantic import Field, create_model

from app.api.schemas.screenplays import SceneWritingResult, WrittenDialogue
from app.application.ai_provider import StructuredRequest
from app.application.review_opposition import contains, normalized
from app.application.scene_count import NUMBER, WORDS
from app.application.screenplay_composition import SceneSourceConflict, cast_names, sentences

SHORT = re.compile(r"\b(?:2|hai)\s*(?:[-–—]|đến|tới)\s*(?:3|ba)\s*phút\b", re.I)
NUMBERED_STOP = re.compile(rf"\bcảnh ({NUMBER}) (?:dừng|kết thúc) (?:khi|ở) ([^.!?;\n]+)", re.I)
FINAL_QUOTE = re.compile(r'[“"]([^”"\n]+)[”"][.!?]?\s+(?:phim )?cắt (?:ngay )?sau (?:câu|lời thoại)', re.I)
HAND_STOPS = (re.compile(r"\b(?:dừng|ngừng) (?:tay|lại)\b", re.I),
              re.compile(r"\b(?:thả|buông|rời) tay\b", re.I))
SPOKEN_DETAIL = re.compile(r'[“”"?]|\b(?:hỏi|đáp|trả lời|gật đầu|lắc đầu|nói rằng)\b', re.I)
CUT_NOTE = re.compile(r"^(?:cắt\b|câu thoại cuối\b|điểm dừng\b|[^.!?]{1,40}\bchưa trả lời\b)", re.I)


@dataclass(frozen=True)
class ShortFilmBeats:
    request: StructuredRequest
    actions: list[str]
    heading: str
    closing: WrittenDialogue | None
    stop: re.Pattern | None
    future_actions: list[str]
    absent_cast: list[str]
    seconds: int

    def render(self, response):
        output = self.request.response_model.model_validate(response)
        details = [detail.strip() for detail in output.details]
        keys = {normalized(detail).rstrip(".") for detail in details}
        anchors = [normalized(action).rstrip(".") for action in self.actions + self.future_actions]
        if len(keys) != len(details) or any(len(key) < 8 for key in keys):
            raise ValueError("Give each beat a distinct visible detail.")
        for detail in details:
            if (SPOKEN_DETAIL.search(detail) or (self.stop and self.stop.search(detail))
                    or any(contains(detail, anchor) for anchor in anchors)
                    or any(contains(detail, name) for name in self.absent_cast)):
                raise ValueError("A detail crossed an approved action, cast or dialogue boundary.")
        blocks = [{"kind": "action", "text": f"{detail} {action}"}
                  for detail, action in zip(details, self.actions, strict=True)]
        if self.closing:
            blocks.append(self.closing.model_dump())
        return SceneWritingResult(scene={"heading": self.heading, "blocks": blocks}).scene


def _split_closing(action, line, cast):
    quoted = re.search(r'[“"]' + re.escape(line) + r'[”"]', action)
    if not quoted or any(not CUT_NOTE.search(beat) for beat in sentences(action[quoted.end():].lstrip(" ."))):
        raise SceneSourceConflict("Hãy ghi câu kết nguyên văn ở cuối diễn tiến cảnh, đúng điểm cắt đã chốt.")
    before = sentences(action[:quoted.start()])
    cue = before.pop() if before else ""
    speech = re.search(r"\b(?:hỏi|nói)\b", cue, re.I)
    lead = cue[:speech.start()].rstrip(" ,:") if speech else ""
    lead = re.sub(r"\b(?:rồi|và)$", "", lead, flags=re.I).rstrip(" ,:")
    speaker = next((name for name in sorted(cast, key=len, reverse=True)
                    if re.match(r"^" + re.escape(normalized(name)) + r"(?!\w)", normalized(lead))), None)
    if not speaker:
        raise SceneSourceConflict("Hãy ghi tên người nói trước câu kết để khớp với nhân vật của cảnh.")
    if normalized(lead) != normalized(speaker):
        before.append(lead + ".")
    return before, WrittenDialogue(kind="dialogue", speaker=speaker, text=line)


def plan_short_film_scene(proposal, source, target, position):
    script = proposal.source_screenplay
    outline = script.source_outline
    context = outline.source.context
    texts = [context.idea, *context.constraints, *(item.answer for item in context.clarifications)]
    if not any(SHORT.search(text) for text in texts):
        return None
    quotes = {quote for text in texts for quote in FINAL_QUOTE.findall(text)}
    stops = {beat for text in texts for number, beat in NUMBERED_STOP.findall(text)
             if (int(number) if number.isdecimal() else WORDS[number.casefold()]) == position + 1}
    if len(quotes) > 1 or len(stops) > 1:
        raise SceneSourceConflict("Brief có nhiều điểm cắt khác nhau. Hãy chốt điểm dừng cho cảnh trước khi viết.")
    if not quotes and not stops:
        return None

    cast = cast_names([source])
    final = position == len(script.scenes) - 1
    closing_line = next(iter(quotes), None) if final else None
    actions, closing = (_split_closing(source.action, closing_line, cast)
                        if closing_line else (sentences(source.action), None))
    stop = next((cue for cue in HAND_STOPS if cue.search(next(iter(stops), ""))), None)
    if stop and [i for i, action in enumerate(actions) if stop.search(action)] != [len(actions) - 1]:
        raise SceneSourceConflict("Hãy đặt hành động dừng tay đã chốt ở đúng cuối diễn tiến cảnh.")
    if not actions or any('“' in action or '"' in action or any(quote in action for quote in quotes) for action in actions):
        raise SceneSourceConflict("Hãy tách hành động của cảnh và giữ câu kết ở đúng cảnh đã chốt.")

    seconds, remainder = divmod(150, len(script.scenes))
    seconds += position < remainder
    previous = script.scenes[position - 1].blocks if position else []
    response_model = create_model("ShortFilmSceneDetails", details=(
        list[Annotated[str, Field(min_length=8, max_length=460,
                                 description="Chi tiết diễn xuất xảy ra ngay trước mốc, không kể lại mốc.")]],
        Field(min_length=len(actions), max_length=len(actions)),
    ))
    scene_limits = source.keep_or_avoid
    instructions = proposal.instructions
    for quote in quotes:
        scene_limits = scene_limits.replace(quote, "[câu kết đã giữ]")
        instructions = instructions.replace(quote, "[câu kết đã giữ]")
    request = StructuredRequest(
        stage="screenplay_generation",
        instructions=(
            "Viết chi tiết diễn xuất ngắn bằng tiếng Việt cho từng mục trong approved_beats. "
            "Mỗi chi tiết cho thấy tay, ánh nhìn, tư thế hoặc sức lực thay đổi thế nào ngay trước mốc đó. "
            "Ứng dụng tự viết nguyên văn mốc sau chi tiết của bạn. Không kể lại mốc ở bất kỳ vị trí nào. "
            "Ví dụ, nếu mốc là 'An đóng ngăn kéo', hãy viết 'An tì lòng bàn tay lên mép gỗ, vai hơi nhô ra trước.'. "
            "Chỉ dùng người, vật và nơi trong dữ liệu, ví dụ không phải nội dung phim. "
            "Mỗi mục dài một hoặc hai câu, viết một chuyển động nhỏ khác biệt để giữ nhịp diễn. "
            "Giữ vật ở cùng chỗ và giữ đúng trạng thái trước mốc. Không cho ai bước vào, rời đi, "
            "lặp thao tác, lên tiếng hoặc thực hiện hành động của mốc sau. "
            "Dừng ở nhịp cuối đã lưu. Ứng dụng tự thêm câu kết nếu đã chốt. Trả mảng details đúng thứ tự."
        ),
        input_text=json.dumps({
            "allowed_cast": cast, "location": source.location, "time": source.time,
            "entry_state": next((block.text for block in reversed(previous) if block.kind == "action"), ""),
            "approved_beats": [
                {"phase": "end" if final and index == len(actions) - 1 else
                 "opening" if index == 0 else "development", "action": action}
                for index, action in enumerate(actions)
            ],
            "target_scene_seconds": seconds, "closing_dialogue_reserved": bool(closing),
            "author_request": instructions, "scene_limits": scene_limits,
        }, ensure_ascii=False),
        response_model=response_model,
    )
    outsiders = [normalized(name) for name in cast_names(outline.scenes)
                 if normalized(name) not in {normalized(person) for person in cast}]
    future = [beat for scene in outline.scenes[position + 1:] for beat in sentences(scene.action)]
    return ShortFilmBeats(request, actions, target.heading.strip() or source.title,
                          closing, stop, future, outsiders, seconds)
