"""Bounded comparisons of visible events. Keep both extracts private to the check."""
import re
from collections import Counter, defaultdict
from typing import NamedTuple

from app.application.author_evidence import (
    ACTION_NAME as NAME,
    PRONOUN,
    Passage,
    passages,
    polarity,
    visible_action, transfer_parts,
)
from app.application.bilingual_continuity import PROPS, VERBS, person
from app.application.generated_language import QUOTES
from app.application.review_opposition import normalized

MOVES = {
    **VERBS, "khui": "open", "trao": "give", "đưa": "give", "hands": "give", "hand": "give", "gives": "give",
    "mời": "invite", "invites": "invite", "nhảy": "jump", "jumps": "jump",
}
OBJECTS = {**PROPS, "đài": "radio", "đồng hồ": "clock", "máy": "machine", "máy hát": "record player"}
ARTICLE = r"(?:(?:the|a|an|cái|chiếc|tờ|tấm|lá|cuốn|quyển|một) )?"
NEG = r"(?:does not|do not|must not|doesn't|never|không được|không|chưa|đừng|cấm)"
SWITCH = re.compile(rf"(?:(?P<who>{NAME}) )?(?:(?:{NEG}) )?(?:bật|turns? on|switch(?:es)? on|starts?) (.+)")
DEVICE = re.compile(
    rf"{ARTICLE}(?P<what>[\w ]{{1,36}}?) (?:(?:{NEG}) )?"
    r"(?:chạy|kêu|sáng|phát nhạc|plays?|ticks?|runs?|starts? (?:ticking|playing|running))(?: lại| again)?"
)
ACTOR = re.compile(rf"({NAME}) (.+)")
OPEN = re.compile(
    r"(?:(?:is|remains|still|has|vẫn|còn) )*(?:undecided|unsure|not decided|hasn't decided|"
    r"chưa (?:quyết định|biết|chọn)|phân vân|do dự)(?:$| .*\b(?:leave|go|stay|đi|ở)\b.*$)"
)
CHOICE = re.compile(
    r"(?:(?:finally |đã )?(?:chooses? to|decides? to|has decided to|quyết định|chọn) )?"
    r"(go|leaves?|stays?|đi|ra đi|ở lại)"
)


class Action(NamedTuple):
    actor: str
    verb: str
    prop: str = ""
    peer: str = ""
    state: str = "yes"


class Conflict(NamedTuple):
    source: Passage
    target: Passage
    reason: str


class Assessment(NamedTuple):
    conflict: Conflict | None
    uncertain: bool


def _object(words):
    name = re.sub(r" (?:on(?:to)? the table|lên bàn|trên bàn)$", "", words)
    name = re.sub(r" (?:slowly|gently|quietly|từ từ|nhẹ nhàng)$", "", name)
    name = re.sub("^" + ARTICLE, "", name)
    return OBJECTS.get(name, name)


def transfer_key(observed):
    if observed.verb in {"đưa", "trao"}:
        item, recipient = transfer_parts(observed.item.partition(" để ")[0])
        if item and recipient:
            return _object(item), recipient


def _actor(name):
    return person(name.removeprefix("the "))


