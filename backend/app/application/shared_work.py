"""Resolve a named contribution inside one task. No new event, speech or actor."""
import re

from app.application.outline_cuts import OBJECT_CLASSIFIER, PLACEMENT
from app.application.review_opposition import contains, normalized
from app.application.screenplay_composition import cast_names, sentences


ROLES = {"ông", "bà", "mẹ", "cha", "ba", "bố"}
GRIP = re.compile(
    r"(?P<name>\w+(?: \w+){0,2}?) (?:(?:đưa|dùng) (?:một |hai )?tay )?"
    r"(?:chủ động |khẽ |liền )?(?:giữ|ghì|nắm|đỡ|cầm)(?: chặt| lấy)? "
    r"(?P<part>(?:mép|vạt|nẹp|mặt|đầu) [\w-]+)", re.I
)
UNCERTAIN = re.compile(r"\b(?:chưa|sẽ|không|đã|xong|định|sắp|ngừng|dừng|lại lần|lần nữa)\b", re.I)


def forbidden(text, author, *, present=""):
    return any(contains(text, term) and not contains(present, term) for a in author for term in re.findall(
        r"\b(?:không (?:để |cho |thêm )?|cấm |tránh )([^.!?,;]+)", normalized(a)))


def _recipient(name, opening):
    return (all(part.istitle() for part in name.split()) and
            any(re.match(rf"^{re.escape(normalized(name))}[ ,]", normalized(s)) for s in sentences(opening)))


def _helper(name, work):
    words = normalized(name).split()
    return (0 < len(words) <= 3 and words[0] in ROLES and not UNCERTAIN.search(name)
            and contains(work, normalized(name)))


def _same_work(description, work, base):
    """A conjunction such as 'while' must refer to this worker doing this task."""
    match = re.fullmatch(r"(\w+(?: \w+){0,2}?) ((?:chà|khâu|buộc|gỡ) .+)", normalized(description))
    if not match:
        return False
    actor, act = match.groups()
    if not _helper(actor, base):
        return False
    if not normalized(work).startswith(actor + " "):
        # A title alone can resume a single named helper, never a different one.
        title, _, name = actor.partition(" ")
        people = {normalized(m[0]) for m in re.finditer(rf"\b{title} \w+", base, re.I)
                  if m[0].split()[-1].istitle()}
        if not name or people != {actor} or not normalized(work).startswith(title + " "):
            return False
    simplified = re.sub(r"\b(?:một|chiếc|cái) ", "", normalized(work).rstrip("."))
    action = re.sub(r"\b(?:một|chiếc|cái) ", "", act)
    return simplified.endswith(" " + action) and not UNCERTAIN.search(work)


def _placed(line):
    match = PLACEMENT.search(line)
    if match and not line[match.end():].strip(" ."):
        prop = OBJECT_CLASSIFIER.sub("", normalized(match[1])).removesuffix(" ngay ngắn").removesuffix(" đã sửa")
        return prop, normalized(match[2]).removeprefix("mặt ")


def _material_response(turn, opening, work, last):
    # When placement is mentioned again as a deadline, resolve 'fabric' only
    # against the garment explicitly touched in the very same sentence.
    if not re.search(r"\b(?:mũi khâu|mũi may)\b", turn, re.I) or " để " not in turn:
        return None
    prior = _placed(last)
    if not prior or not re.search(r"\b(?:khâu|may)\b", work, re.I):
        return None
    event, _, deadline = turn.rstrip(".").partition(" trước khi ")
    if deadline and (not normalized(deadline).startswith("đặt ") or _placed(deadline) != prior):
        return ""
    if UNCERTAIN.search(work):
        return ""
    match = re.fullmatch(
        r"([\w ]+) đặt tay (?:lên|ở) (?:cạnh )?((?:vạt|mép|nẹp) (?:áo|váy|quần)), "
        r"([\w ]+?) (?:liền |khẽ )?(đỡ|giữ|ghì)( lấy)? (?:phần |lớp )?vải(?: thưa| mỏng)? "
        r"để (\w+) (?:dễ dàng )?(?:hoàn thiện|hoàn thành|khâu|may) mũi (?:khâu|may)(?: cuối cùng)?", event, re.I)
    if not match:
        return ""
    helper, part, name, verb, take, role = match.groups()
    if (not _recipient(name, opening) or not contains(opening, normalized(part))
            or normalized(part).split()[-1] != prior[0] or not _helper(helper, work)
            or not _helper(role, work)):
        return ""
    return f"{name} {verb}{take or ''} {part}"


