"""Bind a review to one current requirement and one current field, never to an AI synopsis."""
import re

from app.application.author_evidence import PRONOUN, passages, visible_action
from app.application.review_opposition import normalized
from app.application.intent_events import transfer_key
from app.application.scene_dialogue import FAMILY
from app.application.scene_evidence import SLIDER, shared_pull
from app.application.scene_observations import INTENT, REPORT, collect
from app.application.scene_sequence import SequenceDecision
from app.application.screenplay_composition import cast_names, sentences


def _assignments(requirements, cast):
    # Larger chains, final lines and cuts have dedicated checks. Only claim a
    # literal, numbered, self-contained action here. A heading is not an actor.
    for number, lines in requirements.items():
        for line in lines:
            for row in passages("brief", line):
                if row.scene != int(number) or row.uncertain or row.quotes or row.polarity != "affirmative":
                    continue
                actor, verb, prop, recipient = row.actor, row.verb, row.prop, row.recipient
                if not actor:
                    # The simple action reader accepts a single name token. Only
                    # extend it for a complete name at the start of this clause.
                    text = normalized(row.text)
                    actor = max((n for n in cast if " " in n and text.startswith(n + " ")), key=len, default="")
                    if not actor:
                        continue
                    part = visible_action(actor.split()[-1] + text[len(actor):])
                    verb, prop, recipient = part.get("verb"), part.get("prop"), part.get("recipient")
                if not prop or (actor not in cast and (not row.text[0].isupper() or len(prop.split()) > 3)):
                    continue
                # Relationship terms are resolved by the dialogue and listening checks.
                if recipient and (verb not in {"đưa", "trao"} or recipient in FAMILY or recipient in PRONOUN
                                  or recipient not in cast and len(recipient.split()) > 1):
                    continue
                names = tuple(dict.fromkeys((*cast, actor)))
                events = list(collect(row.text, row.scene, names, "brief", None))
                if len(events) != 1:
                    continue
                expected = events[0]
                if (expected.actors == (actor,) and expected.verb == verb
                        and expected.mode == "performed" and expected.item
                        and len((prop if recipient else expected.item).split()) <= 3 and not expected.destination):
                    yield row.scene, expected


def _verdict(number, expected, seen, other):
    def result(verdict, reason, observed=None):
        src = observed.source if observed else None
        block = src.blocks[0] if src and src.blocks else None
        action = expected.source.text
        prompt = "Chưa rõ người thực hiện" if verdict == "UNCERTAIN" else (
            "Giữ việc này ở cảnh được giao" if other else "Giữ đúng người, vật và hành động")
        return SequenceDecision(verdict, reason, number, action, src.text if src else "",
                                "blocks" if block else "action", block,
                                f"Cảnh {number}. {prompt} theo nguồn ‘{action}’." if verdict != "PASS" else "",
                                "order", reason)

    relevant = [a for a in seen if a.change == expected.change
                and (a.verb == expected.verb or a.change in {"opened", "placed", "held"})]
    exact = [a for a in relevant if a.item == expected.item or (
        a.item.startswith(expected.item + " ") and a.item[len(expected.item)+1:] in
        {"từ từ", "thật nhẹ", "khẽ khàng", "nhẹ nhàng", "chậm rãi"})]
    if transfer := transfer_key(expected):
        relevant = [a for a in seen if transfer_key(a)]
        exact = [a for a in relevant if transfer_key(a) == transfer]
    # A hold can continue across cuts without another visible pickup.
    if expected.change == "held" and (other or not relevant):
        return
    for a in exact:
        if other:
            if a.after and a.actors == expected.actors:
                return result("FAIL", "wrong_scene", a)
        elif a.after or (a.mode == "ongoing" and a.actors and expected.change == "held"):
            return result("PASS", "performed", a) if a.actors == expected.actors else result("FAIL", "actor", a)
        elif a.mode in ("performed", "uncertain") and not a.actors:
            return result("UNCERTAIN", "actor", a)
    if not other:
        return result("FAIL", "missing_action", next(iter(exact or relevant), None))


