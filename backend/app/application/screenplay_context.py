"""Bound text requests without silently dropping the author's source."""
import json

from app.application.ai_provider import (
    ProviderRequestError, StructuredProvider, StructuredRequest, response_schema, strict_json_instructions,
)


SCREENPLAY_OUTPUT_TOKENS = 4096
UNANSWERED_QUESTIONS_RULE = (
    "\nLeave unanswered_questions open unless answered elsewhere by the author. "
    "A question does not establish facts or supply dialogue."
)


class ScreenplayContextTooLarge(ProviderRequestError):
    pass


def required_evidence(data, existing, rows):
    # Keep repeated source clauses in order. A complete idea already present needs no second copy.
    idea = data.get("author_intent", {}).get("idea")
    selected = [r.text for r in rows if not r.uncertain and not (
        r.source_ref == "idea" and r.scene is None and idea and r.text in idea
    )]
    return [*(x for x in existing or () if x not in selected), *selected]


def request_context_size(request: StructuredRequest, provider: StructuredProvider) -> tuple[int, int]:
    # Leave room for the response and chat-template overhead.
    context_limit = provider.metadata.parameters.get("num_ctx")
    if context_limit is None and provider.metadata.provider != "gemini":
        context_limit = 16384
    budget = min(12000, max(0, context_limit - SCREENPLAY_OUTPUT_TOKENS - 512)) if isinstance(context_limit, int) else 12000
    size = len(request.input_text.encode()) + len(strict_json_instructions(request).encode())
    if provider.metadata.provider == "gemini":
        # Conservative application cap in bytes, not a model token estimate.
        schema = response_schema(request, "gemini")
        size += len(json.dumps(schema, ensure_ascii=False, separators=(",", ":")).encode())
    return size, budget


def check_context_budget(request: StructuredRequest, provider: StructuredProvider) -> None:
    size, budget = request_context_size(request, provider)
    if size > budget:
        raise ScreenplayContextTooLarge(
            f"Ngữ cảnh vượt giới hạn yêu cầu AI hiện hỗ trợ ({size}/{budget} byte); chưa gửi AI. "
            "Bản tác giả vẫn giữ, bạn có thể tiếp tục tự viết và lưu."
        )
