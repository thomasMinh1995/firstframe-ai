"""Only the line is generated. The saved target is authoritative at send and adoption."""
import json
import re
from dataclasses import replace
from unicodedata import category, normalize

from pydantic import BaseModel, ConfigDict, Field

from app.api.schemas.screenplays import BlockRevisionResult
from app.application.author_evidence import from_screenplay, passages, relevant
from app.application.bilingual_continuity import silent, spoken_lines
from app.application.generated_language import QUOTES
from app.application.outline_cuts import closing_quotes
from app.application.screenplay_composition import SceneSourceConflict

CONTRACT = "single-dialogue-v1"
GUIDE = (
    "Rewrite the selected spoken line only. Return one JSON object with text only. Keep the speaker, "
    "meaning, intent and terms of address. Respond with the words to speak. Omit labels, stage directions, "
    "markup and explanations. When shorter is true, use fewer characters than the original line."
)
SHORTER = re.compile(r"\b(?:ngắn (?:hơn|lại)|rút (?:ngắn|gọn)|nói gọn|gọn hơn|shorter|shorten|more concise)\b")
NEGATED = re.compile(r"\b(?:đừng|không|never|not|don't|don’t|without|no need to)\b(?: \w+){0,5}\s*$")
LOCK = re.compile(r"\b(?:nguyên văn|chính xác|giữ nguyên|khóa|không (?:được )?(?:thay đổi|đổi|sửa|viết lại)|"
                  r"exact(?:ly)?|verbatim|unchanged|locked|do not (?:change|edit|alter)|must (?:say|ask))\b")
FIXED = re.compile(
    r"\b(?:(?:giữ nguyên|không (?:được )?(?:thay đổi|sửa|đổi|viết lại)|khóa|nguyên văn) (?:tất cả )?"
    r"(?:lời thoại|câu thoại|thoại|câu này)|(?:lời thoại|câu thoại) (?:đã )?khóa"
    r"|(?:do not|don't|don’t|never) (?:edit|change|alter|rewrite) (?:the |this )?(?:dialogue|line)"
    r"|(?:dialogue|line) (?:is |must be )?(?:locked|unchanged|verbatim|exactly as written|as is))\b")
DIRECTION = re.compile(r"\([^)]+\)|\[[^\]]+\]")
LABEL = re.compile(r"^(?:[\w .'\-]{1,80}(?:\s*\([^)]*\))?\s*(?:(?<!\d)[:：]|[:：](?!\d))|[({\[<#*]|"
                   r"[\w -]{1,60} (?:nói|hỏi|đáp|says?|asks?|replies)[ ,]*[“\"])", re.IGNORECASE)


class SpokenText(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    text: str = Field(min_length=1, max_length=10000, strict=True)


def _clean(text):
    return normalize("NFC", text).strip()


def _spoken_key(text):
    text = _clean(text)
    if quote := QUOTES.fullmatch(text):
        text = quote[quote.lastindex]
    return " ".join(LABEL.sub("", text).casefold().split())


def _shorter(command):
    words = QUOTES.sub(" ", _clean(command).casefold())
    return any(not NEGATED.search(words[:m.start()]) for m in SHORTER.finditer(words))


def checked_source(proposal, target, active):
    selected, = [b for b in target.blocks if b.id in proposal.block_ids]
    original = _clean(selected.text)
    if not original or not selected.speaker.strip() or selected.kind != "dialogue":
        raise SceneSourceConflict("Kiểm tra lại người nói và lời thoại gốc.")
    lines = set(closing_quotes(proposal.source_screenplay.source_outline.source.context))
    lines.update(s.line for s in spoken_lines(active, None) if s.required)
    for row in active:
        if row.uncertain:
            continue
        if not row.quotes and FIXED.search(row.key):
            raise SceneSourceConflict("Câu thoại đã khóa. Hãy kiểm tra lại yêu cầu sửa.")
        if LOCK.search(row.key):
            lines.update(row.quotes)
    unlabelled = LABEL.sub("", original).strip()
    values = {original, unlabelled, *(m[m.lastindex] for m in QUOTES.finditer(original))}
    values.update(row.text for row in passages("selected", unlabelled))
    if silent(active) or set(map(_spoken_key, values)).intersection(map(_spoken_key, lines)):
        raise SceneSourceConflict("Câu thoại đã khóa hoặc cảnh yêu cầu im lặng. Hãy kiểm tra nguồn.")
    return selected


def request(base, proposal, target, active):
    selected = checked_source(proposal, target, active)
    index = target.blocks.index(selected)
    context = json.loads(base.input_text)
    data = {
        "author_request": context["author_request"],
        "shorter": _shorter(proposal.instructions),
        "selected": selected.model_dump(exclude={"id"}),
        "before": [b.model_dump(exclude={"id"}) for b in target.blocks[max(0, index - 1):index]],
        "after": [b.model_dump(exclude={"id"}) for b in target.blocks[index + 1:index + 2]],
        "choices": list(dict.fromkeys(r.text for r in active if not r.blocks)),
    }
    for key in ("speaker_self_references", "speaker_addresses"):
        if selected.speaker in context.get(key, {}):
            data[key] = {selected.speaker: context[key][selected.speaker]}
    return replace(base, instructions=GUIDE, input_text=json.dumps(data, ensure_ascii=False),
                   response_model=SpokenText)


def reconstruct(raw, proposal, target):
    line = SpokenText.model_validate(raw)
    block, = [b for b in target.blocks if b.id in proposal.block_ids]
    expected = block.model_dump(exclude={"id"})
    return BlockRevisionResult(replacements=[{
        "block_id": block.id, "expected": expected, "replacement": {**expected, "text": line.text},
    }])


def validate(proposal, target, scene):
    script = proposal.source_screenplay
    index = script.scenes.index(target)
    rows = from_screenplay(script, instructions=proposal.instructions, position=index, blocks=proposal.block_ids)
    try:
        selected = checked_source(proposal, target, relevant(rows, index, proposal.block_ids))
    except SceneSourceConflict as error:
        raise ValueError(str(error)) from error
    updated = next(b for b in scene.blocks if b.id == selected.id)
    old, new = _clean(selected.text), _clean(updated.text)
    if (updated.kind, updated.speaker) != ("dialogue", selected.speaker):
        raise ValueError("Giữ nguyên người nói và loại khối.")
    if (not new or LABEL.match(new) or QUOTES.fullmatch(new) or DIRECTION.search(new) or len(new.splitlines()) != 1
            or any(category(c) in {"Cc", "Cf"} for c in new)):
        raise ValueError("Chỉ nhập lời thoại, bỏ nhãn người nói và chỉ dẫn.")
    if _spoken_key(new) == _spoken_key(old):
        raise ValueError("Câu thoại chưa thay đổi.")
    if _shorter(proposal.instructions) and len(new) >= len(old):
        raise ValueError("Câu thoại mới cần ngắn hơn câu gốc.")
