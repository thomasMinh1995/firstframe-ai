"""Resolve a parent locally from author evidence, never from model explanations."""
import re
from dataclasses import dataclass

from app.application.review_opposition import normalized
from app.application.screenplay_composition import cast_names, sentences

FATHER = r"(?:ba|cha|bố)"
NAME = r"\w+(?: \w+){0,2}?"
INTRO = re.compile(rf"{FATHER} (?:của )?({NAME}) là (ông {NAME})(?: nhìn thấy| thấy)?")
PAIR = re.compile(rf"(?:chỉ có )?hai nhân vật(?: xuất hiện)? là ({NAME})(?: đã trưởng thành)? "
                  rf"và {FATHER} (?:là )?(ông {NAME})")
JOINT = re.compile(rf"hai {FATHER} con (?:cùng )?kéo thử(?:, khóa trượt qua (?:chỗ|đoạn) (?:mắc|kẹt))?")


LIMIT = re.compile(r"\b(?:không|chưa|đừng|cấm|tránh|chỉ|một mình|riêng)\b[^,;]*\b(?:gỡ|kéo thử)\b")


def lines(text):
    return [normalized(line).removesuffix(".") for line in sentences(text)]


@dataclass(frozen=True)
class Family:
    child: str
    father: str
    part: str | None

    def in_scene(self, scene):
        return {normalized(n) for n in cast_names([scene], joined=True)} == {self.child, self.father}

    def speaks(self, role, lead):
        return bool(re.fullmatch(FATHER, role) and
                    lead in {self.father + " " + verb + target
                             for verb in ("hỏi", "nói") for target in ("", " " + self.child)})

    def coordinated(self, checks, cited):
        """The two citations must independently show the repair then the shared test."""
        if (not self.part or len(cited) != 2 or len(checks) != 2
                or checks[0][0] != "action" or not re.fullmatch(rf"{FATHER} giúp gỡ", checks[0][1])
                or checks[1] != ("action", "kéo thử")):
            return False
        repair, test = [normalized(line).removesuffix(".") for line in cited]
        if repair not in {f"{self.father} gỡ {self.part}{tail}"
                          for tail in ("", " khỏi răng khóa", " ra khỏi răng khóa")}:
            return False
        return any(test == f"{first} và {second} cùng {grip}kéo thử"
                   for first, second in ((self.father, self.child), (self.child, self.father))
                   for grip in ("", "nắm cần khóa và ", "cầm con trượt và "))


def identify(context):
    if not context:
        return None
    idea = lines(context.idea)
    other = [line for text in [*context.constraints, *(c.answer for c in context.clarifications)]
             for line in lines(text)]
    intros = [(i, m.groups()) for i, line in enumerate(idea) if (m := INTRO.fullmatch(line))]
    pairs = {m.groups() for line in other if (m := PAIR.fullmatch(line))}
    if len(intros) != 1 or pairs != {intros[0][1]}:
        return None
    i, (child, father) = intros[0]
    # A second identity or a correction must not silently inherit the first role.
    address = re.compile(rf'^{re.escape(child)} gọi {FATHER} là [“"]{FATHER}[”"](?=,|$)')
    for line in idea + other:
        if line == idea[i] or PAIR.fullmatch(line):
            continue
        line = address.sub("", line)
        if re.search(rf"\b{FATHER} (?:của {NAME} )?(?:không phải|là)\b|\bông (?!xưng |ngồi |gỡ |cúi )", line):
            return None
    part = None
    if i + 2 < len(idea) and JOINT.fullmatch(idea[i + 2]):
        # Keep the named part and the following test bound to the introduction.
        work = re.fullmatch(r"ông (?:ngồi xuống, |cúi xuống, )?gỡ ((?:mép|mảnh|lớp) vải)"
                            r"(?: và chà (?:một mẩu )?nến(?: trắng)? lên răng khóa)?", idea[i + 1])
        if work and not any(LIMIT.search(line) for line in idea + other):
            part = work[1]
    return Family(child, father, part)
