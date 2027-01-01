"""Compare a concrete action sequence with the author's own scene assignment."""
import re
from dataclasses import dataclass
from typing import Literal

from app.application.author_sequence import (
    CLASSIFIER, NON_EVENT, NOUN, PLACE, QUANTITY, author_order, event_pattern, performances, unquoted,
)
from app.application.generated_language import classify
from app.application.review_opposition import normalized
from app.application.scene_count import WORDS
from app.application.screenplay_composition import cast_names

FAMILY = ({"ba", "cha", "bố", "ông"}, {"mẹ", "má", "bà"})
NON_SUBJECT = re.compile(r"\b(?:của|cho|tay|gần|cạnh|nhìn|sau|trước|với|bên|từ) $")
REPEAT = re.compile(r"\b(?:lại|lần nữa|thêm lần|thêm lượt|lần thứ)\b")


def actor_matcher(actor, cast, noun=None):
    expected = normalized(actor)
    others = {normalized(name) for name in cast} - {expected}
    names = {expected}
    for relatives in FAMILY:
        if expected in relatives:
            names.update(relatives - others)
    pattern = re.compile(r"\b(?:" + "|".join(map(re.escape, sorted(names | others, key=len, reverse=True))) + r")\b")
    counted = rf"{CLASSIFIER}|{re.escape(noun)}" if noun else CLASSIFIER

    def performs(prefix):
        speakers = []
        for m in pattern.finditer(prefix):
            before, after = prefix[:m.start()], prefix[m.end():]
            if m[0] == "ba" and re.match(rf" (?:{counted})\b", after):
                continue
            if NON_SUBJECT.search(before) and not (before.endswith("nhìn ") and not after.strip()):
                continue
            speakers.append(m[0])
        return speakers[-1] in names if speakers else False

    return performs


def _number(value):
    return str(WORDS.get(value, value.lstrip("0") or "0"))


def _wrong_quantity(order, match, before, performs, cast):
    count, noun = NOUN.match(normalized(order.object)).groups()
    if not count:
        return False
    if match["pair"]:
        return _number(count) != "2"
    if match["ordinal"]:
        return True  # A single item identified by position is not the whole set.
    if match["count"]:
        return _number(match["count"]) != _number(count)
    if match["implied"] and match["implied"].endswith("cả hai") and _number(count) != "2":
        return True
    # Distribution or elision requires a quantified antecedent in the same beat.
    context = re.split(r"\b(?:cắt cảnh|chuyển cảnh|lát sau)\b|⟂", before[-180:])[-1]
    context = ".".join([s for s in re.split(r"[.!?;]", context) if s.strip()][-2:])
    items = list(re.finditer(rf"\b({QUANTITY}) (?:{CLASSIFIER} )?{re.escape(noun)}\b", context))
    if not items or _number(items[-1][1]) != _number(count):
        return True
    reference = items[-1]
    clause = re.split(r"[.!?;]", context[:reference.start()])[-1]
    if not performs(clause) or NON_EVENT.search(clause):
        return True
    gap = context[reference.end():]
    if re.search(rf"\b{QUANTITY} {CLASSIFIER} |\b(?:đổi|trao|đưa cho|trả lại|cho)\b", gap):
        return True
    for name in cast:
        if not performs(normalized(name)):
            for mention in re.finditer(rf"\b{re.escape(normalized(name))}\b", gap):
                if not gap[:mention.start()].endswith("từ tay "):
                    return True
    return False


SCREEN = r"màn (?:ảnh|hình|chiếu)"
LIGHT = r"(?:luồng|ánh|vệt|tia) sáng"
SCREEN_EVENT = re.compile(
    rf"\b(?:{SCREEN}(?: rộng| lớn)?(?: phía trước)? (?:vừa |đột ngột |từ từ |bỗng |dần |bắt đầu )?"
    rf"(?:bừng |rực |bật |được chiếu |lóe )?sáng"
    rf"|{LIGHT} (?:hắt |tỏa )?từ {SCREEN}"
    rf"|{LIGHT}(?: \w+){{0,10}}? (?:rọi|chiếu|phóng|hắt) (?:thẳng )?(?:lên|vào) {SCREEN}"
    rf"|(?:rọi|chiếu|hắt) {LIGHT}(?: \w+){{0,5}}? (?:lên|vào) {SCREEN}"
    r"|phim (?:vừa )?(?:bắt đầu chiếu|khởi chiếu))\b")
