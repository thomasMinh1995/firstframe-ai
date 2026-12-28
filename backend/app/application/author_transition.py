"""Read a change of action explicitly required and demonstrated by the author."""
import re
import unicodedata
from typing import NamedTuple

from app.application.author_evidence import PRONOUN, passages
from app.application.author_purpose import matches_decision, matches_preparation, matches_reserved_opening
from app.application.author_sequence import NON_EVENT
from app.application.outline_cuts import CUT, author_texts, closing_quotes
from app.application.review_opposition import contains, normalized

CHANGE = re.compile(
    r"(?:^|, )giữ(?: trọn)? chuyển biến từ (?P<old>\w+(?: \w+){0,5}) "
    r"sang (?P<new>\w+(?: \w+){0,5}) và kết quả (?P<effect>\w+(?: \w+){1,9})[.]?$"
)


def _confirmed(p):
    return not (p.uncertain or p.quotes or p.polarity != "affirmative" or NON_EVENT.search(p.key))


def _choice(text):
    # The planner may link the same two actions with "và" instead of a comma.
    return normalized(text).rstrip(".").replace(", và ", ", ").replace(" và ", ", ")


def _effect_key(text):
    # A specific wheel satisfies a generic reference to a wheel, never the reverse.
    return re.sub(r"\bbánh (?:trước|sau)\b", "bánh xe", text)


def _response_actor(text, new, effect):
    # Only the required action and its visible result belong here. A final state
    # can accompany that result, but a further action may belong to the next scene.
    action, _, result = text.rstrip(".").partition(", ")
    performed = re.fullmatch(rf"(\w+) {re.escape(new)}(?: đi bộ| chậm lại| từ từ)?", action)
    if not performed or performed[1] in PRONOUN:
        return None
    outcome, more, state = result.partition(", ")
    if effect not in (outcome, _effect_key(outcome)):
        return None
    if more and not re.fullmatch(r"(?:\w+ ){1,4}(?:nằm|đứng|ở) yên", state):
        return None
    return performed[1]


def conflicts_with_transition(author, turn):
    """Check a proposed action against a single explicit, demonstrated change."""
    rules = [p for text in author[1:] for p in passages("instruction", text)
             if p.scene == 1 and "chuyển biến từ " in p.key]
    if len(rules) != 1 or not _confirmed(rules[0]):
        return False
    match = CHANGE.search(rules[0].key)
    if not match:
        return False
    action, effect = match["new"], match["effect"]
    sources = [p for p in passages("idea", author[0])
               if p.scene in (None, 1) and contains(p.key, action)]
    if len(sources) != 1 or not _confirmed(sources[0]):
        return False
    actor = _response_actor(sources[0].key, action, effect)
    if not actor:
        return False
    outcome = sources[0].key.rstrip(".").split(", ")[1]
    # A generic instruction may refer to a specific object in the story.
    # Accept either wording, but never swap a front wheel for the rear one.
    width = min(2, len(effect.split()) - 1)
    subjects = {" ".join(s.split()[:width]) for s in (effect, outcome)}
    if "bánh xe" in subjects:
        subjects.update(("bánh trước", "bánh sau"))
    if not contains(turn, action):
        return False
    performed = re.compile(rf"^{re.escape(actor)}(?: đã| đang| tự)? {re.escape(action)}\b")
    result = " ".join(effect.split()[width:])
    for line in passages("turn", turn):
        for fragment in re.split(r"[,;]|\b(?:rồi|và)\b", line.key):
            clause = fragment.strip()
            if contains(clause, action):
                if line.uncertain or not (event := performed.match(clause)):
                    return True
                if contains(clause[event.end():], action):
                    return True
            for subject in subjects:
                if clause.startswith(subject + " "):
                    state = clause[len(subject) + 1:].removeprefix("vẫn ")
                    if not (effect.startswith(subject + " ") or outcome.startswith(subject + " ")):
                        return True
                    if not re.match(rf"{re.escape(result)}\b", state):
                        return True
    return False


class _Placement(NamedTuple):
    room: str
    items: tuple[str, str]
    destination: str
    gesture: str


