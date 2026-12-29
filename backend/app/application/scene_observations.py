"""Local, source-bound observations. No new provider fields or persisted claims."""
import re
from dataclasses import dataclass

from app.application.author_evidence import Passage, passages
from app.application.generated_language import QUOTES
from app.application.review_opposition import normalized

# Categories express physical changes, not a list of required story events.
CHANGES = {
    verb: state
    for state, verbs in {
        "lifted": "nâng nhấc bưng",
        "held": "giữ nắm đỡ cầm",
        "moving": "chuyển mang dời dịch kéo đẩy đưa trao xê",
        "placed": "đặt hạ",
        "released": "buông thả rời",
        "opened": "mở khui",
        "closed": "đóng đậy",
        "pressed": "ấn nhấn bấm",
    }.items()
    for verb in verbs.split()
}
DIRECTION = set("xuống lên trước sang về tới đến qua vượt vào trên cạnh bên sát".split())
REPORT = set("kể nói dặn hỏi nhớ nhờ bảo tưởng nhắc".split())
PRONOUN = set("cô anh chị em ông bà cậu nó họ".split())
INTENT = set("định muốn sẽ sắp toan suýt tính".split())
SPLIT = {",", "rồi", "nhưng", "khi", "lúc", "và", "còn", "nên"}
TOKEN = re.compile(r"[^,;:.!?\s]+|[,;:.!?]")


@dataclass(frozen=True)
class Observation:
    source: Passage
    offset: int
    actors: tuple[str, ...]
    verb: str
    item: str
    destination: str
    link: str
    mode: str
    before: str | None
    after: str | None

    @property
    def change(self):
        return CHANGES[self.verb]


def _subject(lead, cast, prior):
    # Use the beginning of the clause, never the closest character to the verb.
    if len(cast) == 2 and any(lead.startswith(group) for group in (
            "họ ", "hai người ", "cả hai ", "hai bố con ", "hai mẹ con ", "hai cha con ")):
        return cast
    names = sorted(cast, key=len, reverse=True)
    for name in names:
        if lead.startswith(name + " "):
            for other in names:
                if other != name and lead.startswith((f"{name} và {other} ", f"{name} cùng {other} ")):
                    return name, other
            return (name,)
    first = lead.partition(" ")[0]
    if first in PRONOUN:
        titled = [n for n in names if n.startswith(first + " ")]
        if len(titled) == 1:
            return tuple(titled)
        return cast if len(names) == 1 and first != "họ" else ()
    if not first or first in {"cùng", "khẽ", "nhẹ", "lại", "chậm", "liền", "đã", "vừa"}:
        return prior
    return ()


def _lead(words, start, position, cast, prior):
    window = words[start:position]
    # Protect joined subjects. “X nhìn Y rồi ...” keeps X, “..., Y ...” changes it.
    left = [0] + [i + 1 for i, w in enumerate(window) if w in SPLIT]
    actors = ()
    for i in left:
        prefix = " ".join(window[i:]) + " "
        if len(actors) == 2 and window[i-1] == "và" and prefix.startswith(actors[1] + " "):
            continue
        if found := _subject(prefix, cast, ()):
            actors = found
    split = left[-1]
    if not actors and prior and split:
        actors = _subject(" ".join(window[split:]) + " ", cast, prior.actors)
    joined = " ".join(window)
    clause = window[split:]
    if len(actors) < 2 and clause and clause[0] in PRONOUN | {"người"}:
        # An unresolved new subject cannot inherit the previous participant.
        actors = _subject(" ".join(clause) + " ", cast, ())
    link = "then" if start or split else "initial"
    if any(marker in joined for marker in ("trong khi", "trong lúc", "đồng thời", "cùng lúc")):
        link = "parallel"
    elif "trước khi" in joined:
        link = "before"
    elif "sau khi" in joined:
        link = "after"
    return actors, link, split


def _observes_other(clause, tokens, cast):
    for i, word in enumerate(clause):
        if word in {"nhìn", "ngắm", "thấy", "xem", "nghe", "chờ", "cho"}:
            rest = clause[i+1:]
            tail = " " + " ".join(rest) + " "
            return ("người" in rest or any(token[0][0].isupper() for token in tokens[i+1:])
                    or any(" " + name + " " in tail for name in cast))
    return False


def _mode(prefix, ending, previous, boundary, passage):
    if previous and previous.item and not boundary and prefix and prefix[-1] in {"đã", "vừa", "được"}:
        return "state"
    lead = " ".join(prefix)
    if "đâu có" in lead:
        return "negative"
    if "có lẽ" in lead:
        return "uncertain"
    if REPORT.intersection(prefix) or "mơ thấy" in lead:
        return "reported"
    if {"chưa", "không", "chẳng", "đừng", "cấm"}.intersection(prefix):
        return "negative"
    if "để" in prefix or "nhằm" in prefix or prefix[-1:] == ["cách"]:
        return "purpose"
    if INTENT.intersection(prefix) or "chuẩn bị" in " ".join(prefix):
        return "intention"
    if "đang" in prefix or any(x in ending for x in ("một chút", "một phần đường", "nửa chừng", "nửa đường")):
        return "ongoing"
    if passage.uncertain:
        return "uncertain"
    return "performed"


