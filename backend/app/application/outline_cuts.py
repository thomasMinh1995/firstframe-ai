"""Check explicit author cut instructions at the handoff into writing."""

import re
import unicodedata

from app.application.author_sequence import NON_EVENT, prose_requirements, unquoted
from app.application.film_duration import film_duration
from app.application.text_integrity import damaged_field
from app.application.generated_language import bilingual_ai_enabled
from app.application.opening_activity import opening_activity, opening_problem
from app.application.prop_location import displaced_pair, persistent_locations
from app.application.review_opposition import contains, normalized
from app.application.scene_evidence import (
    SURFACE, handled_item, motion_steps, pulls_container_in_trial,
    HAND_USE, STOP, attempted_movement, author_observation, dependency_problem, opening_request, pull_count,
    ADJACENT, placement_issue, pushes_instead, repeated_entry, repeated_lift, shared_pull, solo_to_joint, zipper_pull_problem,
)
from app.application.scene_count import NUMBER, WORDS, SceneCountConflict, scene_count_bounds
from app.application.scene_sequence import outline_sequence_problem
from app.application.screenplay_composition import SceneSourceConflict, cast_names, sentences
from app.application.short_film_beats import (
    HAND_STOPS, NUMBERED_STOP, _split_closing, check_coordination, final_lines, hand_events, hand_stop_match, performed_hand_stop,
)


NUMBERED_SCENE = re.compile(rf"\bcảnh\s+(?!một\s+mình\b)({NUMBER})\b", re.I)
SCENE_HEADING = re.compile(
    rf"(?:^|(?<=[.!?;\n]))[ \t]*(?:(?:ở|trong|sang)\s+)?cảnh\s+(?!một\s+mình\b)({NUMBER})\b", re.I,
)
CUT = re.compile(r"\b(?:cắt|dừng|kết(?: thúc)?) (?:ngay )?(?:khi|lúc|ở|tại|sau)\b", re.I)
ONLY_CAST = re.compile(
    rf"\bcảnh\s+({NUMBER}) chỉ có (?!hành động\b|âm thanh\b|khoảng lặng\b|(?:một|1) câu\b|(?:lời )?thoại\b)"
    r"(.+?)(?: và (?:dừng|kết)|[.!?;\n]|$)", re.I,
)
SCOPED_ACTION_STOP = re.compile(
    r"(?:^|(?<=[.!?;\n]))\s*(?:cảnh )?(?:cắt|dừng|kết(?: thúc)?)(?: ngay)? (?:khi|lúc|ở|tại) ([^.!?;\n]+)", re.I,
)
ENGLISH_STOP = re.compile(
    rf"(?:^|(?<=[.!?;\n]))\s*(?:scene ({NUMBER}) )?(?:ends?|cuts?|stops?) (?:right )?when ([^.!?;\n]+)", re.I)
COLLECTIVE_RELEASE = re.compile(
    r"\b(?:cả hai|hai người|hai bố con|hai cha con|hai mẹ con|họ)\s+"
    r"(?:(?:cùng|đồng thời) )?(?:buông|thả|rời) tay\b", re.I,
)
SCENE_NOTE = re.compile(
    rf"(?:^|[.;!?\n])\s*(?:(?:ở|trong|sang)\s+)?cảnh\s+"
    rf"(?!một\s+mình\b)(?:(?:thứ\s+)?{NUMBER}|đầu|cuối)\b", re.I,
)
OUTLINE_DIRECTION = re.compile(
    r"\b(?:chạm vào|ở đúng|gắn vào|đặt vào|chèn vào|viết) (?:câu|khối|dòng) cuối\b"
    r"|\b(?:mốc (?:cắt|dừng)|điểm cắt|điểm dừng của cảnh)\b|\b(?:chỉ dẫn|ghi chú) (?:cho |của )?writer\b", re.I,
)
STOP_BUTTON = re.compile(r"\b(?:bấm|nhấn|ấn) (?:vào )?(?:nút )?(?:dừng|ngừng)\b")
FIRST_SOUND = re.compile(r"\b(?:tiếng|âm thanh)(.{0,48}?) (?:đầu tiên\b.*?\b|bắt đầu )(?:vang|phát|cất)\b")
CONTACT = re.compile(r"^(.+?) (?:vừa )?chạm (?:vào )?(.+)$")
PLACEMENT = re.compile(r"\b(?:đặt|hạ) (.+?) (?:lên|xuống) ([^,.!?;]+)", re.I)
OBJECT_CLASSIFIER = re.compile(r"\b(?:chiếc|cái|cuốn|quyển|tờ) ")
CUT_JOIN = re.compile(r"[, ]+(?:(?:cho )?(?:đến|tới) khi|và|rồi) ", re.I)


def author_texts(context):
    return [context.idea, *context.constraints, *(answer.answer for answer in context.clarifications)]


def closing_quotes(context):
    return {quote for text in author_texts(context) for quote in final_lines(text)}


def _confirmed_clause(clause):
    # Keep source words (including a quoted question, prohibition or open state).
    # A hypothetical example remains in author_intent, never in mandatory events.
    from app.application.author_evidence import passages

    parts = tuple(passages("author", clause))
    if not any(not p.uncertain for p in parts):
        return ""
    for p in reversed(parts):
        if p.uncertain:
            clause = clause[:p.start].rstrip(" ,") + clause[p.end:]
    return clause.strip()