def _action(words):
    state = "no" if polarity(words) in ("not_yet", "forbidden") else "yes"
    jump = re.fullmatch(rf"({NAME}) (?:has not|hasn't) jumped(?: yet)?", words)
    if jump and jump[1] not in PRONOUN:
        return Action(_actor(jump[1]), "jump", state="no"), 1
    if words in ("no jumping", "không nhảy", "cấm nhảy", "do not jump"):
        return Action("", "jump", state="no"), 1
    if device := DEVICE.fullmatch(words):
        prop = _object(device["what"])
        if prop in OBJECTS.values():
            return Action("", "activate", prop, state=state), 1
    if switch := SWITCH.fullmatch(words):
        actor, prop = switch["who"] or "", _object(switch[2])
        if re.fullmatch(NEG, actor):
            actor = ""
        if actor not in PRONOUN and prop in OBJECTS.values() and (actor or state == "no"):
            return Action(_actor(actor), "activate", prop, state=state), 1
    if (subject := ACTOR.fullmatch(words)) and subject[1] not in PRONOUN:
        if OPEN.fullmatch(subject[2]):
            return Action(_actor(subject[1]), "decide", state="open"), 1
        if choice := CHOICE.fullmatch(subject[2]):
            side = "stay" if choice[1] in ("stay", "stays", "ở lại") else "go"
            return Action(_actor(subject[1]), "decide", state=side), 1
    words = re.sub(r"\b(hands?) over ", r"\1 ", words).replace(" back to ", " to ")
    if data := visible_action(words):
        verb = MOVES.get(data["verb"], data["verb"])
        recipient = re.split(r" (?:đang|đã|vừa|who|while)\b", data["recipient"] or "", maxsplit=1)[0]
        peer = _actor(recipient)
        prop = "" if verb == "jump" else _object(data["prop"] or "")
        if verb in ("give", "invite") and not peer:
            return None
        if verb == "jump" or verb == "invite" or (prop and prop not in PRONOUN):
            return Action(_actor(data["actor"]), verb, prop, peer, state), data["count"] or 1
    return None


CUT = re.compile(r"^(?:cắt|kết(?: thúc)?|dừng|cut|end|stop)(?: ngay| right)? (trước khi|before|khi|when|while) ")


def _events(rows, *, source=False):
    moves, unsure = [], False
    for row in rows:
        if row.uncertain:
            unsure = True
            continue
        words = normalized(QUOTES.sub(" … ", row.text)).rstrip(".!;")
        before_cut = False
        if source:
            if cut := CUT.match(words):
                words = words[cut.end():]
                before_cut = cut[1] in {"before", "trước khi"}
            # Future clauses in a generated description do not show an enacted event.
            parts = re.split(r" (before|trước khi|after|sau khi) ", words)
            if len(parts) == 3:
                first, link, last = parts
                words = first + ", " + last if link in ("before", "trước khi") else last + ", " + first
        actor = ""
        for clause in re.split(r",|\s+(?:rồi|sau đó|then|and then|and|và)\s+", words):
            clause = re.sub(r"^(?:then|rồi|sau đó) ", "", clause.strip())
            if not clause:
                continue
            if actor and clause.startswith(("mở ", "khui ", "đóng ")):
                clause = actor + " " + clause
            actor = ""
            if result := _action(clause):
                move, count = result
                if before_cut and move.state == "yes":
                    move = move._replace(state="no")
                if move.verb in {"open", "close"} and move.state == "yes":
                    actor = move.actor
                for _ in range(count):
                    moves.append((move, row))
            elif clause:
                unsure = True
    return moves, unsure


def _contradiction(rule, move):
    if rule.verb != move.verb:
        return None
    same = rule.actor == move.actor or (not rule.actor and rule.state == "no")
    same |= any(a in (f"bà {b}", f"ông {b}") for a, b in ((rule.actor, move.actor), (move.actor, rule.actor)))
    if (rule.prop == move.prop and rule.peer == move.peer and same
            and rule.state != move.state and move.state != "open"):
        return "decision" if rule.verb == "decide" else "polarity"
    if rule.state == move.state == "yes":
        if rule.verb == "invite" and (rule.actor, rule.peer) == (move.peer, move.actor):
            return "roles"
        # A description outside the name grammar cannot prove a different recipient.
        different_peer = rule.peer != move.peer and all(re.fullmatch(NAME, p) for p in (rule.peer, move.peer))
        if {p.partition(" ")[0] for p in (rule.peer, move.peer)} in ({"mother", "bà"}, {"father", "ông"}):
            different_peer = False
        if (rule.prop and rule.prop == move.prop and rule.verb in {"give", "put", "open", "close", "take"}
                and (not same or different_peer)):
            return "roles"
        if (rule.verb == "give" and same and rule.peer == move.peer and rule.prop != move.prop
                and {rule.prop, move.prop} <= set(OBJECTS.values())):
            return "prop"
    return None


