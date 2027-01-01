"""Compare a physical change with its assigned scene and actual position, including after editing."""
import re

from app.application.author_sequence import unquoted
from app.application.review_opposition import normalized
from app.application.scene_evidence import _release_target, missing_placement, named_release, observations
from app.application.scene_observations import collect
from app.application.scene_sequence import SequenceDecision, SequenceViolation
from app.application.screenplay_composition import cast_names


def _decision(status, reason, rule, beat, message=""):
    source = beat.source
    block = source.blocks[0] if source.blocks else None
    return SequenceDecision(status, reason, source.scene, rule, source.text,
                            "blocks" if block else source.source_ref, block,
                            f"Cảnh {source.scene}. {message}" if message else "", "order", reason)


def _carries(beat, who, item, previous=None):
    if beat.item == item:
        return True
    vessel, _, contents = item.partition(" ")
    if beat.item != "phần" or not contents or beat.actors != (who,):
        return False
    # A portion can refer to the vessel just lifted by the same actor.
    # Never bridge a sentence, a block, or an intervening action.
    if (previous and previous.source == beat.source and beat.link == "then"
            and previous.actors == beat.actors and previous.item == item
            and previous.change == "lifted" and previous.mode == "performed"):
        return True
    divided = rf"\b{re.escape(who)} chia {re.escape(contents)} (?:vào|ra) (?:hai|2) {re.escape(vessel)}\b"
    lead = beat.source.text[:beat.offset - beat.source.start]
    return bool(re.search(divided, unquoted(normalized(lead))))


def _requested_delivery(scene, sources, who, item, target, number, recipient):
    """Distinguish an authored transfer from an optional slide on the same surface."""
    cast = tuple(map(normalized, cast_names([scene], joined=True))) or (who, recipient)
    for text in sources:
        for beat in collect(text, None, cast, "requirement", None):
            if beat.source.uncertain or beat.source.scene not in (None, number):
                continue
            if beat.actors != (who,) or beat.mode != "performed" or beat.change != "moving":
                continue
            if not re.fullmatch(rf"(?:về phía|tới|đến) (?:trước (?:mặt )?)?{target}", beat.destination):
                continue
            if _carries(beat, who, item):
                return True
    return False