def scene_requirements(context, *, prose_only=False) -> dict[str, list[str]]:
    from app.application.author_evidence import scene_mask

    requirements: dict[str, list[str]] = {}
    idea = unicodedata.normalize("NFC", context.idea)
    for original in author_texts(context):
        text = unicodedata.normalize("NFC", original)
        headings = list(SCENE_HEADING.finditer(scene_mask(text)))
        for index, heading in enumerate(headings):
            end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
            clause = _confirmed_clause(text[heading.start():end].strip().rstrip(","))
            number = heading[1].casefold()
            if not clause or number.isdecimal() and (len(number) > 2 or not 1 <= int(number) <= 60):
                continue
            key = str(int(number) if number.isdecimal() else WORDS[number])
            if clause not in requirements.setdefault(key, []):
                requirements[key].append(clause)
    if not requirements:
        return prose_requirements(context, author_texts(context))
    if prose_only:
        return {}
    first = requirements.get("1", [])
    heading = SCENE_HEADING.search(scene_mask(idea))
    if first and heading and heading[1].casefold() in {"hai", "2"}:
        if opening := idea[:heading.start()].strip():
            first.insert(0, opening)
    for rule in tuple(first):
        if stop := STOP.search(normalized(rule)):
            setup = attempted_movement(context.idea, stop)
            if setup and not any(setup in text for text in first):
                first.insert(0, setup)
    if not heading and set(requirements) == {"1", "2"}:
        if lead := author_observation(context.idea, first, requirements["2"], author_texts(context)):
            requirements["2"].insert(0, lead)
        solo = [m[2] for rule in first for m in ONLY_CAST.finditer(unquoted(rule))]
        if len(solo) == 1 and (pair := solo_to_joint(context.idea, solo[0], first, requirements["2"])):
            for text, group in zip(pair, (first, requirements["2"])):
                if not any(contains(rule, normalized(text)) for rule in group):
                    group.insert(0, text)
    if request := opening_request(context.idea, requirements):
        requirements["1"].insert(0, request)
    if opening := opening_activity(context, requirements):
        if not any(opening.matches(line) for line in first):
            first.insert(0, opening.line)
    return requirements


def cut_instructions(context):
    locked = {}
    for original in author_texts(context):
        # Retain the qualifier before a heading when deciding whether it is binding.
        text = _confirmed_clause(unicodedata.normalize("NFC", original))
        if bilingual_ai_enabled():
            for event in ENGLISH_STOP.finditer(unquoted(text)):
                number = (event[1] or "final").casefold()
                key = str(WORDS.get(number, number))
                if event[0].strip() not in locked.setdefault(key, []):
                    locked[key].append(event[0].strip())
        matches = list(NUMBERED_SCENE.finditer(unquoted(text)))
        for index, match in enumerate(matches):
            limit = matches[index + 1].start() if index + 1 < len(matches) else len(text)
            clause = text[match.start():limit].strip()
            if CUT.search(unquoted(clause)) or ONLY_CAST.search(unquoted(clause)):
                number = match[1].casefold()
                if number.isdecimal() and (len(number) > 2 or not 1 <= int(number) <= 60):
                    continue
                key = str(int(number) if number.isdecimal() else WORDS[number])
                if clause not in locked.setdefault(key, []):
                    locked[key].append(clause)
        if not matches and (final_lines(text) or SCOPED_ACTION_STOP.search(unquoted(text))):
            locked.setdefault("final", []).append(text)
    return locked


def action_cuts(locks, *, include_hands=False):
    cuts = {}
    for key, clauses in locks.items():
        beats = [beat for clause in map(unquoted, clauses) for beat in (
            [stop for _, stop in NUMBERED_STOP.findall(clause)] + SCOPED_ACTION_STOP.findall(clause)
            + ([m[2] for m in ENGLISH_STOP.finditer(clause)] if bilingual_ai_enabled() else [])
        ) if include_hands or not any(hand_stop_match(cue, beat) for cue in HAND_STOPS)]
        if beats:
            cuts[key] = list(dict.fromkeys(beats))
    return cuts


def scene_action_cuts(cuts, index, total):
    from app.application.scene_evidence import named_release

    stops = list(cuts.get(str(index), []))
    if index == total:
        stops = list(dict.fromkeys([*stops, *cuts.get("final", [])]))
    if len(stops) < 2:
        return stops
    # Resolve shorthand only from another explicit cut for this very scene.
    releases = {s: m.groups() for s in stops if (m := named_release(s))}
    for stop, (who, item, target) in releases.items():
        if " " in item:
            continue
        names = {obj for actor, obj, dest in releases.values()
                 if (actor, dest) == (who, target) and obj.startswith(item + " ")}
        if len(names) == 1:
            stops.remove(stop)
    return stops


def story_cut_sources(context):
    requirements = scene_requirements(context)
    locks = cut_instructions(context)
    low, high = scene_count_bounds(context)
    # A synopsis and the separate instruction can name the very same final hand release.
    final = locks.get("final", [])
    if low == high == 2 and len(final) == 1 and (explicit := SCOPED_ACTION_STOP.match(final[0])):
        for cue in HAND_STOPS:
            if not (release := hand_stop_match(cue, normalized(explicit[1]))):
                continue
            actor = normalized(explicit[1])[:release.start()]

            def same_release(text):
                clause = SCOPED_ACTION_STOP.search(text)
                if clause and (other := hand_stop_match(cue, normalized(clause[1]))):
                    return normalized(clause[1])[:other.start()] == actor
                return False

            locks["2"] = [s for s in locks.get("2", []) if not same_release(s)]
            requirements["2"] = [SCOPED_ACTION_STOP.split(s)[0].strip() if same_release(s) else s
                                 for s in requirements.get("2", [])]
    return requirements, locks, low, high

