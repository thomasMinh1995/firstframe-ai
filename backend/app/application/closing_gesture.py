"""A single performed action immediately before the reserved line."""
import re

from app.application.review_opposition import normalized


# A closed set of gestures avoids swallowing a change of subject or another verb.
_JOIN = r"(?:,|,? (?:rồi|và)) "
_PULL = (rf"(?:(?P<notice>(?:nhìn )?thấy vết hằn){_JOIN})?"
         r"kéo (?:chiếc )?ghế(?P<place> bên cạnh(?: mình)?)?")


def chair_cue(cue, speaker, verb):
    return bool(re.fullmatch(rf"{re.escape(speaker)} {_PULL}{_JOIN}{verb}", cue, re.I))


def names_another_speaker(text, line, name):
    """The model can change both closing_speaker and the action in the same response."""
    tag = rf"{re.escape(name)} (?:{_PULL}{_JOIN})?(?:asks|says|hỏi|nói)"
    return re.search(rf'(?:^|[.!?;\n])\s*{tag}[:,]?\s*[“"]{re.escape(line)}[”"]', text, re.I)


def trim_repeated_pull(before, prefix, source):
    """Keep the author's cue, trimming only its adjacent copy in the resolution."""
    cue = re.fullmatch(rf"(?P<actor>\w+(?: \w+){{0,2}}?) {_PULL}{_JOIN}(?:nói|hỏi)", prefix.rstrip(" :"), re.I)
    if not cue or not all(word.istitle() for word in cue["actor"].split()):
        return before
    # When the author actually specifies two pulls, preserve them both.
    if len(re.findall(r"\bkéo (?:chiếc )?ghế\b", normalized(source))) > 1:
        return before
    # A placeholder for the same spoken cue can trail a simultaneous
    # action in the resolution. Keep that action, not the duplicate cue.
    state, link, preview = before.rpartition(", trong khi ")
    if link and state and normalized(preview) == normalized(prefix.rstrip(" :") + " câu thoại."):
        return state + "."
    prior = re.search(rf"(?:^|(?P<sep>[.!?,]) ){re.escape(cue['actor'])} {_PULL}\.?$", before, re.I)
    if not prior:
        return before
    if prior["notice"] and not cue["notice"]:
        return before
    if not normalized(cue["place"] or "").startswith(normalized(prior["place"] or "")):
        return before
    if not prior["sep"]:
        return ""
    return before[:prior.start()] + ("." if prior["sep"] == "," else prior["sep"])
