"""Keep an author's explicit opening activity with the named actor, before the first cut."""
from dataclasses import dataclass
import re
import unicodedata

from app.application.author_sequence import NON_EVENT
from app.application.review_opposition import contains, normalized
from app.application.screenplay_composition import cast_names, sentences

INTRO = re.compile(r"^phim ngắn (?:khoảng )?\d+(?:\s*[-–]\s*\d+)? (?:phút|giây)\.$")
OPEN = re.compile(
    r"(?P<name>[\w]+(?: [\w]+){0,2}?)(?:, \d{1,3} tuổi,)? "
    r"(?P<ongoing>đang )?(?P<work>làm việc|(?:đọc|viết|vá|chỉnh|sửa|vẽ|may|xếp|đan|soạn|gõ|lau|rửa)"
    r" [\w-]+(?: [\w-]+){0,3}?) (?P<place>(?:ở|tại|bên|trong|ngoài|cạnh|trước|dưới) [\w-]+(?: [\w-]+){0,8})\."
)
UNCLEAR = re.compile(
    r"\b(?:chưa|không|có thể|muốn|tránh|cấm|thay vì|nếu|hay|hoặc|và|nhưng|rồi|sau|khi|chờ|để|"
    r"trước khi|định|đừng|mai|hôm qua|ngày trước|năm trước|mỗi|thường|lúc|từng|sẽ|sắp|nữa|cảnh)\b"
)


def _work_at(text, landmark):
    """Bind the location and task to one opening subject, in either order."""
    desk = rf"(?:ở|tại|bên|trên) (?:(?:mặt|đầu) )?bàn (?:làm việc )?(?:sát|cạnh) {re.escape(landmark)}"
    device = r"(?:bàn phím(?: (?:của )?máy tính)?|máy tính(?: xách tay)?|laptop)"
    tool = rf"(?:trên|lên|vào) (?:chiếc |cái )?{device}(?: cũ| mới)?"
    work = rf"(?:gõ (?:phím|các phím {tool}|{tool}|{device})|làm việc trên {device})"
    place = re.search(rf"\b{desk}\b", text)
    task = re.search(rf"\b{work}\b", text)
    if not place or not task:
        return False
    # Keep complements attached to their own verb. A new subject cannot fill the gap.
    pace = r"(?:đều đặn|liên tục|thoăn thoắt|nhanh|chậm rãi|tập trung)"
    manner = rf"(?:{pace}|{tool}|bằng (?:cả )?hai tay)"
    modifiers = rf"(?: {manner}){{0,3}}"
    if place.start() == 0:
        link = rf"(?:, | và | rồi )(?:mắt dõi màn hình, )?(?:(?:hai )?tay )?(?:đang |vừa )?(?:{pace} )?"
        return bool(re.fullmatch(link, text[place.end():task.start()])
                    and re.match(modifiers + r"(?:$|[,;!]| vừa )", text[task.end():]))
    gap = text[task.end():place.start()]
    if task.start() or not re.match(r"$|[,;!]", text[place.end():]):
        return False
    # A tool can have its own qualifiers, but not a new subject or location.
    gap = gap.strip().removesuffix(",")
    if gap in ("", "đặt", "để") or re.fullmatch(pace, gap):
        return True
    changed = r"\b(?:và|rồi|nhưng|khi|mà|nhìn|đến|đưa|ngồi|đứng|ở|tại|khác|chưa|không|cho|sang|về|đang|trong|ngoài|của (?!mình\b|máy tính\b)\w+)\b"
    return bool(re.fullmatch(r"\w+(?: \w+)*", gap) and not re.search(changed, gap)
                and not NON_EVENT.search(gap.removesuffix(" để"))
                and re.search(rf"\b(?:{device}|(?:hai )?tay)\b", gap))


@dataclass(frozen=True)
class Opening:
    actor: str
    work: str
    line: str
    place: str

    def matches(self, text):
        lead = rf"^{re.escape(normalized(self.actor))} (?:đang )?(?:(?:ngồi|đứng) )?(?:đang )?"
        match = re.match(lead + re.escape(self.work) + r"\b", normalized(text))
        workstation = re.fullmatch(r"(?:ở|tại) (?:đầu )?bàn sát ([\w ]+)", normalized(self.place))
        if self.work == "làm việc" and workstation:
            first = normalized(text).split(".", 1)[0]
            if "?" in first or re.search(r"\b(?:ký ức|kỷ niệm|hồi tưởng|hôm qua|trong mơ|giấc mơ|tưởng tượng)\b", first):
                return False
            if subject := re.match(lead, first):
                if _work_at(first[subject.end():], workstation[1]):
                    return True
        if not match:
            return False
        rest = match.string[match.end():].strip()
        place = normalized(self.place)
        where = (r"(?:ở|tại) " + re.escape(place.split(" ", 1)[1])
                 if place.startswith(("ở ", "tại ")) else re.escape(place))
        # An unqualified activity may rely on the scene heading for its location.
        return bool(re.match(rf"(?:{where})?(?:$|[.,;!])|{where} và (?!(?:ở|tại|trong|ngoài)\b)\w", rest))

    def in_cast(self, scene):
        return normalized(self.actor) in {normalized(n) for n in cast_names([scene])}

    def establish(self, scene):
        """Only fill an omission on a proposed list. Do not overwrite conflicting evidence."""
        if not self.in_cast(scene) or contains(scene.action, self.work):
            return
        actor = re.escape(normalized(self.actor))
        if re.search(rf"\b{actor} (?:chưa|không|đã|đang|vừa|bước|đi|đến|tới|vào|rời|(?:còn )?vắng)\b", normalized(scene.action)):
            return
        full = self.line + " " + scene.action
        if len(full) <= 10000:
            scene.action = full


def opening_activity(context, requirements):
    """Recognize a single affirmative setup, never a goal or an activity inferred from a prop."""
    if not requirements.get("1") or not requirements.get("2"):
        return
    lines = sentences(unicodedata.normalize("NFC", context.idea))
    if lines and INTRO.fullmatch(normalized(lines[0])):
        lines = lines[1:]
    if not lines or not (m := OPEN.fullmatch(lines[0])):
        return
    name = m["name"]
    if UNCLEAR.search(normalized(lines[0][len(name):])) or UNCLEAR.search(normalized(name).removesuffix("mai")):
        return
    if any(not w.isalpha() or not w[0].isupper() for w in name.split()):
        return
    if not m["ongoing"] and m["work"] != "làm việc":
        return
    work = normalized(m["work"])
    rules = [*context.constraints, *(c.answer for c in context.clarifications)]
    for rule in map(normalized, rules):
        if (contains(rule, work)
                or re.search(r"\bcảnh (?:một|1|đầu)[,:]? (?:chỉ có|mở|bắt đầu)\b", rule)
                or re.search(rf"\b{re.escape(normalized(name))} (?:cũng )?(?:không|chưa|vắng)\b", rule)):
            return
    line = f"{name} {m['ongoing'] or ''}{m['work']} {m['place']}."
    return Opening(name, work, line, m['place'])


def opening_problem(context, requirements, scene):
    if entry := opening_activity(context, requirements):
        if not entry.in_cast(scene) or not entry.matches(scene.action):
            return f"Cảnh 1. Giữ hoạt động mở đầu của đúng nhân vật trước các việc tiếp theo. {entry.line}"