def evaluate(sources, targets, *, changed=None):
    """One target timeline per call. Never add a synopsis to its dramatization."""
    expected, unclear_source = _events(sources, source=True)
    actual, unclear_target = _events(targets)

    def touched(row):
        return changed is None or row.source_ref in changed

    unknown = unclear_source or unclear_target or not expected or not actual
    unknown |= bool({m for m, _ in expected} - {m for m, _ in actual})
    for index, (move, row) in enumerate(actual):
        if not touched(row):
            continue
        local = [(rule, src) for rule, src in expected if src.scene in (None, row.scene)]
        matching = [src for rule, src in local if rule == move]
        if not matching:
            unknown = True
        for rule, src in local:
            if (not matching and src.scene and rule.verb == move.verb in {"open", "close"}
                    and rule.actor == move.actor and rule.state == move.state == "yes"
                    and {rule.prop, move.prop} <= set(OBJECTS.values())
                    and not any(m == rule and r.scene == src.scene for m, r in actual)):
                return Assessment(Conflict(src, row, "prop"), False)
            if (not matching and {rule.verb, move.verb} == {"open", "close"}
                    and rule.state == move.state == "yes" and rule.actor == move.actor
                    and rule.prop == move.prop and rule.prop in OBJECTS.values()
                    and not any(m == rule and src.scene in (None, r.scene) for m, r in actual)):
                return Assessment(Conflict(src, row, "opposite"), False)
            reason = _contradiction(rule, move)
            if (reason == "polarity" and rule.state == "yes" and row.polarity == "not_yet"
                    and any(m == rule and r.scene == row.scene for m, r in actual[index + 1:])):
                continue
            if reason and (not matching or reason in ("polarity", "decision")):
                return Assessment(Conflict(src, row, reason), False)
        if not matching and row.scene and move.state == "yes":
            misplaced = next((src for rule, src in expected if rule == move and src.scene), None)
            if misplaced:
                return Assessment(Conflict(misplaced, row, "scope"), False)

    # Repeated mentions in a logline, an answer and a section are separate accounts.
    grouped = defaultdict(list)
    for move, src in expected:
        if move.state == "yes":
            group = src.source_ref
            if group.startswith("m2:") and group.endswith(":action"):
                group = "outline"
            elif group.startswith("block:") and group.endswith(":text"):
                group = "script"
            grouped[group].append((move, src))
    for group in grouped.values():
        for move, src in group:
            if move.verb not in {"give", "invite", "put", "take", "jump"}:
                continue
            uses = [row for found, row in actual if found == move and src.scene in (None, row.scene)]
            if not any(touched(row) for row in uses):
                continue
            allowed = max(sum(m == move and s.scene in (None, src.scene) for m, s in account)
                          for account in grouped.values())
            if len(uses) > allowed:
                return Assessment(Conflict(src, next(r for r in reversed(uses) if touched(r)), "repeat"), False)
        # Compare only events uniquely ordered by the same author account.
        counts = Counter(m for m, _ in group)
        order = {m: (i, s) for i, (m, s) in enumerate(group) if counts[m] == 1}
        previous = None
        for move, row in actual:
            if move not in order:
                continue
            index, src = order[move]
            if src.scene not in (None, row.scene):
                continue
            if previous and index < previous[0] and (touched(row) or touched(previous[1])):
                return Assessment(Conflict(src, row, "order"), False)
            previous = index, row
    return Assessment(None, unknown)


def screenplay_evidence(script, position, scene):
    for index, saved in enumerate(script.scenes):
        current = scene if index == position else saved
        for block in current.blocks:
            if block.kind == "action":
                yield from passages(block.id, block.text, scene=index + 1, blocks=(block.id,))