def _approach(scene, sources, stop, release, events, *, blocks=(), approved=None, number=1):
    who, item, recipient = release.groups()
    target = _release_target(scene, who, recipient, [unquoted(normalized(s)) for s in sources])
    # When a cast field is blank the release still names both roles. Use only
    # an explicit subject for the slide, never infer a lone actor from a pronoun.
    if not blocks and not cast_names([scene]) and any(
            b.verb in {"đẩy", "kéo"} and b.item == item
            and normalized(b.source.text).startswith(who + " ") for b in events):
        events = collect(scene.action, number, (who, recipient), "action", None)
    # In “X after Y”, Y happened first. Do not reorder different sentences or blocks.
    events = list(events)
    for i in range(1, len(events)):
        a, b = events[i-1:i+1]
        if (b.link == "after" and b.source == a.source and a.item == b.item == item
                and {a.change, b.change} == {"moving", "placed"}):
            events[i-1], events[i] = b, a
    verbs = {"đưa", "mang", "chuyển"}
    if any(b.verb in {"đẩy", "kéo"} and b.item == item for b in events):
        if _requested_delivery(scene, sources, who, item, target, number, recipient):
            verbs.update(("đẩy", "kéo"))
    approaches = [b for i, b in enumerate(events) if b.verb in verbs
                  and _carries(b, who, item, events[i - 1] if i else None)
                  and b.mode in {"performed", "ongoing"} and b.destination.startswith(("về phía ", "tới ", "đến "))
                  and (not b.actors or b.actors == (who,))]
    if not approaches:
        if approved is not None:
            original = _approach(approved, sources, stop, release, observations(approved, number), number=number)
            if original and original.verdict == "PASS":
                return SequenceDecision("FAIL", "missing_action", original.scene, stop, "", "blocks",
                                        message="Thiếu hành động đưa vật đến người nhận trong bản đã duyệt.",
                                        code="order", detail="missing_action")
        return
    move = approaches[-1]
    manner = r"(?: (?:thật |một cách )?(?:nhẹ nhàng|chậm rãi|cẩn thận))?$"
    goal = re.compile(rf"\btrước (?:mặt )?{target}{manner}")
    if not move.actors:
        return _decision("UNCERTAIN", "actor", stop, move, "Chưa rõ ai đưa vật tới người nhận.")
    if not (re.fullmatch(rf"(?:về phía|tới|đến) {target}{manner}", move.destination) or goal.search(move.destination)):
        return _decision("FAIL", "recipient", stop, move, f"Giữ đúng hướng đưa {item} về phía {recipient}.")
    # A slide completed at the required position can keep contact with the surface.
    # A direction ("towards") or unfinished motion cannot establish arrival.
    arrived = (move.verb in {"đẩy", "kéo"} and move.mode == "performed"
               and move.destination.startswith(("tới ", "đến ")) and goal.search(move.destination))
    placed = move if arrived else None
    end = None
    for i in range(events.index(move) + 1, len(events)):
        beat = events[i]
        if beat.change == "released" and beat.item in {item, item.split()[0]} and beat.mode == "performed":
            if end:
                return _decision("FAIL", "repeated_action", stop, beat, f"Chỉ buông tay một lần ở mốc {stop}.")
            if beat.actors != (who,):
                return _decision("FAIL" if beat.actors else "UNCERTAIN", "actor", stop, beat,
                                 f"Kiểm lại người buông tay ở mốc ‘{stop}’.")
            end = beat
            continue
        if end:
            continue
        refers_back = placed and events[i-1] is placed and beat.item == "nó"
        if beat.mode != "performed":
            continue
        if placed and beat.change in {"moving", "lifted", "placed"} and " " in item:
            short = item.split()[0]
            if beat.item in {short, short + " ấy"}:
                # Only resolve an abbreviation within this action track.
                if any(b.mode == "performed" and b.item.startswith(short + " ")
                       and b.item not in {item, short + " ấy"} for b in events[:i]):
                    return _decision("UNCERTAIN", "object", stop, beat,
                                     f"Chưa rõ có phải {item} vừa đặt hay không.")
                refers_back = True
        if beat.item != item and not refers_back:
            continue
        if placed and beat.change in {"moving", "lifted", "placed"}:
            return _decision("FAIL", "repeated_action", stop, beat,
                             f"Giữ {item} ở đúng chỗ sau khi đặt và trước khi buông tay.")
        if beat.change != "placed" or (beat.link == "parallel" and beat.source == move.source):
            continue
        if not beat.actors:
            return _decision("UNCERTAIN", "actor", stop, beat, "Chưa rõ ai đặt vật xuống trước khi buông.")
        if beat.actors != (who,):
            return _decision("FAIL", "actor", stop, beat, f"Giữ đúng người đặt {item} trước khi buông.")
        placed = beat
    if placed and goal.search(placed.destination):
        if blocks and (not end or end.source.blocks != (len(blocks),)
                       or blocks[-1].text[end.source.end:].strip() or missing_placement(scene, stop, sources)):
            return _decision("FAIL", "closing_cue", stop, end or move, f"Dừng đúng lúc {stop}.")
        return _decision("PASS", "placed", stop, placed)
    if placed:
        return _decision("FAIL", "recipient", stop, placed,
                         f"Đã có thao tác đặt. Ghi rõ đích đặt {item} trước {recipient} rồi mới buông tay.")
    return _decision("FAIL", "missing_action", stop, move,
                     f"Sau khi đưa {item}, cần một hành động {who} đặt {item} trước {recipient} "
                     f"rồi mới tới mốc ‘{stop}’.")


def _barrier(beat):
    direction = beat.destination.removeprefix("lên ").removeprefix("vượt ")
    if direction.startswith("qua "):
        # Crossing the same threshold in either direction consumes the later action.
        return re.split(r" (?:sang|ra|vào|về|tới|đến|bên|ở) ", direction[4:], maxsplit=1)[0]


def _same_boundary(through, expected, track):
    if through == expected:
        return True
    # Resolve a named part of a boundary only through an explicit local relation.
    return bool(through) and f" {through} của {expected} " in track


