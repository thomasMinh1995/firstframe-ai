"""Source-first review output for the local Vietnamese Qwen critics."""

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, create_model

from app.application.review_failure import ReviewEvidenceError
from app.application.revision_review import CardReview, GroundedDecisionCheck, review_card_ids


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class _DraftCheck(_Strict):
    draft_reason: str = Field(min_length=1, description="Chi tiết đã xảy ra và liên hệ với quyết định này.")
    draft_comparison: Literal["aligned", "mismatch", "uncertain", "not_applicable"]
    card_ids: list[str]
    evidence_card_id: str | None


class _Assessment(_Strict):
    anchor: str
    decision_id: str
    observation: str = Field(min_length=1)
    comparison: Literal["aligned", "uncertain", "mismatch"]


class _EditCheck(_Strict):
    suggestion_reason: str = Field(min_length=1, description="Nêu điều còn xảy ra sau khi thực hiện đề xuất.")
    effect: Literal["preserves_choice", "breaks_choice", "cannot_tell", "unaffected"]


class _SingleEdit(_Strict):
    before: str = Field(min_length=1, description="Chép đúng một đoạn nguyên văn cần sửa trên card chính.")
    after: str = Field(default="", description="Chỉ ghi khi cần lời thay thế khác hẳn. Bỏ trường này để xóa đoạn.")


def _check_explicit_action(decision: str, text: str) -> None:
    # These are literal contradictions, not a substitute for the semantic comparison.
    decision = " ".join(decision.casefold().split()).rstrip(".!")
    text = " ".join(text.casefold().split())
    if re.fullmatch(r"(?:phim )?(?:không (?:có )?(?:lời )?thoại|im lặng suốt cảnh)", decision):
        if re.search(r'\b(?:nói|hỏi|đáp|gọi|bảo)\s*[:,]?\s*["“‘]', text):
            raise ReviewEvidenceError("unsafe_suggestion", "The revision adds spoken text to a silent draft.")
    ban = re.fullmatch(r"(?:không (?:nhân vật nào|người nào|ai)|(?:cảnh|phim) (?:dừng|kết thúc) trước khi) ([\w ]+)", decision)
    if ban:
        performed = re.sub(r"\b(?:đã|đang|vừa) ", "", text)
        for match in re.finditer(rf"\b{re.escape(ban[1])}\b", performed):
            if not re.search(r"\b(?:chưa|không|đừng|trước khi|định|muốn) $", performed[:match.start()]):
                raise ReviewEvidenceError("invalid_decision", "The cited passage still performs the forbidden action.")


def _narrow_removal(before: str, decision: str) -> str:
    # A deletion spanning consecutive actions may only drop a proven forbidden tail.
    ban = re.fullmatch(r"không (?:ai|nhân vật nào|người nào) ([\w ]+)[.!]?", decision.strip(), re.I)
    parts = re.split(r"\s+(?:rồi|sau đó|tiếp đó)\s+", before, flags=re.I)
    if not ban or len(parts) < 2:
        return ""
    action = ban[1].strip().casefold()
    tail = parts[-1].strip().casefold().rstrip(".!")
    if action.startswith("rời "):
        location = re.escape(action.removeprefix("rời "))
        departure = rf"(?:đi|bước|chạy) (?:ra khỏi {location}|từ {location} ra .+)"
    else:
        departure = None
    if len(parts) != 2 or not (tail == action or departure and re.fullmatch(departure, tail)):
        raise ReviewEvidenceError("unsafe_suggestion", "Cannot remove multiple actions without isolating the violation.")
    return parts[0].rstrip(", ") + (before[-1] if before.endswith((".", "!")) else "")


def _source_edit(edit: dict, text: str, choices: list[dict], decision_id: str) -> str:
    # One-for-one quote folding keeps offsets in the original Unicode text.
    quotes = str.maketrans({c: '"' for c in "“”'‘’"})
    target, after = edit["before"].translate(quotes), edit["after"]
    source = text.translate(quotes)
    start = source.find(target)
    if start < 0 or start != source.rfind(target) or target == after.translate(quotes):
        raise ReviewEvidenceError("invalid_quote", "The proposed edit must change one exact source span.")
    before = text[start:start + len(target)]
    if not after:
        decision = next(d["text"] for d in choices if d["id"] == decision_id)
        after = _narrow_removal(before, decision)
    edited = (text[:start] + after + text[start + len(target):]).casefold()
    for item in choices:
        _check_explicit_action(item["text"], edited)
        hidden = re.search(r"\b(?:giữ kín|không (?:tiết lộ|cho biết)) ai (?:đã )?([\w ]+)", item["text"], re.I)
        if not hidden:
            continue
        action = re.split(r"\s+(?:cho tới|cho đến|trước khi|đến khi)\b", hidden[1].casefold())[0].strip()
        statements = re.sub(rf"\bai (?:đã )?{re.escape(action)}\s*\?", "", edited)
        if re.search(rf"\b{re.escape(action)}\b", statements):
            raise ReviewEvidenceError("unsafe_suggestion", "Proposed edit can still disclose the protected action.")
    return f"Đổi “{before}” thành “{after}”." if after else f"Bỏ “{before}”."


