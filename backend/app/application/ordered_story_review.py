"""Source-first review output for the local Vietnamese Qwen critics."""

import re
from typing import ClassVar, Literal

from pydantic import BaseModel, ConfigDict, Field, create_model

from app.application.ai_provider import MalformedProviderResponseError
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
    after: str = Field(description="Nội dung duy nhất thay vào đoạn đó. Để rỗng nếu bỏ đoạn đó.")


class OrderedStoryReview(_Strict):
    bound_edit: ClassVar[bool] = False
    draft_checks: _Strict
    assessment: _Assessment

    def grounded(self, context: dict) -> tuple[CardReview, list[GroundedDecisionCheck]]:
        fields = self.assessment.model_dump()
        edits = fields.pop("edit_checks", {})
        suggestion = fields.pop("question", fields.pop("suggestion", ""))
        primary, _, neighbor = fields.pop("anchor").partition("/")
        cards = {card["id"]: card["text"] for card in context["cards"]}
        draft_checks = self.draft_checks.model_dump()
        if self.bound_edit and fields["comparison"] == "aligned":
            if fields["decision_id"] == "idea":
                supported = [key for key, check in draft_checks.items() if key != "idea"
                             and check["draft_comparison"] == "aligned" and check["evidence_card_id"] == primary]
                if len(supported) > 1:
                    raise MalformedProviderResponseError("Choose a specific supported author decision.")
                if supported:
                    fields["decision_id"] = supported[0]
            if fields["decision_id"] != "idea":
                fields["observation"] = draft_checks[fields["decision_id"]]["draft_reason"]
        if isinstance(suggestion, dict):
            before, after = suggestion["before"], suggestion["after"]
            text = cards[primary]
            start = text.find(before)
            if start < 0 or start != text.rfind(before) or before == after:
                raise MalformedProviderResponseError("The proposed edit must change one exact source span.")
            suggestion = f"Đổi “{before}” thành “{after}”." if after else f"Bỏ “{before}”."
        review = CardReview(**fields, card_id=primary, related_card_id=neighbor or None, suggestion=suggestion)
        if review.comparison == "mismatch" and edits.keys() != draft_checks.keys():
            raise MalformedProviderResponseError("The proposed edit did not check each author choice.")
        effects = {"preserves_choice": "aligned", "breaks_choice": "mismatch",
                   "cannot_tell": "uncertain", "unaffected": "not_applicable"}
        checks = []
        for key, check in draft_checks.items():
            evidence = check.pop("evidence_card_id")
            if evidence is not None and (evidence not in check["card_ids"] or evidence not in cards):
                raise MalformedProviderResponseError("Draft evidence is outside the cited cards.")
            edit = edits.get(key)
            checks.append(GroundedDecisionCheck(
                decision_id=key, draft_quote=cards.get(evidence, ""), **check,
                suggestion_comparison=effects[edit["effect"]] if edit else "not_applicable",
                suggestion_reason=edit["suggestion_reason"] if edit else "Không có phương án sửa.",
            ))
        return review, checks


def ordered_story_review_schema(context: dict, *, bound_edit: bool = False) -> type[OrderedStoryReview]:
    scope = review_card_ids(context)
    cards = Literal[tuple(scope)]
    decision_ids = sorted((item["id"] for item in context["decisions"]), key=lambda key: key == "idea")
    decisions = Literal[tuple(decision_ids)]
    neighbors = context["neighbor_checks"]
    order = [key for passage in context.get("passages", []) for key in passage["card_ids"]]
    pairs = ([(p["card_id"], p["related_card_id"]) for p in neighbors] if neighbors else
             [(a, b) for a, b in zip(order, order[1:]) if a in scope and b in scope])
    anchors = ([] if neighbors else scope.copy()) + [f"{a}/{b}" for a, b in pairs] + [f"{b}/{a}" for a, b in pairs]
    anchor = create_model("ReviewAnchor", __base__=_Assessment, anchor=(Literal[tuple(anchors)], ...),
                          decision_id=(decisions, ...))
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
                            suggestion=(_SingleEdit if bound_edit else str, ... if bound_edit else Field(min_length=1)),
                            edit_checks=(edit_checks, ...))
    model = create_model("OrderedStoryReview", __base__=OrderedStoryReview, draft_checks=(draft_checks, ...),
                         assessment=(aligned | uncertain | mismatch, ...))
    model.bound_edit = bound_edit
    return model


def conflicting_cut_review(context: dict) -> CardReview | None:
    scope = set(review_card_ids(context))
    endings = [card["id"] for card in context["cards"]
               if card["id"] in scope and card["section"] == "Ending" and card["text"].strip()]
    if not endings:
        return None
    # shortcut: match explicit before/completed cut points with the same subject and action.
    # Leave negation, intent, paraphrases and conflicts between different scopes to the critic.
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
    return CardReview(card_id=pair["card_id"] if pair else endings[0], decision_id=primary["id"],
                      related_card_id=pair["related_card_id"] if pair else None,
                      comparison="uncertain",
                      observation=f'{primary["label"]} và {other["label"]} yêu cầu hai điểm cắt khác nhau.\n'
                                  f'{primary["label"]}: {primary["text"]}\n{other["label"]}: {other["text"]}',
                      suggestion="Bạn muốn giữ điểm cắt theo lựa chọn nào?")