def concurrent_response(lines, turn, opening):
    """None leaves the existing assembly alone. Empty means an unresolved conflict."""
    if len(lines) < 2 or len(sentences(turn)) != 1:
        return None
    work, last = lines[-2:]
    pair = re.split(r" trong (?:khi|lúc) ", turn.rstrip("."), maxsplit=1)
    if len(pair) == 2 and (grip := GRIP.fullmatch(pair[0])):
        response, description = pair
        if (not _recipient(grip["name"], opening)
                or not contains(opening + " " + work, normalized(grip["part"]))
                or not _same_work(description, work, " ".join(lines))):
            return ""
    else:
        response = _material_response(turn, opening, work, last)
        if not response:
            return response
    return " ".join([*lines[:-2], work.rstrip(".") + " trong lúc " + response + ".", last])


def carry_support(scene, middle, ending, author):
    """Restore a missing participant only at a unique, already staged stitch."""
    names = cast_names([scene])
    lines = sentences(middle)
    if len(names) != 2 or len(lines) < 2 or middle.count(" trong lúc ") != 1:
        return
    work, _, action = lines[-2].rstrip(".").partition(" trong lúc ")
    grip = GRIP.fullmatch(action)
    if not grip or not re.search(r"\bkhâu cúc\b", work, re.I) or UNCERTAIN.search(work) or forbidden(action, author):
        return
    placement = _placed(lines[-1])
    if not placement or normalized(grip["part"]).split()[-1] != placement[0]:
        return
    recipient = next((name for name in names if normalized(name) == normalized(grip["name"])), None)
    # A proposal may already refer to the second actor by role or pronoun.
    staged = scene.action
    if ending and staged.endswith((ending + "”.", ending + '".')):
        staged = staged.rsplit(ending, 1)[0]
    if (not recipient or contains(staged, normalized(recipient))
            or re.search(r"\b(?:cậu|anh|cô|con|em|hai người|cả hai|cùng nhau)\b", staged, re.I)):
        return
    partner = next(n for n in names if n != recipient)
    if not _helper(partner, work):
        return
    roles = [partner]
    title = partner.split()[0]
    if normalized(title) in ("ông", "bà") and normalized(recipient.split()[0]) != normalized(title):
        roles.append(title)
    subject = "(?:" + "|".join(re.escape(s) for s in roles) + ")"
    garment = re.escape(placement[0])
    act = re.compile(
        rf"{subject} (?:khâu (?:lại )?(?:chiếc )?cúc(?: {garment})?(?: lại)?"
        rf"|luồn (?:mũi )?kim (?:qua lại )?(?:xuyên )?qua (?:vạt|mép|nẹp) {garment}"
        rf" và lỗ (?:chiếc )?cúc(?: {garment})?)\.", re.I)
    beats = sentences(scene.action)
    stitch = re.compile(r"\b(?:(?<!kim )khâu\b|luồn (?:mũi )?kim\b)", re.I)
    work_indices = [i for i, line in enumerate(beats) if stitch.search(line)]
    if len(work_indices) != 1:
        return
    i = work_indices[0]
    placements = [(j, _placed(line)) for j, line in enumerate(beats) if PLACEMENT.search(line)]
    if not act.fullmatch(beats[i]) or len(placements) != 1 or placements[0][0] <= i:
        return
    item = placements[0][1]
    same_table = placement[1] == "bàn" and item == (placement[0], "bàn ăn")
    if item != placement and not same_table:
        return
    beats[i] = beats[i][:-1] + " trong lúc " + action + "."
    restored = " ".join(beats)
    if len(restored) <= 10000:
        scene.action = restored
