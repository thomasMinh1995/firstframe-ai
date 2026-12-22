"""Compare explicit participants and simple visible events. Never resolve pronouns or rewrite a scene."""
import re
from collections import Counter
from typing import NamedTuple

from app.application.ai_provider import MalformedProviderResponseError
from app.application.author_evidence import NAME, PRONOUN, relevant
from app.application.generated_language import QUOTES
from app.application.outline_cuts import _CUT_OBJECTS
from app.application.review_opposition import normalized
from app.application.scene_count import NUMBER, WORDS
from app.application.screenplay_composition import cast_names, speaker_addresses, speaker_voices

CLOSED = re.compile(r"(?:the )?([\w ]+?) (?:vẫn đóng|remains closed|stays closed)")
ROLES = {
    "mẹ": "mother", "má": "mother", "mom": "mother", "mum": "mother",
    "cha": "father", "bố": "father", "ba": "father", "dad": "father",
    "con gái": "daughter", "con trai": "son", "con": "child",
}
PROPS = {
    **_CUT_OBJECTS, "túi": "bag", "thư": "letter", "lá thư": "letter", "đèn": "lamp",
    "chìa khóa": "key", "chìa khoá": "key", "vé": "ticket", "ghế": "chair", "ảnh": "photo",
    "tách": "cup", "cốc": "cup", "bát": "bowl", "điện thoại": "phone", "gói hàng": "parcel",
}
VERBS = {
    "đặt": "put", "puts": "put", "places": "put", "place": "put",
    "lấy": "take", "cầm": "take", "takes": "take", "picks up": "take", "pick up": "take",
    "mở": "open", "opens": "open", "đóng": "close", "closes": "close",
}
EVENT = re.compile(
    r"(.{1,80}?) (?:(không được|không|chưa|never|does not|doesn't|must not|cannot|can't) )?"
    rf"({'|'.join(sorted(VERBS.keys() | set(VERBS.values())))}) "
    r"(?:(?:chiếc|cái|cuốn|quyển|tấm|tờ|the|a|an) )?([\w -]+?)"
    r"(?: (?:lên bàn|trên bàn|on the table|onto the table))?"
    r"(?: (một lần|hai lần|once|twice))?"
)
TABLE = re.compile(r"\b(?:lên bàn|trên bàn|on the table|onto the table)\b")
CUE = re.compile(r"(.{1,80}?) (đọc nguyên văn|nói nguyên văn|reads verbatim|says exactly|nói|hỏi|says|asks)[:,]?$")
SCOPE = re.compile(rf"^(?:scene|cảnh) ({NUMBER})\s*[:,]?\s+")
SILENT = re.compile(
    r"(?:không (?:có |thêm )?(?:lời )?thoại|không ai nói|im lặng suốt cảnh|"
    r"no dialogue|without dialogue|no one speaks|silent throughout)"
)
ADDRESS = re.compile(
    r"^(mom|mum|mother|dad|father|son|daughter|mẹ|bố|ba|cha|má|con)(?: ơi| ạ)?\s*[,!?]"
    r"|,\s*(mom|mum|mother|dad|father|son|daughter|mẹ|bố|ba|cha|má|con)(?: ơi| ạ)?[.!?]*$"
)


def person(name):
    key = normalized(name)
    return ROLES.get(key, key)


def scene_rules(texts, position):
    for text in texts:
        active = True
        for clause in re.split(r"(?<=[.!?;\n])", QUOTES.sub(" ", text)):
            clause = normalized(clause)
            if scope := SCOPE.match(clause):
                number = scope[1]
                active = (int(number) if number.isdecimal() else WORDS[number]) == position + 1
                clause = clause[scope.end():]
            if active and clause and not clause.endswith("?"):
                yield clause.rstrip(".!;")


AUTHOR_SILENT = re.compile(
    rf"(?:{SILENT.pattern}|cấm (?:có )?(?:lời )?thoại|không (?:được )?(?:có )?(?:bất kỳ )?"
    r"(?:lời |hội )?thoại(?: nào)?|không ai được (?:nói|lên tiếng)|không lời|"
    r"nobody speaks|no (?:dialogue|spoken lines)(?: (?:is )?allowed)?|dialogue is forbidden)"
)
SPOKEN = re.compile(
    r"(?P<who>[^,:.!?;]{1,80}?) (?P<cue>(?:phải )?(?:đọc|nói|hỏi|đáp|trả lời)(?: nguyên văn| chính xác)?|"
    r"(?:must )?(?:reads?|says?|asks?|replies|reply)(?: exactly| verbatim)?)\s*[:,]?"
)
EXACT = re.compile(r"\b(?:nguyên văn|chính xác|phải|must|exactly|verbatim)\b")


def silent(rows):
    for row in rows:
        if row.uncertain:
            continue
        # A placeholder keeps a quoted example from completing a prohibition.
        text = normalized(QUOTES.sub(" … ", row.text)).rstrip("!.;")
        for part in re.split(r",|\s+(?:và|and|nhưng|but)\s+", text):
            if AUTHOR_SILENT.fullmatch(part.strip()):
                return True
    return False


