"""Library of complete, individually written Reading passages.

Each passage in ``actgen/data/library/<kind>.json`` was written as a whole,
with its own nine questions; nothing in it is recombined.  Questions are
stored in the canonical order for their passage position (see
``engine.PASSAGE_STYLES``), with the correct answer listed first unless the
question sets ``"fixed": true`` (choices in a natural order, ``answer``
given explicitly).

Selection:

* With an explicit seed, a passage is chosen deterministically, so a form
  can be reproduced.
* Without a seed, the least-used passages are chosen and recorded in a
  small state file (``$ACTGEN_STATE`` or ``~/.actgen/used.json``), so a
  student does not see the same passage twice until the library has been
  used up.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from ..model import Passage, Question

KINDS = ["literary_narrative", "informational_humanities", "paired_informational", "informational_natural_science"]
LABELS = {"literary_narrative": "LITERARY NARRATIVE"}
CATEGORIES = [
    ["CS", "KID", "KID", "CS", "KID", "KID", "KID", "CS", "KID"],
    ["CS", "KID", "KID", "CS", "CS", "KID", "KID", "CS", "CS"],
    ["KID", "CS", "KID", "KID", "KID", "KID", "IKI", "IKI", "IKI"],
    ["IKI", "KID", "CS", "KID", "CS", "KID", "IKI", "KID", "CS"],
]


def load(kind: str) -> list[dict]:
    """All passages of one kind: every ``*.json`` file in ``data/library/<kind>/`` (one passage or a list)."""
    from importlib import resources
    d = resources.files("actgen").joinpath("data", "library", kind)
    out = []
    try:
        files = sorted((f for f in d.iterdir() if f.name.endswith(".json")), key=lambda f: f.name)
    except (FileNotFoundError, NotADirectoryError, OSError):
        return out
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        out.extend(data if isinstance(data, list) else [data])
    return out


def state_path() -> Path:
    return Path(os.environ.get("ACTGEN_STATE") or Path.home() / ".actgen" / "used.json")


def _read_state() -> dict:
    try:
        return json.loads(state_path().read_text())
    except (OSError, ValueError):
        return {}


def _write_state(st: dict) -> None:
    try:
        p = state_path()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(st, indent=1))
    except OSError:
        pass


def choose(kind: str, rng, track: bool, avoid_topics=()) -> dict | None:
    items = [it for it in load(kind) if not it.get("topic") or it.get("topic") not in set(avoid_topics)] or load(kind)
    if not items:
        return None
    if not track:
        return rng.choice(items)
    st = _read_state()
    used = st.setdefault(kind, {})
    least = min(used.get(it["id"], 0) for it in items)
    pool = [it for it in items if used.get(it["id"], 0) == least]
    item = rng.choice(pool)
    used[item["id"]] = used.get(item["id"], 0) + 1
    _write_state(st)
    return item


def remaining(kind: str) -> int:
    items = load(kind)
    used = _read_state().get(kind, {})
    return sum(1 for it in items if not used.get(it["id"]))


def to_passage(item: dict, position: int, rng) -> Passage:
    qs = []
    for k, q in enumerate(item["questions"]):
        choices = list(q["choices"])
        if q.get("fixed"):
            answer = q["answer"]
        else:
            correct = choices[0]
            rng.shuffle(choices)
            answer = choices.index(correct)
        qs.append(Question(stem=q["stem"], choices=choices, answer=answer, category=CATEGORIES[position][k],
                           style="library"))
    meta = {"source": "library", "id": item["id"], "topic": item.get("topic")}
    if "pair_split" in item:
        meta["pair_split"] = item["pair_split"]
    return Passage(title=f"Passage {'I II III IV'.split()[position]}", label=item.get("label", "INFORMATIONAL"),
                   intro=item["intro"], paragraphs=list(item["paragraphs"]), questions=qs, kind=item["kind"],
                   meta=meta)


def validate(item: dict, position: int) -> list[str]:
    """Return a list of problems with a library (or model-written) passage; empty means valid."""
    from ..analysis import classify, textstats
    from .engine import PASSAGE_STYLES
    errs = []
    for key in ("id", "kind", "intro", "paragraphs", "questions"):
        if key not in item:
            errs.append(f"missing {key}")
    if errs:
        return errs
    if item["kind"] != KINDS[position]:
        errs.append(f"kind {item['kind']} != {KINDS[position]}")
    paras = item["paragraphs"]
    words = textstats.stats(" ".join(paras))["words"]
    lo, hi = (450, 1100)
    if not lo <= words <= hi:
        errs.append(f"{words} words (expected {lo}-{hi})")
    for i in range(1, len(paras)):
        w = re.findall(r"[a-z']+", paras[i].lower())
        g = {tuple(w[j:j + 5]) for j in range(len(w) - 4)}
        for e in paras[:i]:
            we = re.findall(r"[a-z']+", e.lower())
            ge = {tuple(we[j:j + 5]) for j in range(len(we) - 4)}
            if g and len(g & ge) / len(g) > 0.25:
                errs.append(f"paragraph {i + 1} repeats text from an earlier paragraph")
                break
    if position == 2 and not (0 < item.get("pair_split", 0) < len(paras)):
        errs.append("paired passage needs pair_split")
    qs = item["questions"]
    if len(qs) != 9:
        return errs + [f"{len(qs)} questions"]
    for k, (q, style) in enumerate(zip(qs, PASSAGE_STYLES[position])):
        got = classify.reading(q["stem"])
        if got != style:
            errs.append(f"Q{k + 1} classified {got}, expected {style}: {q['stem']}")
        ch = q["choices"]
        if len(ch) != 4 or len(set(ch)) != 4:
            errs.append(f"Q{k + 1} needs 4 distinct choices")
        if q.get("fixed") and q.get("answer") not in range(4):
            errs.append(f"Q{k + 1} fixed order needs answer 0-3")
        for n in re.findall(r"paragraph (\d+)", q["stem"]):
            if int(n) > len(paras):
                errs.append(f"Q{k + 1} cites paragraph {n} of {len(paras)}")
        m = re.search(r"paragraph (\d+), the word \*?([\w-]+)\*?", q["stem"])
        if m and m.group(2).lower() not in paras[int(m.group(1)) - 1].lower():
            errs.append(f"Q{k + 1}: '{m.group(2)}' not in paragraph {m.group(1)}")
        m = re.search(r"the phrase [\"“]([^\"”]+)[\"”]", q["stem"])
        if m and m.group(1).lower() not in " ".join(paras).lower():
            errs.append(f"Q{k + 1}: phrase '{m.group(1)}' not in passage")
    return errs
