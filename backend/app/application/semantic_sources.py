"""Bind checklist evidence to performed actions, end points and persistent states."""
import re

from app.application import semantic_brief
from app.application.ai_provider import MalformedProviderResponseError
from app.application.author_sequence import NON_EVENT, unquoted
from app.application.prop_location import LOCK, Location
from app.application.review_opposition import FINAL_QUOTE, normalized
from app.application.scene_observations import PRONOUN
from app.application.screenplay_composition import sentences

HEADING = re.compile(r"^cảnh (?:\d+|một|hai|ba|bốn|năm|sáu|cuối)[.,:]? (?:là )?")
STOP = re.compile(r"^(?:dừng|cắt|kết thúc) (?:ngay )?(?:khi|lúc|sau) ")


def index_sources(scenes, links):
    return {f"{i}{field[0]}{j}": (i, field, line)
            for i, scene in enumerate(scenes, 1)
            for field, text in (("action", scene.action), ("transition", links.get(getattr(scene, "id", None), "")))
            for j, line in enumerate(sentences(text), 1)}


def conditions(text, *, final=False):
    """Retain the original requirement for repair and local decision matching."""
    context, checks = [], []
    closing = FINAL_QUOTE.search(text)
    if closing:
        before = text[:closing.start()]
        prefix = re.split(r"(?<=[.!?])\s+", before)
        cue = prefix.pop()
        if final:
            context, prefix = semantic_brief.split_background(prefix)
        if prior := re.match(r"^sau khi ([^,]+),\s*", cue, re.IGNORECASE):
            prefix.append(prior[1] + ".")
            cue = cue[prior.end():]
        checks.append(("closing", cue + closing[0]))
        text = " ".join(line if line.endswith((".", "!", "?")) else line + "." for line in prefix)
        tail = re.sub(r"^(?: này| hỏi| thoại| cuối)*[.,;]?\s*", "", closing.string[closing.end():])
        for line in sentences(normalized(tail)):
            if semantic_brief.CONTEXT.match(line):
                context.append(line)
                continue
            for clause in re.split(r"[,.;]|\bvà\b", line):
                part = clause.strip()
                if part:
                    checks.append(("state" if LOCK.fullmatch(part) else "after", part))
    for line in sentences(text):
        line = normalized(line).rstrip(".!")
        if semantic_brief.CONTEXT.match(line):
            context.append(line)
            continue
        beat = HEADING.sub("", line)
        if LOCK.fullmatch(beat):
            checks.append(("state", beat))
        elif STOP.match(beat):
            end, _, reason = STOP.sub("", beat).partition(" vì ")
            if reason:
                checks.append(("cause", reason))
            checks.append(("stop", end.replace(" chịu ", " ")))
        elif beat and not HEADING.fullmatch(line + " "):
            checks.extend(("action", part) for part in re.split(r"\s+rồi\s+", beat))
    if closing and final:
        checks = [("prior" if kind == "action" else kind, value) for kind, value in checks]
    return context, checks


def bind_source(item, sources, checks):
    """Resolve on the validated copy. Never broaden the evidence for an edit."""
    if item.verdict == "UNCERTAIN" and not item.quote and not item.source_id:
        return item
    lines = {k: text for k, (scene, field, text) in sources.items()
             if (scene, field) == (item.scene, item.field)}
    closing = item.verdict == "PASS" and any(kind == "closing" for kind, _ in checks)

    def matches(line):
        if line == item.quote:
            return True
        if not closing or not line.removesuffix(".").endswith(('”', '"')):
            return False
        return line.removesuffix(".") == item.quote.removesuffix(".")

    # Legacy responses have no ID. Never guess between repeated occurrences.
    keys = [k for k, line in lines.items() if (not item.source_id or item.source_id == k) and matches(line)]
    if len(keys) != 1 or (item.reason == "missing" and (
            item.field != "action" or keys[0] != next(reversed(lines)))):
        raise MalformedProviderResponseError("Unbound outline review")
    key, = keys
    return item.model_copy(update={"source_id": key, "quote": lines[key]})


def citations(item, sources, checks):
    extras = item.extra_ids
    ids = {item.source_id} if item.source_id else set()
    spanning = any(kind in {"state", "prior"} for kind, _ in checks)
    if (len(set(extras)) != len(extras) or ids.intersection(extras)
            or any(k not in sources or sources[k][0] > item.scene
                   or (sources[k][0] != item.scene and not spanning) for k in extras)):
        raise MalformedProviderResponseError("Invalid checklist source IDs")
    return ids.union(extras)


def canonical(text):
    value = normalized(unquoted(text)).strip(" .!")
    return re.sub(r"\b(?:khui|bật nắp)\b", "mở", value).replace(" còn mắc", " mắc").replace(" vẫn mắc", " mắc")


def beats(lines):
    for key, text in lines:
        line = canonical(text)
        if NON_EVENT.search(line) or "?" in text or "nhưng không thành" in line:
            continue
        actor = ""
        for raw in re.split(r"\s+rồi\s+", unquoted(text), flags=re.IGNORECASE):
            part = canonical(raw)
            if not part:
                break
            subject = part.split()[0]
            if not actor or raw.strip()[0].isupper() or subject in PRONOUN:
                actor = subject
            else:
                part = actor + " " + part
            yield key, part


