"""Read a target from the saved author brief, including historical source snapshots."""
from dataclasses import dataclass
import re

WORDS = {"hai": 2, "ba": 3, "two": 2, "three": 3}
AMOUNT = r"(?:[0-9]{1,4}|hai|ba|two|three)"
DURATION = re.compile(
    rf"(?P<min>{AMOUNT})(?:\s*(?:[-–—]|đến|tới|to)\s*(?P<max>{AMOUNT}))?"
    r"\s*(?P<unit>phút|giây|minutes?|seconds?)\b"
    r"(?:\s+(?P<remainder>[0-5]?[0-9])\s*(?:giây|seconds?)\b)?", re.I,
)
EXPLICIT = re.compile(r"^\s*(?:thời lượng mục tiêu|target duration)\s*:\s*", re.I)
FILM = re.compile(r"(?:\bphim(?: ngắn)?\b|\bshort film\b)[^.!?;\n]{0,60}$", re.I)
START = re.compile(r"^\s*(?:(?:khoảng|từ|about|around)\s+)?$", re.I)


@dataclass(frozen=True)
class FilmDuration:
    minimum: int
    maximum: int

    @property
    def target(self) -> int:
        return (self.minimum + self.maximum) // 2

    @property
    def label(self) -> str:
        def clock(seconds):
            return f"{seconds // 60}:{seconds % 60:02d}"
        first = clock(self.minimum)
        return first if self.minimum == self.maximum else f"{first}–{clock(self.maximum)}"

    def scene_seconds(self, index: int, count: int) -> int:
        seconds, remainder = divmod(self.target, count)
        return seconds + (index < remainder)


def film_duration(idea: str, constraints: list[str]) -> FilmDuration | None:
    def interval(match):
        first = match["min"].casefold()
        last = (match["max"] or first).casefold()
        low, high = (WORDS[value] if value in WORDS else int(value) for value in (first, last))
        scale = 60 if match["unit"].casefold() in {"phút", "minute", "minutes"} else 1
        extra = int(match["remainder"] or 0) if scale == 60 and not match["max"] else 0
        low, high = low * scale + extra, high * scale + extra
        return FilmDuration(low, high) if 120 <= low <= high <= 180 else None

    explicit = []
    inferred = []
    for text in [idea, *constraints]:
        label = EXPLICIT.match(text)
        for match in DURATION.finditer(text):
            prefix = text[:match.start()]
            if label and label.end() == match.start():
                if duration := interval(match):
                    explicit.append(duration)
            elif FILM.search(prefix) or START.fullmatch(prefix):
                if duration := interval(match):
                    inferred.append(duration)
    values = explicit or inferred
    if not values:
        return None
    low = max(value.minimum for value in values)
    high = min(value.maximum for value in values)
    return FilmDuration(low, high) if low <= high else None
