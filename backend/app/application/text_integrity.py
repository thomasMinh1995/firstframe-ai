"""Inspect text before rendering. Glyph coverage is a separate PDF check."""
import re
import unicodedata


def unusual(text):
    return re.search(r"[\u0180-\u01ff\u200b\ufffd]", re.sub("[ơưƠƯ]", "", text))


def suspect(text):
    # Remove tone marks, retaining vowel shapes. Only flag unlikely Vietnamese pairs.
    word = "".join(c for c in unicodedata.normalize("NFD", text.casefold())
                   if c not in "\u0300\u0301\u0303\u0309\u0323")
    return any(not token.isascii() and re.search(r"[eêâă]i", plain)
               for token, plain in zip(text.split(), unicodedata.normalize("NFC", word).split()))


def damaged_field(scene, link, sources):
    # Leave author-provided spelling and names alone. Limit language heuristics
    # to generated Vietnamese prose, never a font's repertoire.
    source = unicodedata.normalize("NFC", " ".join(sources))
    vietnamese = bool(re.search("[ăâđêôơưẠ-ỹ]", source, re.IGNORECASE))
    for field in ("action", "transition", "title", "characters", "location", "time"):
        text = link if field == "transition" else getattr(scene, field, "")
        for match in re.finditer(r"\S+", text or ""):
            word = unicodedata.normalize("NFC", match[0])
            if ("\ufffd" in word or "\u200b" in word or
                    (vietnamese and field in ("action", "transition") and word.islower()
                     and (unusual(word) or suspect(word) or re.search("[åøæßðþ]", word)) and word.strip(".,?!;:") not in source)):
                return field, text[max(0, match.start()-40):match.end()+40]
