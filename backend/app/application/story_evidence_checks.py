"""Evidence keys belong to a single review. The server owns their source and draft spans."""
import re
from collections import defaultdict
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.application.generated_language import QUOTES
from app.application.review_failure import ReviewEvidenceError
from app.application.review_opposition import FINAL_QUOTE, normalized
from app.application.revision_review import review_card_ids

GUIDE = {
    True: (
        "\nFor each decision return beats for exactly its story_evidence IDs, once each. Each pair is a "
        "source and a continuous draft excerpt. Check the actor, recipient, line, action and final state in "
        "context. Prioritize conflicts, then uncertainty. Cite the actual conflicting passage on the main card "
        "including the speaker. Use [] without evidence. A proposed fix must respect all choices."
    ),
    False: (
        "\nTrong beats của mỗi quyết định, kiểm đủ mỗi ID story_evidence thuộc quyết định đó đúng một lần. "
        "Mỗi cặp gồm nguồn và trích đoạn thật. Xét người làm, người nhận, câu thoại, hành động và điểm dừng. "
        "Ưu tiên mâu thuẫn rồi đến chỗ chưa rõ. Trích đúng phần vi phạm trên thẻ chính, cả người nói. "
        "Không có dẫn chứng thì dùng []. Mọi đề xuất đều phải giữ tất cả lựa chọn."
    ),
}
LAST = re.compile(r"\b(?:cuối|cắt|kết thúc|dừng|final|last|stop|cut|end|undecided|not decided|chưa quyết định)\b")

CUT_AFTER = re.compile(r'[“"]([^”"\n]+)[”"][.!?]?\s+(?:then )?(?:cut|stop|end) (?:immediately |right )?'
                       r'after (?:this|that|the) (?:line|quote|sentence)\b', re.IGNORECASE)


class Beat(BaseModel):
    model_config = ConfigDict(extra="forbid")
    evidence_id: str
    comparison: Literal["aligned", "mismatch", "uncertain"]


@dataclass(frozen=True)
class Span:
    decision_id: str
    source: str
    card_id: str
    draft_quote: str
    conflict: bool = False
    confirmed: bool = False

    def wire(self, key):
        return {"id": key, "decision_id": self.decision_id, "source": self.source,
                "card_id": self.card_id, "draft_quote": self.draft_quote}


def _timeline(context):
    scope = set(review_card_ids(context))
    cards = {c["id"]: c for c in context["cards"] if c["id"] in scope and c["text"].strip()}
    ordered = [cards[key] for p in context.get("passages", []) for key in p["card_ids"] if key in cards]
    return ordered + [c for c in cards.values() if c["id"] in context["focus_card_ids"] and c not in ordered]


def _cuts(text):
    return {q for rule in (FINAL_QUOTE, CUT_AFTER) for q in rule.findall(text)}


def _attributions(rows):
    from app.application.author_evidence import NAME, PRONOUN
    from app.application.bilingual_continuity import SPOKEN, Speech, person

    for i, row in enumerate(rows):
        if row.uncertain or not (quote := QUOTES.match(row.text)):
            continue
        after = row.text[quote.end():].strip(" .!?,;–—-")
        target = rows[i+1] if not after and i+1 < len(rows) else row
        if target.source_ref.split("-part-")[0] != row.source_ref.split("-part-")[0]:
            continue
        cue = SPOKEN.fullmatch(normalized(after or target.text.strip(" .!?,;–—-")))
        if cue and re.fullmatch(NAME, cue["who"]) and cue["who"] not in PRONOUN:
            yield Speech(person(cue["who"]), quote[quote.lastindex], False, row.scene), target


def _past_cut(cuts, ending):
    for i, row in enumerate(ending):
        for match in QUOTES.finditer(row.text):
            left = len(ending)-i-1 + bool(row.text[match.end():].strip(" .!?;"))
            if match[match.lastindex] in cuts and left and (left > 1 or not any(_attributions(ending[i:]))):
                return True
    return False


def collect(context):
    from app.application.author_evidence import passages
    from app.application.bilingual_continuity import silent, spoken_lines
    from app.application.intent_events import _events, evaluate

    cards = _timeline(context)
    sources = [r for d in context["decisions"] for r in passages(d["id"], d["text"])]
    rows = [r for c in cards for r in passages(c["id"], c["text"])]
    events, _ = _events(rows)
    voiced = [(s, r) for r in rows for s in spoken_lines([r], None)]
    voiced.extend(_attributions(rows))
    speakers = tuple(spoken_lines(sources, None))
    ends = {c["id"] for c in cards if c["section"] == "Ending"}
    ending = [r for r in rows if r.source_ref in ends]
    final_id = next((p["card_ids"][-1] for p in reversed(context.get("passages", []))
                     if p["section"] == "Ending" and p["card_ids"]), None)
    final = ending[-1] if ending and ending[-1].source_ref == final_id else None
    decisions, selected = {d["id"]: d["text"] for d in context["decisions"]}, {}

    def add(source, target, conflict=False):
        key = (source.source_ref, source.start, target.source_ref, target.start)
        if conflict or key not in selected:
            local = evaluate([source], [target])
            confirmed = not (conflict or local.conflict or local.uncertain)
            selected[key] = Span(source.source_ref, source.text, target.source_ref, target.text, conflict, confirmed)

    for src in sources:
        if src.uncertain:
            continue
        if final and LAST.search(src.key):
            add(src, final)
        for rule, _ in _events([src], source=True)[0]:
            for move, target in events:
                if rule.verb == move.verb and src.scene in (None, target.scene):
                    add(src, target)
        for speech, target in voiced:
            if src.scene not in (None, target.scene):
                continue
            locks = [s for s in speakers if s.line == speech.line and s.scene in (None, target.scene)]
            if silent([src]):
                add(src, target, True)
            elif speech.line in src.quotes and locks:
                add(src, target, all(s.speaker != speech.speaker for s in locks))
        for target in rows:
            if set(src.quotes).intersection(target.quotes):
                add(src, target)
        cuts = _cuts(decisions[src.source_ref]).intersection(src.quotes)
        if final and cuts and _past_cut(cuts, ending):
            add(src, final, True)
    pending = {c["id"] for c in cards}
    while pending and (issue := evaluate(sources, rows, changed=pending).conflict):
        add(issue.source, issue.target, True)
        if issue.target.source_ref not in pending:
            break
        pending.remove(issue.target.source_ref)
    # Cover each narrative beat, even when the local comparisons abstain.
    if "idea" in decisions:
        for part in ("Beginning", "Middle", "Ending"):
            ids = {c["id"] for c in cards if c["section"] == part}
            candidates = [r for r in rows if r.source_ref in ids]
            if candidates and not any(s.card_id in ids for s in selected.values()):
                row = candidates[-1] if part == "Ending" else candidates[0]
                options = [s for s in sources if s.source_ref == "idea" and not s.uncertain
                           and (part == "Ending" or not LAST.search(s.key))]
                if not options and not context["focus_card_ids"]:
                    options = [s for s in sources if s.source_ref == "idea" and not s.uncertain]
                if options:
                    add(max(options, key=lambda s: len(set(s.key.split()).intersection(row.key.split()))), row)
    return {f"b{i}": span for i, span in enumerate(selected.values())}


