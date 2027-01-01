"""Conservative dialogue checks for explicitly ordered Vietnamese exchanges."""
import re
from dataclasses import dataclass
from itertools import pairwise

from app.application.scene_block_plan import _TURN, _without_lines, turn_text

_NUMBERS = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín", "mười"]
_VALUE = {word: i for i, word in enumerate(_NUMBERS)} | {str(i): i for i in range(11)}
_WH = re.compile(r"\b(?:ai|gì|nào|đâu|mấy|bao nhiêu|bao giờ)\b")
_BOUNDARY = re.compile(r"(?<=[.!?])\s+(?=\S)")
_EXACT = re.compile(r'(?i)(?:đúng câu|nguyên văn|chính xác)\s*:?\s*(?:“([^”]+)”|"([^"]+)")')
_AMOUNT = re.compile(r"(còn|thiếu|còn thiếu) (\w+) ([\w ]+)")
_POLARITY = {"chưa": {"rồi", "đã rồi", "xong rồi"}, "rồi": {"chưa", "chưa xong"},
             "không": {"có", "có chứ"}, "có": {"không"}, "còn": {"hết", "hết rồi"}}


def _sentence(value: str, end=".") -> str:
    return value[0].upper() + value[1:] + end


def _direct_reply(fact: str, text: str) -> str:
    """Strip a reporting fragment only for a complete, unqualified short reply."""
    fragments = {"không": "không rồi|là không|rằng không",
                 "rồi": "đã rồi|là rồi|rằng rồi", "chưa": "là chưa|rằng chưa"}
    if fact not in fragments:
        return text
    match = re.fullmatch(rf"(?i:{fragments[fact]})(, \w+(?: \w+)?)?([.!]?)", text)
    if not match or (match[1] and not match[1][2:].istitle()):
        return text
    return fact.capitalize() + (match[1] or "") + match[2]


@dataclass(frozen=True)
class DialogueCheck:
    speaker: str
    verb: str
    goal: str
    single: bool
    countdown: bool

    def check(self, text: str) -> str:
        if exact := _EXACT.match(self.goal):
            if re.match(r"\s*(?:hoặc|hay)\b", self.goal[exact.end():], re.IGNORECASE):
                return text
            return exact[1] or exact[2]
        goal = self.goal.casefold()
        words = " ".join(re.findall(r"\w+", text.casefold()))
        if self.verb == "đếm thành tiếng":
            count = re.fullmatch(r"(?:đúng )?(\w+) số", goal)
            n = _VALUE.get(count[1], 0) if count else 0
            values = [_VALUE.get(w) for w in words.split()]
            if not 1 <= n <= 10:
                return text
            valid = len(values) == n and None not in values
            if self.countdown and valid:
                valid = all(a > b for a, b in pairwise(values))
            if not valid:
                numbers = _NUMBERS[1:n + 1]
                return _sentence(", ".join(reversed(numbers) if self.countdown else numbers))
            return text
        if self.verb == "hỏi":
            # Only move the exact time phrase from the author's question.
            # At the end it can ask about the past instead of the future.
            when = re.fullmatch(r"bao giờ ([\w ]+)", goal)
            if when and text.casefold() == when[1] + " bao giờ?":
                return _sentence(self.goal, "?")
            # Reported yes/no question about *having asked* instead of asking
            # for the object itself. Preserve natural direct paraphrases.
            if (_WH.search(goal) and re.search(r"\bhỏi\b.*\bchưa$", words)
                    and not goal.endswith("chưa") and re.fullmatch(r"[\w ]+", self.goal)):
                return _sentence(self.goal, "?")
            return text
        if self.verb not in {"đáp", "trả lời"}:
            return text
        fact = re.sub(r"^(?:là|rằng) ", "", goal)
        if not fact or not re.fullmatch(r"[\w ]+", fact):
            return text
        text = _direct_reply(fact, text)
        first = _BOUNDARY.split(text.strip(), maxsplit=1)[0]
        lead = " ".join(re.findall(r"\w+", first.casefold()))
        if lead in _POLARITY.get(fact, ()):
            return _sentence(fact)
        if amount := _AMOUNT.fullmatch(fact):
            # Compare the same predicate and unit. Do not confuse a time or
            # quantity elsewhere in the reply with the requested number.
            observed = re.fullmatch(rf"(?:vẫn |chỉ )?{amount[1]} (\w+) {amount[3]}(?: nữa)?", lead)
            if observed and amount[2] in _VALUE and observed[1] in _VALUE and _VALUE[amount[2]] != _VALUE[observed[1]]:
                return _sentence(fact)
        # Do not cut a qualification or a second sentence that carries the
        # required answer. A single turn alone never implies a sentence limit.
        rest = text.strip()[len(first):].strip()
        if (self.single and rest and not first.endswith(("...", "?"))
                and not re.match(r"(?:nhưng|tuy nhiên|trừ khi|nếu|chỉ khi)\b", rest, re.IGNORECASE)
                and (lead == fact or lead.startswith(fact + " "))):
            return first
        return text


def dialogue_checks(action: str, keep: str, order: tuple[str, ...], cast: list[str]) -> dict[int, DialogueCheck]:
    """Bind a line only to its own unambiguous speaker and source clause."""
    turns = list(_TURN.finditer(turn_text(_without_lines(action), cast)))
    slots = [(i, name) for i, name in enumerate(order) if name]
    if len(slots) != len(turns):
        return {}
    result = {}
    for (index, name), turn in zip(slots, turns, strict=True):
        tail = action[turn.end():].strip()
        end = re.search(r"[.!?;]|\btrong (?:lúc|khi)\b", tail, re.IGNORECASE)
        goal = tail if _EXACT.match(tail) or not end else tail[:end.start()].strip()
        if not goal or len(goal) > 500:
            continue
        single = bool(re.search(rf"\b(?:mỗi người|{re.escape(name)}(?: nói| đáp| trả lời)?) một câu\b",
                                keep, re.IGNORECASE))
        countdown = bool(re.search(r"\bđếm ngược\b", keep, re.IGNORECASE))
        result[index] = DialogueCheck(name, turn[0], goal, single, countdown)
    return result