class OrderedStoryReview(_Strict):
    draft_checks: _Strict
    assessment: _Assessment

    def grounded(self, context: dict) -> tuple[CardReview, list[GroundedDecisionCheck]]:
        fields = self.assessment.model_dump()
        edits = fields.pop("edit_checks", {})
        suggestion = fields.pop("question", fields.pop("suggestion", ""))
        primary, _, neighbor = fields.pop("anchor").partition("/")
        if fields["comparison"] == "uncertain" and suggestion:
            question = suggestion.rstrip("?").strip().casefold()
            withheld = rf"\b(?:giữ kín|không tiết lộ|không cho biết) {re.escape(question)}\b"
            if (any(q.rstrip("?").strip().casefold() == question for q in context.get("open_questions", []))
                    and any(re.search(withheld, d["text"].casefold()) for d in context["decisions"])):
                suggestion = ""
        cards = {card["id"]: card["text"] for card in context["cards"]}
        draft_checks = self.draft_checks.model_dump()
        if fields["comparison"] == "aligned":
            supported = [(key, check["evidence_card_id"]) for key, check in draft_checks.items()
                         if key != "idea" and check["draft_comparison"] == "aligned"]
            if fields["decision_id"] == "idea" and len(supported) == 1 and not neighbor:
                fields["decision_id"], primary = supported[0]
            key = fields["decision_id"]
            if neighbor and draft_checks[key]["evidence_card_id"] == neighbor and primary in draft_checks[key]["card_ids"]:
                primary, neighbor = neighbor, primary
            decision = next(d["text"] for d in context["decisions"] if d["id"] == key)
            _check_explicit_action(decision, cards[primary])
            option = re.fullmatch(r"có thể (.+?),? nhưng không bắt buộc[.!]?", decision, re.I)
            if option:
                presence = ""
                if prop := re.search(r" với ([^.,!?]+)$", option[1]):
                    mention = "có" if prop[1].casefold() in cards[primary].casefold() else "không"
                    presence = f"Đoạn trích {mention} nhắc tới {prop[1]}. "
                fields["observation"] = f"{presence}Tác giả cho phép {option[1]} nhưng không yêu cầu thêm. Có thể giữ nguyên."
            elif ban := re.fullmatch(r"không (?:nhân vật nào|người nào|ai) (.+?)[.!]?", decision, re.I):
                fields["observation"] = f"Trong đoạn được dẫn, chưa có ai {ban[1]}."
            elif key != "idea":
                fields["observation"] = draft_checks[key]["draft_reason"]
        if isinstance(suggestion, dict):
            suggestion = _source_edit(suggestion, cards[primary], context["decisions"], fields["decision_id"])
        review = CardReview(**fields, card_id=primary, related_card_id=neighbor or None, suggestion=suggestion)
        if review.comparison == "mismatch" and edits.keys() != draft_checks.keys():
            raise ReviewEvidenceError("invalid_decision", "The proposed edit did not check each author choice.")
        effects = {"preserves_choice": "aligned", "breaks_choice": "mismatch",
                   "cannot_tell": "uncertain", "unaffected": "not_applicable"}
        checks = []
        for key, check in draft_checks.items():
            evidence = check.pop("evidence_card_id")
            if evidence is not None and (evidence not in check["card_ids"] or evidence not in cards):
                raise ReviewEvidenceError("invalid_quote", "Draft evidence is outside the cited cards.")
            edit = edits.get(key)
            checks.append(GroundedDecisionCheck(
                decision_id=key, draft_quote=cards.get(evidence, ""), **check,
                suggestion_comparison=effects[edit["effect"]] if edit else "not_applicable",
                suggestion_reason=edit["suggestion_reason"] if edit else "Không có phương án sửa.",
            ))
        return review, checks