def validate(review, evidence, context, *, local_only=False):
    from app.application.author_evidence import passages
    from app.application.bilingual_continuity import silent, spoken_lines
    from app.application.intent_validation import IntentConflict, check_rows

    def deny(code):
        raise ReviewEvidenceError(code, "Invalid story beat evidence.")

    main, = review.reviews
    if not evidence and main.comparison == "aligned" and not context["focus_card_ids"]:
        deny("invalid_decision")
    seen, flagged = set(), defaultdict(list)
    for check in review.decision_checks:
        if local_only:
            # Full-card answers have no generated beat labels. Enforce known conflicts locally.
            relevant = [s for s in evidence.values() if s.decision_id == check.decision_id]
            for span in relevant:
                if span.conflict:
                    flagged[check.decision_id].append(span)
                elif (span.confirmed and check.draft_comparison == "mismatch"
                      and span.card_id in check.card_ids and span.draft_quote == check.draft_quote):
                    deny("invalid_decision")
        for beat in (() if local_only else check.beats):
            ref = evidence.get(beat.evidence_id)
            if not ref or beat.evidence_id in seen or ref.decision_id != check.decision_id:
                deny("invalid_decision")
            seen.add(beat.evidence_id)
            if ((ref.conflict and beat.comparison != "mismatch")
                    or (ref.confirmed and beat.comparison == "mismatch")):
                deny("invalid_decision")
            if beat.comparison == "mismatch":
                flagged[check.decision_id].append(ref)
            elif beat.comparison == "uncertain" and check.draft_comparison not in {"uncertain", "mismatch"}:
                deny("invalid_decision")
        problems = flagged[check.decision_id]
        if not local_only and check.beats and (check.draft_comparison == "not_applicable" or
                            (check.draft_comparison == "mismatch" and not problems)):
            deny("invalid_decision")
        if problems:
            if check.draft_comparison != "mismatch":
                deny("invalid_decision")
            primary = [s for s in problems if s.conflict] or problems
            if not any(s.card_id in check.card_ids and s.draft_quote in check.draft_quote
                       and (main.decision_id != s.decision_id or main.card_id == s.card_id) for s in primary):
                deny("invalid_quote")
    if not local_only and seen != evidence.keys():
        deny("invalid_decision")
    if not main.suggestion.strip():
        return
    if any(check.suggestion_comparison != "aligned" for check in review.decision_checks):
        deny("unsafe_suggestion")
    sources = [r for d in context["decisions"] for r in passages(d["id"], d["text"])]
    timeline, targets = _timeline(context), []
    proposed = re.sub(r"^(?:show|instead,|add|have|replace (?:it|this) with|để|thay bằng|cho)\s+",
                      "", main.suggestion.strip(), flags=re.IGNORECASE)
    if quoted := re.fullmatch(r"""[“‘"'](.+)[”’"'][.!]?""", proposed, re.DOTALL):
        proposed = quoted[1]
    for card in timeline:
        text = card["text"]
        if card["id"] == main.card_id:
            selected = next(c for c in review.decision_checks if c.decision_id == main.decision_id)
            text = (text.replace(selected.draft_quote, proposed, 1)
                    if selected.draft_quote and selected.draft_quote in text else proposed)
        targets.extend(passages(card["id"], text))
    ends = {c["id"] for c in timeline if c["section"] == "Ending"}
    cuts = {q for d in context["decisions"] for q in _cuts(d["text"])}
    if cuts and _past_cut(cuts, [r for r in targets if r.source_ref in ends]):
        deny("unsafe_suggestion")
    for speech, row in _attributions(targets):
        local = [s for s in sources if s.scene in (None, row.scene)]
        roles = {s.speaker for s in spoken_lines(local, None) if s.line == speech.line}
        if silent(local) or (roles and speech.speaker not in roles):
            deny("unsafe_suggestion")
    try:
        check_rows(sources, targets, "planning", "sections")
        check_rows(sources, passages("proposal", proposed), "planning", "sections")
    except IntentConflict:
        deny("unsafe_suggestion")