def _mixed_sections(context, scope, stop, quote):
    """Split only a uniquely located action followed by the author's spoken ending."""
    first = " ".join(scope[0])
    middle = []
    for text in scope[1]:
        # An inline question belongs to the closing cue, never to both sections.
        for line in sentences(text):
            if quote in line:
                break
            middle.append(line)
    second = " ".join(middle)
    cue = next((c for c in HAND_STOPS if hand_stop_match(c, normalized(stop))), None)
    lines = sentences(unicodedata.normalize("NFC", context.idea))
    if cue and not SCENE_HEADING.search(context.idea):
        stops = [i for i, line in enumerate(lines) if performed_hand_stop(cue, line)]
        endings = [i for i, line in enumerate(lines) if quote in line]
        if len(stops) == len(endings) == 1 and stops[0] + 1 < endings[0]:
            i, end = stops[0], endings[0]
            actor = normalized(stop).split()[0]
            before = normalized(lines[i])
            named = before.startswith(actor + " ")
            pronoun = (i and contains(lines[i-1], actor)
                       and re.match(r"(?:cô|anh|cậu) ", before))
            if (named or pronoun) and not after_hand_stop([lines[i]], cue) and not re.search(
                    r'["“”]', lines[i]):
                start = int(bool(re.match(r"^phim ngắn .+?, tên ", lines[0], re.I)))
                first = " ".join(lines[start:i+1])
                second = " ".join(lines[i+1:end])
    # The ending stays with _closed_ending so that the named speaker and state survive.
    return {k: v for k, v in (("Beginning", first), ("Middle", second)) if 0 < len(v) <= 10000}


def authored_plan_sections(context):
    requirements, locks, low, high = story_cut_sources(context)
    cuts = action_cuts(locks, include_hands=True)
    if not cuts:
        return {}
    scope = [requirements.get(str(index), []) for index in range(1, low + 1)]
    if (low == high == 2 and all(scope) and set(cuts) == {"1"} and len(cuts["1"]) == 1
            and len(quotes := closing_quotes(context)) == 1):
        return _mixed_sections(context, scope, cuts["1"][0], next(iter(quotes)))
    if low != high or low < 2 or not all(scope) or any(
        len(scene_action_cuts(cuts, index, low)) != 1 for index in range(1, low + 1)
    ):
        return {}
    ending = [*scope[-1], *locks.get("final", [])]
    middle = [text for group in scope[1:-1] for text in group]
    if low == 2:
        middle, ending = [], [*locks.get("final", [])]
        for text in scope[-1]:
            marker = NUMBERED_STOP.search(text) or SCOPED_ACTION_STOP.search(text)
            middle.append(text[:marker.start()].strip() if marker else text)
            if marker:
                ending.insert(0, text[marker.start():].strip())
        if locks.get("final") and (parts := sentences(middle[-1])) and len(parts) > 1:
            if contact_placement(parts[-1], scene_action_cuts(cuts, low, low)[0]):
                middle[-1] = " ".join(parts[:-1])
                ending.insert(0, parts[-1])
    return {name: content for name, parts in zip(("Beginning", "Middle", "Ending"), (scope[0], middle, ending))
            if 0 < len(content := " ".join(filter(None, parts))) <= 10000}


def contact_placement(action, stop):
    cut, placed = CONTACT.fullmatch(normalized(stop)), PLACEMENT.search(action)
    if not cut or not placed:
        return None
    item, expected = (OBJECT_CLASSIFIER.sub("", normalized(value)) for value in (placed[1], cut[1]))
    prefix = normalized(action[:placed.start()])
    if item == "nó" and re.search(rf"\b(?:cầm|giữ|dùng)(?: cùng)? {re.escape(expected)} (?:rồi|và)$",
                                   OBJECT_CLASSIFIER.sub("", prefix)):
        item = expected
    if item != expected or re.search(r"\b(?:chưa|không|sắp|sẽ|định|muốn|chuẩn bị|hỏi|nhờ|yêu cầu)\b", prefix):
        return None
    surface, destination = (re.sub(r"\b(?:chỗ|vùng) có nắng\b", "phía sáng", normalized(value))
                            .replace(" ở phía ", " phía ").removeprefix("vùng mặt ").removeprefix("mặt ")
                            for value in (cut[2], placed[2]))
    # “vùng có nắng trên mặt kệ” identifies both the area and the supporting surface.
    if area := re.fullmatch(r"(phía (?:sáng|trái|phải)) trên (?:mặt )?([\w -]+)", destination):
        return placed if surface == f"{area[2]} {area[1]}" else None
    same_area = destination.startswith(("phía ", "vùng ", "chỗ ")) and surface.endswith(f" {destination}")
    # An unqualified placement on the named surface also completes contact.
    same_surface = surface.startswith(destination + " phía ")
    return placed if surface == destination or same_area or same_surface else None


def lift_feedback(index):
    return f"Cảnh {index}. Vật đã nhấc khỏi chỗ cũ. Giữ một lần nhấc trước khi đặt xuống."


def placement_actor(text, scene, *, fallback=()):
    names = cast_names([scene]) if getattr(scene, "characters", "") else fallback
    if len(names) == 1:
        # A completed placement can follow a gesture in the same sentence.
        return re.sub(r"(^|\b(?:rồi|và) )(?:cô|anh|cậu|ông|bà) (?=đặt |hạ )",
                      lambda m: m[1] + names[0] + " ", text, flags=re.I)
    return text


def plain_letters(text):
    return unicodedata.normalize("NFD", normalized(text).replace("đ", "d")).encode("ascii", "ignore").decode()