def _matches_bridge(bridge, response, entry, place):
    """Account for the entire first-scene response and the next scene's placement."""
    if bridge == response.key + " " + entry.key:
        return True
    # The planner may join the outcome with "với" and elide the same subject after "rồi".
    action, _, result = response.key.rstrip(".").partition(", ")
    leads = (f"{action}, {result}", f"{action} với {result}")
    _, then, follow = entry.key.rstrip(".").partition(" rồi ")
    for prop in place.items:
        placement = f"vào {place.room} đặt {prop} {place.destination}"
        if then:
            placement += " và " + follow
        if any(bridge == f"{lead}, rồi {placement}." for lead in leads):
            return True
    return False


def _placement(tail, rules, actor, ending, opening) -> _Placement | None:
    """Keep a placement immediately before the author's closing cue, in its own scene."""
    if len(tail) != 2 or not tail[1].quotes or tail[1].key != normalized(ending) or not _confirmed(tail[0]):
        return None
    place = re.fullmatch(r"(?:vào|trong|ở) ([\w ]+), (\w+) đặt ([\w ]+) (lên|xuống) ([\w ]+)",
                         tail[0].key.rstrip(".").split(" rồi ")[0])
    if not place or place[2] != actor:
        return None
    room, _, item, direction, surface = place.groups()
    orders = [p for p in rules if p.scene == 2 and contains(p.key, "đặt")]
    if len(orders) != 1 or orders[0].uncertain or orders[0].polarity != "affirmative":
        return None
    prefix = re.escape(f"{room}, {actor} đặt ")
    suffix = re.escape(f" {direction} {surface} trước khi ")
    order = re.fullmatch(r"(?:ở|trong|tại) " + prefix + r"([\w ]+)" + suffix + r"(\w+) (.+)",
                         orders[0].key.rstrip("."))
    if not order or not tail[1].key.startswith(order[2] + " ") or not contains(ending, order[3]):
        return None
    if contains(tail[0].text, order[3]):
        return None
    # The same item may be referred to by container or contents.
    if order[1] != item and not contains(opening, item + " " + order[1]):
        return None
    return _Placement(room, (item, order[1]), f"{direction} {surface}", order[3])


def _closing_placement(tail, rules, actor, context, beginning):
    if len(tail) != 2:
        return None
    entry, cue = tail
    quotes = {unicodedata.normalize("NFC", quote) for quote in closing_quotes(context)}
    if len(quotes) != 1 or len(cue.quotes) != 1 or unicodedata.normalize("NFC", cue.quotes[0]) not in quotes:
        return None
    if CUT.search(entry.key) or not _same_subject(entry.text.partition(", ")[2]):
        return None
    place = _placement(tail, rules, actor, cue.text, context.idea)
    if not place or cue.key.count(place.gesture) != 1 or contains(beginning, place.gesture):
        return None
    # A named or negated gesture cannot be attributed to the speaker by proximity.
    before, _, _ = cue.key.partition(place.gesture)
    if (cue.uncertain or cue.polarity != "affirmative" or NON_EVENT.search(before)
            or not _same_subject(cue.text.split(cue.quotes[0], 1)[0])):
        return None
    if contains(beginning, "vào " + place.room):
        return None
    if any(contains(beginning, f"đặt {item} {place.destination}") for item in place.items):
        return None
    return place


def _split_ending(ending, tail, response, place):
    """Move only the verified lead-in, retaining the author placement and closing cue."""
    entry, cue = tail
    suffix = " " + cue.key
    if not ending.endswith(suffix) or not _matches_bridge(ending.removesuffix(suffix), response, entry, place):
        return None
    return entry.text, cue.text


class Transition(NamedTuple):
    beginning: str
    choice: str
    turn: str
    entry: str
    cue: str


def _copied_instruction(beginning, change):
    # Only replace an entire scene-one instruction, never prose mentioning the same action.
    parts = list(passages("plan", beginning))
    return (len(parts) == 1 and parts[0].scene == 1
            and parts[0].key == change.key
            and re.fullmatch(r"cảnh (?:một|1)\s*[:,.-]?", normalized(beginning[:parts[0].start])))


def _confirmed_setup(setup, choice, rules, initial, location):
    # Reusing source prose requires a unique starting event in the requested location.
    starts = [i for i, line in enumerate(setup) if initial.search(line.key)]
    if len(starts) != 1 or any(p.quotes for p in setup):
        return False
    start = starts[0]
    if location and not setup[start].key.startswith(location + ", "):
        return False
    if not all(_confirmed(p) for p in setup[start:]):
        return False
    if any(p.scene in (None, 1) and (p.uncertain or p.polarity != "affirmative") for p in rules):
        return False
    # Keep a later scene's closing gesture out of the setup.
    for rule in rules:
        if rule.scene == 2 and " trước khi " in rule.key:
            cue = rule.key.split(" trước khi ", 1)[1].rstrip(".")
            if any(contains(line.key, cue) for line in [*setup, choice]):
                return False
    keys = [_choice(p.key) for p in [*setup, choice]]
    return len(keys) == len(set(keys))


