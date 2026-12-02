"""Library of complete, individually written English passages.

Files: ``actgen/data/library/english/<id>.json`` (format in
``docs/ENGLISH_LIBRARY_FORMAT.md``).  Each passage is written whole with its
own underlined portions and questions; markup numbers are local (1..n) and
are renumbered when the passage is placed in a test.

A test needs four long passages (10 questions) and two short ones (5), in
the order long, short, long, long, short, long.  The first 40 questions are
scored and must total POW 15, KLA 8, CSE 17, so the scored long passages are
two with POW 4 / KLA 2 / CSE 4 and one with POW 3 / KLA 2 / CSE 5, and the
scored short passage is POW 2 / KLA 1 / CSE 2.
"""
from __future__ import annotations

import json
import re
from collections import Counter

from ..model import Passage, Question
from ..reading import library as rlib

KIND = "english"
MARK = re.compile(r"⟦(U|BOX) (\d+)(?:\|[^⟧]+)?⟧")
NEED = {"long": 10, "short": 5}
WORDS = {"long": (240, 400), "short": (160, 300)}
UNDERLINE_STYLES = {"grammar", "transition", "tone", "redundancy", "precision", "pattern"}


def load() -> list[dict]:
    return rlib.load(KIND)


def mix(item: dict) -> tuple[int, int, int]:
    c = Counter(q["category"] for q in item["questions"])
    return c["POW"], c["KLA"], c["CSE"]


def validate(item: dict) -> list[str]:
    from ..analysis import classify, textstats
    errs = []
    for key in ("id", "title", "length", "paragraphs", "questions"):
        if key not in item:
            errs.append(f"missing {key}")
    if errs:
        return errs
    length = item["length"]
    if length not in NEED:
        return [f"length must be long or short, not {length}"]
    n = NEED[length]
    qs = item["questions"]
    if len(qs) != n:
        errs.append(f"{len(qs)} questions (a {length} passage needs {n})")
    text = " ".join(item["paragraphs"])
    plain = re.sub(r"⟦U \d+\|([^⟧]+)⟧", r"\1", text)
    plain = re.sub(r"⟦[^⟧]*⟧", "", plain)
    words = len(textstats.words(plain))
    lo, hi = WORDS[length]
    if not lo <= words <= hi:
        errs.append(f"{words} words (a {length} passage should have {lo}-{hi})")
    marks = Counter(int(m.group(2)) for m in MARK.finditer(text))
    for k, q in enumerate(qs, 1):
        whole = q.get("whole", False) or "placed at" in (q.get("stem_after") or "")
        if whole and marks.get(k):
            errs.append(f"Q{k} is a whole-passage or placement question and must not have a ⟦U⟧/⟦BOX⟧ marker")
        if not whole and marks.get(k, 0) != 1:
            errs.append(f"Q{k} needs exactly one ⟦U {k}|...⟧ or ⟦BOX {k}⟧ marker (found {marks.get(k, 0)})")
        ch = q.get("choices", [])
        if len(ch) != 4 or len(set(ch)) != 4:
            errs.append(f"Q{k} needs 4 distinct choices")
        if q.get("answer") not in range(4):
            errs.append(f"Q{k} answer must be 0-3")
        if q.get("category") not in ("POW", "KLA", "CSE"):
            errs.append(f"Q{k} category must be POW, KLA or CSE")
        style = classify.english(" ".join(filter(None, [q.get("stem", ""), q.get("stem_after", "")])))
        if style == "other" and not whole:
            errs.append(f"Q{k} stem does not match any ACT English question type: {q.get('stem')}")
        if style in UNDERLINE_STYLES and ch and ch[0] != "NO CHANGE":
            errs.append(f"Q{k} ({style}) must list \"NO CHANGE\" as the first choice")
        if "placed at" in (q.get("stem_after") or "") and not all(f"⟦PT {p}⟧" in text for p in "ABCD"):
            errs.append(f"Q{k} is a placement question but the passage lacks ⟦PT A⟧..⟦PT D⟧ markers")
    if marks and max(marks) > n:
        errs.append(f"marker number {max(marks)} has no question")
    pow_, kla, cse = mix(item)
    ok = {(4, 2, 4), (3, 2, 5)} if length == "long" else {(2, 1, 2)}
    if (pow_, kla, cse) not in ok:
        errs.append(f"category mix POW {pow_} / KLA {kla} / CSE {cse}; allowed: {sorted(ok)}")
    return errs


def _renumber(text: str, first: int) -> str:
    text = re.sub(r"⟦U (\d+)\|", lambda m: f"⟦U {int(m.group(1)) + first - 1}|", text)
    return re.sub(r"⟦BOX (\d+)⟧", lambda m: f"⟦BOX {int(m.group(1)) + first - 1}⟧", text)


def to_passage(item: dict, first: int) -> Passage:
    qs = []
    for k, q in enumerate(item["questions"]):
        question = Question(stem=q["stem"], choices=list(q["choices"]), answer=q["answer"], category=q["category"],
                            style="library", number=first + k, quote=q.get("quote"), stem_after=q.get("stem_after"),
                            explanation=q.get("explanation", ""))
        if q.get("whole") or "placed at" in (q.get("stem_after") or ""):
            question.meta["whole_passage"] = True
        qs.append(question)
    return Passage(title=item["title"], label="", paragraphs=[_renumber(p, first) for p in item["paragraphs"]],
                   questions=qs, kind=item.get("genre", "library"),
                   meta={"numbered_paragraphs": False, "source": "library", "id": item["id"]})


def choose_set(rng, track: bool, avoid_topics=()) -> list[dict] | None:
    """Pick 4 long + 2 short passages in test order with the scored category mix, or None.

    Passages whose ``topic`` is in ``avoid_topics`` (e.g. already used by the
    Reading section of the same test) are skipped."""
    items = [it for it in load() if it.get("topic") not in set(avoid_topics)]
    st = rlib._read_state() if track else {}
    used = st.get(KIND, {})
    key = lambda it: (used.get(it["id"], 0), rng.random())
    longs = sorted((it for it in items if it.get("length") == "long"), key=key)
    shorts = sorted((it for it in items if it.get("length") == "short"), key=key)
    l3 = [it for it in longs if mix(it) == (3, 2, 5)]
    l4 = [it for it in longs if mix(it) == (4, 2, 4)]
    if len(l3) < 1 or len(l4) < 2 or len(longs) < 4 or len(shorts) < 2:
        return None
    picked: list[dict] = []
    topics: set = set()

    def take(pool):
        for it in pool:
            t = it.get("topic")
            if it not in picked and (t is None or t not in topics):
                picked.append(it)
                if t:
                    topics.add(t)
                return it
        return None

    a, b, c = take(l4), take(l4), take(l3)
    d = take(longs)
    s1, s2 = take(shorts), take(shorts)
    if None in (a, b, c, d, s1, s2):
        return None
    order = [a, s1, c, b, s2, d]
    if track:
        for it in order:
            used[it["id"]] = used.get(it["id"], 0) + 1
        st[KIND] = used
        rlib._write_state(st)
    return order


def remaining() -> int:
    used = rlib._read_state().get(KIND, {})
    return sum(1 for it in load() if not used.get(it["id"]))