def carried_placement(action, stop, expected):
    """Resolve the object of ‘lấy … rồi đặt’ only within one uninterrupted action."""
    actor = normalized(stop[:expected.start()])
    item = re.split(r" (?:đã|đang) ", normalized(expected[1]), maxsplit=1)[0]
    destination = normalized(expected[2]).removeprefix("mặt ")
    text = OBJECT_CLASSIFIER.sub("", normalized(action)).rstrip(".! ")
    if re.search(r"\b(?:chưa|không|sẽ|định|sắp|muốn|chuẩn bị|nhờ|hỏi|nói|để)\b", text):
        return False
    return bool(re.fullmatch(
        rf"{re.escape(actor)} (?:nhấc|lấy|cầm|rút) {re.escape(OBJECT_CLASSIFIER.sub('', item))} "
        rf"(?:(?:từ|trong) (?:\w+ ){{1,4}})?(?:ra |lên )?(?:rồi |và )?"
        rf"(?:đặt|hạ) (?:nó )?(?:lên|xuống) (?:mặt )?{re.escape(destination)}", text,
    ))


def _repeats_adjacent_placement(action, stop):
    # A second, passive account of the same placement still consumes the cut.
    cue = re.fullmatch(rf"([\w -]+?) (?:đặt|hạ) (.+?) {ADJACENT} ([\w -]+)[.!]?", normalized(stop))
    if not cue:
        return False
    actor, item, where = map(re.escape, cue.groups())
    done = rf"(?:{actor} (?:nhẹ nhàng |khẽ )?(?:đặt|hạ) {item}|{item} (?:đã )?được (?:đặt|hạ))"
    match = re.match(rf"{done} {ADJACENT} {where}\b", normalized(action))
    if not match:
        return False
    # The surface may be qualified, but a different one or a question proves no repeat.
    tail = re.split(r"[,;]|\b(?:và|rồi|nhưng)\b", match.string[match.end():], maxsplit=1)[0].strip(" .!")
    destination = f"{cue[3]} {tail}"
    if any(other.startswith(cue[3] + " ") and (destination + " ").startswith(other + " ") for other in _CUT_OBJECTS):
        return False
    if re.search(r"\b(?:khác|thứ \w+|được không|chưa)\b|[?]", tail):
        return False
    if "bởi " in tail:
        return tail.split("bởi ", 1)[1] == cue[1]
    return True


def placement_prefix(action, stop, scene):
    # Carry the same actor across a posture change, never across another subject or an intention.
    motion = re.fullmatch(r"(([\w -]+?) (?:cúi người|cúi xuống|khom lưng)) (?:và|rồi) ((?:đặt|hạ) .+)", action, re.I)
    if motion:
        placed = normalized(f"{motion[2]} {motion[3]}").rstrip(".! ")
        if placed == normalized(placement_actor(stop, scene).split(",", 1)[0]).rstrip(".! "):
            return motion[1]


def repeats_placement(action, stop, scene=None):
    action, stop = (placement_actor(text, scene) for text in (action, stop))
    bare = [OBJECT_CLASSIFIER.sub("", text) for text in (action, stop)]
    if _repeats_adjacent_placement(*bare) or placement_prefix(action, stop, scene):
        return True
    placed, expected = PLACEMENT.search(action), PLACEMENT.search(stop)
    if not expected:
        return False
    if carried_placement(action, stop, expected):
        return True
    if not placed:
        return False
    actor = CUT_JOIN.split(normalized(action[:placed.start()]))[-1]
    owner = normalized(stop[:expected.start()])
    if actor != owner and not (getattr(scene, "characters", "") and len(cast_names([scene])) == 1
                               and plain_letters(actor) == plain_letters(owner)):
        return False
    objects = [OBJECT_CLASSIFIER.sub("", re.split(r" (?:đã|đang) ", normalized(event[1]), maxsplit=1)[0])
               for event in (placed, expected)]
    destination, surface = (normalized(event[2]).removeprefix("mặt ") for event in (placed, expected))
    return objects[0] == objects[1] and (destination + " ").startswith(surface + " ")


def unaccented_repeat(text, beat):
    # A replacement can lose all accents before the canonical final line is appended.
    if (not text.isascii() and "dat " not in text) or beat.isascii() or "đặt " not in beat:
        return False
    folded = plain_letters(beat)
    text = plain_letters(text)
    phrase = folded.split("dat ", 1)[-1].replace(" xuong ", " ")
    if re.search(r"\b(?:chua|khong|sap|se|dinh|chuan bi)\b", text):
        return False
    return bool(re.search(r"\bdat " + re.escape(phrase) + r"\b", text.replace(" xuong ", " ")))


def repeats_cut(action, stop):
    """Match literal and narrowly recognizable Vietnamese variants of a performed cut."""
    text = normalized(action).rstrip(".!? ")
    beat = normalized(stop)
    parts = CUT_JOIN.split(text, maxsplit=1)
    if len(parts) == 2 and parts[1] == beat:
        return not re.search(r"\b(?:định|muốn|sẽ)\b", parts[0])
    modifiers = r"\b(?:vừa|nhanh chóng|lập tức) |(?<=dừng )(?:nỗ lực|việc) "
    plain_text, plain_beat = (re.sub(modifiers, "", value) for value in (text, beat))
    if plain_text == plain_beat or contact_placement(action, stop) or unaccented_repeat(text, beat):
        return True
    principal, *state = re.split(r" và (?=giữ\b|vẫn\b|còn\b|chưa\b)", plain_beat, maxsplit=1)
    if state and OBJECT_CLASSIFIER.sub("", plain_text) == OBJECT_CLASSIFIER.sub("", principal):
        return True
    before = STOP_BUTTON.search(plain_beat)
    after = STOP_BUTTON.search(plain_text)
    if before and after:
        target = re.split(r"[,;]|\b(?:theo|rồi|và|trên|ở|khi|lúc|sau|để)\b",
                          plain_beat[before.end():], maxsplit=1)[0].strip()
        return (plain_beat[:before.start()] == plain_text[:after.start()]
                and (not target or plain_text[after.end():].lstrip().startswith(target)))
    expected = FIRST_SOUND.search(beat)
    actual = FIRST_SOUND.search(text)
    return bool(expected and actual and expected[1].strip() in ("", actual[1].strip())
                and not re.search(r"\b(?:chưa|không|sắp|sẽ)\b", text[:actual.end()]))


