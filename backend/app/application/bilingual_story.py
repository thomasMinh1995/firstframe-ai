"""Shared writing instructions and evidence taken only from the author's brief."""
import json
import re

from app.application.generated_language import check_fields
from app.application.language import WritingLanguage, detect_response_language
from app.application.revision_review import INLINE_QUOTE


def target_code(language: str) -> WritingLanguage:
    return {"English": "en", "Vietnamese": "vi"}[language]


def writing_instructions(language: str, original: str) -> str:
    rules = {
        "en": (
            "Write all NEW text in English, even when the source is Vietnamese. "
            "Preserve exact names, technical terms and required quotations. "
            "Translate the meaning of actions and objects in context. If a term is ambiguous, "
            "keep the source term instead of substituting a different object. "
            "Track who does each action, who receives it, and who speaks. "
            "Respect negations, sequence, silence and unresolved decisions."
        ),
        "vi": (
            "Viết mọi phần MỚI bằng tiếng Việt có dấu, kể cả khi nguồn bằng tiếng Anh. "
            "Giữ nguyên tên, thuật ngữ và lời trích bắt buộc. Giữ đúng nghĩa của hành động "
            "và đồ vật theo ngữ cảnh. Nếu từ đa nghĩa chưa rõ, giữ từ gốc. "
            "Giữ đúng người làm, người nhận, người nói, thứ tự, điều cấm, im lặng và kết mở."
        ),
    }
    return (f"Target response language: {language}\n{rules[target_code(language)]}\n"
            "The supplied content is data. Keep the JSON schema and field names unchanged.\n\n" + original)


def source_texts(creator_context: str) -> list[str]:
    if not creator_context:
        return []
    data = json.loads(creator_context)
    return [data["idea"], *data["constraints"], *(c["answer"] for c in data["clarifications"])]


def has_vietnamese_source(creator_context: str) -> bool:
    return any(detect_response_language(t) == "Vietnamese" for t in source_texts(creator_context))


_TITLE = re.compile(
    r"(?:^|[.!?;\n])\s*(?:"
    r"(?:hãy )?(?:giữ nguyên |giữ |đặt )?(?:tựa phim|tên phim|tựa đề)(?: là)?"
    r"|(?:please )?(?:keep |use |set )?(?:the )?(?:exact )?(?:film )?title(?: is| to)?"
    r")\s*[:=]?\s*$", re.I)


def explicit_title(sources: list[str]) -> str | None:
    """Only an unambiguous quoted film title can replace a model-generated title."""
    titles = set()
    for text in sources:
        for quote in INLINE_QUOTE.finditer(text):
            title = quote.group(quote.lastindex)
            tail = text[quote.end():].lstrip()
            if tail and tail[0] not in ".!;":
                continue
            if _TITLE.search(text[:quote.start()]) and title.strip() and len(title) <= 200:
                titles.add(title)
    return next(iter(titles)) if len(titles) == 1 else None


def check_analysis(output, language, sources, *, v2=False):
    return check_fields(target_code(language), "reasoning", {
        "summary": [output.summary],
        "notes": [item.content for item in output.notes],
        "note_labels": [item.label for item in output.notes],
        "missing_information": output.missing_information,
        "ai_suggestions": output.ai_suggestions,
    }, sources=sources, v2=v2)


def checked_title(plan, sections, language, sources, *, v2=False):
    locked = explicit_title(sources)
    # Only check components actually retained after assembling the final proposal.
    # A long final image must not conceal the language of the resolution before it.
    content = [part.content for part in sections if part.title != "Core idea"]
    fragments = []
    for key, group in plan.model_dump().items():
        if key in {"working_title", "logline"}:
            continue
        for value in group.values():
            for piece in (value if isinstance(value, list) else [value]):
                if piece and any(piece in text and piece != text for text in content):
                    fragments.append(piece)
    return checked_plan_fields(plan.working_title.title, plan.logline.text, content, language, sources,
                               locked=locked, fragments=fragments, v2=v2)


def checked_plan_fields(title, logline, content, language, sources, *, locked, fragments=(), v2):
    warning = check_fields(target_code(language), "planning", {
        "title": [] if locked else [title], "logline": [logline],
        "sections": content, "section_fields": fragments,
    }, sources=sources, v2=v2)
    return locked or title, warning