TIME_SHIFT = re.compile(
    rf"⟂|\b(?:cắt cảnh|chuyển cảnh|từ trước|từ lâu|sau (?:đó|đấy|một lúc|{QUANTITY} (?:giây|phút|giờ))|"
    r"lát sau|(?:giây|phút|giờ|ngày) sau|trước đó|mãi sau|ký ức|hồi tưởng|giấc mơ)\b")
AMBIGUOUS = re.compile(r"\b(?:không rõ (?:lúc|khi|từ)|hình như|dường như|có lẽ)\b")


def _screen_illuminated(following, cast):
    # A contiguous beat can span a block boundary. A cut or explicit delay ends it.
    sentences = re.split(r"(?:[.!?;]\s*)+", following, maxsplit=2)
    for sentence in sentences[:2]:
        if AMBIGUOUS.search(sentence):
            return False
        for clause in sentence.split(","):
            if TIME_SHIFT.search(clause):
                return False
            if any(re.match(rf"\s*{re.escape(normalized(name))}\s+", clause) for name in cast):
                return False
            if not NON_EVENT.search(clause) and SCREEN_EVENT.search(clause):
                return True
    return False


def _missing_cue(order, following, preceding, cast):
    # Only enforce an explicit "khi <subject> <predicate> lên" following the action.
    cue = re.search(r"\bkhi (\w+(?: \w+){0,2}) (\w+) lên$", normalized(order.after))
    if not cue:
        return False
    if cue[1] in {"màn ảnh", "màn hình", "màn chiếu"} and cue[2] == "sáng":
        # "Màn ảnh bừng sáng khi Ba ngồi" is simultaneous despite clause order.
        link = re.search(r"\b(?:đúng lúc|ngay khi|(?<!trước )(?<!sau )khi) (?:\w+ ){1,5}$", preceding)
        if link and _screen_illuminated(preceding[:link.start()], cast):
            return False
        return not _screen_illuminated(following, cast)
    following = ". ".join(c for c in re.split(r"[.,!?;]", following) if not NON_EVENT.search(c))
    subject = re.escape(cue[1])
    if cue[1] in {"màn ảnh", "màn hình", "màn chiếu"}:
        subject = r"màn (?:ảnh|hình|chiếu)"
    change = re.escape(cue[2])
    return not re.search(rf"\b(?:{subject}\b[^.!?]{{0,45}}\b{change}|{change}\b[^.!?]{{0,30}}\b{subject})\b",
                         following)


def _order_detail(observed):
    # Only diagnose a single omission or adjacent inversion. Multiple plausible
    # edits should not be presented as a definite correction.
    expected = ["entry", "action", "after"]
    for index, event in enumerate(expected):
        if observed == expected[:index] + expected[index + 1:]:
            return "missing_" + event
    if observed == ["action", "entry", "after"]:
        return "action_before_entry"
    if observed == ["entry", "after", "action"]:
        return "action_after_final"
    return "order"


def _block_number(order, blocks, detail):
    target = {
        "actor": "action", "quantity": "action", "location": "action",
        "action_before_entry": "action", "action_after_final": "action",
        "closing_cue": "after", "wrong_scene": "action",
    }.get(detail)
    if target:
        hits = [i for i, block in enumerate(blocks, 1) if block.kind == "action"
                for kind, _, _ in performances(order, block.text) if kind == target]
        if len(hits) == 1:
            return hits[0]
    return None


@dataclass(frozen=True)
class SequenceDecision:
    verdict: Literal["PASS", "FAIL", "UNCERTAIN"]
    reason: str
    scene: int
    requirement: str
    evidence: str
    field: str
    block_number: int | None = None
    message: str = ""
    code: str = ""
    detail: str = ""


class SequenceViolation(ValueError):
    """Keep repair diagnostics stable while exposing the semantic outcome."""

    def __init__(self, decision):
        super().__init__(decision.message)
        self.decision = decision
        self.verdict = decision.verdict
        self.code = decision.code
        self.requirement = decision.requirement
        self.detail = decision.detail
        self.block_number = decision.block_number


def _problem(decision, diagnose):
    if not decision or decision.verdict == "PASS":
        return None
    if diagnose and decision.field != "location":
        raise SequenceViolation(decision)
    return decision.message


SOUND = re.compile(r"\btiếng (?:kêu )?tách\b", re.I)