def has_cut_direction(actions):
    return any(OUTLINE_DIRECTION.search(action) or SCOPED_ACTION_STOP.match(action) or SCENE_NOTE.search(action)
               for action in (unicodedata.normalize("NFC", item) for item in actions))


# Compare a complete, affirmative event, never fragments or a model's own verdict.
# Unrecognized actions keep the exact-match requirement. No rewriting of stored text.
_CUT_OBJECTS = {"cửa": "door", "cửa sổ": "window", "sách": "book", "hộp": "box",
                "ngăn kéo": "drawer", "cổng": "gate", "vali": "suitcase", "phong bì": "envelope"}


def _cut_event(text):
    match = re.fullmatch(r"([\w -]+?) (mở|đóng) (?:(?:chiếc|cái|cuốn|quyển) )?([\w ]+)", text)
    if match and match[3] in _CUT_OBJECTS:
        return "vi", match[1], "opens" if match[2] == "mở" else "closes", _CUT_OBJECTS[match[3]]
    match = re.fullmatch(r"([\w -]+?) (opens|closes) the (\w+)", text)
    if match and match[3] in _CUT_OBJECTS.values():
        return "en", *match.groups()


def _placement_with_gesture(beat, scene):
    """Allow a preparatory bend by the same actor. Keep the full action and its end state."""
    match = re.fullmatch(r"([\w -]+?) ((?:đặt|hạ) .+)", beat)
    if match and getattr(scene, "characters", "") and match[1] in map(normalized, cast_names([scene], joined=True)):
        return re.compile(rf"{re.escape(match[1])} (?:khẽ )?cúi (?:người(?: xuống)?|xuống) "
                          rf"(?:rồi|và) {re.escape(match[2])}")


def solo_cast(rules):
    return tuple(normalized(who) for rule in rules for _, who in ONLY_CAST.findall(unquoted(rule)))


def _held_placement(action, beat, scene, solo, number):
    """Read the two performed beats, keeping the entire final clause as the cut."""
    from app.application.scene_observations import collect

    if " cầm " not in action or not getattr(scene, "characters", ""):
        return False
    cast = tuple(map(normalized, cast_names([scene])))
    cue = re.fullmatch(r"([\w -]+?) ((?:đặt|hạ) .+)", beat)
    if not cue or not action.endswith(" " + cue[2]):
        return False
    owner = cue[1]
    if owner not in cast:
        if len(cast) != 1 or cast != solo or normalized(placement_actor(beat, scene)) != f"{cast[0]} {cue[2]}":
            return False
        owner = cast[0]
    actor = re.escape(owner)
    beats = list(collect(action, number, cast, "action", None))
    if len(beats) != 2:
        return False
    hold, place = beats
    if (hold.after != "held" or place.after != "placed" or hold.actors != (owner,) or place.actors != (owner,)
            or place.link != "then" or not re.fullmatch(ADJACENT + r" [\w -]+", place.destination)
            or not place.item or not re.fullmatch(handled_item(place.item), hold.item)):
        return False
    # No intervening actor, unparsed action or trailing prose.
    return bool(re.fullmatch(
        rf"{actor} (?:khẽ )?cầm (?:lấy )?(?:chiếc |cái )?{re.escape(hold.item)},? (?:rồi|và) "
        rf"(?:(?:{actor}|{re.escape(cue[1])}) )?", action[:place.offset]))


def _last_clause(action, beat, scene):
    if not beat or not action.endswith(beat) or not getattr(scene, "characters", ""):
        return False
    prefix = action[:-len(beat)]
    if CONTACT.fullmatch(beat):
        prefix = re.sub(rf"\b(?:{SURFACE})?(?:{OBJECT_CLASSIFIER.pattern})?$", "", prefix)
        prefix = re.sub(r"\b(?:lúc này|hạ|đặt|đưa|đẩy|kéo) $", "", prefix)
    join = re.search(r"(?:, |,? (?:rồi|và|sau đó|(?:(?:cho )?(?:đến|tới)|đúng|ngay) (?:khi|lúc)) )$", prefix)
    if not join:
        return False
    lead = prefix[:join.start()]
    if (NON_EVENT.search(lead) or re.search(r"\b(?:sắp|tính|rằng|nhắn|khi|mơ|thuật lại|bị cấm|kịch bản)\b|[:?!]", lead)
            or contains(lead, beat) or repeats_cut(lead, beat) or repeats_placement(lead, beat, scene)):
        return False
    names = [normalized(name) for name in cast_names([scene], joined=True)]
    actor = next((name for name in names if lead.startswith(name + " ")), None)
    if not actor or any(contains(lead, n) for n in names if n != actor):
        return False
    if re.search(r"\bcầm\b", lead) and PLACEMENT.search(beat):
        return False  # Only _held_placement may link a grip to an adjacent placement.
    return not any(beat.startswith(n + " ") for n in names if n != actor)