def ordered_story_review_schema(context: dict) -> type[OrderedStoryReview]:
    scope = review_card_ids(context)
    cards = Literal[tuple(scope)]
    decision_ids = sorted((item["id"] for item in context["decisions"]), key=lambda key: key == "idea")
    neighbors = context["neighbor_checks"]
    order = [key for passage in context.get("passages", []) for key in passage["card_ids"]]
    pairs = ([(p["card_id"], p["related_card_id"]) for p in neighbors] if neighbors else
             [(a, b) for a, b in zip(order, order[1:]) if a in scope and b in scope])
    anchors = ([] if neighbors else scope.copy()) + [f"{a}/{b}" for a, b in pairs] + [f"{b}/{a}" for a, b in pairs]
    anchor = create_model("ReviewAnchor", __base__=_Assessment, anchor=(Literal[tuple(anchors)], ...),
                          decision_id=(Literal[tuple(decision_ids)], ...))
    confirmed = create_model("ConfirmedEvidence", __base__=_DraftCheck, card_ids=(list[cards], ...),
                             evidence_card_id=(cards, ...), draft_comparison=(Literal["aligned", "mismatch"], ...))
    unresolved = create_model("UnresolvedEvidence", __base__=_DraftCheck, card_ids=(list[cards], ...),
                              evidence_card_id=(cards | None, ...),
                              draft_comparison=(Literal["uncertain", "not_applicable"], ...))
    draft_checks = create_model("DraftChecks", __base__=_Strict,
                                **{key: (confirmed | unresolved, ...) for key in decision_ids})
    edit_checks = create_model("EditChecks", __base__=_Strict,
                               **{key: (_EditCheck, ...) for key in decision_ids})
    aligned = create_model("Aligned", __base__=anchor, comparison=(Literal["aligned"], ...))
    uncertain = create_model("Uncertain", __base__=anchor, comparison=(Literal["uncertain"], ...),
                             question=(str, Field(pattern=r"^(.*\?)?$")))
    mismatch = create_model("Mismatch", __base__=anchor, comparison=(Literal["mismatch"], ...),
                            suggestion=(_SingleEdit, ...),
                            edit_checks=(edit_checks, ...))
    return create_model("OrderedStoryReview", __base__=OrderedStoryReview, draft_checks=(draft_checks, ...),
                        assessment=(aligned | uncertain | mismatch, ...))


def conflicting_cut_review(context: dict, *, english: bool = False) -> CardReview | None:
    scope = set(review_card_ids(context))
    endings = [card["id"] for card in context["cards"]
               if card["id"] in scope and card["section"] == "Ending" and card["text"].strip()]
    if not endings:
        return None
    # Only match literal, completed actions with the same subject and scope.
    before, completed = {}, {}
    for decision in context["decisions"]:
        text = " ".join(decision["text"].casefold().split()).removesuffix(".")
        early = re.fullmatch(r"(phim|cảnh) (?:dừng|kết thúc) (?:ngay )?trước khi ([\w ]+)", text)
        if early:
            before[early[1], early[2]] = decision
        late = re.fullmatch(r"(phim|cảnh) (?:dừng|kết thúc) khi ([\w ]+?) đã (\w+)(?: và \w+)? ([\w ]+)", text)
        if late and late[3] not in {"không", "chưa", "định", "muốn", "tính"}:
            completed[late[1], f"{late[2]} {late[3]} {late[4]}"] = decision
    pair = next(((item, completed[key]) for key, item in before.items() if key in completed), None)
    if pair is None:
        return None
    primary, other = pair
    pair = next((item for item in context["neighbor_checks"] if set(item.values()).intersection(endings)), None)
    if english:
        return CardReview(card_id=pair["card_id"] if pair else endings[0], decision_id=primary["id"],
                          related_card_id=pair["related_card_id"] if pair else None, comparison="uncertain",
                          observation=f'{primary["label"]} and {other["label"]} require different cutoffs.\n'
                                      f'{primary["label"]}: “{primary["text"]}”\n{other["label"]}: “{other["text"]}”',
                          suggestion="Which cutoff would you like to keep?")
    return CardReview(card_id=pair["card_id"] if pair else endings[0], decision_id=primary["id"],
                      related_card_id=pair["related_card_id"] if pair else None,
                      comparison="uncertain",
                      observation=f'{primary["label"]} và {other["label"]} yêu cầu hai điểm cắt khác nhau.\n'
                                  f'{primary["label"]}: {primary["text"]}\n{other["label"]}: {other["text"]}',
                      suggestion="Bạn muốn giữ điểm cắt theo lựa chọn nào?")