def _same_subject(text):
    # A named subject in a later clause can break the implicit subject of a merge.
    clauses = re.split(r", (?:và )?| và | rồi ", text)
    return not any(c[:1].isupper() or re.match(r"(?:mẹ|bố|ba|má|cha|con) ", c)
                   for c in clauses[1:])


def _merged_choice(base, setup, actor, step, choice, includes_setup):
    # The last setup sentence can be joined to the next action with an implied subject.
    previous = setup[-1]
    if not _confirmed(previous) or not previous.key.startswith(actor + " "):
        return None
    if not _same_subject(previous.text):
        return None
    prefix = previous.key.rstrip(".")
    action, purpose, reason = normalized(base).rstrip(".").partition(" để ")
    if purpose:
        # A corrective purpose is not another event. Require the problem in the setup.
        problem = re.fullmatch(r"khắc phục (?:độ|sự) (\w+)", reason)
        if not problem or not any(contains(p.key, problem[1]) for p in setup[:-1] if _confirmed(p)):
            return None
    joined = re.fullmatch(re.escape(prefix) + r",? (?:sau đó|rồi) (.+)", action)
    if not joined or _choice(joined[1]) != _choice(step.removeprefix(actor + " ")):
        return None
    # Avoid replaying the preparation if the opening already ends with it.
    return choice.text if includes_setup else base


def _choice_conflicts(step, actor, setup, rules, change):
    # A partial replay is still a replay. Check the individual actions even
    # when the actor is implicit in a later clause.
    actions = re.split(r", (?:và )?| và | rồi ", step.removeprefix(actor + " ").rstrip("."))
    if any(contains(p.key, action) for p in setup for action in actions):
        return True
    for rule in rules:
        if rule is change:
            continue
        if rule.scene is None:
            if any(contains(rule.key, action) for action in actions):
                return True
            continue
        # We can account for only one scene-one change and the verified
        # placement, dialogue and closing cut in scene two.
        if rule.scene != 2 or rule.uncertain:
            return True
        if not (contains(rule.key, "đặt") or rule.quotes or CUT.search(rule.key)
                or rule.polarity == "forbidden"):
            return True
    return False


def _opening_prefix(beginning, setup, step, response, actor, old, location):
    """Remove only a final sentence consisting of the choice and the repeated action."""
    parts = list(passages("plan", beginning))
    if len(parts) < 2 or not location or any(p.scene is not None for p in parts):
        return None
    verb = response.key.partition(", ")[0].removeprefix(actor + " ")
    suffix = step.rstrip(".") + " và chuyển sang " + verb
    if normalized(beginning[parts[-1].start:]).removesuffix(".") != suffix:
        return None
    prefix = beginning[:parts[-1].start].rstrip()
    key = normalized(prefix)
    if key == " ".join(p.key for p in setup):
        return prefix
    # The planner may start with the first action, move its location after the
    # verb and join the last consequence to its cause. Account for every word.
    action = f"{actor} {old}"
    lead = f"{location}, {action}, "
    start = next((i for i, p in enumerate(setup) if p.key.startswith(lead)), None)
    if start is None:
        return None
    events = [p.key for p in setup[start:]]
    events[0] = events[0].replace(lead, f"{action} {location}, ", 1)
    if key == " ".join(events):
        return prefix
    if len(events) < 2 or not events[-1].startswith(actor + " ") or not _same_subject(setup[-1].text):
        return None
    consequence = events[-1].removeprefix(actor + " ").replace(", ", " và ")
    joined = " ".join(events[:-1]).removesuffix(".") + f", buộc {actor} phải {consequence}"
    return prefix if key == joined else None


def _matches_observation(base, response, location):
    # Keep the planner's observation, but require the complete authored result
    # including the state of any other objects, without additional events.
    action, _, result = response.key.rstrip(".").partition(", ")
    locations = ["", " " + location]
    if location.endswith(" về"):
        locations.append(" " + location + " nhà")
    body = normalized(base).removesuffix(".")
    return any(body == f"{action}{where}, {observer}{outcome}"
               for where in locations for observer in ("", "quan sát ")
               for outcome in (result, result.replace(", ", " và ")))