def action_cut_problems(scenes, cuts, target, *, locks=None):
    if not cuts:
        return []
    problems = []
    actions_by_scene = [[normalized(action).rstrip(".!? ") for action in motion_steps(sentences(scene.action))] for scene in scenes]
    expected = [set(map(normalized, scene_action_cuts(cuts, index, len(scenes)))) for index in range(1, len(scenes) + 1)]
    for index, actions in enumerate(actions_by_scene, 1):
        if target is not None and target != index:
            continue
        # Keep questions distinct from completed actions even after punctuation folding.
        questions = {i for i, line in enumerate(sentences(scenes[index - 1].action)) if line.endswith("?")}
        for stop in scene_action_cuts(cuts, index, len(scenes)):
            beat = normalized(stop)
            scene = scenes[index - 1]
            rules = (locks or {}).get(str(index), []) + ((locks or {}).get("final", []) if index == len(scenes) else [])
            solo = solo_cast(rules)
            named = beat
            if len(solo) == 1:
                # Missing cast is independently rejected. Do not also reject the correct named action.
                named = normalized(placement_actor(beat, scene, fallback=solo))
            gesture = _placement_with_gesture(named, scene)
            event = _cut_event(beat) if bilingual_ai_enabled() else None

            def equivalent(action):
                if (named != beat and action == named) or (gesture and gesture.fullmatch(action)):
                    return True
                if _held_placement(action, beat, scene, solo, index):
                    return True
                other = _cut_event(action) if event else None
                return bool(other and event[0] != other[0] and event[1:] == other[1:])

            matched = actions and len(actions) - 1 not in questions and (
                actions[-1] == beat or _last_clause(actions[-1], beat, scene) or (equivalent(actions[-1]) and (
                    not event or event[1] in map(normalized, cast_names([scenes[index - 1]])))))
            if not matched or any(equivalent(action) or repeats_cut(action, stop)
                                  or repeats_placement(action, stop, scenes[index - 1])
                                  for i, action in enumerate(actions[:-1]) if i not in questions):
                problems.append(f"Cảnh {index}. Hãy dùng đúng mốc kết ‘{stop}’ một lần, ở cuối diễn tiến.")
            elif any((beat in other or any(map(equivalent, other))) and beat not in assigned
                     and not any(map(equivalent, assigned)) for other, assigned in zip(actions_by_scene, expected)):
                problems.append(f"Cảnh {index}. Hãy bỏ mốc kết ‘{stop}’ khỏi cảnh khác.")
    return problems


NEXT_GESTURE = re.compile(
    r"\b(?:rồi|sau đó|tiếp đó)\b|(?:[,;]\s*|\bvà |^ (?=[A-ZĐÀ-ÖØ-ÞĂÂÊÔƠƯẠ-Ỹ]))"
    r"(?:(?:[A-ZĐÀ-ÖØ-ÞĂÂÊÔƠƯẠ-Ỹ]\w*|cô|anh|ông|bà|cậu|mẹ|cha|ba) ){0,3}"
    rf"(?:(?:{HAND_USE} )?(?<!Khóa )(?:kéo|giật)|nhìn|bước|quay|nói|đáp|hỏi|trả lời|"
    r"thở|cười|ngồi|đứng|dừng tay|(?:buông|thả|rời)(?: hẳn| nhẹ)? tay|ngẩng|cúi|gật|lắc)\b"
)


def after_hand_stop(actions, cue):
    # Locate the performed beat, including when the model substituted a release for a stop.
    for rule in sorted(HAND_STOPS, key=lambda rule: rule != cue):
        for i, line in enumerate(actions):
            line = unicodedata.normalize("NFC", re.sub(r'“[^”]*”|"[^"]*"', "", line))
            if not performed_hand_stop(rule, line):
                continue
            line = " ".join(line.split())
            tail = line[hand_stop_match(rule, line).end():]
            if extra := NEXT_GESTURE.search(tail):
                return i + 1, tail[extra.start():].strip(" ,;")
            if i + 1 < len(actions):
                return i + 1, unicodedata.normalize("NFC", actions[i + 1])
            return None
    return None


def hand_stop_problem(actions, stop, cue, scene, texts, cast):
    actions = [re.sub(r'“[^”]*”|"[^"]*"', "", line) for line in actions]
    actions = hand_events(actions, stop)
    matches = [i for i, action in enumerate(actions) if performed_hand_stop(cue, action)]
    if matches != [len(actions) - 1]:
        return True
    ending = normalized(actions[-1])
    names = [normalized(name) for name in cast_names([scene])]
    hand = hand_stop_match(cue, ending)
    start = ending[:hand.start()].strip()
    if COLLECTIVE_RELEASE.search(stop) and not COLLECTIVE_RELEASE.search(ending):
        pair = start.removesuffix(" cùng")
        if len(names) != 2 or set(pair.split(" và ")) != set(names):
            return True
    actor = next((name for name in names if normalized(stop).startswith(name + " ")), None)
    if not actor:
        return False
    if ending.startswith("bàn tay ") and not re.match(rf"bàn tay (?:của )?{re.escape(actor)}\b", ending):
        return True
    start = re.split(r"[,;]\s*|\b(?:rồi|và) ", start)[-1]
    # A change from a mechanical subject to the actor must be explicit.
    if hand.start() != cue.search(ending).start() and not re.match(rf"^{re.escape(actor)}\b", start):
        return True
    if any(name != actor and re.fullmatch(re.escape(name) + r"(?: (?:khẽ|nhẹ nhàng|chậm rãi))?", start)
           for name in map(normalized, cast)):
        return True
    if not re.search(rf"\b(?:{re.escape(actor)}|cô|anh|cậu) (?:{HAND_USE} )?(?:kéo|giật) (?:hai|2) lần\b",
                     normalized(" ".join(texts))):
        return False
    return pull_count(actions, actor) != 2


