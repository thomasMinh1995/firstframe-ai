"""Read a change of action explicitly required and demonstrated by the author."""
import re
import unicodedata
from typing import NamedTuple

from app.application.author_evidence import PRONOUN, passages
from app.application.author_sequence import NON_EVENT
from app.application.outline_cuts import CUT, author_texts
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


def _entry(tail, rules, actor, ending, opening):
    """Keep a placement immediately before the author's closing cue, in its own scene."""
    if len(tail) != 2 or not tail[1].quotes or tail[1].key != normalized(ending) or not _confirmed(tail[0]):
        return ""
    place = re.fullmatch(r"(?:vào|trong|ở) ([\w ]+), (\w+) đặt ([\w ]+) (lên|xuống) ([\w ]+)",
                         tail[0].key.rstrip(".").split(" rồi ")[0])
    if not place or place[2] != actor:
        return ""
    room, _, item, direction, surface = place.groups()
    orders = [p for p in rules if p.scene == 2 and contains(p.key, "đặt")]
    if len(orders) != 1 or orders[0].uncertain or orders[0].polarity != "affirmative":
        return ""
    prefix = re.escape(f"{room}, {actor} đặt ")
    suffix = re.escape(f" {direction} {surface} trước khi ")
    order = re.fullmatch(r"(?:ở|trong|tại) " + prefix + r"([\w ]+)" + suffix + r"(\w+) (.+)",
                         orders[0].key.rstrip("."))
    if not order or not tail[1].key.startswith(order[2] + " ") or not contains(ending, order[3]):
        return ""
    if contains(tail[0].text, order[3]):
        return ""
    # The same item may be referred to by container or contents.
    if order[1] != item and not contains(opening, item + " " + order[1]):
        return ""
    return tail[0].text


class Transition(NamedTuple):
    beginning: str
    choice: str
    turn: str
    entry: str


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


def authored_transition(context, beginning, base, ending) -> Transition | None:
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
    if old == new or contains(base, new) or contains(ending, new) or (not copied and contains(beginning, new)):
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
    merged = _choice(base) not in (_choice(step), _choice(choice.key))
    if copied or merged:
        location = changes[0].key[:match.start()]
        action = re.sub(r"^thay\s+vì\s+[^,]+,\s*", "", unicodedata.normalize("NFC", choice.text), flags=re.I)
        if not _same_subject(action) or not _confirmed_setup(setup, choice, rules, initial, location):
            return None
        if any(_choice(step) == _choice(line.key) for line in setup):
            return None
    opening = context.idea[:choice.start].strip()
    if copied:
        if len(opening) > 10000:
            return None
        beginning = opening
    elif not has_start(passages("plan", beginning)):
        return None
    if merged:
        includes_setup = normalized(beginning) == normalized(opening)
        if not includes_setup and normalized(beginning) != normalized(context.idea[:setup[-1].start]):
            return None
        base = _merged_choice(base, setup, actor, step, choice, includes_setup)
        if not base:
            return None
    entry = _entry(lines[index + 1:], rules, actor, ending, context.idea)
    # A recovered setup must not unlock the outline if it loses a required placement.
    if (copied or merged) and not entry and any(
        p.scene == 2 and contains(p.key, "đặt") and " trước khi " in p.key for p in rules
    ):
        return None
    if entry and contains(beginning, normalized(entry).rstrip(".")):
        return None
    if entry and (copied or merged):
        placement = normalized(entry).partition(", ")[2].split(" rồi ")[0].rstrip(".")
        if placement and contains(beginning, placement):
            return None
    return Transition(beginning, base, response.text, entry)