def assigned_decisions(requirements, scenes, *, target=None, blocks=(), cuts=None):
    from app.application.outline_cuts import scene_action_cuts
    cast = tuple(map(normalized, cast_names([s for s in scenes if getattr(s, "characters", "")], joined=True)))
    assigned = tuple(_assignments(requirements, cast))
    if not assigned and not cuts:
        return
    for number, scene in enumerate(scenes, 1):
        if target is not None and number != target:
            continue
        if blocks:
            seen = [a for i, b in enumerate(blocks, 1) if b.kind == "action"
                    for a in collect(b.text, number, cast, "action", i)]
        else:
            seen = list(collect(scene.action, number, cast, "action", None))
        stops = scene_action_cuts(cuts or {}, number, len(scenes))
        for stop in stops:
            terminal = list(collect(stop, number, cast, "brief", None))
            if len(terminal) != 1 or terminal[0].change not in {"opened", "closed"}:
                continue
            end = terminal[0]
            uses = [a for a in seen if a.after == end.change and a.item == end.item and a.actors == end.actors]
            if len(uses) > 1:
                src = uses[0].source
                block = src.blocks[0] if src.blocks else None
                yield SequenceDecision("FAIL", "repeated_action", number, stop, src.text,
                                       "blocks" if block else "action", block,
                                       f"Cảnh {number}. Mốc ‘{stop}’ đã diễn ra sớm. Chỉ giữ ở cuối cảnh.",
                                       "order", "repeated_action")
        for owner, expected in assigned:
            if owner != number and any(n == number and (other.actors, other.change, other.item) ==
                                       (expected.actors, expected.change, expected.item) for n, other in assigned):
                continue  # The author may repeat the action deliberately.
            if decision := _verdict(number, expected, seen, owner != number):
                # A physical lead into the author's audible cut may imply the action.
                # Leave this to the cut review, without asserting a literal PASS.
                if decision.reason == "missing_action" and not decision.evidence and len(stops) == 1:
                    cue = normalized(stops[0])
                    lines = list(passages("action", scene.action, scene=number))
                    if (cue.startswith(("tiếng ", "nốt ", "âm thanh ")) and len(lines) >= 2
                            and lines[-1].key.rstrip(".!? ") == cue and lines[-2].polarity == "affirmative"
                            and "tay" in lines[-2].key.split() and not lines[-2].uncertain
                            and not (INTENT | REPORT | {"chờ", "nhìn", "thấy", "để"}).intersection(lines[-2].key.split())
                            and not lines[-2].quotes and lines[-2].key.startswith(expected.actors[0] + " ")
                            and lines[-2].key.rstrip(".!? ").endswith(" " + expected.item)):
                        continue
                yield decision


def _joint_trial(author, rule, claim, actors, action, quote):
    """A parent's participation need not be exclusive. Check both beats in the action."""
    if not author or len(actors) != 2 or not re.fullmatch(
            r"cảnh (?:hai|2) (?:là )?(?:ba|bố|cha) giúp gỡ rồi kéo thử\.?", rule):
        return False
    trial = shared_pull(author[0], {"2": [rule]})
    if not trial or not re.match(r"hai (?:cha|ba|bố) con ", normalized(trial)):
        return False
    claim = normalized(claim)
    if not (re.search(r"\b(?:himself|alone|một mình|tự (?:tay )?kéo)\b", claim)
            and re.search(r"\b(?:together|jointly|cùng)\b", claim)):
        return False
    source = normalized(" ".join(author))
    if re.search(r"\b(?:(?:chỉ|riêng) (?:\w+ ){1,5}kéo|một mình|tự kéo|không (?:cùng |được )?kéo)\b", source):
        return False
    pair = "|".join(r" (?:cùng|và) ".join(map(re.escape, order)) for order in (actors, actors[::-1]))
    if not re.fullmatch(rf"(?:{pair}) kéo {SLIDER} qua (?:chỗ|đoạn) (?:mắc|kẹt)", quote):
        return False
    beats = [normalized(line).rstrip(".!? ") for line in sentences(action)]
    if quote not in beats:  # A transition cannot supply the trial.
        return False
    for child, father in (actors, actors[::-1]):
        child, father = re.escape(child), re.escape(father)
        parent = r"(?:cha|bố|ba)"
        relation = rf"{father} là {parent} (?:của )?{child}|{parent} của {child} là {father}"
        if re.search(rf"\b(?:{relation})\b", source):
            prep = rf"{father} (?:dùng ngón tay )?gỡ (?:mép )?vải (?:ra )?khỏi (?:răng )?khóa"
            return any(re.fullmatch(prep, beat) for beat in beats[:beats.index(quote)])
    return False


def review_claim(review, scenes, locks, links, decisions, *, author=()):
    # Keep grounded_problem's historical replay contract distinct from the
    # decision to request a repair. Literal grounding alone proves no contradiction.
    problem = review.grounded_problem(scenes, locks, links)
    if not problem:
        return None, "unbound" if review.problem.strip() else "empty"
    scene = scenes[review.scene-1]
    requirement = normalized(review.requirement.strip().strip("\"'“”‘’«»"))
    quote = normalized(review.evidence.strip().strip("\"'“”‘’«»")).rstrip(".!? ")
    fields = [scene.action, links.get(scene.id, "")]
    matches = [s for text in fields for s in sentences(text) if normalized(s).rstrip(".!? ") == quote]
    if len(matches) != 1:
        return None, "ambiguous_field"
    duties = [p.key for p in passages("brief", requirement)]
    if any(d.scene == review.scene and d.verdict == "PASS" and normalized(d.requirement)
           in (requirement, *duties) and (len(duties) == 1 or normalized(d.evidence).rstrip(".!? ") == quote)
           for d in decisions):
        return None, "verified_action"
    actors = tuple(map(normalized, cast_names([scene], joined=True)))
    if review.scene == len(scenes) == 2 and _joint_trial(
            author, requirement, review.problem, actors, scene.action, quote):
        return None, "verified_action"
    found = tuple(collect(matches[0], review.scene, actors, "action", None))
    if found and all(a.mode in {"purpose", "reported", "intention", "negative", "state"} for a in found):
        return None, "not_performed"
    return problem, "grounded"
