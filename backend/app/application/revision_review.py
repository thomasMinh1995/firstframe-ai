"""Exact source anchors shared by initial and manual review."""

import re
import unicodedata
from bisect import bisect_right
from collections.abc import Sequence
from difflib import SequenceMatcher
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.application.review_failure import ReviewEvidenceError
from app.application.review_opposition import FINAL_QUOTE, contains, normalized
from app.core.artifacts import RevisionNote, RevisionTarget

BROWSER_WHITESPACE = (
    "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006"
    "\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
)
# A single quote inside a word is an apostrophe, even inside a quoted sentence.
INLINE_QUOTE = re.compile(
    r'“([^”\n]+)”|"([^"\n]+)"|«([^»\n]+)»'
    r"|(?<!\w)'((?:[^'\n]|(?<=\w)'(?=\w))+)'(?!\w)"
    r"|‘((?:[^’\n]|(?<=\w)’(?=\w))+)’(?!\w)"
)


class CardReview(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    card_id: str
    decision_id: str
    related_card_id: str | None
    observation: str = Field(min_length=1)
    comparison: Literal["aligned", "uncertain", "mismatch"]
    suggestion: str

    @property
    def source_ids(self) -> tuple[str, ...]:
        return (self.card_id,) if self.related_card_id is None else (self.card_id, self.related_card_id)


class _ThreeSourceReview(CardReview):
    """Presentation only. Never add derived context to the provider schema or receipt."""
    context_ids: tuple[str, str]

    @property
    def source_ids(self) -> tuple[str, ...]:
        return (self.card_id, *self.context_ids)


class DecisionCheck(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    decision_id: str
    draft_comparison: Literal["aligned", "mismatch", "uncertain", "not_applicable"]
    card_ids: list[str]
    draft_reason: str = Field(min_length=1)
    suggestion_comparison: Literal["aligned", "mismatch", "uncertain", "not_applicable"]
    suggestion_reason: str = Field(min_length=1)


class GroundedDecisionCheck(DecisionCheck):
    draft_quote: str = Field(description=(
        "Copy ONE continuous excerpt, preferably from one cited card. Never join passages, skip words "
        "or copy author decisions. For a form of address quote the speaker. Empty only for uncertain/not_applicable."))
    suggestion_comparison: Literal["aligned", "mismatch", "uncertain", "not_applicable"] = Field(
        description="If reviews[0].suggestion is empty, this MUST be not_applicable. Otherwise check that exact suggestion.")


def review_card_ids(context: dict) -> list[str]:
    neighbors = [pair["related_card_id"] for pair in context["neighbor_checks"]]
    return list(dict.fromkeys([*context["focus_card_ids"], *neighbors])) or [
        card["id"] for card in context["cards"]]


_ADDRESS_CLAIM = re.compile(
    r"\b(?:xưng hô|cách xưng|đại từ nhân xưng|gọi (?:cha|bố|ba|mẹ|con) là"
    r"|(?:terms?|forms?) of address|pronouns?)\b", re.I)
_REPORTED_ADDRESS = re.compile(
    r"\b(?:gọi (?:\w+ ){1,4}là|(?:tự )?xưng(?! hô)|calls? (?:him|her|them|(?:his|her|their) \w+)"
    r"|addresses \w+ as) +[“\"‘']?((?!(?:on|by|from|at|to)\b)[\w-]+)", re.I)
_SPEAKS = re.compile(
    r"\b(?:nói|hỏi|thưa|gọi|đáp|bảo|thì thầm|kêu|says?|said|asks?|asked|replies|replied)"
    r"(?: \w+){0,4}[,:]?\s*$", re.I)


def _voiced(text: str, start: int, end: int) -> bool:
    """Require actual words inside the cited span on the main card."""
    def overlaps(left, right):
        return re.search(r"\w", text[max(start, left):min(end, right)])

    def asserted(offset):
        return not re.search(r"\b(?:chưa|không|định|muốn|sẽ|not|never)(?: \w+)?\s+$", text[:offset], re.I)

    quotes = list(INLINE_QUOTE.finditer(text))
    for usage in _REPORTED_ADDRESS.finditer(text):
        if any(q.start() <= usage.start() < q.end() for q in quotes):
            continue
        if asserted(usage.start()) and overlaps(*usage.span(1)):
            return True
    for quote in quotes:
        if not overlaps(quote.start() + 1, quote.end() - 1):
            continue
        lead = text[:quote.start()].strip()
        if not lead or (lead.endswith(":") and lead[:-1].istitle() and len(lead.split()) <= 4
                        and lead[:-1].casefold() not in {"biển", "bảng", "chữ", "nhãn", "sign", "label"}):
            return True
        cue = _SPEAKS.search(lead)
        if cue and asserted(cue.start()):
            return True
    return False


def address_evidence_card_ids(cards: list[dict]) -> list[str]:
    """Use the same evidence rule for the visible choices and the publication check."""
    return [card["id"] for card in cards if _voiced(card["text"], 0, len(card["text"]))]


def _address_choice(text: str) -> bool:
    return bool(_ADDRESS_CLAIM.search(text) or _REPORTED_ADDRESS.search(text)
                or re.search(r"\bcách gọi (?:nhau|cha|bố|ba|mẹ|con)\b", text, re.I))


def compact_review_prompt(prompt: str, context: dict) -> str:
    if any(_address_choice(item["text"]) for item in context["decisions"]):
        prompt += (
            "\nLời kể về quan hệ gia đình không chứng minh cách nhân vật xưng hô. "
            "Chỉ báo sai khi card chính cho thấy lời nói hoặc cách gọi thực sự trái lựa chọn. "
            "Không tự buộc người im lặng lên tiếng."
        )
    return prompt


def _needs_voiced_evidence(review, selected, context):
    claim = " ".join((review.observation, review.suggestion, selected.draft_reason))
    choice = next(d["text"] for d in context["decisions"] if d["id"] == review.decision_id)
    if not (_ADDRESS_CLAIM.search(claim) or _address_choice(choice) and (
            _REPORTED_ADDRESS.search(claim) or re.search(r"\bcách gọi\b", claim, re.I))):
        return False
    # A choice may separately govern narration or explicitly require an utterance.
    choice = re.sub(r"\b(?:không (?:cần |nhất thiết )?phải|không bắt buộc|must not)\b", "", choice, flags=re.I)
    return not re.search(r"\b(?:lời kể|lời dẫn truyện|narration|narrator|"
                         r"(?:bắt buộc|phải) (?:phải )?(?:nói|thốt|lên tiếng)|must (?:say|speak))\b", choice, re.I)


_MISSING_ADDRESS = re.compile(
    r"\b(?:thiếu|vắng|chưa(?! đúng)|không(?: hề)? (?:có|thấy|thể hiện)|chưa hề)"
    r"(?: \w+){0,8} (?:xưng(?: hô)?|gọi|đại từ|lời thoại|hội thoại|lên tiếng|nói)\b"
    r"|\b(?:xưng hô|cách gọi|lời thoại)(?: \w+){0,4} (?:còn thiếu|vắng mặt|chưa xuất hiện)\b"
    r"|\b(?:missing|absent|lacks?|absence of|does not (?:call|address|say)|never (?:calls?|says?))\b",
    re.I,
)
_ADD_SPEECH = re.compile(
    r"\b(?:thêm|bổ sung|viết thêm|chèn|add|insert)(?: \w+){0,5} "
    r"(?:thoại|lời|câu|lượt nói|dialogue|reply|line)\b",
    re.I,
)


def _asserts_missing_address(review, selected):
    # Do not count the character's own words as the critic's rationale.
    for field in (review.observation, selected.draft_reason):
        if _MISSING_ADDRESS.search(INLINE_QUOTE.sub(" ", field)):
            return True
    for clause in re.split(r"[.!?;\n]+", INLINE_QUOTE.sub(" ", review.suggestion)):
        if _ADD_SPEECH.search(clause) and not re.search(
                r"\b(?:không|đừng|tránh|do not|avoid)(?: \w+){0,2} (?:thêm|bổ sung|add|insert)\b",
                clause, re.I):
            return True
    return False


def _speaker_matches(card, start, speaker):
    lead = card[:start].rstrip()
    cue = _SPEAKS.search(lead)
    if cue:
        # In "Hải hỏi Bình:" the final name is the listener, not a dialogue label.
        return bool(re.search(rf"\b{speaker}\s+$", lead[:cue.start()]))
    return bool(re.search(rf"\b{speaker}:$", lead))


def _named_uses(text):
    for usage in _REPORTED_ADDRESS.finditer(text):
        if any(q.start() <= usage.start() < q.end() for q in INLINE_QUOTE.finditer(text)):
            continue
        who = re.search(r"\b(\w+)\s+$", text[:usage.start()])
        if who and who[1].istitle():
            relation = text[usage.start():usage.start(1)].rstrip("“\"‘' ").strip()
            yield who[1], normalized(relation), normalized(usage[1])


_OPENING_TERM = re.compile(r"(?:ba|bố|cha|má|mẹ|con|cháu|ông|bà|anh|chị|em|cậu|bạn)\b", re.IGNORECASE)


def _addressed_lines(card):
    for quote in INLINE_QUOTE.finditer(card):
        cue = _SPEAKS.search(card[:quote.start()].rstrip())
        if cue:
            recipient = normalized(cue[0]).rstrip(":,").partition(" ")[2].removeprefix("với ")
            if recipient:
                yield quote, recipient
        elif card[:quote.start()].rstrip().endswith(":"):
            # An explicit vocative can name the listener even without a speech verb.
            call = re.match(r"(bố|cha|ba|mẹ|má) ơi\b", normalized(quote[0][1:-1]))
            if call:
                yield quote, "cha" if call[1] in {"bố", "ba", "cha"} else "mẹ"


def _contrary_address(card, cited, required, claims, lines):
    """A whole speech turn needs a conflicting use, not just a speech verb."""
    for name, relation, expected in required:
        if claims and not any(c[:2] == (name, relation) for c in claims):
            continue
        for use in _REPORTED_ADDRESS.finditer(card):
            if (re.search(rf"\b{re.escape(name)}\s+$", card[:use.start()])
                    and normalized(use[0]).startswith(relation + " ")
                    and normalized(use[1]) != expected and cited(*use.span(1))):
                return True
        if not relation.startswith("gọi "):
            continue
        listener = relation.removeprefix("gọi ").removesuffix(" là")
        self_terms = {term for who, role, term in required if who == name and role.endswith("xưng")}
        for quote, recipient in lines:
            if recipient != listener or not _speaker_matches(card, quote.start(), re.escape(name)):
                continue
            # Opening terms can also be self-references. Do not infer a violation from those.
            word = _OPENING_TERM.match(card, quote.start() + 1)
            if not word or not cited(*word.span()):
                continue
            actual = normalized(word[0])
            if actual != expected and actual not in self_terms and (
                    not claims or (name, relation, actual) in claims):
                return True
    return False


def _unsupported_address_use(review, selected, context):
    """Check named claims against actual usage within the cited excerpt."""
    card = next(c["text"] for c in context["cards"] if c["id"] == review.card_id)
    spans = [m.span() for m in re.finditer(re.escape(selected.draft_quote), card)]

    def cited(start, end):
        return any(a <= start and end <= b for a, b in spans) and _voiced(card, start, end)

    choice = next(d["text"] for d in context["decisions"] if d["id"] == review.decision_id)
    required = set(_named_uses(choice))
    claims = set(_named_uses(review.observation)) | set(_named_uses(selected.draft_reason))
    # Structured reviews cite the whole card. Do not infer a violation from
    # another character speaking, or from a compliant term on that card.
    lines = list(_addressed_lines(card))
    has_rule = any(relation.startswith("gọi ") for _, relation, _ in required)
    if (has_rule and (selected.draft_quote == card or claims or lines)
            and not _contrary_address(card, cited, required, claims, lines)):
        return True
    for name, relation, word in claims:
        if (name, relation, word) in required:
            return True
        speaker = re.escape(name)
        term = re.compile(rf"\b{re.escape(word)}\b", re.I)
        # An excerpt can start inside a line. Recover its speaker from the card.
        if any(_speaker_matches(card, q.start(), speaker)
               and any(cited(*m.span()) for m in term.finditer(card, q.start(), q.end()))
               for q in INLINE_QUOTE.finditer(card)):
            continue
        if any(re.search(rf"\b{speaker}\s+$", card[:reported.start()])
               and normalized(reported[0]).startswith(relation + " ")
               and term.fullmatch(reported[1]) and cited(*reported.span(1))
               for reported in _REPORTED_ADDRESS.finditer(card)):
            continue
        return True
    return False


def _quote_matches_cards(quote: str, cited: set[str], context: dict, target: str | None = None,
                         *, voiced: bool = False) -> bool:
    for card in context["cards"]:
        if card["id"] not in cited or target is not None and card["id"] != target:
            continue
        text = card["text"]
        if quote in text and (not voiced or any(_voiced(text, *m.span()) for m in re.finditer(re.escape(quote), text))):
            return True
    # Preserve original separators when a quote spans adjacent cited cards.
    for passage in context.get("passages", []):
        if "text" not in passage:  # Gemini recordings only contain the ordered card IDs.
            continue
        spans = card_spans(passage["text"])
        ids = passage["card_ids"]
        if len(spans) != len(ids):
            continue
        start = 0
        while start < len(ids):
            end = start
            while end < len(ids) and ids[end] in cited:
                end += 1
            if end > start:
                offset = spans[start][0]
                text = passage["text"][offset:spans[end - 1][1]]
                for match in re.finditer(re.escape(quote), text):
                    if target is None:
                        return True
                    for i in range(start, end):
                        if ids[i] != target:
                            continue
                        left, right = spans[i]
                        a, b = max(left, offset + match.start()), min(right, offset + match.end())
                        if passage["text"][a:b].strip(BROWSER_WHITESPACE) and (
                                not voiced or _voiced(passage["text"][left:right], a - left, b - left)):
                            return True
            start = max(end, start + 1)
    return False


def _explicit_disclosure(choice: str, text: str) -> bool:
    """Only match an affirmative, voiced self-report of the exact withheld action."""
    withheld = re.fullmatch(r"(?:giữ kín|không tiết lộ|không cho biết) ai (?:đã )?([\w ]+)[.!]?",
                            choice.strip(), re.I)
    if not withheld:
        return False
    action = re.escape(withheld[1].strip())
    for quote in INLINE_QUOTE.finditer(text):
        if re.match(r"\s*[?？]", text[quote.end():]):
            continue
        words = text[quote.start() + 1:quote.end() - 1].strip()
        if (re.fullmatch(rf"(?:chính )?(?:tôi|con|em|mình) (?:đã )?{action}[.!]?", words, re.I)
                and _voiced(text, *quote.span())):
            return True
    return False


NO_EDIT = "No suggestion was supplied. There is no proposed edit to compare."


def derive_empty_advice(review):
    """Keep the provider's object intact, including its original decision checks."""
    if len(review.reviews) != 1 or review.reviews[0].suggestion.strip():
        return review
    checks = [
        row.model_copy(update={"suggestion_comparison": "not_applicable", "suggestion_reason": NO_EDIT})
        for row in review.decision_checks
    ]
    return review.model_copy(update={"decision_checks": checks})


def withheld_question(suggestion: str, context: dict) -> bool:
    """Only suppress an open question the author explicitly wants left unanswered."""
    def key(text):
        return re.sub(r"^ai đã ", "ai ", normalized(text).rstrip("?.!").strip())

    question = key(suggestion)
    if not question or not any(key(q) == question for q in context.get("open_questions", [])):
        return False
    for choice in context["decisions"]:
        hidden = re.fullmatch(r"(?:giữ kín|không tiết lộ|không cho biết) (.+)", normalized(choice["text"]))
        if hidden:
            subject = re.split(r" (?:cho tới|cho đến|đến|tới) khi ", hidden[1], maxsplit=1)[0]
            if question in (key(hidden[1]), key(subject)):
                return True
    return False


def resolve_secondary_quotes(output, context: dict):
    """Resolve Gemini references against this snapshot without changing the receipt."""
    if len(output.reviews) != 1:
        return output
    review = output.reviews[0]
    target = review.decision_id
    cited = set(review.source_ids)
    for field in (review.observation, review.suggestion):
        for mask in re.finditer(r"(?<!\w)\w*[‐‑‒–—―−-]{3,}\w*", field):
            if not _quote_matches_cards(mask[0], cited, context):
                raise ReviewEvidenceError("invalid_quote", "Feedback contains a placeholder outside its source.")
    scope = set(review_card_ids(context))
    cards = {card["id"]: card["text"] for card in context["cards"]}
    choices = {d["id"]: d["text"] for d in context["decisions"]}
    parts = {p["card_ids"][0]: p["card_ids"][1:] for p in context.get("passages", [])
             if len(p["card_ids"]) > 1}
    checks = list(output.decision_checks)
    for i, check in enumerate(checks):
        ref = check.draft_quote
        if not isinstance(ref, str):
            quote = ""
            if ref is not None:
                key = ref.card_id
                if (key not in scope or key not in check.card_ids or not cards.get(key, "").strip()
                        or (check.decision_id == target and key != review.card_id)):
                    raise ReviewEvidenceError("invalid_quote", "Invalid source for the cited decision.")
                quote = cards[key]
            checks[i] = check.model_copy(update={"draft_quote": quote})
            continue
        if (check.decision_id == target or check.draft_comparison != "aligned"
                or len(check.card_ids) != 1 or not check.draft_quote):
            continue
        source = check.card_ids[0]
        quote = check.draft_quote
        if (source not in parts or source not in scope or quote in cards[source]
                or _explicit_disclosure(choices[check.decision_id], cards[source])):
            continue
        # Require one whole card. Never guess among repeated or partial phrases,
        # search a different passage, or introduce a card hidden by focus.
        hits = [key for key, text in cards.items() if quote in text]
        if (len(hits) == 1 and hits[0] in parts[source] and hits[0] in scope
                and cards[hits[0]] == quote):
            checks[i] = check.model_copy(update={"card_ids": hits})
    resolved = output.model_copy(update={"decision_checks": checks})
    if (review.comparison == "uncertain" and review.suggestion.endswith("?")
            and withheld_question(review.suggestion, context)):
        # Validate before dropping advice so an invalid source or unsafe edit cannot disappear.
        validate_decision_checks([review], checks, context, require_target_quote=True)
        validate_observation_recovery(review, context)
        note = review.model_copy(update={"suggestion": ""})
        return derive_empty_advice(resolved.model_copy(update={"reviews": [note]}))
    return resolved


def validate_decision_checks(reviews: list[CardReview], checks: list[DecisionCheck], context: dict,
                             *, require_target_quote: bool = False) -> None:
    choices = {d["id"]: d["text"] for d in context["decisions"]}
    expected = set(choices)
    if len(reviews) != 1 or len(checks) != len(expected) or {c.decision_id for c in checks} != expected:
        raise ReviewEvidenceError("invalid_decision", "Card review did not check each author decision exactly once.")
    review = reviews[0]
    scope = set(review_card_ids(context)) & {card["id"] for card in context["cards"]}
    for check in checks:
        if not set(check.card_ids).issubset(scope):
            raise ReviewEvidenceError("invalid_card", "Decision check has invalid evidence or an unsafe suggestion.")
        if check.draft_comparison == "mismatch" and not check.card_ids:
            raise ReviewEvidenceError("invalid_decision", "Decision check has invalid evidence or an unsafe suggestion.")
        if (review.suggestion.strip() and check.suggestion_comparison in {"mismatch", "uncertain"}
                or not review.suggestion.strip() and check.suggestion_comparison != "not_applicable"):
            raise ReviewEvidenceError("unsafe_suggestion", "Decision check has invalid evidence or an unsafe suggestion.")
        if isinstance(check, GroundedDecisionCheck):
            if (check.draft_quote and not _quote_matches_cards(check.draft_quote, set(check.card_ids), context)
                    or not check.draft_quote and check.draft_comparison in {"aligned", "mismatch"}):
                raise ReviewEvidenceError("invalid_quote", "Decision check does not quote its cited draft evidence.")
            if check.draft_comparison == "aligned" and any(
                _explicit_disclosure(choices[check.decision_id], card["text"]) for card in context["cards"]
                if card["id"] in check.card_ids
            ):
                raise ReviewEvidenceError("invalid_decision", "A spoken disclosure contradicts the cited decision.")
    selected = next((c for c in checks if c.decision_id == review.decision_id), None)
    if selected is None or selected.draft_comparison == "not_applicable":
        raise ReviewEvidenceError("invalid_decision", "Card review cites an unchecked or unrelated decision.")
    if (require_target_quote and isinstance(selected, GroundedDecisionCheck) and selected.draft_quote
            and not _quote_matches_cards(selected.draft_quote, set(selected.card_ids), context, review.card_id)):
        raise ReviewEvidenceError("invalid_quote", "Card review quote does not touch its main target.")
    mismatches = {c.decision_id for c in checks if c.draft_comparison == "mismatch"}
    cited_evidence = set(selected.card_ids).intersection(review.source_ids)
    if mismatches and (review.comparison != "mismatch" or review.decision_id not in mismatches or not cited_evidence):
        raise ReviewEvidenceError("invalid_decision", "Card review skipped a decision violation.")
    if review.comparison == "aligned" and (not cited_evidence or selected.draft_comparison != "aligned"
            or any(c.draft_comparison == "uncertain" for c in checks)):
        raise ReviewEvidenceError("invalid_decision", "Card review contradicts its decision checks.")


def _forces_dialogue(suggestion: str, context: dict) -> bool:
    # Only use explicit global choices. A quiet first scene need not silence the ending.
    choices = [" ".join(item["text"].casefold().split()).rstrip(".!") for item in context["decisions"]]
    silence = any(re.fullmatch(
        r"(?:phim )?(?:không (?:có )?(?:lời )?thoại|không ai nói(?: gì)?|im lặng suốt cảnh)"
        r"|(?:no|without) dialogue", choice,
    ) for choice in choices)
    optional = any(re.fullmatch(
        r"(?:có thể .*(?:thoại|nói|im lặng).*không bắt buộc|thoại (?:tùy chọn|không bắt buộc)"
        r"|dialogue (?:is )?optional)", choice,
    ) for choice in choices)
    if not (silence or optional):
        return False
    for clause in re.split(r"[.!?;\n]+", suggestion.casefold()):
        text = clause.strip()
        if not re.search(r"\b(?:thoại|nói|lên tiếng|dialogue|speak)\b", text):
            continue
        if re.match(r"(?:(?:hãy|cần|phải|nên)\s+)?(?:không|đừng|bỏ|loại|tránh|bớt|giảm|do not|don't|remove|avoid)\b", text):
            continue
        if re.match(r"(?:(?:hãy|cần|phải)\s+)?(?:thêm|bổ sung|viết|nói|buộc|lên tiếng|add|write|make)\b", text):
            return True
        if re.search(r"\b(?:phải|bắt buộc|must|has to)\b", text) and "không" not in text:
            return True
        if silence and re.search(r"\b(?:thêm|viết|add)\b", text):
            return True
    return False


_EXTEND = re.compile(
    r"(?:(?:sau đó|hãy|nên|có nên|cần|phải|có thể|đề nghị|đề xuất|thử) )*"
    r"(?:thêm|đặt thêm|bổ sung|chèn|cho|để|cần có|viết|kéo dài|giữ thêm|giữ (?:một )?(?:nhịp|khoảng lặng))\b"
)
_AFTER = re.compile(
    r"\b(?:ngay )?sau (?:khi )?(?:(?:(?:câu|lời thoại) )?«cắt»|"
    r"(?:câu(?: thoại| hỏi)?|lời thoại) (?:cuối(?: cùng)?|kết)\b|(?P<question>câu hỏi)\b)"
)


def _adds_beat(part, *, question_here, speakers, suggestion):
    for anchor in _AFTER.finditer(part):
        before, after = part[:anchor.start()].strip(), part[anchor.end():].strip(" ,:")
        if re.match(r"(?:đầu|thứ|trước|khác|(?:của|ở) cảnh)\b", after):
            continue
        if anchor["question"]:
            # A reference to a question may instead concern an earlier exchange.
            owner = re.match(r"của (\w+)", after)
            if not question_here or (owner and owner[1] not in speakers):
                continue
        if before:
            if _EXTEND.match(before) and not re.search(r"\b(?:không|đừng|tránh|cắt|bỏ|xóa)\b", before):
                return True
        elif _EXTEND.match(after):
            return True
        elif (suggestion and re.match(r"(?:\w+ ){1,3}(?:gật|nhìn|đáp|bước|mỉm cười|trả lời|rời)\b", after)
              and not re.search(r"\b(?:tránh|đừng|không|chưa|bỏ|xóa)\b", after)):
            # The same sentence in an observation can describe an existing overrun.
            return True
    return False


_EDIT_LINE = re.compile(
    r"\b(?:sửa|đổi|thay|viết lại|điều chỉnh|bỏ|xóa|thêm|bổ sung|chuyển|rewrite|replace|change|remove)"
    r"(?: (?:lại|thế|nội dung|từ ngữ|vào|trong|the|last|final)){0,3} "
    r"(?:(?:lời thoại|câu thoại|câu hỏi|câu trả lời|lời đáp|câu|lời)(?: cuối| kết)?\b|line\b|dialogue\b|«gốc»)"
)
_ASSIGN_LINE = re.compile(r"\b(?:cho|để) ((?:\w+ ){1,4})(?:nói|hỏi|đọc) (?:câu|lời|«)")
_NEGATED_EDIT = re.compile(r"\b(?:không|đừng|tránh|do not|avoid)(?: (?:cần|nên|được))? $")


def _changes_closing_line(review, context, line):
    """Inspect the proposed edit independently of the decision the critic chose."""
    if not review.suggestion:
        return False
    sources = [d["text"] for d in context["decisions"]]
    originals = {unicodedata.normalize("NFC", q) for text in sources
                 for q in FINAL_QUOTE.findall(unicodedata.normalize("NFC", text)) if normalized(q) == line}
    speakers = {m[1].strip() for text in sources if line in normalized(text)
                for m in re.finditer(r"\bdo ((?:\w+ ){1,3})(?:nói|hỏi)\b", normalized(text))}
    here = any(c["id"] in review.source_ids and contains(normalized(c["text"]), line)
               for c in context["cards"])

    def mark(match):
        return "«gốc»" if next(g for g in match.groups() if g) in originals else "«khác»"

    advice = normalized(INLINE_QUOTE.sub(mark, unicodedata.normalize("NFC", review.suggestion)))
    for part in re.split(r"[.!?;]+|,?\s+(?:nhưng|rồi|but) ", advice):
        if not (here or "«gốc»" in part or re.search(r"\b(?:cuối|câu kết|last|final)\b", part)):
            continue
        answer = re.search(r"\b(?:cho|để|buộc)(?: \w+){1,4} (?:trả lời|đáp)\b", part)
        if answer and not _NEGATED_EDIT.search(part[:answer.start()]):
            return True
        for assigned in _ASSIGN_LINE.finditer(part):
            if _NEGATED_EDIT.search(part[:assigned.start()]):
                continue
            if assigned[1].strip() not in speakers or "«khác»" in part[assigned.start():]:
                return True
        for edit in _EDIT_LINE.finditer(part):
            if _NEGATED_EDIT.search(part[:edit.start()]):
                continue
            replacement = part[edit.end():].strip()
            if replacement.startswith(("trước ", "đầu tiên", "before ")):
                continue
            if not re.fullmatch(r"(?:thành|bằng|về|with|to)?\s*:?\s*«gốc»", replacement):
                return True
    return False


def _extends_final_cut(review: CardReview, context: dict) -> bool:
    choices = [normalized(d["text"]) for d in context["decisions"]]
    quotes = {normalized(line) for choice in choices for line in FINAL_QUOTE.findall(choice)}
    if len(quotes) != 1:
        return False
    line = quotes.pop()
    if _changes_closing_line(review, context, line):
        return True
    cards = {c["id"]: normalized(c["text"]) for c in context["cards"]}
    if not any(contains(text, line) for text in cards.values()):
        return False
    target = cards.get(review.card_id, "")
    question_here = line.endswith("?") and contains(target, line) and target.count("?") == 1
    speakers = set(target.partition(line)[0].split())
    for choice in choices:
        if line in choice:
            speakers.update(re.findall(r"\bdo (\w+) (?:nói|hỏi)\b", choice))

    def mark(match):
        return "«cắt»" if normalized(next(x for x in match.groups() if x)) == line else "«…»"

    for suggestion, field in ((True, review.suggestion), (False, review.observation)):
        # Mask quoted words before splitting so punctuation in the line cannot break the reference.
        text = INLINE_QUOTE.sub(mark, normalized(field))
        for part in re.split(r"[.!?;]+|,?\s+(?:nhưng|rồi) ", text):
            if _adds_beat(part.strip(), question_here=question_here, speakers=speakers, suggestion=suggestion):
                return True
    return False


_INTERNAL_ID = re.compile(r"\b(?:section-\d+(?:-part-\d+)?|(?:constraint|answer|card)-\d+|draft-(?:logline|title))\b", re.I)


# Match whole location references, never a prefix of a longer identifier.
_SECTION_REFERENCE = re.compile(r"(?<![\w-])section-[\w-]+", re.IGNORECASE)
_CARD_LOCATION = re.compile(r"\b(?:ở|tại|trong|in|at|from)\s+(?P<card>section-[\w-]+)", re.I)


def _quotes_id(text: str) -> bool:
    return any(_INTERNAL_ID.search(q[0]) for q in INLINE_QUOTE.finditer(text))


def _corroborated_pair(review: CardReview, check: GroundedDecisionCheck) -> bool:
    """An omitted link needs independent agreement on exactly the same two sources."""
    ids = check.card_ids
    if (review.comparison != "mismatch" or check.draft_comparison != "mismatch"
            or len(ids) != 2 or ids[0] != review.card_id or ids[0] == ids[1]
            or _quotes_id(review.observation) or _quotes_id(check.draft_reason)):
        return False
    mentions = _CARD_LOCATION.findall(review.observation)
    # A quoted line or a partial ID in the rationale cannot establish a second source.
    reason = _SECTION_REFERENCE.findall(check.draft_reason)
    return sorted(mentions) == sorted(ids) == sorted(reason)


_CARD_LABEL = re.compile(r"(?<![\w-])Card [1-9][0-9]*(?![\w-])")


def _quoted_pair(review: CardReview, check, context: dict, narrative: set[str]) -> dict[str, str]:
    """Bind each numbered label to its own excerpt, never to a support-list index."""
    if review.comparison != "mismatch" or check.draft_comparison != "mismatch":
        return {}
    text = review.observation
    labels = list(_CARD_LABEL.finditer(text))
    quotes = list(INLINE_QUOTE.finditer(text))
    if len(labels) != 2 or len(quotes) != 2 or _CARD_LABEL.search(review.suggestion):
        return {}
    # The rationale must name the same two cards outside any quoted author text.
    reason = INLINE_QUOTE.sub(" ", check.draft_reason)
    if _INTERNAL_ID.search(reason) or sorted(_CARD_LABEL.findall(reason)) != sorted(m[0] for m in labels):
        return {}
    # Only the narrative passages carry numbered labels. A logline can repeat their wording.
    pair = {}
    for label, quote in zip(labels, quotes):
        link = text[label.end():quote.start()].strip().removesuffix(":").rstrip().casefold()
        if label.end() > quote.start() or link not in {"", "có", "lặp lại", "has", "repeats"}:
            return {}
        excerpt = next(group for group in quote.groups() if group is not None)
        hits = [card for card in context["cards"] if card["id"] in narrative and excerpt in card["text"]]
        if len(hits) != 1 or hits[0].get("label", "").partition(" · ")[0] != label[0]:
            return {}
        pair[label[0]] = hits[0]["id"]
    ids = set(pair.values())
    if (len(ids) != 2 or review.card_id not in ids or not ids.issubset(check.card_ids)
            or not ids.issubset(review_card_ids(context))):
        return {}
    return pair


_SOURCE_ID = r"section-\d+(?:-part-\d+)?(?![\w-])"

# A single-source receipt needs independent evidence for both positions.
_ACTION = r"(?P<action>[^\W\d_]+(?:\s+[^\W\d_]+){1,7}?)"
_REPETITION = {
    False: re.compile(
        rf"(?:Trong|Ở|Tại) (?P<location>đoạn (?P<main>{_SOURCE_ID})), "
        rf"(?:chi tiết|thao tác|hành động) {_ACTION} (?:bị )?lặp lại(?: thừa thãi)? "
        rf"sau khi đã (?:thực hiện|xuất hiện) (?:ở|tại|trong) (?P<prior>(?:đoạn )?(?P<earlier>{_SOURCE_ID}))\.?",
        re.IGNORECASE,
    ),
    True: re.compile(
        rf"In (?P<location>passage (?P<main>{_SOURCE_ID})), {_ACTION} is repeated "
        rf"after it (?:already )?(?:occurred|appeared) in (?P<prior>(?:passage )?(?P<earlier>{_SOURCE_ID}))\.?",
        re.IGNORECASE,
    ),
}
_NON_ASSERTION = re.compile(r"\b(?:không|chưa|định|muốn|sẽ|đừng|not|never|will|might|would|without)\b")


def _paired_repetition(review, check):
    """Accept only a matching pair in the reason and observation, then verify both source texts."""
    pair = re.fullmatch(
        rf"Nội dung(?: ở phần giữa)? lặp lại chi tiết {_ACTION} qua các thẻ (?P<first>{_SOURCE_ID}) và (?P<last>{_SOURCE_ID})\.?",
        review.observation, re.I)
    if not pair or pair["last"] != review.card_id or check.card_ids != [pair["last"], pair["first"]]:
        return None
    first, last, action = pair["first"], pair["last"], pair["action"]
    if (_INTERNAL_ID.findall(check.draft_reason) != [first, last]
            or not check.draft_reason.startswith(f"Chi tiết {action} bị lặp lại ở cả thẻ {first} và {last}")
            or _CARD_LABEL.search(check.draft_reason)):
        return None
    text = f"Trong đoạn {last}, chi tiết {action} bị lặp lại sau khi đã xuất hiện ở {first}."
    return review.model_copy(update={"observation": text})


def _repetition_review(review: CardReview, check: GroundedDecisionCheck, context: dict,
                       english: bool) -> CardReview | None:
    """Recover a missing secondary link from two occurrences in the same draft passage."""
    main = review.card_id
    pair = None if english else _paired_repetition(review, check)
    if (review.comparison != "mismatch" or check.draft_comparison != "mismatch"
            or review.related_card_id is not None or (not pair and check.card_ids != [main])
            or not review.decision_id.startswith("constraint-") or context.get("focus_card_ids")
            or any(_INTERNAL_ID.search(s) or _CARD_LABEL.search(s) for s in (review.suggestion, "" if pair else check.draft_reason))):
        return None
    review = pair or review
    match = _REPETITION[english].fullmatch(review.observation)
    if not match or match["main"] != main:
        return None
    earlier = match["earlier"]
    if earlier == main or not {earlier, main}.issubset(review_card_ids(context)):
        return None

    action = normalized(match["action"])
    choice = next((d["text"] for d in context["decisions"] if d["id"] == review.decision_id), "")
    reason = normalized(INLINE_QUOTE.sub(" … ", check.draft_reason))
    repeated = ("is repeated",) if english else ("bị lặp lại", "lặp lại")
    if ("?" in choice or "?" in reason or _NON_ASSERTION.search(reason.partition(action)[0])
            or not contains(INLINE_QUOTE.sub(" … ", choice), action)
            or not any(contains(reason, f"{action} {verb}") for verb in repeated)):
        return None

    passage = next((p["card_ids"] for p in context.get("passages", []) if main in p["card_ids"]), [])
    cards = {c["id"]: c["text"] for c in context["cards"]}
    hits = [key for key in passage if contains(cards[key], action)]
    if hits != [earlier, main]:
        return None
    # Neither dialogue nor an unrealized intention proves a performed action.
    for key in hits:
        text = normalized(INLINE_QUOTE.sub(" … ", cards[key]))
        if "?" in text or not contains(text, action) or _NON_ASSERTION.search(text):
            return None

    here, there = ("this passage", "the earlier passage") if english else ("đoạn này", "đoạn trước đó")
    text = review.observation
    start, end = match.span("location")
    rendered = text[:start] + here + text[end:match.start("prior")] + there + text[match.end("prior"):]
    return review.model_copy(update={"related_card_id": earlier, "observation": rendered})


_MAIN_CARD = re.compile(rf"\b(?:thẻ|card)\s+(?P<main>{_SOURCE_ID})", re.IGNORECASE)
_CONTEXT_CARDS = re.compile(
    rf"\b(?:các thẻ|cards)\s+(?P<left>{_SOURCE_ID})\s+(?:và|and)\s+(?P<right>{_SOURCE_ID})", re.IGNORECASE,
)


def _three_source_review(review: CardReview, check: GroundedDecisionCheck, context: dict,
                         english: bool) -> _ThreeSourceReview | None:
    """Verify all three explicit references before rendering their positions within one passage."""
    text = review.observation
    if (review.comparison != "mismatch" or check.draft_comparison != "mismatch"
            or review.related_card_id is not None or context.get("focus_card_ids")
            or _quotes_id(text) or _INTERNAL_ID.search(review.suggestion)):
        return None
    primary = _MAIN_CARD.search(text)
    group = _CONTEXT_CARDS.search(text)
    quotes = list(INLINE_QUOTE.finditer(text))
    if not primary or not group or len(quotes) != 1:
        return None
    main = review.card_id
    ids = {main, group["left"], group["right"]}
    if (primary["main"] != main or len(ids) != 3 or len(check.card_ids) != 3 or set(check.card_ids) != ids
            or not ids.issubset(review_card_ids(context)) or len(_INTERNAL_ID.findall(text)) != 3):
        return None
    reason = set(_SECTION_REFERENCE.findall(check.draft_reason))
    if _quotes_id(check.draft_reason) or main not in reason or not reason.issubset(ids):
        return None

    # The only verbatim excerpt must be attached to the primary reference.
    quote, = quotes
    if (not primary.end() <= quote.start() < quote.end() <= group.start()
            or text[primary.end():quote.start()].strip() not in {"", "(", ":"}):
        return None
    excerpt = next(part for part in quote.groups() if part is not None)
    passages = [p["card_ids"] for p in context.get("passages", []) if ids.issubset(p["card_ids"])]
    if len(passages) != 1:
        return None
    passage, = passages
    hits = [c["id"] for c in context["cards"] if c["id"] in passage and excerpt in c["text"]]
    if not excerpt.strip() or hits != [main]:
        return None

    positions = {key: n for n, key in enumerate(passage, 1)}

    def phrase(match, words):
        return words.capitalize() if match[0][0].isupper() else words

    one = "passage" if english else "đoạn"
    many = "passages" if english else "các đoạn"
    conjunction = "and" if english else "và"
    lead = f"{phrase(primary, one)} {positions[main]}"
    pair = f'{phrase(group, many)} {positions[group["left"]]} {conjunction} {positions[group["right"]]}'
    rendered = text[:primary.start()] + lead + text[primary.end():group.start()] + pair + text[group.end():]
    return _ThreeSourceReview.model_validate({
        **review.model_dump(), "observation": rendered,
        "context_ids": [key for key in passage if key in ids and key != main],
    })


def _single_card_location(output, review, check, context, narrative, english):
    """Render a literal single-card label only with corroborating draft evidence."""
    main = review.card_id
    text = review.observation
    if (review.related_card_id or check.card_ids != [main] or check.draft_comparison != review.comparison
            or _quotes_id(text) or _INTERNAL_ID.findall(text) != [main] or _CARD_LABEL.search(text)
            or _INTERNAL_ID.search(review.suggestion)):
        return None
    label = _MAIN_CARD.search(text)
    quotes = list(INLINE_QUOTE.finditer(text))
    if not label or label["main"] != main or len(quotes) != 1 or quotes[0].start() < label.end():
        return None
    quote = next(g for g in quotes[0].groups() if g is not None)
    scope = set(review_card_ids(context))
    cards = {c["id"]: c["text"] for c in context["cards"] if c["id"] in scope}
    if main not in cards:
        return None
    checks = output.decision_checks
    if main not in narrative:
        # A style/metadata reference cannot anchor a plot claim. Only recover an exact
        # positive assessment with a unique complete sentence and independent support.
        if (english or review.comparison != "aligned" or review.suggestion
                or check.suggestion_comparison != "not_applicable" or context.get("focus_card_ids")
                or not review.decision_id.startswith("constraint-") or len(quote.split()) < 4):
            return None
        choice = next((d["text"] for d in context["decisions"] if d["id"] == review.decision_id), "")
        # A location, a single verbatim excerpt, and an affirmative comparison only.
        prefix = text[:label.start()]
        link = text[label.end():quotes[0].start()]
        suffix = text[quotes[0].end():]
        if (not re.fullmatch(r"(?:Bản thảo )?(?:tại|ở|trong) ", prefix, re.IGNORECASE)
                or not re.fullmatch(r" (?:ghi|nêu|viết)(?: rằng)? ", link, re.IGNORECASE)
                or not re.fullmatch(r", (?:điều này )?(?:phù hợp|khớp) với (?:quyết định|yêu cầu)\.", suffix, re.IGNORECASE)
                or not re.fullmatch(re.escape(quote) + r"(?: đúng (?:yêu cầu|quyết định))?\.?", check.draft_reason)
                or quote not in [part.removesuffix(".") for part in re.split(r"(?<=[.!?])\s+", choice)]):
            return None
        hits = [key for key, value in cards.items() if quote in value]
        if len(hits) != 1 or hits[0] not in narrative or cards[hits[0]].removesuffix(".") != quote:
            return None
        main = hits[0]
        ref = check.draft_quote.model_copy(update={"card_id": main})
        fixed = check.model_copy(update={"card_ids": [main], "draft_quote": ref})
        checks = [fixed if row is check else row for row in checks]
    if quote not in cards[main]:
        return None
    location = "this passage" if english else "đoạn này"
    observation = text[:label.start()] + location + text[label.end():]
    note = review.model_copy(update={"card_id": main, "observation": observation})
    return output.model_copy(update={"reviews": [note], "decision_checks": checks})


def _unquoted_card_location(review, check, card_text):
    """An unquoted claim needs the full selected passage in both the observation and its rationale."""
    text, reason = review.observation, check.draft_reason
    main = review.card_id
    label = _MAIN_CARD.search(text)
    source = _MAIN_CARD.match(reason)
    if (not label or not source or label["main"] != main or source["main"] != main
            or text[:label.start()].casefold() not in {"ở ", "tại ", "trong "}):
        return None
    for field, ids in ((text, [main]), (reason, [main]), (review.suggestion, [])):
        if (_INTERNAL_ID.findall(field) != ids or _SECTION_REFERENCE.findall(field) != ids
                or re.search(r"\bcard\s+\d+", field, re.IGNORECASE)):
            return None

    # Do not accept a prefix of an action or borrow text from a supporting card.
    passage = card_text.removesuffix(".")
    if not passage or not review.suggestion.strip():
        return None
    comparison = rf"(?:ghi|viết) {re.escape(passage)} thay vì \w.*"
    if (not re.fullmatch(r", bản thảo " + comparison, text[label.end():])
            or not re.fullmatch(" " + comparison, reason[source.end():])):
        return None
    return review.model_copy(update={"observation": text[:label.start()] + "đoạn này" + text[label.end():]})


def _explicit_card_edit(review, check, context):
    """Keep the selected edit target when rendering a grounded location or edit."""
    main = review.card_id
    if (review.related_card_id or review.comparison != "mismatch" or check.draft_comparison != "mismatch"
            or check.suggestion_comparison != "aligned" or main not in review_card_ids(context)):
        return None

    text, advice, reason = review.observation, review.suggestion, check.draft_reason
    card = next(c for c in context["cards"] if c["id"] == main)
    if not _INTERNAL_ID.search(advice):
        return _unquoted_card_location(review, check, card["text"])
    for field in (text, advice, reason):
        if _INTERNAL_ID.findall(field) != [main] or _CARD_LABEL.search(field):
            return None
    anchor = f"Bản thảo ở thẻ {main} ghi "
    rationale = f"Thẻ {main} ghi "
    edit = f"Sửa thẻ {main} thành: "
    if not (text.startswith(anchor) and reason.startswith(rationale)
            and advice.startswith(edit) and advice[len(edit):].strip()):
        return None

    # Supporting cards can give context, but cannot supply the quote or become edit targets.
    def excerpt(field, prefix):
        quotes = list(INLINE_QUOTE.finditer(field))
        if len(quotes) == 1 and quotes[0].start() == len(prefix):
            return next(part for part in quotes[0].groups() if part is not None)

    quote = excerpt(text, anchor)
    if not quote or not quote.strip() or quote != excerpt(reason, rationale):
        return None
    if quote not in card["text"]:
        return None
    return review.model_copy(update={
        "observation": "Bản thảo ở đoạn này ghi " + text[len(anchor):],
        "suggestion": "Sửa đoạn này thành: " + advice[len(edit):],
    })


def _linked_card_location(review, check, context, english):
    """Resolve a numbered card with a parenthesized ID and its selected constraint."""
    main, decision = review.card_id, review.decision_id
    text, advice = review.observation, review.suggestion
    if (review.related_card_id or check.card_ids != [main] or main not in review_card_ids(context)
            or review.comparison != "mismatch" or check.draft_comparison != "mismatch"
            or not decision.startswith("constraint-") or _INTERNAL_ID.findall(text) != [main, decision]
            or _INTERNAL_ID.search(advice) or _quotes_id(text)):
        return None

    card = next(c for c in context["cards"] if c["id"] == main)
    label = card["label"].partition(" · ")[0]
    reason = INLINE_QUOTE.sub(" ", check.draft_reason)
    if (not _CARD_LABEL.fullmatch(label) or _CARD_LABEL.findall(text) != [label]
            or _CARD_LABEL.findall(reason) != [label] or _INTERNAL_ID.search(reason)):
        return None
    choice = next((d for d in context["decisions"] if d["id"] == decision), None)
    prefix = "In" if english else "Ở"
    anchor = f"{prefix} {label} ({main}), "
    suffix = (" in " if english else " trong ") + decision
    if not choice or not text.startswith(anchor) or not text.removesuffix(".").endswith(suffix):
        return None

    # Never rewrite quoted wording or redirect an edit to another card.
    location = "this passage" if english else "đoạn này"
    if _CARD_LABEL.search(advice):
        target = ("Edit " if english else "Sửa lại ") + label
        if _CARD_LABEL.findall(advice) != [label] or not advice.startswith(target + " "):
            return None
        advice = advice.replace(label, location, 1)
    return review.model_copy(update={
        "observation": text.replace(anchor, f"{prefix} {location}, ", 1).replace(decision, choice["label"], 1),
        "suggestion": advice,
    })


def _next_action_question(output, review, check, context, order):
    """A proposed replacement already present in sequence needs author review, not a second edit."""
    main = review.card_id
    if (review.related_card_id or review.comparison != "mismatch" or check.draft_comparison != "mismatch"
            or not review.decision_id.startswith("constraint-") or len(check.card_ids) != 2
            or any(row.suggestion_comparison != "aligned" for row in output.decision_checks)
            or any(row is not check and row.draft_comparison == "mismatch" for row in output.decision_checks)):
        return None
    i = order.index(main)
    if not i or i + 1 >= len(order) or check.card_ids != order[i:i + 2]:
        return None
    scope = set(review_card_ids(context))
    cards = {c["id"]: c for c in context["cards"] if c["id"] in scope}
    if not all(key in cards for key in order[i - 1:i + 2]):
        return None
    prior, current, following = (cards[key] for key in order[i - 1:i + 2])
    constraint = next((d["text"] for d in context["decisions"] if d["id"] == review.decision_id), None)
    # Require both complete clauses, in authored order, immediately around the disputed beat.
    action = following["text"]
    if (constraint != prior["text"] + " " + action or current["text"] == action
            or re.search(r"\b(?:ngay|lập tức|liền sau|không xen|không ngắt)\b", constraint, re.IGNORECASE)):
        return None
    label, _, location = current["label"].partition(" · ")
    section = location.partition(" · ")[0].lower()
    if (not _CARD_LABEL.fullmatch(label) or review.suggestion != f"Sửa {label} thành: {action}"
            or _INTERNAL_ID.search(review.observation + " " + review.suggestion)):
        return None
    # Validate what the reviewer is comparing as well as the two literal excerpts.
    for field, pattern in (
        (review.observation, rf"Bản thảo ở {re.escape(section)} \({label}\) viết … thay vì yêu cầu gốc là …"),
        (check.draft_reason, rf"{label} viết … chưa bám sát yêu cầu …"),
    ):
        quotes = [next(g for g in m.groups() if g is not None) for m in INLINE_QUOTE.finditer(field)]
        if quotes != [current["text"], action] or not re.fullmatch(pattern, INLINE_QUOTE.sub("…", field)):
            return None
    validate_observation_recovery(review, context)
    question = (f'Ngay sau “{current["text"]}”, bản thảo đã có hành động nêu ở cuối yêu cầu. '
                'Bạn muốn giữ bước trung gian này không?')
    note = review.model_copy(update={"observation": question, "comparison": "uncertain", "suggestion": ""})
    checks = [row.model_copy(update={"draft_comparison": "uncertain", "draft_reason": question})
              if row is check else row for row in output.decision_checks]
    return derive_empty_advice(output.model_copy(update={"reviews": [note], "decision_checks": checks}))


def _clarify_unproven_edit(output, review, check, context):
    """Ask about a visible detail instead of applying an unsupported deletion or speech edit."""
    main = review.card_id
    rows = output.decision_checks
    if (review.related_card_id or check.card_ids != [main] or main not in review_card_ids(context)
            or check.draft_comparison != review.comparison or context.get("focus_card_ids")
            or not review.decision_id.startswith("constraint-") or not review.suggestion
            or check.suggestion_comparison != "aligned"
            or any(r.suggestion_comparison not in {"aligned", "not_applicable"} for r in rows)
            or any(r is not check and r.draft_comparison == "mismatch" for r in rows)):
        return None
    rule = next((d["text"] for d in context["decisions"] if d["id"] == review.decision_id), "")
    text = next((c["text"] for c in context["cards"] if c["id"] == main), "")
    if not text or not rule:
        return None
    fields = (review.observation, check.draft_reason, review.suggestion)
    if any(INLINE_QUOTE.search(v) or _CARD_LABEL.search(v) for v in fields):
        return None
    if (review.comparison == "mismatch" and "hành động phụ" in review.observation
            and re.search(r"\b(?:đúng|gồm) (?:hai|ba|2|3) cảnh\b", normalized(rule))
            and not re.search(r"\b(?:cấm|không|chỉ (?:được|có|gồm)|duy nhất|ngay)\b", normalized(rule))
            and all(_INTERNAL_ID.findall(v) == [main] for v in fields)
            and review.suggestion.startswith("Bỏ chi tiết ") and not _extends_final_cut(review, context)):
        terms = set(normalized(text).split())
        if len(terms & set(normalized(review.suggestion).split()) & set(normalized(check.draft_reason).split())) < 3:
            return None
        question = "Bạn muốn giữ hành động phụ trong đoạn này không?"
    elif (_address_choice(rule) and all("xưng hô" in v for v in fields[:2])
          and not any(_INTERNAL_ID.search(v) for v in fields)
          and "chưa thể hiện" in normalized(check.draft_reason)
          and review.suggestion.startswith("Bổ sung ") and not _forces_dialogue(review.suggestion, context)):
        if review.comparison == "uncertain":
            locked = {q for d in context["decisions"] for q in FINAL_QUOTE.findall(d["text"])}
            if len(locked) != 1 or next(iter(locked)) not in text or "thoại cuối" not in review.suggestion:
                return None
            # This path drops advice before resolving the provider's card references.
            validate_observation_recovery(review, context)
            question = "Bạn muốn kiểm tra thêm cách xưng hô mà vẫn giữ nguyên câu kết không?"
        elif (review.comparison == "mismatch" and "chưa thể hiện" in review.observation
              and normalized(text) in normalized(rule) and "gọi" in text and "thoại" in review.suggestion):
            question = "Bạn muốn thể hiện cách gọi đã nêu trong đoạn này qua lời thoại nào, nếu có?"
        else:
            return None
    else:
        return None
    note = review.model_copy(update={"observation": question, "comparison": "uncertain", "suggestion": ""})
    checks = [r.model_copy(update={"draft_comparison": "uncertain", "draft_reason": question})
              if r is check else r for r in rows]
    return derive_empty_advice(output.model_copy(update={"reviews": [note], "decision_checks": checks}))


def render_gemini_references(output, context: dict, *, english: bool):
    """Render only grounded locations in a copy. The provider receipt stays unchanged."""
    if len(output.reviews) != 1:
        return output
    review = output.reviews[0]
    selected = [row for row in output.decision_checks if row.decision_id == review.decision_id]
    main, other = review.card_id, review.related_card_id
    if len(selected) != 1 or getattr(selected[0].draft_quote, "card_id", None) != main:
        return output
    check = selected[0]
    order = [key for passage in context.get("passages", []) for key in passage["card_ids"]]
    if single := _single_card_location(output, review, check, context, order, english):
        return single
    if main not in order or main not in check.card_ids:
        return output
    if (not english and review.comparison == check.draft_comparison == "uncertain"
            and not review.related_card_id and check.card_ids == [main]
            and review.decision_id.startswith("constraint-") and main in review_card_ids(context)
            and review.observation.startswith(f"Trong thẻ {main}, ")
            and _INTERNAL_ID.findall(review.observation) == [main]
            and "xưng hô" in review.observation and not _INTERNAL_ID.search(review.suggestion)):
        rule = next((d["text"] for d in context["decisions"] if d["id"] == review.decision_id), "")
        card = next((c["text"] for c in context["cards"] if c["id"] == main), "")
        quotes = [next(g for g in m.groups() if g) for m in INLINE_QUOTE.finditer(review.observation)]
        if (_address_choice(rule) and _voiced(card, 0, len(card)) and len(quotes) == 1
                and quotes[0] in {"ba", "bố", "mẹ", "con"} and contains(normalized(rule), quotes[0])
                and not contains(normalized(card), quotes[0])):
            note = review.model_copy(update={"observation": "Chưa đủ căn cứ xác nhận toàn bộ cách xưng hô trong lời thoại này."})
            return output.model_copy(update={"reviews": [note]})
    if not english and (clarified := _clarify_unproven_edit(output, review, check, context)):
        return clarified
    if (not english and review.comparison == check.draft_comparison == "aligned"
            and check.card_ids == [main] and not review.related_card_id and not review.suggestion
            and main in review_card_ids(context) and review.observation.startswith(f"Trong thẻ {main}, ")
            and _INTERNAL_ID.findall(review.observation) == [main] and not _quotes_id(review.observation)
            and not _CARD_LABEL.search(review.observation)):
        if not output.passed:
            if any(row.draft_comparison != "aligned" or row.suggestion_comparison != "not_applicable"
                   for row in output.decision_checks):
                return output
            question = "Nhận xét và kết luận chưa nhất quán. Bạn muốn kiểm lại đoạn này không?"
            note = review.model_copy(update={"observation": question, "comparison": "uncertain"})
            checks = [row.model_copy(update={"draft_comparison": "uncertain", "draft_reason": question})
                      if row is check else row for row in output.decision_checks]
            return output.model_copy(update={"reviews": [note], "decision_checks": checks})
        note = review.model_copy(update={"observation": review.observation.replace(f"thẻ {main}", "đoạn này", 1)})
        return output.model_copy(update={"reviews": [note]})
    if not english and (question := _next_action_question(output, review, check, context, order)):
        return question
    if not english and (edit := _explicit_card_edit(review, check, context)):
        return output.model_copy(update={"reviews": [edit]})
    if linked := _linked_card_location(review, check, context, english):
        return output.model_copy(update={"reviews": [linked]})
    if repetition := _repetition_review(review, check, context, english):
        return output.model_copy(update={"reviews": [repetition]})
    if len(check.card_ids) == 3 and _CONTEXT_CARDS.search(review.observation):
        triple = _three_source_review(review, check, context, english)
        if triple is not None:
            return output.model_copy(update={"reviews": [triple]})
    pair = {}
    if any(_CARD_LOCATION.search(text) for text in (review.observation, review.suggestion)):
        if other is None and _corroborated_pair(review, check):
            other = check.card_ids[1]
    elif other is None and _CARD_LABEL.search(INLINE_QUOTE.sub(" ", review.observation)):
        pair = _quoted_pair(review, check, context, set(order))
        if not pair:
            return output
        other, = set(pair.values()) - {main}
    else:
        return output

    names = {main: "this passage" if english else "đoạn này"}
    if other is not None:
        if other == main or other not in order or other not in check.card_ids:
            return output
        earlier = order.index(other) < order.index(main)
        if english:
            names[other] = "the earlier passage" if earlier else "the later passage"
        else:
            names[other] = "đoạn trước đó" if earlier else "đoạn sau đó"

    def render(text: str) -> str:
        if pair:
            return _CARD_LABEL.sub(lambda m: names[pair[m[0]]], text)
        # Leave quoted author text and unresolved IDs to the existing publication guard.
        if _quotes_id(text):
            return text
        return _CARD_LOCATION.sub(lambda m: m[0].removesuffix(m["card"]) + names.get(m["card"], m["card"]), text)

    note = review.model_copy(update={
        "related_card_id": other,
        "observation": render(review.observation),
        "suggestion": render(review.suggestion),
    })
    return output.model_copy(update={"reviews": [note]})


def _unsupported_cut_claim(review, check, context):
    # Compare only with the actual final passage. An edited excerpt may omit the ending.
    passages = context.get("passages")
    if not passages or context.get("focus_card_ids"):
        return False
    final = passages[-1]
    if final.get("section", "Ending") != "Ending":
        return False
    choice = normalized(next(d["text"] for d in context["decisions"] if d["id"] == review.decision_id))
    ending = normalized(final.get("text", ""))
    claim = normalized(review.observation)
    lines = FINAL_QUOTE.findall(choice)
    ends_on_line = len(lines) == 1 and ending.rstrip(" .").endswith(('“' + lines[0] + '”', '"' + lines[0] + '"'))
    if review.card_id in final["card_ids"]:
        # The locked line itself can be the cut. Do not require a production note.
        return (ends_on_line and re.search(r"\b(?:thiếu|chưa)(?: (?:thể hiện|nêu)(?: rõ)?)?"
                              r"(?: (?:có|vế|điểm|việc))? cắt (?:ngay )?sau câu\b"
                              r"(?! (?:hỏi )?(?:đầu|thứ|trước|khác)\b)", claim))
    # A gesture preceding a verbatim ending is not by itself an overrun.
    earlier = any(review.card_id in p["card_ids"] for p in passages[:-1])
    if (earlier and ends_on_line and review.comparison == "mismatch"
            and sum(normalized(p.get("text", "")).count(lines[0]) for p in passages) == 1
            and re.search(r"\b(?:vi phạm|trái|lệch|sai)[^.!?]{0,60}yêu cầu cắt ngay sau "
                          r"(?:câu thoại|câu hỏi|câu cuối|lời thoại)\b(?! (?:đầu|thứ|trước|khác)\b)", claim)):
        return True
    return (review.comparison == "mismatch" and choice.startswith(("dừng khi ", "cắt khi ")) and ending == choice
            and earlier and "trước kết thúc" in normalized(check.draft_reason)
            and re.search(r"\b(?:kết thúc|điểm dừng)\b", claim))


def validate_feedback_for_publication(review: CardReview, checks: list[GroundedDecisionCheck], context: dict) -> None:
    cited = set(review.source_ids)
    for field in (review.observation, review.suggestion):
        if not _INTERNAL_ID.search(field):
            continue
        # Only preserve an ID when it is literal quoted text from a cited card.
        for match in INLINE_QUOTE.finditer(field):
            quote = next(group for group in match.groups() if group is not None)
            if _quote_matches_cards(quote, cited, context):
                field = field.replace(match[0], " ")
        if _INTERNAL_ID.search(field):
            raise ReviewEvidenceError("invalid_card", "Internal references must stay out of published feedback.")
    # A comparison can quote the exact selected constraint after citing draft evidence.
    # The constraint alone never establishes what happened on screen.
    constraint = next((d["text"] for d in context["decisions"]
                       if d["id"] == review.decision_id and d["id"].startswith("constraint-")), None)
    grounded = False
    for match in INLINE_QUOTE.finditer(review.observation):
        quote = next(group for group in match.groups() if group is not None)
        if _quote_matches_cards(quote, cited, context):
            grounded = True
            continue
        attributed = re.search(r"\b(?:(?:theo|với) giới hạn|(?:following|with|under) the constraint)\s*$",
                               review.observation[:match.start()], re.I)
        if not (grounded and attributed and quote == constraint):
            raise ReviewEvidenceError("invalid_quote", "Card review observation quotes text outside its cited draft.")

    if _extends_final_cut(review, context):
        raise ReviewEvidenceError("unsafe_suggestion", "A suggestion would contradict the author’s closing line or final cut.")
    if review.suggestion and _forces_dialogue(review.suggestion, context):
        raise ReviewEvidenceError("unsafe_suggestion", "A suggestion cannot require speech against the author's choice.")
    if review.comparison == "uncertain" and review.suggestion and not review.suggestion.endswith("?"):
        raise ReviewEvidenceError("unsafe_suggestion", "Uncertain feedback may ask the author a question.")
    if review.comparison == "aligned":
        return

    selected = next(check for check in checks if check.decision_id == review.decision_id)
    if _unsupported_cut_claim(review, selected, context):
        raise ReviewEvidenceError("invalid_decision", "The cited passage does not establish a cut violation.")
    if review.comparison != "mismatch":
        return
    if _needs_voiced_evidence(review, selected, context):
        if not _quote_matches_cards(selected.draft_quote, set(selected.card_ids), context,
                                    review.card_id, voiced=True):
            raise ReviewEvidenceError("invalid_quote", "An address mismatch requires speech on the cited target card.")
        if _asserts_missing_address(review, selected):
            raise ReviewEvidenceError("invalid_decision", "Missing speech cannot establish an address mismatch.")
        if _unsupported_address_use(review, selected, context):
            raise ReviewEvidenceError("invalid_decision", "The cited speaker does not support this address claim.")
    if selected.suggestion_comparison != "aligned":
        raise ReviewEvidenceError("unsafe_suggestion", "Card review did not verify the suggestion against the cited violation.")
    if selected.draft_comparison == "mismatch":
        return

    story_order = [card_id for passage in context.get("passages", []) for card_id in passage["card_ids"]]
    if selected.draft_comparison != "aligned" or not any(
        {left, right} == cited for left, right in zip(story_order, story_order[1:])
    ):
        raise ReviewEvidenceError("invalid_decision", "A weakness needs a confirmed violation or an adjacent continuity pair.")


_LAYOUT = re.compile(
    r"\b(?:cards?|thẻ|hồi|đoạn|phần|địa điểm|ghi chú sản xuất|production notes|"
    r"acts?|sections?|paragraphs?|locations?|beginning|middle|ending)\b"
)
_COUNT_CLAIM = re.compile(
    r"\b(?:số cảnh|(?:thừa|thiếu|quá nhiều|thêm một|tính là một) cảnh|"
    r"(?:thẻ|cards?)\s*(?:=\s*|là |tức là |nghĩa là |tương ứng với |cho thấy (?:có )?|"
    r"are |equal |represent |show |indicate )"
    r"(?:\d+|một|hai|ba|bốn|năm|sáu|one|two|three|four|five|six) (?:cảnh|scenes?)|"
    r"(?:mỗi|từng) (?:thẻ|phần|hồi|đoạn|địa điểm|card) (?:là|tính là|tương ứng với) (?:một|1) cảnh|"
    r"(?:each|every) (?:card|section|act|paragraph|location) (?:is|counts as|equals) (?:a|one) scene|"
    r"(?:vượt|giới hạn|tương ứng|thay vì|tính thành|nhiều hơn|ít hơn|nên có|nên thành) "
    r"[^.!?\n]{0,42}(?<!bối )\bcảnh|"
    r"(?:number of|too many|too few|extra|more than|fewer than|imply|means?|exceeds?) [^.!?\n]{0,40}scenes?|"
    r"scene (?:count|limit)|scenes? instead of)\b"
)
_CHANGE_COUNT = re.compile(r"\b(?:thu gọn|gộp|rút xuống|reduce|merge|combine)\b.{0,45}\b(?:cảnh|scenes?)\b")


_ADDRESS_QUESTION = "Lời thoại trong đoạn này đã đủ để kiểm tra cách xưng hô đã chọn chưa?"


def _quoted_address_terms(choice):
    terms = {m[1] for m in _REPORTED_ADDRESS.finditer(choice)}
    return terms & {next(g for g in m.groups() if g) for m in INLINE_QUOTE.finditer(choice)}


def clarify_partial_address(review: CardReview, selected: GroundedDecisionCheck, context: dict) -> CardReview:
    """Keep uncertainty, never a claim of missing speech contradicted by the cited card."""
    if ("xưng hô" not in normalized(review.observation) or not review.decision_id.startswith("constraint-")
            or _INTERNAL_ID.search(review.observation) or selected.card_ids != [review.card_id]):
        return review
    choice = next((d["text"] for d in context["decisions"] if d["id"] == review.decision_id), "")
    terms = _quoted_address_terms(choice)
    quoted = {next(g for g in m.groups() if g) for m in INLINE_QUOTE.finditer(review.observation)}
    cited = set(review.source_ids)
    if len(quoted) < 2 or not quoted <= terms or all(_quote_matches_cards(t, cited, context) for t in quoted):
        return review
    text = selected.draft_quote
    if not any(c["id"] == review.card_id and c["text"] == text for c in context["cards"]):
        return review
    spoken = {term for term in quoted for match in re.finditer(rf"\b{re.escape(term)}\b", text, re.I)
              if _voiced(text, *match.span())}
    if not spoken or spoken == quoted:
        return review
    return review.model_copy(update={"observation": _ADDRESS_QUESTION})


_GENERIC_ADDRESS_ADVICE = re.compile(
    r"(?:bổ sung|thêm) lời thoại (?:để )?(?:thể hiện|làm rõ) cách xưng hô"
    r"(?: giữa hai (?:cha|mẹ) con)?(?: cho đúng yêu cầu)?[.]?"
)


def _address_from_source(review, selected, context):
    """Only replace a generic absence claim anchored to the exact speaker and listener."""
    choice = next(d["text"] for d in context["decisions"] if d["id"] == review.decision_id)
    text = selected.draft_quote
    if (not review.decision_id.startswith("constraint-") or selected.card_ids != [review.card_id]
            or not any(c["id"] == review.card_id and c["text"] == text for c in context["cards"])):
        return review
    turn = re.fullmatch(r'(?P<who>\w+(?: \w+){0,2}) hỏi (?P<listener>\w+(?: \w+){0,2}):\s*'
                        r'[“"](?P<line>[^”"]+)[”"][.]?', text)
    if not turn or not _voiced(text, *turn.span("line")):
        return review
    speaker = re.escape(normalized(turn["who"]))
    listener = re.escape(normalized(turn["listener"]))
    prefix = rf"(?:trong (?:bản thảo hiện tại ở )?thẻ {re.escape(review.card_id)}, )?"
    claim = (rf"{speaker} hỏi {listener} nhưng không thể hiện (?:rõ )?cách xưng hô"
             r"(?: cụ thể)?(?: giữa hai (?:cha|mẹ) con)?(?: trong lời thoại)?[.]?")
    if not re.fullmatch(prefix + claim, normalized(review.observation)):
        return review
    # The closing speaker can be named directly or explicitly identified by the author.
    closing = [normalized(d["text"][:m.start()]) for d in context["decisions"]
               for m in FINAL_QUOTE.finditer(d["text"])]
    if not (any(re.search(rf"\bdo {speaker} (?:nói|hỏi)\b", cue) for cue in closing)
            or (re.search(rf"\b(?:cha|ba|bố) là {speaker}[.]", normalized(choice))
                and any(re.search(r"\bdo (?:cha|ba|bố) (?:nói|hỏi)\b", cue) for cue in closing))):
        return review
    if re.search(r"\b(?:không|chưa|tránh|đừng|cấm)\b", normalized(choice)):
        return review
    required = _quoted_address_terms(choice)
    spoken = {t for t in required if re.search(rf"\b{re.escape(t)}\b", turn["line"], re.I)}
    if len(required) != 2 or len(spoken) != 1:
        return review
    address = re.escape(normalized(next(iter(spoken))))
    other = re.escape(normalized(next(iter(required - spoken))))
    # Bind both halves of the rule to the same pair, including the silent party.
    rule = (rf'(?:^|[.] ){listener} gọi (?:cha|ba|bố|{speaker}) là [“"]{other}[”"], '
            rf'(?:{speaker}|ông) (?:xưng [“"]{other}[”"] và )?gọi {listener} là [“"]{address}[”"][.]?$')
    if not re.search(rule, normalized(choice)):
        return review
    return review.model_copy(update={"observation": _ADDRESS_QUESTION})


def checked_observation(review: CardReview, selected: GroundedDecisionCheck,
                        checks: list[GroundedDecisionCheck], context: dict) -> CardReview:
    """Only discard an untargeted request for speech on a partly evidenced closing card."""
    advice = normalized(review.suggestion)
    general = re.fullmatch(
        r"(?:bổ sung hoặc )?làm rõ (?:lời thoại để (?:đảm bảo )?)?(?:cách )?xưng hô(?: đúng yêu cầu)?[.]?",
        advice,
    )
    if (review.comparison == selected.draft_comparison == "uncertain"
            and review.source_ids == (review.card_id,) and selected.suggestion_comparison == "aligned"
            and (general or _GENERIC_ADDRESS_ADVICE.fullmatch(advice))
            and not _forces_dialogue(review.suggestion, context)
            and not re.search(r"[.!?;\n]", review.observation.rstrip("."))
            and all(c is selected or c.draft_comparison == "aligned" for c in checks)):
        locked = {q for d in context["decisions"] for q in FINAL_QUOTE.findall(d["text"])}
        spoken = [next(g for g in m.groups() if g) for m in INLINE_QUOTE.finditer(selected.draft_quote)]
        if len(spoken) == 1 and locked == set(spoken):
            validate_decision_checks([review], checks, context, require_target_quote=True)
            clarification = _address_from_source(review, selected, context)
            if clarification is review:
                clarification = clarify_partial_address(review, selected, context)
            if clarification is not review:
                # The entire tip matched the generic form. Check the observation
                # itself as advice too, so an embedded edit cannot disappear.
                validate_observation_recovery(review.model_copy(update={"suggestion": review.observation}), context)
                return clarification
    validate_observation_recovery(review, context)
    return clarify_partial_address(review, selected, context)


def validate_observation_recovery(review: CardReview, context: dict) -> None:
    """Check the original advice before dropping it and validating the remaining draft evidence."""
    if _extends_final_cut(review, context) or _forces_dialogue(review.suggestion, context):
        raise ReviewEvidenceError("unsafe_suggestion", "Advice contradicts the author's dialogue or ending.")
    rationale = normalized(review.observation)
    if _LAYOUT.search(rationale) and (_COUNT_CLAIM.search(rationale) or _CHANGE_COUNT.search(rationale)):
        raise ReviewEvidenceError("invalid_decision", "Card structure cannot establish a scene count violation.")


def validate_scene_count_basis(review: CardReview, checks: list[GroundedDecisionCheck], context: dict) -> None:
    """Run after quote validation. Card boundaries are a retrieval detail of the Critic."""
    if review.comparison != "mismatch":
        return
    selected = next(c for c in checks if c.decision_id == review.decision_id)
    rationale = normalized(review.observation + " " + selected.draft_reason)
    narrative = {key for passage in context.get("passages", [])
                 if passage["section"] != "Production Notes" for key in passage["card_ids"]}
    if review.card_id in narrative and not _LAYOUT.search(rationale):
        return
    if not (_COUNT_CLAIM.search(rationale) or _CHANGE_COUNT.search(normalized(review.suggestion))):
        return

    # A numbered third scene in the cited text is real evidence even if the reviewer
    # also names its card. Never infer an excess from uncited or out-of-scope material.
    from app.api.schemas.projects import AuthorContext
    from app.application.scene_count import NUMBER, WORDS, SceneCountConflict, scene_count_bounds

    choice = next(d for d in context["decisions"] if d["id"] == review.decision_id)
    question = choice.get("question")
    author = AuthorContext(idea="" if question else choice["text"], constraints=[], pending_questions=[],
        clarifications=[{"question": question, "answer": choice["text"]}] if question else [])
    try:
        _, maximum = scene_count_bounds(author)
    except SceneCountConflict:
        maximum = None
    if maximum is not None and review.card_id in narrative:
        heading = rf"(?:^|[.!?])\s*(?:(?:cắt sang )?cảnh (?:thứ )?|(?:cut to )?scene )({NUMBER})\b"
        for match in re.finditer(heading, normalized(selected.draft_quote)):
            word = match[1]
            number = int(word) if word.isdecimal() and len(word) < 4 else WORDS.get(word, 0)
            if number > maximum:
                return
    raise ReviewEvidenceError("invalid_decision", "Card structure cannot establish a scene count violation.")


def card_spans(text: str) -> list[tuple[int, int]]:
    # Mirror StoryPlanEditor.splitStorySection so anchors match the visible cards.
    space = f"[{re.escape(BROWSER_WHITESPACE)}]"
    spans = []
    units = [0]
    for char in text:
        units.append(units[-1] + (2 if ord(char) > 0xFFFF else 1))
    start = 0
    boundaries = [m.end() for m in re.finditer(rf'''(?:[.!?…。！？]+[”"'’)\]]*(?={space}|$)|\r?\n+)''', text)]
    for end in [*boundaries, len(text)]:
        while start < end and text[start] in BROWSER_WHITESPACE:
            start += 1
        stop = end
        while stop > start and text[stop - 1] in BROWSER_WHITESPACE:
            stop -= 1
        while units[stop] - units[start] > 200:
            limit = bisect_right(units, units[start] + 200) - 1
            gaps = list(re.finditer(f"{space}+", text[start:limit]))
            if not gaps or units[start + gaps[-1].start()] - units[start] < 40:
                break
            gap = gaps[-1]
            spans.append((start, start + gap.start()))
            start += gap.end()
        if start < stop:
            spans.append((start, stop))
        start = end
    return spans or [(0, len(text))]


def review_context(draft: dict, previous: dict | None, author: dict, vietnamese: bool,
                   *, open_questions: Sequence[str] = ()) -> dict:
    sections = draft["sections"]
    narrative = [i for i, s in enumerate(sections) if s["title"] in {"Beginning", "Middle", "Ending"}]
    path = narrative or list(range(len(sections)))
    labels = {"Beginning": "Mở đầu", "Middle": "Phần giữa", "Ending": "Kết thúc"} if vietnamese else {}
    cards = []
    for i in [*path, *(j for j in range(len(sections)) if j not in path)]:
        section = sections[i]
        text = section["content"]
        spans = card_spans(text) if i in path else [(0, len(text))]
        old = None
        if previous and i < len(previous["sections"]) and previous["sections"][i]["title"] == section["title"]:
            old = previous["sections"][i]["content"]
        edits = [] if old is None else [(b1, b2) for tag, _, _, b1, b2
            in SequenceMatcher(None, old, text, autojunk=False).get_opcodes() if tag != "equal"]
        deletions = {min(range(len(spans)), key=lambda p: min(abs(spans[p][0] - b1), abs(spans[p][1] - b1)))
                     for b1, b2 in edits if b1 == b2}
        for part, (start, end) in enumerate(spans):
            label = labels.get(section["title"], section["title"])
            if len(spans) > 1:
                label += f" · {part + 1}"
            if i in path:
                label = f"Card {len(cards) + 1} · {label}"
            cards.append({
                "id": f"section-{i}" + (f"-part-{part}" if part else ""),
                "label": label, "section": section["title"], "text": text[start:end],
                "changed": previous is not None and (old is None or part in deletions or any(
                    start < b2 and end > b1
                    for b1, b2 in edits)),
            })
    for key in ("title", "logline"):
        cards.append({"id": f"draft-{key}", "label": key, "section": key, "text": draft[key],
                      "changed": previous is not None and previous[key] != draft[key]})
    decisions = [{"id": "idea", "label": "Ý tưởng" if vietnamese else "Idea", "text": author["idea"]}]
    decisions += [{"id": f"constraint-{i}", "label": f"Giới hạn {i + 1}" if vietnamese else f"Constraint {i + 1}",
                   "text": text} for i, text in enumerate(author["constraints"])]
    for i, item in enumerate(author["clarifications"]):
        index = item.get("input_index", i)
        label = (f"Làm rõ {index + 1}" if vietnamese else f"Clarification {index + 1}") if index is not None else (
            "Lựa chọn đã lưu" if vietnamese else "Saved decision")
        decisions.append({"id": f"answer-{i}", "label": label, "question": item["question"], "text": item["answer"]})
    path_cards = [card for card in cards if card["label"].startswith("Card ")]
    neighbors = [{"card_id": card["id"], "related_card_id": path_cards[j]["id"]}
                 for i, card in enumerate(path_cards) if card["changed"]
                 for j in (i - 1, i + 1) if 0 <= j < len(path_cards)]
    passages = [{"section": sections[i]["title"], "text": sections[i]["content"],
                 "card_ids": [card["id"] for card in cards if card["id"] == f"section-{i}"
                              or card["id"].startswith(f"section-{i}-part-")]}
                for i in path]
    return {"cards": cards, "decisions": decisions, "neighbor_checks": neighbors,
            "passages": passages, "open_questions": list(open_questions),
            "focus_card_ids": [card["id"] for card in cards if card["changed"]]}


def feedback_messages(reviews: list[CardReview], context: dict) -> tuple[list[str], list[str], list[str], list[str]]:
    cards = {card["id"]: card for card in context["cards"]}
    decisions = {decision["id"]: decision for decision in context["decisions"]}
    strengths, weaknesses, suggestions, clarifications = [], [], [], []
    for review in reviews:
        if len(set(review.source_ids)) != len(review.source_ids) or not set(review.source_ids).issubset(cards):
            raise ReviewEvidenceError("invalid_card", "Card review contains an invalid anchor or missing next step.")
        if review.decision_id not in decisions:
            raise ReviewEvidenceError("invalid_decision", "Card review contains an invalid anchor or missing next step.")
        if (review.comparison == "aligned" and review.suggestion.strip()
                or review.comparison == "mismatch" and not review.suggestion.strip()):
            raise ReviewEvidenceError("unsafe_suggestion", "Card review contains an invalid anchor or missing next step.")
        card, decision = cards[review.card_id], decisions[review.decision_id]
        anchor = f'{card["label"]}: “{card["text"]}”'
        for key in review.source_ids[1:]:
            related = cards[key]
            anchor += f' ↔ {related["label"]}: “{related["text"]}”'
        message = f'{anchor}\n{decision["label"]}: “{decision["text"]}”\n{review.observation}'
        if review.comparison == "aligned":
            strengths.append(message)
        elif review.comparison == "uncertain":
            clarifications.append(message)
            if review.suggestion.strip():
                suggestions.append(f'{card["label"]} — {review.suggestion}')
        else:
            weaknesses.append(message)
            suggestions.append(f'{card["label"]} — {review.suggestion}')
    focus = set(context["focus_card_ids"])
    if focus and not focus.intersection((reviews[0].card_id, reviews[0].related_card_id)):
        raise ReviewEvidenceError("invalid_card", "Card review did not examine any edited card.")
    neighbors = context.get("neighbor_checks", [])
    if neighbors and not any({"card_id": review.card_id, "related_card_id": review.related_card_id} in neighbors
                            or {"card_id": review.related_card_id, "related_card_id": review.card_id} in neighbors
                            for review in reviews):
        raise ReviewEvidenceError("invalid_card", "Card review skipped continuity with neighboring cards.")
    return strengths, weaknesses, suggestions, clarifications


def revision_notes(reviews: list[CardReview], context: dict, artifact_id: str) -> tuple[RevisionNote, ...]:
    # Validate the entire result before attaching any actionable source metadata.
    feedback_messages(reviews, context)
    cards = {card["id"]: card for card in context["cards"]}
    decisions = {decision["id"]: decision for decision in context["decisions"]}
    return tuple(RevisionNote(
        note_id=f"revision-{i + 1}", artifact_id=artifact_id, comparison=review.comparison,
        observation=review.observation, suggestion=review.suggestion,
        decision_id=review.decision_id, decision_quote=decisions[review.decision_id]["text"],
        decision_question=decisions[review.decision_id].get("question"),
        targets=tuple(RevisionTarget(target_id=key, quote=cards[key]["text"])
                      for key in review.source_ids),
    ) for i, review in enumerate(reviews) if review.comparison != "aligned")