def _future_crossings(number, rules):
    def crossings(n):
        for text in rules.get(str(n), ()):
            for cue in collect(text, n, (), "requirement", None):
                if (cue.item and cue.change in {"moving", "lifted"} and cue.mode == "performed"
                        and _barrier(cue)):
                    yield cue

    current = {(c.item, _barrier(c)) for c in crossings(number)}
    for cue in crossings(number + 1):
        if (cue.item, _barrier(cue)) not in current:
            yield cue


def _early_crossing(scene, events, future, link):
    cast = tuple(map(normalized, cast_names([scene], joined=True)))
    track = " " + " ".join(re.findall(r"\w+", unquoted(normalized(scene.action)))) + " "
    number = future.source.scene - 1
    expected = _barrier(future)
    for beat in (*events, *collect(link, number, cast, "transition", None)):
        if (beat.change not in {"moving", "lifted"} or beat.mode != "performed"
                or not (beat.item == future.item or beat.item.startswith(future.item + " "))
                or not (through := _barrier(beat)) or not _same_boundary(through, expected, track)):
            continue
        raw = unquoted(normalized(beat.source.text[beat.offset - beat.source.start:]))
        if re.search(r"\bnhưng (?:vẫn )?(?:(?:bị )?(?:kẹt|vướng)(?=[.,;!]|$| (?:ở|tại) )|(?:chưa|không) (?:thể )?(?:vượt )?qua)\b", raw):
            continue
        if not beat.actors:
            return _decision("UNCERTAIN", "actor", future.source.text, beat,
                             "Chưa rõ ai đã chuyển vật qua ranh giới trước thời điểm yêu cầu.")
        return _decision("FAIL", "early_action", future.source.text, beat,
                         f"Giữ việc chuyển {future.item} qua {expected} ở cảnh {number+1}, "
                         "sau thao tác đã chốt. Quay về sau đó vẫn là vượt mốc.")


def motion_decisions(context, scenes, *, target=None, transitions=None, blocks=(), requirements=None, cuts=None,
                     approved=None):
    from app.application.outline_cuts import (
        action_cuts, author_texts, cut_instructions, scene_action_cuts, scene_requirements,
    )
    from app.application.scene_prerequisites import prerequisites
    if requirements is None:
        requirements = scene_requirements(context)
    if cuts is None:
        cuts = action_cuts(cut_instructions(context), include_hands=True)
    for n, scene in enumerate(scenes, 1):
        if target is not None and n != target:
            continue
        stops = scene_action_cuts(cuts, n, len(scenes))
        yield from prerequisites(scene, n, requirements.get(str(n), []), stops, approved)
        releases = [(stop, r) for stop in stops if (r := named_release(stop))]
        future = list(_future_crossings(n, requirements))
        if not future and not releases:
            continue
        if blocks:
            names = tuple(map(normalized, cast_names([scene], joined=True)))
            events = tuple(b for idx, block in enumerate(blocks, 1) if block.kind == "action"
                           for b in collect(block.text, n, names, "action", idx))
        else:
            events = observations(scene, n)
        for cue in future:
            if decision := _early_crossing(scene, events, cue, (transitions or {}).get(scene.id, "")):
                yield decision
        for stop, release in releases:
            if decision := _approach(scene, author_texts(context), stop, release, events, blocks=blocks,
                                     approved=approved, number=n):
                yield decision


def motion_problem(context, scenes, *, decisions=None, defer_uncertain=False, resolved=None, **scope):
    results = list(motion_decisions(context, scenes, **scope))
    # Check assignments on the complete candidate, after any focused cut repair.
    if "requirements" in scope:
        from app.application.scene_review import assigned_decisions
        results.extend(assigned_decisions(scope["requirements"], scenes, target=scope.get("target"),
                                           blocks=scope.get("blocks"), cuts=scope.get("cuts")))
    if decisions is not None:
        decisions.extend(results)
    for status in ("FAIL", "UNCERTAIN"):
        if status == "UNCERTAIN" and defer_uncertain:
            continue
        if error := next((r for r in results if r.verdict == status and not (resolved and resolved(r))), None):
            if scope.get("blocks"):
                raise SequenceViolation(error)
            return error.message