def _indirect_action(order, text, performs, cast):
    """Require the correct action window, subject and object even for weak signals."""
    track = normalized(unquoted(text))
    count, noun = NOUN.match(normalized(order.object)).groups()
    if re.search(r"\b(?:không(?! gian\b)|chưa|chẳng|đừng|ký ức|giấc mơ|hồi tưởng|tưởng tượng)\b", track):
        return None
    pattern = event_pattern(order)
    for match in pattern.finditer(track):
        if not match["action"]:
            continue
        prefix = re.split(r"[.!?;]", track[:match.start()])[-1]
        intent = re.search(r"\b(?:để|định|chuẩn bị|toan) $", prefix)
        if not intent or NON_EVENT.search(prefix[:intent.start()]) or not performs(prefix):
            return None
        if count and _wrong_quantity(order, match, track[:match.start()], performs, cast):
            return None
        return "intention", intent[0] + match[0]

    if normalized(order.verb) not in {"bấm", "dập"}:
        return None
    for sound in SOUND.finditer(track):
        before = track[:sound.start()]
        clauses = [s for s in re.split(r"[.!?;]", before) if s.strip()]
        context = ". ".join(clauses[-2:])
        obj = re.search(rf"\b({QUANTITY}) (?:{CLASSIFIER} )?{re.escape(noun)}\b", context)
        if (obj and performs(context[:obj.start()]) and performs(context)
                and (not count or _number(obj[1]) == _number(count))
                and not NON_EVENT.search(context) and not TIME_SHIFT.search(context)):
            return "indirect_action", sound[0]


def _weak_screen_cue(order, following):
    if not re.search(rf"\bkhi {SCREEN} sáng lên$", normalized(order.after)):
        return None
    following = ". ".join(re.split(r"(?:[.!?;]\s*)+", following, maxsplit=2)[:2])
    if TIME_SHIFT.search(following) or NON_EVENT.search(AMBIGUOUS.sub("", following)):
        return None
    if re.search(rf"\b{SCREEN}\b.{{0,30}}\b(?:vẫn|tối|đã sáng|từ trước)\b", following):
        return None
    if AMBIGUOUS.search(following) and (light := SCREEN_EVENT.search(following)):
        return light
    return re.search(r"\b(?:ánh|luồng) (?:sáng )?(?:từ )?máy chiếu\b", following)


def assess_sequence(order, scene, text, cast, transition="", *, first_place="", blocks=()):
    """None means there is no applicable rule. Never promote missing context to a pass."""
    if order is None:
        return None

    def decision(code="", message="", detail=None, *, uncertain=None, evidence=None, reason=None):
        detail = detail or code
        verdict = "UNCERTAIN" if uncertain else "FAIL" if code else "PASS"
        number = _block_number(order, blocks, reason or detail) if blocks else None
        if evidence:
            hit = re.search(re.escape(evidence), text, re.I)
            if not hit and uncertain == "indirect_action":
                hit = re.search(r'(?<=tiếng )[“"«]tách[”"»]', text, re.I)
            evidence = hit[0] if hit else None
        if evidence and blocks:
            hits = [i for i, b in enumerate(blocks, 1) if b.kind == "action" and evidence in b.text]
            number = hits[0] if len(hits) == 1 else None
        field = "blocks" if blocks else "action"
        if code == "wrong_scene" and link:
            field, evidence, number = "transition", transition, None
        excerpt = evidence or (blocks[number - 1].text if number else text)
        return SequenceDecision(verdict, reason or uncertain or detail or "satisfied", scene, order.source, excerpt,
                                field, number, message, code, detail)

    # Dialogue separates local references. Its words are never evidence.
    action_track = text
    if blocks and any(b.kind != "action" for b in blocks):
        action_track = ". ".join(b.text if b.kind == "action" else "⟂" for b in blocks)
    action_track = re.sub(r'(?<=tiếng )[“"«]tách[”"»]', "tách", action_track, flags=re.I)
    events = list(performances(order, action_track))
    link = [m for kind, _, m in performances(order, transition) if kind == "action"]
    if not events and not link and classify(unquoted(text)) == "en":
        return  # Translation is checked by the language and continuity contracts.
    if scene != order.scene:
        if link or any(kind == "action" for kind, _, _ in events):
            return decision("wrong_scene", f"Cảnh {scene}. Dành hành động {order.verb} {order.object} cho cảnh {order.scene}.")
        return decision()
    performs = actor_matcher(order.actor, cast, NOUN.match(normalized(order.object))[2])
    observed = []
    track = normalized(unquoted(action_track))
    preceding = following = ""
    entry_start = after_start = cursor = 0
    for kind, prefix, match in events:
        # Equal sentences can occur on opposite sides of an action or a cut.
        start = track.index(match.string, max(0, cursor - match.start())) + match.start()
        cursor = start + len(match[0])
        if kind == "action":
            if not performs(prefix):
                return decision("actor", f"Cảnh {scene}. Giữ đúng người thực hiện là {order.actor}.")
            following = track[start + len(match[0]):]
            if first_place and re.match(rf" (?:ngay )?(?:ở|tại|trong) {re.escape(first_place)}\b", following):
                return decision("location", f"Cảnh {scene}. Hành động này cần diễn ra sau khi rời địa điểm của cảnh đầu.")
            if _wrong_quantity(order, match, track[:start], performs, cast):
                return decision("quantity", f"Cảnh {scene}. Giữ đúng số lượng trong hành động {order.verb} {order.object}.")
        if performs(prefix):
            if kind == "entry" and "entry" not in observed:
                entry_start = start - len(prefix.lstrip())
            if kind == "after" and "after" not in observed:
                after_start = start
                preceding = re.split(r"[.!?;]", track[:start])[-1]
                following = track[start + len(match[0]):]
            observed.append(kind)
    if observed.count("action") > 1 or (link and REPEAT.search(normalized(transition))):
        return decision("repeated_action", f"Cảnh {scene}. Không thực hiện lại hành động {order.verb} {order.object}.")
    if ("action" not in observed or "entry" not in observed or "after" not in observed
            or not observed.index("entry") < observed.index("action") < observed.index("after")):
        detail = _order_detail(observed)
        reason = uncertain = evidence = None
        if detail == "missing_action" and (hint := _indirect_action(
                order, track[entry_start:after_start], performs, cast)):
            if _missing_cue(order, following, preceding, cast) and not _weak_screen_cue(order, following):
                reason = "closing_cue"
            else:
                uncertain, evidence = hint
        return decision("order", f"Cảnh {scene}. Giữ đúng thứ tự hành động của tác giả. {order.source}.",
                        detail, uncertain=uncertain, evidence=evidence, reason=reason)
    if _missing_cue(order, following, preceding, cast):
        hint = _weak_screen_cue(order, following)
        return decision("closing_cue", f"Cảnh {scene}. Giữ mốc cuối tác giả đã chốt. {order.after}.",
                        uncertain="indirect_light" if hint else None, evidence=hint[0] if hint else None)
    return decision()


