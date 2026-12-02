"""Readability and lexical statistics used to compare generated passages
with the reference form.  Pure standard library."""
from __future__ import annotations

import re

_WORD = re.compile(r"[A-Za-z][A-Za-z'’-]*")
_ABBREV = re.compile(r"\b(?:Mr|Mrs|Ms|Dr|St|Jr|Sr|Mt)\.$")
_SENT_END = re.compile(r"(?<=[.!?])[\"”’)]*\s+(?=[\"“‘(]*[A-Z0-9])")


def words(text: str) -> list[str]:
    return _WORD.findall(text)


def sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text.strip())
    if not text:
        return []
    parts = _SENT_END.split(text)
    merged = []
    for p in parts:
        if merged and _ABBREV.search(merged[-1]):
            merged[-1] += " " + p          # "Mr. Lee" is not a sentence break
        else:
            merged.append(p)
    return [p for p in merged if words(p)]


def syllables(word: str) -> int:
    w = word.lower().strip("'’-")
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:es|ed|e)$", "", w) or w
    groups = re.findall(r"[aeiouy]+", w)
    return max(1, len(groups))


def flesch_kincaid_grade(text: str) -> float:
    ws = words(text)
    ss = sentences(text)
    if not ws or not ss:
        return 0.0
    syl = sum(syllables(w) for w in ws)
    return 0.39 * (len(ws) / len(ss)) + 11.8 * (syl / len(ws)) - 15.59


def stats(text: str) -> dict:
    ws = words(text)
    ss = sentences(text)
    n = len(ws) or 1
    sample = [w.lower() for w in ws[:300]]
    return {
        "words": len(ws),
        "sentences": len(ss),
        "avg_sentence_len": round(len(ws) / (len(ss) or 1), 2),
        "fk_grade": round(flesch_kincaid_grade(text), 2),
        "long_word_pct": round(100 * sum(1 for w in ws if len(w) >= 7) / n, 2),
        "polysyllable_pct": round(100 * sum(1 for w in ws if syllables(w) >= 3) / n, 2),
        "ttr_300": round(len(set(sample)) / (len(sample) or 1), 3),
    }


def mean(xs):
    xs = list(xs)
    return round(sum(xs) / len(xs), 2) if xs else 0.0