def _verified_entry(bridge, response, entry, cue, actor, place, raw_ending, ending):
    """Account for every proposed clause before moving the placement to scene two."""
    motion, _, placement = normalized(bridge).partition(" cho đến khi ")
    action, _, result = response.key.rstrip(".").partition(", ")
    if motion not in (f"{action}, {result}", f"{action}, {result.replace(', ', ' và ')}"):
        return False
    if not any(placement == f"vào {place.room} đặt {item} {place.destination}."
               for item in (*place.items, "đồ")):
        return False
    # The remainder of the placement is in the resolution. The planner
    # may restate the same cue there before supplying the literal line.
    _, then, follow = entry.key.partition(" rồi ")
    if not then or not follow.startswith("xoa "):
        return False
    lead, says, _ = cue.key.partition(" và nói “")
    if not says or not lead.endswith(place.gesture + " bên cạnh mình"):
        return False
    state = f"{actor} {follow.rstrip('.')}"
    previews = (state + ".", f"{state}, trong khi {lead} và nói câu thoại.")
    endings = {f"{prefix} {cue.key}" for prefix in previews}
    return normalized(raw_ending) in endings and normalized(ending) in (endings | {cue.key})


def _entry_matches_cast(entry, cue, actor, rules):
    speaker = cue.key.partition(" ")[0]
    if speaker == actor or speaker in PRONOUN:
        return False
    limits = [p.key.partition("chỉ có ")[2].rstrip(".") for p in rules if "chỉ có " in p.key]
    if len(limits) != 1 or limits[0] not in (f"{actor} và {speaker}", f"{speaker} và {actor}"):
        return False
    lines = [p for p in rules if p.quotes]
    if len(lines) != 1 or not lines[0].key.startswith(f"câu thoại duy nhất do {speaker} nói nguyên văn "):
        return False
    # A follow-up must be a single visible action, not a new sequence or speaker.
    _, then, follow = entry.key.partition(" rồi ")
    return not then or (re.fullmatch(r"xoa [\w ]+\.", follow)
                        and not re.search(r"\b(?:và|rồi|sau đó|xong|trước khi|để)\b", follow))


def _complete_body(beginning, decision, outcome, setup, step, response, actor, old, location):
    """Match the performed change and its result, including the objects' final state."""
    action, _, result = response.key.rstrip(".").partition(", ")
    old_verb = old.split()[0]
    motion = action.removeprefix(actor + " ")
    if normalized(decision).rstrip(".") != f"{actor} quyết định {motion} thay vì tiếp tục {old_verb}":
        return False
    visible = normalized(outcome).rstrip(".")
    expected = result.replace(", ", " và ")
    if visible not in (expected, expected + " ổn định suốt quãng đường còn lại về nhà"):
        return False
    # The opening can already contain the preparation. Do not replay it in the middle.
    if len(setup) != 4 or not location:
        return False
    _, trip, cause, brake = setup
    lead = f"{location}, {actor} {old}, "
    if not trip.key.startswith(lead) or not brake.key.startswith(actor + " "):
        return False
    if not _same_subject(brake.text):
        return False
    first = trip.key.replace(lead, f"{location}, {actor} {old} với ", 1)
    event = cause.key.rstrip(".").replace(", ", " khiến ", 1).replace(" lệch hẳn ", " lệch ")
    stop = brake.key.replace(", ", " và ")
    text = re.sub(r"^cảnh (?:một|1) ", "", normalized(beginning))
    prefix, _, last = text.rpartition(". ")
    return (prefix + "." in (" ".join(p.key for p in setup), f"{first} {event}, {stop}")
            and _choice(last) == _choice(step))