def sequence_problem(order, scene, text, cast, transition="", *, first_place="", diagnose=False, blocks=()):
    return _problem(assess_sequence(order, scene, text, cast, transition,
                                    first_place=first_place, blocks=blocks), diagnose)


def assess_outline(requirements, sources, scenes, *, target=None, transitions=None, blocks=()):
    passages = (requirements or {}).get("2")
    if not passages or any(not isinstance(p, str) for p in passages):
        return None
    order = author_order(requirements)
    if not order:
        return
    cast = cast_names(scenes)
    places = {1 if name.startswith("đầu") else 2: place.strip()
              for source in sources for name, place in PLACE.findall(unquoted(normalized(source)))}
    result = None
    for number, scene in enumerate(scenes, 1):
        if target is not None and target != number:
            continue
        if len(places) == 2 and number in places:
            location = normalized(scene.location)
            if places[number] not in location and re.search(rf"\b{re.escape(places[3 - number])}\b", location):
                message = f"Cảnh {number}. Hãy giữ địa điểm tác giả chọn là {places[number]}."
                return SequenceDecision("FAIL", "location", number, places[number], scene.location, "location",
                                        message=message, code="location", detail="location")
        transition = (transitions or {}).get(scene.id, "")
        # A second scene's sequence cannot forbid an independently authored first occurrence.
        if number != order.scene and not any(k == "action" for k, _, _ in performances(order, transition)) and any(
            kind == "action" for line in requirements.get(str(number), ())
            for kind, _, _ in performances(order, line)
        ):
            continue
        decision = assess_sequence(order, number, scene.action, cast, transition,
                                   first_place=places.get(1), blocks=blocks)
        if number == order.scene and decision is None:
            return None
        if decision and decision.verdict == "FAIL":
            return decision
        if decision and (not result or result.verdict == "PASS"):
            result = decision
    return result


def outline_sequence_problem(requirements, sources, scenes, *, target=None, transitions=None, diagnose=False,
                             blocks=(), decisions=None, resolved=None):
    result = assess_outline(requirements, sources, scenes, target=target, transitions=transitions, blocks=blocks)
    if result and decisions is not None:
        decisions.append(result)
    if result and resolved and resolved(result):
        return None
    return _problem(result, diagnose)
