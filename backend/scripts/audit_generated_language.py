"""Check language signals on disjoint VI/EN UI strings from the G1 baseline.

From backend with Git history available, run python -m scripts.audit_generated_language.
The input does not include any story from the model benchmark.
"""
import hashlib
import json
import re
import subprocess
import unicodedata
from collections import Counter
from pathlib import Path

from app.application.generated_language import WORDS, classify

ROOT = Path(__file__).resolve().parents[2]
BASE = "ff7c40a7bd6eaa5dd06acb5b00b0803cce0b558d"
DIGEST = "f0481f9665fd38c23c809f1abac92f03cc464079158ebfb34efceb4ff0edff66"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, encoding="utf-8")


def pairs():
    result = set()
    for name in git("ls-tree", "--name-only", BASE + ":frontend/app").splitlines():
        if not name.endswith("Copy.ts"):
            continue
        for row in git("show", BASE + ":frontend/app/" + name).splitlines():
            if not re.fullmatch(r'\s*".+":\s*".+",?\s*', row):
                continue
            entry = json.loads("{" + row.strip().rstrip(",") + "}")
            if len(entry) == 1:
                vi, en = next(iter(entry.items()))
                if vi != en and min(len(WORDS.findall(s)) for s in (vi, en)) >= 4:
                    result.add((vi, en))
    return sorted(result)


def audit():
    data = pairs()
    if hashlib.sha256(json.dumps(data).encode()).hexdigest() != DIGEST:
        raise ValueError("Unexpected evaluation corpus")
    counts = Counter()
    for pair in data:
        for lang, sample in zip(("vi", "en"), pair):
            actual = classify(sample)
            if classify(unicodedata.normalize("NFD", sample)) != actual:
                raise ValueError("Unicode normalization changed the signal")
            counts[lang, actual] += 1
    print(len(data), "pairs", DIGEST)
    print(counts)
    return counts


if __name__ == "__main__":
    audit()