class Speech(NamedTuple):
    speaker: str
    line: str
    required: bool
    scene: int | None


def spoken_lines(rows, cast):
    for row in rows:
        if row.uncertain or not row.quotes:
            continue
        end = 0
        for quote in QUOTES.finditer(row.text):
            before = normalized(row.text[end:quote.start()]).rstrip(",")
            end = quote.end()
            words = before.rsplit(",", 1)[-1].strip()
            cue = SPOKEN.fullmatch(re.sub(r"^(?:then|and|rồi|và|sau đó) ", "", words))
            if not cue:
                continue
            name = person(cue["who"].removeprefix("the "))
            if cast is None and (not re.fullmatch(NAME, cue["who"]) or cue["cue"] in {"read", "reads", "đọc"}):
                continue
            if (cast is not None and name not in cast) or name in PRONOUN:
                continue
            yield Speech(name, quote[quote.lastindex], bool(EXACT.search(cue["cue"])), row.scene)


def check_author_speech(rows, proposal, position, all_blocks, changed, originals):
    from app.application.intent_validation import IntentConflict

    def conflict(reason):
        return IntentConflict("screenplay_generation", "dialogue", position + 1, reason=reason)

    script = proposal.source_screenplay
    scoped = proposal.scope == "blocks"
    active = relevant(rows, position, proposal.block_ids if scoped else ())
    if any(b.kind == "dialogue" for b in changed) and silent(active):
        raise conflict("Speech in a silent scene.")

    cast = {person(name) for name in cast_names(script.source_outline.scenes)}
    local = set(spoken_lines(active, cast))
    elsewhere = {r.line for r in spoken_lines(rows, cast)
                 if r.required and r.scene not in (None, position + 1)}
    misplaced = elsewhere - {r.line for r in local}
    if any(b.kind == "dialogue" and b.text in misplaced for b in changed):
        raise conflict("The locked line belongs to another scene.")

    def mentions(block, line):
        return block.text == line or (
            block.kind == "action" and any(q[q.lastindex] == line for q in QUOTES.finditer(block.text))
        )

    anchored_lines = {r.line for r in local if r.scene}
    for rule in local:
        selected = any(mentions(b, rule.line) for b in originals)
        touched = any(mentions(b, rule.line) for b in changed)
        if scoped and not (selected or touched):
            continue
        # A film-wide quotation does not imply a performance in every scene.
        anchored = rule.line in anchored_lines or len(script.scenes) == 1 or selected
        if not touched and not (rule.required and anchored):
            continue
        uses = [b for b in all_blocks if mentions(b, rule.line)]
        if len(uses) != 1 or uses[0].kind != "dialogue" or person(uses[0].speaker) != rule.speaker:
            raise conflict("The locked line or speaker changed.")


def _check_speech(proposal, source, position, blocks, originals, texts, cast, language, evidence):
    dialogue = [b for b in blocks if b.kind == "dialogue"]
    rules = scene_rules([source.action, source.keep_or_avoid, proposal.instructions, *texts], position)
    # V2 checks scoped silence against author choices, excluding AI-only suggestions.
    if evidence is None and dialogue and any(SILENT.fullmatch(rule) for rule in rules):
        raise MalformedProviderResponseError("Speech in a silent scene.")
    # A line quoted by one actor does not authorize a different actor to deliver it.
    bound = set()
    for match in QUOTES.finditer(source.action):
        cue = re.split(r"[.!?;\n]", source.action[:match.start()])[-1]
        named = CUE.fullmatch(normalized(cue))
        if not named or (speaker := person(named[1])) not in cast:
            continue
        line = match.group(match.lastindex)
        uses = [b for b in dialogue if b.text == line]
        required = named[2] not in {"nói", "hỏi", "says", "asks"}
        selected = proposal.scope == "scene" or any(b.text == line for b in originals)
        if (uses or (required and selected)) and (len(uses) != 1 or person(uses[0].speaker) != speaker):
            raise MalformedProviderResponseError("The quoted line or its speaker changed.")
        bound.add((speaker, line))

    names = cast_names([source])
    voices = speaker_voices(proposal, names)
    chosen = speaker_addresses(proposal, names, voices, use_role_defaults=False)
    for b in dialogue:
        speaker = person(b.speaker)
        if speaker not in cast or (speaker, b.text) in bound:
            continue
        words = normalized(QUOTES.sub(" ", b.text))
        if language == "Vietnamese" and (voice := voices.get(b.speaker)):
            first = re.match(r"^(tôi|tao|tớ|cháu|mình) (?:đã|đang|sẽ|muốn|cần|phải|xin)\b", words)
            if first and first[1] != voice:
                raise MalformedProviderResponseError("Self-reference differs from the specified voice.")
        if len(cast) != 2:
            continue
        call = ADDRESS.search(words)
        if not call:
            continue
        address = person(call[1] or call[2])
        intended = next((person(choice) for name, choice in chosen.items() if person(name) == speaker), None)
        if intended:
            wrong = address != intended
        else:
            # Only enforce a family vocative when both roles are given, with a unique listener.
            if not cast <= set(ROLES.values()):
                continue
            peer, = cast - {speaker}
            wrong = address != peer and not (address == "child" and peer in {"son", "daughter"})
        if wrong:
            raise MalformedProviderResponseError("Spoken address conflicts with the listener.")


