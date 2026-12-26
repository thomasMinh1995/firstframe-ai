"""Carry a persistent, author-specified prop location across adjacent cuts."""
import re
from dataclasses import dataclass

from app.application.review_opposition import contains, normalized

CLASSIFIER = r"(?:chiếc|cái|tấm|cuốn|quyển|tờ|mẩu|chậu)"
LOCK = re.compile(
    rf"^(?:{CLASSIFIER} )?([\w-]+(?: [\w-]+){{0,2}}?) "
    r"vẫn (?:ở|nằm|đặt)(?: ở)? (?:phía|bên) (trong|ngoài) ([\w-]+(?: [\w-]+){0,3})$"
)
PENDING = re.compile(r"\b(?:chưa|không|đừng|định|muốn|sẽ|sắp|nếu|có thể|tránh|cấm)\b")
PLACED = r"(?:(?:vẫn|được|đang) )*(?:đặt |nằm |để |đứng )?(?:ở )?(?:(?:phía|bên) )?"


def clauses(text):
    visible = re.sub(r'“[^”]*”|"[^"]*"', "", normalized(text))
    return re.split(r"[.!?;,]|\b(?:rồi|sau đó|nhưng)\b", visible)


@dataclass(frozen=True)
class Location:
    prop: str
    side: str
    place: str

    @property
    def state(self):
        return f"{self.prop} ở phía {self.side} {self.place}"

    def movement(self, clause):
        verb = r"(?:đưa|mang|đẩy|kéo|dời|chuyển|xách|bê|khiêng|đặt)"
        prop = re.escape(self.prop)
        return not PENDING.search(clause) and re.search(
            rf"\b(?:{verb} (?:{CLASSIFIER} )?{prop}|{prop} (?:được )?{verb}) (?:qua|ra|vào|sang|khỏi)\b",
            clause)

    def assess(self, text):
        """Return False on contradiction, True on visible support, None on omission."""
        subject = rf"\b{re.escape(self.prop)} "
        place = re.escape(self.place)
        visible = None
        for part in clauses(text):
            if self.movement(part) or re.search(
                    subject + rf"(?:không|chưa)(?: còn)? {PLACED}{self.side} {place}\b", part):
                return False
            if PENDING.search(part):
                continue
            for m in re.finditer(subject + rf"(?:chuyển sang )?{PLACED}(trong|ngoài) {place}\b", part):
                if m[1] != self.side:
                    return False
                visible = True
        return visible

    def establish(self, text):
        """Only enrich generated text. Leave explicit conflicts to the handoff check."""
        if self.assess(text) is not None or not contains(text, self.prop):
            return text
        pattern = rf"\b({re.escape(self.prop)} (?:đặt |nằm |để )?ở )({re.escape(self.place)})\b"
        if (m := re.search(pattern, text, re.I)) and not re.search(r'[“”"]', text):
            updated = text[:m.start(2)] + f"phía {self.side} " + text[m.start(2):]
        else:
            updated = self.state.capitalize() + ". " + text
        return updated if len(updated) <= 10000 else text


# A repair can change the condition of an existing fastener without moving it.
_SITE = r"((?:cổ tay|cổ|tay|vạt|túi|vai|gấu|thân|nẹp) (?:áo|váy|quần))\b"
_FASTENER = r"(cúc|khuy|nút)(?: áo| quần| váy)?(?: đang lỏng| lỏng)?"
_ORIGINAL = re.compile(rf"\b{_FASTENER} (?:ở|trên) {_SITE}")
_ATTACHED = re.compile(rf"\b(?:khâu|đính|may) (?:lại )?(?:chiếc |cái )?{_FASTENER} (?:lại )?(?:ở|lên|vào|trên) {_SITE}(?! khác\b)")


def repair_conflict(before, after, texts):
    """Return the original location and the conflicting instruction, never guess an omitted site."""
    from app.application.screenplay_composition import sentences

    def visible(text):
        for line in sentences(text):
            if line.endswith("?") or re.search(r'[“”":]|\b(?:nói|đáp|hỏi|kể|bảo|nhờ|trả lời)\b', normalized(line)):
                continue
            if not PENDING.search(normalized(line)):
                yield line

    sites = {m.groups() for line in visible(before) for m in _ORIGINAL.finditer(normalized(line))}
    if len(sites) != 1:
        return
    (part, place), = sites
    repair = rf"\b(?:khâu|đính|may) (?:lại (?:chiếc )?{part}|(?:chiếc )?{part}(?: áo)? lại)\b"
    author = [normalized(line) for text in texts for line in visible(text)]
    specified = {m[2] for line in author for m in _ATTACHED.finditer(line) if m[1] == part}
    if len(specified) == 1:
        place, = specified
    elif specified or not any(re.search(repair, s) for s in author):
        return
    elif any(re.search(rf"\b(?:tháo|dời|chuyển|đổi|hai|nhiều) (?:vị trí )?(?:chiếc )?{part}\b", s) for s in author):
        return
    for line in visible(after):
        for m in _ATTACHED.finditer(normalized(line)):
            if m[1] == part and m[2] != place and m[2].split()[-1] == place.split()[-1]:
                return f"Khâu lại {part} đúng vị trí ở {place}.", line


def persistent_locations(author):
    """A later placement, a person, or a scene-scoped direction is not a global lock."""
    if not any("vẫn" in normalized(t) for t in author):
        return ()
    opening = normalized(author[0])
    found = []
    for text in author:
        for line in re.findall(r"[^.!?\n]+[.!?]?", normalized(text)):
            if line.endswith("?") or re.search(
                    r'\b(?:nếu|có thể|liệu|cảnh (?:\d+|một|hai|ba|cuối|đầu))\b|[“”"]', line):
                continue
            for clause in re.split(r"[,;]|\bvà\b", line.rstrip(".!")):
                state = LOCK.fullmatch(clause.strip())
                if not state:
                    continue
                location = Location(*state.groups())
                if location not in found and re.search(rf"\b{CLASSIFIER} {re.escape(location.prop)}\b", opening):
                    if not any(location.movement(part) for t in author for part in clauses(t)):
                        found.append(location)
    return found


PAIR = re.compile(r"\bhai (\w+) (?:vẫn )?còn (?:ở )?trên (\w+)(?=[.!?,]| và |$)")


def displaced_pair(cues, action):
    """An explicit move beside a surface contradicts a final pair on it unless returned."""
    for cue in cues:
        for item, surface in PAIR.findall(normalized(cue)):
            obj = rf"(?:{CLASSIFIER} )?{item}(?: (?!khác\b|thứ\b)\w+)?"
            take = rf"(?:cầm(?: lấy)?|nhấc) {obj}(?: bằng (?:hai )?tay)? và đặt nó"
            move = rf"(?:{take}|(?:đặt|đưa|hạ)(?: lại)? {obj})(?: (?:xuống|trở lại))?"
            destination = rf"((?:(?:sát|bên) )?cạnh|trên|lên) {surface}(?! khác\b)(?=\s*(?:$|và\b))"
            away = False
            for part in clauses(action):
                if PENDING.search(part) or re.search(r"\b(?:nhắc|bảo|nhờ|nói|hỏi)\b", part):
                    continue
                for placement in re.finditer(rf"\b{move} {destination}", part):
                    away = placement[1].endswith("cạnh")
            if away:
                return f"hai {item} trên {surface}"