def closing_supported(cue, last, family=None):
    # Keep punctuation and case inside the quote, separate from the speaker cue.
    lock = FINAL_QUOTE.search(cue)
    found = re.fullmatch(r'([^“"]+)[“"]([^”"]+)[”"][.!]?', last)
    if not found or not lock or lock[1] != found[2]:
        return False
    lead = normalized(found[1]).strip(" :")
    before = normalized(cue[:lock.start()])
    speaker = re.search(r"\bdo (.+?) (?:nói|hỏi)\b", before)
    if not speaker:
        speaker = re.search(r"(?:^|, )([\w -]+?) (?:nói|hỏi)\b", before)
    if NON_EVENT.search(re.sub(r"\b(?:nói|hỏi)\b", "", lead)):
        return False
    if not re.fullmatch(r"[^,:]+ (?:hỏi|nói)(?: [\w -]+)?", lead) and not found[1].rstrip().endswith(":"):
        return False
    if speaker and family and family.speaks(speaker[1], lead):
        return True
    return not speaker or lead == speaker[1] or lead.startswith((speaker[1] + " hỏi", speaker[1] + " nói"))


def conflicting(item, checks, sources):
    """Do not start a repair from an unrelated sentence or an ambiguous sequence."""
    if len(checks) != 1 or item.extra_ids or checks[0][0] != "action":
        return False
    expected = canonical(checks[0][1])
    who, _, act = expected.partition(" ")
    if not act:
        return False
    lines = [(k, text) for k, (n, field, text) in sources.items() if n == item.scene and field == "action"]
    if any(expected == actual for _, actual in beats(lines)):
        return False
    if item.reason == "missing":
        return all(act not in normalized(line) for _, line in lines)
    actual = canonical(item.quote)
    if NON_EVENT.search(actual) or "?" in item.quote or not actual:
        return False
    other, _, change = actual.partition(" ")
    if other != who:
        return change == act
    verb, _, target = act.partition(" ")
    other_verb, _, other_target = change.partition(" ")
    opposite = {"ngồi": "đứng", "đứng": "ngồi", "mở": "đóng", "đóng": "mở"}
    if other_verb == verb:
        return bool(target and other_target and not change.startswith(act) and not act.startswith(change))
    return other_verb == opposite.get(verb) and (
        target == other_target or {change, act} == {"ngồi xuống", "đứng lên"})


def confirms_cause(actual, expected):
    if actual == expected:
        return True
    detail = actual.removeprefix(expected + " vào ")
    return detail != actual and bool(re.fullmatch(r"\w+(?: \w+){0,4}", detail)) and not re.search(
        r"\b(?:nhưng|rồi|và|đã|lại|sau|thì)\b", detail)


def proven(item, checks, selected, sources, resolved, family=None, background=()):
    """Only cited lines prove a condition. Any line may disprove continuity."""
    actions = [(k, text) for k, (n, field, text) in sources.items()
               if n == item.scene and field == "action"]
    if not checks or not actions or item.field != "action":
        return False
    # Restrict the joint reading to two distinct local actions in narrative order.
    if family and len(selected) == 2 and family.coordinated(
            checks, [line for k, line in actions if k in selected]):
        return True
    last, ending = actions[-1]
    used = set()
    stream = beats((k, text) for k, (_, field, text) in sources.items()
                   if k in selected and field == "action")
    actor = ""
    cause = None
    for kind, condition in checks:
        if kind == "state":
            lock = Location(*LOCK.fullmatch(condition).groups())
            evidence = {k: lock.assess(line) for k, (n, _, line) in sources.items() if n <= item.scene}
            matches = {k for k in selected if evidence[k] is True and sources[k][1] == "action"}
            if not matches or False in evidence.values():
                return False
            used.update(matches)
        elif kind == "after":
            if not re.fullmatch(r".+ (?:chưa|không) (?:đáp|trả lời|lên tiếng)", condition):
                return False
        elif kind == "closing":
            if (last not in selected or not closing_supported(condition, ending, family)
                    or any(n == item.scene and f == "transition" for n, f, _ in sources.values())):
                return False
            used.add(last)
        else:
            expected = canonical(condition)
            if not expected:
                return False
            for key, actual in stream:
                if kind != "prior" and sources[key][0] != item.scene:
                    continue
                # Extra evidence must independently establish the same cause
                # between the first match and the stop, in source order.
                if kind == "stop" and cause and confirms_cause(actual, cause[0]):
                    # A split beat can omit a reversal in the rest of its sentence.
                    if not all(confirms_cause(canonical(sources[k][2]), cause[0]) for k in (cause[1], key)):
                        return False
                    used.add(key)
                    continue
                if kind == "cause":
                    if confirms_cause(actual, expected):
                        cause = (expected, key)
                        break
                    continue
                if kind == "prior" and background:
                    actual = semantic_brief.performed_clause(actual, background)
                if actual == expected:
                    actor = expected.split()[0]
                    break
                if actor and actual == actor + " " + expected:
                    break
                if (resolved and len(checks) == 1 and sources[key][2] == item.quote
                        and actual.partition(" ")[2] == expected.partition(" ")[2]):
                    break
            else:
                return False
            if kind == "stop" and (last != key or not canonical(ending).endswith(expected)):
                return False
            if kind == "stop":
                cause = None
            used.add(key)
    return selected == used