def _reserved_ending(turn, response, entry, cue, actor, place, ending):
    # The only removable material is an exact copy of the closing line or
    # the complete cue. A partial response, added reply or new speaker blocks recovery.
    quote = unicodedata.normalize("NFC", cue.quotes[0])
    copies = (quote, f"“{quote}”", f'"{quote}"', unicodedata.normalize("NFC", cue.text))
    supplied = unicodedata.normalize("NFC", turn.strip())
    lead = unicodedata.normalize("NFC", response.text) + " "
    if supplied not in copies and supplied not in tuple(lead + copy for copy in copies):
        return False
    # Demand a separately verified placement in scene two. A cue alone
    # is not evidence that the planner preserved the boundary.
    container, contents = place.items
    state = response.key.rstrip(".").split(", ")[2:]
    if state and not state[0].startswith(container + " "):
        return False
    action = entry.key.partition(", ")[2]
    if not action.startswith(f"{actor} đặt {container} {place.destination}"):
        return False
    named = action.replace(f"đặt {container} ", f"đặt {container} {contents} ", 1)
    return normalized(ending) in (entry.key + " " + cue.key, named + " " + cue.key)


def authored_transition(context, beginning, base, ending, *, raw_ending, bridge="", outcome=None,
                        reserved_turn="") -> Transition | None:
    """Return verbatim evidence, never an inferred response to an open question."""
    rules = [p for text in author_texts(context)[1:] for p in passages("instruction", text)]
    # A stop after a beat can be explicit without being a named action cut.
    if any(p.scene in (None, 1) and CUT.search(p.key) for p in rules):
        return None
    changes = [p for p in rules if "chuyển biến từ " in p.key]
    if len(changes) != 1 or changes[0].scene != 1 or not _confirmed(changes[0]):
        return None
    match = CHANGE.search(changes[0].key)
    if not match:
        return None
    old, new, effect = match.groups()
    copied = _copied_instruction(beginning, changes[0])
    moving = contains(ending, new)
    in_body = contains(base, new)
    # A complete body needs no duplicate in the opening. The older recovery
    # path instead moves a repeated action out of the opening.
    overlap = not copied and contains(beginning, new)
    if outcome is not None and (not in_body or overlap or moving or bridge):
        return None
    if old == new or (outcome is None and in_body != overlap) or (in_body and moving):
        return None
    # Do not reinterpret a cue that already had to be corrected or pruned.
    if (moving or contains(raw_ending, new)) and normalized(raw_ending) != normalized(ending):
        return None
    if moving and copied:
        return None
    lines = list(passages("idea", context.idea))
    if any(p.scene is not None for p in lines):
        return None  # Numbered sources own their own boundaries.
    mentions = [i for i, line in enumerate(lines) if contains(line.text, new)]
    if len(mentions) != 1 or mentions[0] < 2:
        return None
    index = mentions[0]
    if any(line.uncertain or line.polarity != "affirmative" or CUT.search(line.key) for line in lines[:index]):
        return None
    choice, response = lines[index - 1:index + 1]
    if not _confirmed(choice) or not _confirmed(response):
        return None
    actor = _response_actor(response.key, new, effect)
    if not actor:
        return None
    if any(contains(p.key, new) or contains(_effect_key(p.key), _effect_key(effect))
           for p in rules if p is not changes[0]):
        return None
    step = re.sub(r"^thay vì [^,]+, ", "", choice.key)
    if not step.startswith(actor + " "):
        return None

    initial = re.compile(rf"(?:^|, ){re.escape(actor + ' ' + old)}\b")

    def has_start(events):
        return any(_confirmed(line) and initial.search(line.key) for line in events)

    setup = lines[:index - 1]
    if not has_start(setup):
        return None
    # A short purpose can qualify the choice; it cannot prove the missing result.
    comparison = base
    short_balance = False
    if moving:
        action, _, purpose = normalized(base).rstrip(".").rpartition(" để ")
        short_balance = purpose == "cân bằng"
        if short_balance or purpose in ("cân bằng lại", "giữ thăng bằng"):
            comparison = action
    if bridge:
        comparison = re.sub(r" để khắc phục sự cố\.?$", "", normalized(base))
    merged = _choice(comparison) not in (_choice(step), _choice(choice.key))
    if reserved_turn and (copied or moving or in_body or bridge or merged):
        return None
    if moving and merged:
        return None
    # A purpose can mask an actual first action, and the planner may frame
    # the following choice as a decision. Neither is evidence on its own.
    started = has_start(passages("plan", beginning))
    opening_purpose = moving and " để " in normalized(beginning)
    decision = (not (copied or moving or in_body)
                and (bool(bridge) or merged or not started)
                and matches_decision(comparison, choice, step, actor, old))
    if bridge and not decision:
        return None
    if not bridge and (decision or in_body) and normalized(raw_ending) != normalized(ending):
        return None
    if copied or merged or moving or in_body or decision or reserved_turn:
        location = changes[0].key[:match.start()]
        action = re.sub(r"^thay\s+vì\s+[^,]+,\s*", "", unicodedata.normalize("NFC", choice.text), flags=re.I)
        if not _same_subject(action) or not _confirmed_setup(setup, choice, rules, initial, location):
            return None
        if any(_choice(step) == _choice(line.key) for line in setup):
            return None
        if in_body or decision or reserved_turn:
            if _choice_conflicts(step, actor, setup, rules, changes[0]):
                return None
            if any(contains(_effect_key(p.key), _effect_key(effect)) for p in setup):
                return None
            tail = lines[index + 1:]
            place = _closing_placement(tail, rules, actor, context, beginning)
            if not place:
                return None
            entry, cue = tail
            if reserved_turn:
                if (normalized(raw_ending) != normalized(ending)
                        or not _entry_matches_cast(entry, cue, actor, rules)
                        or not _same_subject(setup[-1].text)
                        or not matches_reserved_opening(beginning, setup, actor, old, location, place,
                                                        cue.key.partition(" ")[0])
                        or not _reserved_ending(reserved_turn, response, entry, cue, actor, place, ending)):
                    return None
                return Transition(beginning, base, response.text, entry.text, cue.text)
            if bridge:
                if not _verified_entry(bridge, response, entry, cue, actor, place, raw_ending, ending):
                    return None
            elif normalized(ending) not in (cue.key, entry.key + " " + cue.key):
                return None
            if outcome is not None:
                if (normalized(ending) != cue.key or not _complete_body(
                        beginning, base, outcome, setup, step, response, actor, old, location)):
                    return None
                if not _entry_matches_cast(entry, cue, actor, rules):
                    return None
                return Transition(beginning, base, outcome, entry.text, cue.text)
            if decision:
                if not _same_subject(setup[-1].text):
                    return None
                if not matches_preparation(beginning, setup, actor, old, location, place):
                    return None
                return Transition(beginning, base, response.text, entry.text, cue.text)
            prefix = _opening_prefix(beginning, setup, step, response, actor, old, location)
            if not prefix or not _matches_observation(base, response, location):
                return None
            return Transition(prefix, choice.text, base, entry.text, cue.text)
        if moving:
            if any(p.uncertain or p.polarity != "affirmative" or CUT.search(p.key)
                   for p in passages("plan", beginning)):
                return None
            if location and not contains(beginning, location):
                return None
            if contains(_choice(beginning), _choice(step)) or contains(_effect_key(normalized(beginning)), effect):
                return None
    opening = context.idea[:choice.start].strip()
    if copied:
        if len(opening) > 10000:
            return None
        beginning = opening
    elif not started and not opening_purpose:
        return None
    if merged:
        includes_setup = normalized(beginning) == normalized(opening)
        if not includes_setup and normalized(beginning) != normalized(context.idea[:setup[-1].start]):
            return None
        base = _merged_choice(base, setup, actor, step, choice, includes_setup)
        if not base:
            return None
    tail = lines[index + 1:]
    if moving:
        place = _closing_placement(tail, rules, actor, context, beginning)
        if not place:
            return None
        # A purpose can mask the trip. Verify the complete opening against
        # the author's wish, cargo and stop before moving the closing action.
        if short_balance or opening_purpose:
            if (_choice_conflicts(step, actor, setup, rules, changes[0])
                    or not _same_subject(setup[-1].text)
                    or not matches_preparation(beginning, setup, actor, old, location, place, moving=True)):
                return None
        split = _split_ending(normalized(ending), tail, response, place)
        if not split:
            return None
        entry, ending = split
    else:
        entry = tail[0].text if _placement(tail, rules, actor, ending, context.idea) else ""
    # A recovered setup must not unlock the outline if it loses a required placement.
    if (copied or merged) and not entry and any(
        p.scene == 2 and contains(p.key, "đặt") and " trước khi " in p.key for p in rules
    ):
        return None
    if entry and contains(beginning, normalized(entry).rstrip(".")):
        return None
    if entry and (copied or merged or moving):
        placement = normalized(entry).partition(", ")[2].split(" rồi ")[0].rstrip(".")
        if placement and contains(beginning, placement):
            return None
    return Transition(beginning, base, response.text, entry, ending)