class Event(NamedTuple):
    actor: str
    verb: str
    prop: str
    negative: bool
    on_table: bool


def _events(text, cast):
    text = QUOTES.sub(" ", text)
    if "?" in text or re.search(r"\b(?:if|unless|nếu|có thể|might|maybe|perhaps|ví dụ)\b", text, re.I):
        return
    for part in re.split(r"[.!?;,\n]|\s+(?:rồi|sau đó|và|and then|then|and)\s+", text, flags=re.I):
        if not (m := EVENT.fullmatch(normalized(part))):
            continue
        actor = person(m[1].removeprefix("the "))
        name = m[4].removesuffix(" lên") if m[3] in {"lấy", "cầm"} else m[4]
        prop = PROPS.get(name, name)
        if actor not in cast or prop not in PROPS.values():
            continue
        event = Event(actor, VERBS.get(m[3], m[3]), prop, bool(m[2]), bool(TABLE.search(m[0])))
        yield event
        if m[5] in {"twice", "hai lần"}:
            yield event


def _conflict(rules, shown, cast):
    for rule in rules:
        if state := CLOSED.fullmatch(rule):
            prop = PROPS.get(state[1], state[1])
            if any(e.verb == "open" and e.prop == prop and not e.negative for e in shown):
                return "An explicitly closed prop was opened."
        for prohibition in _events(rule, cast):
            if prohibition.negative and any(
                    event[:3] == prohibition[:3] and not event.negative and
                    (not prohibition.on_table or event.on_table) for event in shown):
                return "A forbidden action was performed."
    return None


def constraint_conflict(constraint, target, scene, position):
    """Only a complete, grounded action and its explicit author rule can establish a finding."""
    names = cast_names([scene])
    cast = {person(name) for name in names}
    if len(cast) != len(names):
        return False
    shown = list(_events(target, cast))
    return bool(shown and _conflict(scene_rules([constraint], position), shown, cast))


def _check_events(source, position, script, actions, cast, instructions):
    planned = list(_events(source.action, cast))
    shown = [event for text in actions for event in _events(text, cast)]
    if not shown:
        return
    brief = script.source_outline.source.context
    rules = [*brief.constraints, source.keep_or_avoid, instructions]
    if CLOSED.fullmatch(normalized(source.action).rstrip(".")):
        rules.append(source.action)
    if conflict := _conflict(scene_rules(rules, position), shown, cast):
        raise MalformedProviderResponseError(conflict)
    allowed = Counter(planned)
    seen = Counter()
    order = []
    for event in shown:
        if event in allowed:
            if seen[event] < allowed[event]:
                order.append(event)
            seen[event] += 1
            if seen[event] > allowed[event] and not event.negative:
                raise MalformedProviderResponseError("Repeated a single action.")
            continue
        same = [p for p in planned if p.verb == event.verb and p.prop == event.prop]
        if any(p.actor == event.actor and p.negative != event.negative for p in same):
            raise MalformedProviderResponseError("The action reverses a negation.")
        if same and not event.negative and all(not p.negative and p.actor != event.actor for p in same):
            raise MalformedProviderResponseError("A different actor performs the action.")
        if (event.on_table and event.verb == "put" and not event.negative and
                len(planned) == len(shown) == 1 and planned[0].prop != event.prop
                and planned[0] == event._replace(prop=planned[0].prop)):
            raise MalformedProviderResponseError("The placed object changed.")
    # A subsequence allows interleaved performance and deliberately repeated events.
    remaining = iter(planned)
    if any(item not in remaining for item in order):
        raise MalformedProviderResponseError("The visible actions are out of order.")
    if not position:
        return
    prior = script.scenes[position - 1]
    previous = next(s for s in script.source_outline.scenes if s.id == prior.source_scene_id)
    if any(a and b and normalized(a) != normalized(b)
           for a, b in [(previous.location, source.location), (previous.time, source.time)]):
        return
    prior_actions = [b.text for b in prior.blocks if b.kind == "action"] if prior.blocks else [previous.action]
    history = [e for text in prior_actions for e in _events(text, cast) if not e.negative]
    for event in shown:
        if event.negative or not event.on_table or event.verb != "put" or event in allowed:
            continue
        last = next((e for e in reversed(history) if e.prop == event.prop), None)
        if last == event and not any(p.prop == event.prop and not p.negative for p in planned):
            raise MalformedProviderResponseError("The prop is already in place.")


def validate_continuity(proposal, source, position, blocks, originals, texts, language, *, evidence=None):
    """Only reject supported conflicts in the parts requested. Leave ambiguous readings to the author."""
    names = cast_names([source])
    cast = {person(name) for name in names}
    if len(cast) != len(names):
        cast = set()  # Ambiguous identities still permit checking explicit silence.
    _check_speech(proposal, source, position, blocks, originals, texts, cast, language, evidence)
    actions = [b.text for b in blocks if b.kind == "action"]
    _check_events(source, position, proposal.source_screenplay, actions, cast, proposal.instructions)