def _clause_mode(window, ending, previous, boundary, actors, passage):
    # A completed gesture can introduce a separate action. A coordinated
    # second verb can also remain under the same report, intention or purpose.
    prefix = window[boundary:]
    name = actors[0].split() if actors else []
    explicit = bool(name and prefix[:len(name)] == name)
    if explicit:
        prefix = prefix[len(name):]
    if boundary:
        lead = window[:boundary-1]
        if previous and not explicit and previous.actors == actors and window[boundary-1] in {"rồi", "và"}:
            if previous.mode in {"reported", "intention", "purpose"}:
                return previous.mode
        if REPORT.intersection(lead) and not ({"xong", "không", "chẳng"} & set(lead)):
            if window[boundary-1] != "nhưng" and ("rằng" in lead or window[boundary-1] == ","):
                return "reported"
    return _mode(prefix, ending, previous, boundary, passage)


def _object(tail, verb, previous, actors):
    if CHANGES[verb] == "released" and "khỏi" in tail:
        tail = tail[tail.index("khỏi") + 1:]
        if tail and tail[0] in {"thành", "mép", "miệng", "quai"}:
            tail = tail[1:]
    while tail and tail[0] in {"một", "chiếc", "cái", "tấm", "bổng", "nhẹ", "mạnh", "lấy"}:
        tail = tail[1:]
    # In a grip, “hai cạnh/bên …” describes the held object, not a destination.
    grip = CHANGES[verb] == "held"
    if grip and tail[:3] == ["hai", "tay", "vào"]:
        tail = tail[3:]

    def grip_position(i, word):
        if not grip:
            return False
        if i and tail[i-1] == "hai" and word in {"cạnh", "bên"}:
            return True
        return (word in {"cạnh", "bên", "trước", "trên"} and (
            (i and tail[i-1] in {"cạnh", "mép", "góc", "viền", "thân"})
            or (word == "cạnh" and i + 1 < len(tail) and tail[i+1] in {"bên", "trái", "phải"})))

    direction = next((i for i, w in enumerate(tail)
                      if not grip_position(i, w)
                      and (w in DIRECTION or (i and w == "ra")
                      or (i == 1 and tail[:2] == ["nó", "đi"] and CHANGES[verb] == "moving"))), len(tail))
    item = []
    for word in tail[:direction]:
        if word in {"vừa", "đã", "được"} or (item and word == "bằng"):
            break
        item.append(word)
    if item and item[-1] == "ngay" and direction < len(tail):
        item.pop()
    if len(item) > 1 and item[-1] in {"đó", "này"}:
        item.pop()
    if item in ([], ["nó"]) and previous and previous.actors == actors and previous.after:
        item = [previous.item]
    return " ".join(item), " ".join(tail[direction:])


def collect(text, number, cast, field, block):
    states = {}
    for source in passages(field, text, scene=number, blocks=(block,) if block is not None else ()):
        quotes = [m.end() for m in QUOTES.finditer(source.text)
                  if m[m.lastindex].strip().endswith((".", "!", "?"))]
        masked = QUOTES.sub(lambda m: " " * len(m[0]), source.text)
        tokens, words = [], []
        for token in TOKEN.finditer(masked):
            word = normalized(token[0])
            # A compound move is one event. Keep the first offset and never join across speech.
            if (word == "chuyển" and words and words[-1] == "dịch"
                    and source.text[tokens[-1].end():token.start()].isspace()):
                words[-1] = word
                continue
            words.append(word)
            tokens.append(token)
        indices = [i for i, w in enumerate(words) if w in CHANGES and not (
            w in cast and tokens[i][0].istitle() and (not i or words[i-1] in SPLIT)
        )]
        previous, start = None, 0
        for i, end in zip(indices, [*indices[1:], len(tokens)]):
            while quotes and quotes[0] < tokens[i].start():
                boundary_at = quotes.pop(0)
                following = next(j for j in range(start, i+1) if tokens[j].start() >= boundary_at)
                if words[following] not in {"và", "rồi", ","}:
                    start, previous = following, None
            actors, link, boundary = _lead(words, start, i, cast, previous)
            prefix = words[start:i]
            if actors:
                if _observes_other(prefix[boundary:], tokens[start+boundary:i], cast):
                    actors = ()
            tail = []
            for position in range(i + 1, end):
                word = words[position]
                if " ".join(words[position:position+2]) in {"trước khi", "sau khi", "trong khi", "trong lúc"}:
                    break
                if word in SPLIT or word in ".;:!?":
                    break
                tail.append(word)
            mode = _clause_mode(prefix, " ".join(tail), previous, boundary, actors, source)
            next_word = i + 1 + len(tail)
            if words[next_word:next_word+1] == [","]:
                next_word += 1
            # A failed attempt is not a completed action. A separate prohibition
            # ("nhưng không được lấy đồ") does not negate an earlier success.
            outcome = words[next_word:next_word+3]
            if (outcome == ["nhưng", "không", "thành"]
                    or outcome == ["nhưng", "không", "được"]
                    and (next_word + 3 == len(words) or words[next_word+3] in {".", ",", ";", "!", "?"})):
                mode = "negative"
            item, destination = _object(tail, words[i], previous, actors)
            after = CHANGES[words[i]] if (actors and item and field == "action" and mode == "performed") else None
            beat = Observation(source, source.start + tokens[i].start(), actors, words[i],
                               item, destination, link, mode, states.get(item), after)
            if after:
                states[item] = after
            yield beat
            # A relative clause describes the object. Keep the principal
            # verb's subject and item for the next coordinated action.
            if mode != "state":
                previous = beat
            start = i + 1