def numbered_conflict(requirements, index, text, *, blocks=None, changed=None):
    from app.application.author_evidence import passages
    from app.application.intent_events import evaluate

    rules = [row for key, lines in requirements.items() for line in lines
             for row in passages("author", line) if str(row.scene) == key and not row.uncertain]
    if not rules:
        return
    actual = (passages("action", text, scene=index) if blocks is None else
              (p for b in blocks if b.kind == "action" for p in passages(b.id, b.text, scene=index)))
    if evaluate(rules, actual, changed=changed).conflict:
        return f"Cảnh {index}. Kiểm tra lại người, vật và hành động đã chốt trong brief."


def outline_cut_problem(context, scenes, *, target=None, transitions=None, decisions=None, defer_uncertain=False, resolved=None):
    return _check_outline(context, scenes, target=target, transitions=transitions, decisions=decisions,
                          defer_uncertain=defer_uncertain, resolved=resolved)


def manual_outline_check(context, scenes):
    """Collect only explicitly classified warnings. Any remaining failure takes precedence."""
    warnings: dict[str, str] = {}
    problem = _check_outline(context, scenes, warnings=warnings)
    return problem, warnings


def _check_outline(context, scenes, *, target=None, transitions=None, decisions=None,
                   defer_uncertain=False, resolved=None, warnings=None):
    low, high = scene_count_bounds(context)
    from app.application.scene_timing import last_timed_scene
    requirements = scene_requirements(context)
    required = last_timed_scene(requirements)
    if target is None and required > len(scenes):
        return f"Thiếu cảnh {required} có thời lượng do tác giả chốt."
    if target is None and not low <= len(scenes) <= high:
        message = f"Dàn cảnh có {len(scenes)} cảnh. Brief yêu cầu {low}–{high} cảnh."
        if warnings is None or not scenes or len(scenes) > high:
            return message
        warnings["scene_count_below_minimum"] = message
    if scenes and target in (None, 1) and (problem := opening_problem(context, requirements, scenes[0])):
        return problem
    if defer_uncertain and decisions is None:
        raise ValueError("Deferral requires a decision sink")
    if issue := outline_sequence_problem(requirements, author_texts(context), scenes,
                                         target=target, transitions=transitions, decisions=decisions, resolved=resolved):
        if not defer_uncertain or decisions[-1].verdict != "UNCERTAIN":
            return issue
    texts = [unicodedata.normalize("NFC", text) for text in author_texts(context)]
    quotes = closing_quotes(context)
    locks = cut_instructions(context)
    cuts = action_cuts(locks)
    hand_cuts = action_cuts(locks, include_hands=True)
    from app.application.scene_motion import motion_problem
    if issue := motion_problem(context, scenes, target=target, transitions=transitions, requirements=requirements,
                               cuts=hand_cuts, decisions=decisions, defer_uncertain=defer_uncertain, resolved=resolved):
        return issue
    if len(quotes) > 1:
        return "Brief có nhiều câu kết được khóa. Hãy chốt một câu kết trước khi sang Writer."
    locations = persistent_locations(texts)
    for index, scene in enumerate(scenes, 1):
        if target is not None and target != index:
            continue
        link = transitions.get(scene.id, "") if transitions else ""
        if damage := damaged_field(scene, link, texts):
            return f"Cảnh {index}. Kiểm tra ký tự bất thường trong {damage[0]} trước khi viết."
        cues = locks.get(str(index), []) + (locks.get("final", []) if index == len(scenes) else [])
        if conflict := numbered_conflict(requirements, index, scene.action):
            return conflict
        if state := displaced_pair(cues, scene.action):
            return f"Cảnh {index}. Giữ {state} trước điểm dừng, không đặt sang bên cạnh."
        for location in locations:
            visible = location.assess(scene.action)
            link = (transitions or {}).get(scene.id, "")
            if visible is False or (index == 1 and not visible) or location.assess(link) is False:
                return f"Cảnh {index}. Giữ vị trí đã chốt trước điểm dừng: {location.state}."
        for text in locks.get(str(index), []):
            for _, who in ONLY_CAST.findall(unquoted(text)):
                if [normalized(name) for name in cast_names([scene])] != [normalized(who)]:
                    return f"Cảnh {index} chỉ có {who.strip()} theo brief. Hãy kiểm tra nhân vật của cảnh."
        actions = sentences(scene.action)
        if quotes:
            quote = next(iter(quotes))
            if index < len(scenes) and quote in scene.action:
                return f"Cảnh {index} dùng câu khóa của cảnh cuối. Hãy giữ câu đó ở đúng cảnh."
            if index == len(scenes):
                try:
                    actions, _ = _split_closing(scene.action, quote, cast_names([scene]), texts)
                except SceneSourceConflict as error:
                    return f"Cảnh {index}. {error}"
        if scene_action_cuts(cuts, index, len(scenes)) and any(
            line.isascii() and len(line.split()) >= 6
            and re.search(r"\b(?:buoc (?:vao|ra)|nhin thay|di chuyen|ha tay|nhac len)\b", normalized(line))
            for line in actions
        ):
            return f"Cảnh {index}. Viết lại diễn tiến tiếng Việt có dấu trước mốc dừng."
        try:
            check_coordination(texts, index - 1, scene, requirements.get(str(index), []))
        except SceneSourceConflict as error:
            return f"Cảnh {index}. {error}"
        if index == len(scenes) == 2 and shared_pull(context.idea, requirements):
            if pulls_container_in_trial(actions):
                return "Cảnh 2. Hai người cùng kéo thử con trượt của khóa. Có thể giữ túi, không kéo thử cả túi."
            if pushes_instead(actions):
                return "Cảnh 2. Giữ lần kéo thử cùng nhau, đừng thay bằng đẩy con trượt."
        if has_cut_direction(actions):
            return f"Cảnh {index}. Hãy bỏ chỉ dẫn viết hoặc điểm cắt khỏi phần diễn tiến."
        if (scene_action_cuts(cuts, index, len(scenes)) and film_duration(context.idea, context.constraints)
                and any('“' in action or '"' in action for action in actions)):
            return f"Cảnh {index}. Hãy mô tả ý lời nói trong dàn cảnh để Writer viết câu thoại."
        stops = scene_action_cuts(hand_cuts, index, len(scenes))
        if any(repeated_lift(scene, placement_actor(stop, scene)) for stop in stops):
            return lift_feedback(index)
        for cue in HAND_STOPS:
            for stop in stops:
                if not hand_stop_match(cue, stop):
                    continue
                actor = next((normalized(n) for n in cast_names([scene])
                              if normalized(stop).startswith(normalized(n) + " ")), None)
                pull_error = actor and zipper_pull_problem(actions, actor, texts)
                instruction = ("Giữ đúng người kéo con trượt của khóa hai lần trước khi dừng tay. Đếm số lần, giữ đúng vật."
                               if pull_error else "Giữ đúng người và số lần thao tác trước mốc.")
                # A pause on approach cannot mark the end of a joint release.
                if COLLECTIVE_RELEASE.search(stop) and not any(performed_hand_stop(cue, a) for a in actions):
                    return f"Cảnh {index}. Viết rõ cả hai buông tay ở mốc ‘{stop}’."
                if overrun := after_hand_stop(actions, cue):
                    line, tail = overrun
                    message = (f"Cảnh {index}, câu {line}. Kết cảnh ngay khi {stop}. "
                               f"Bỏ phần sau mốc “{tail[:160]}”. {instruction}")
                    if warnings is None:
                        return message
                    warnings.setdefault("cut_point", message)
                if pull_error:
                    return f"Cảnh {index}. {instruction}"
                if hand_stop_problem(actions, stop, cue, scene, texts, cast_names(scenes, joined=True)):
                    message = f"Cảnh {index}. Hãy giữ đúng người, số lần thao tác và kết cảnh ngay khi {stop}."
                    if warnings is None:
                        return message
                    warnings.setdefault("cut_point", message)
                if problem := placement_issue(scene, stop, texts):
                    return f"Cảnh {index}. {problem.message} Giữ mốc cuối ‘{stop}’."
    for index, (left, right) in enumerate(zip(scenes, scenes[1:]), 1):
        if transitions and target in (None, index):
            if who := repeated_entry(transitions.get(left.id, ""), right):
                return (f"Cảnh {index}. Nhịp nối lặp hành động của {who} ở đầu cảnh {index + 1}. "
                        "Bỏ hành động lặp khỏi nhịp nối, giữ diễn tiến của cảnh sau.")
        if target in (None, index + 1) and left.action.strip() and right.action.strip():
            from app.application.scene_assembly import entry_problem
            if issue := entry_problem(index + 1, left, right, texts):
                return issue
            last = normalized(sentences(left.action)[-1]).rstrip(".!?")
            opening = normalized(sentences(right.action)[0])
            if (any(performed_hand_stop(cue, last) for cue in HAND_STOPS)
                    and re.match(rf"^{re.escape(last)}(?:[.,;!?]| (?:rồi|và) |$)", opening)
                    and any(hand_stop_match(c, beat) for beat in hand_cuts.get(str(index), ()) for c in HAND_STOPS)):
                return (f"Cảnh {index + 1}. Câu đầu lặp mốc dừng tay ở cảnh {index}. "
                        "Bắt đầu từ trạng thái sau mốc.")
    references = []
    issue = dependency_problem(scenes, requirements, target, transitions, idea=context.idea, references=references)
    if issue:
        # A missing setup can mask a second error in the very same scene. Report
        # borrowed actions on retry without invalidating their intended scene.
        if target and target < len(scenes):
            later = {n: rules for n, rules in requirements.items() if int(n) > target}
            extra = dependency_problem(scenes, later, target, transitions)
            if extra and extra != issue:
                return issue + " " + extra
        return issue
    problems = action_cut_problems(scenes, cuts, target, locks=locks)
    if problems:
        message = " ".join(problems)
        if warnings is None:
            return message
        warnings.setdefault("cut_point", message)
    if references:
        if decisions is not None:
            decisions.extend(references)
        if not defer_uncertain:
            return references[0].message
    return None


def align_production_scene_count(draft, context, language):
    for section in draft.sections:
        if section.title == "Production Notes":
            section.content = production_text(section.content, context, language)
    return draft


def production_text(text, context, language):
    low, high = scene_count_bounds(context)
    if (low, high) == (1, 60):
        return text
    empty = context.model_copy(update={"constraints": [], "clarifications": []})
    lines = re.split(r"(?<=[.!?])\s+|\n+", text)
    compatible = []
    for line in lines:
        try:
            notes_low, notes_high = scene_count_bounds(empty.model_copy(update={"idea": line}))
        except SceneCountConflict:
            continue
        if max(low, notes_low) <= min(high, notes_high):
            compatible.append(line)
    if len(compatible) != len(lines):
        if language == "Vietnamese":
            specification = f"Đúng {low} cảnh." if low == high else f"Từ {low} đến {high} cảnh."
        else:
            specification = f"Exactly {low} scenes." if low == high else f"{low}–{high} scenes."
        return " ".join([specification, *compatible]).strip()
    return text
