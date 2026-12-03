"""Validate library passages:  python -m actgen.reading.check_library [FILE ...]

With no arguments, checks every file in actgen/data/library/.  Exits 1 on any problem."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from ..analysis import textstats
from .library import KINDS, validate

LIB = Path(__file__).resolve().parents[1] / "data" / "library"


def main(argv=None) -> int:
    files = [Path(a) for a in (argv if argv is not None else sys.argv[1:])] or sorted(LIB.rglob("*.json"))
    bad = 0
    ids = {}
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        for item in (data if isinstance(data, list) else [data]):
            if f.parent.name == "english":
                from ..english.library import validate as evalidate
                errs = evalidate(item)
                st = textstats.stats(re.sub(r"⟦[^⟧|]*\|?([^⟧]*)⟧", r"\1", " ".join(item.get("paragraphs", []))))
            else:
                kind = item.get("kind", f.parent.name)
                pos = KINDS.index(kind) if kind in KINDS else KINDS.index(f.parent.name)
                errs = validate(item, pos)
                st = textstats.stats(" ".join(item.get("paragraphs", [])))
            if item.get("id") in ids:
                errs.append(f"duplicate id (also in {ids[item['id']]})")
            ids[item.get("id")] = f.name
            tag = "OK " if not errs else "BAD"
            print(f"{tag} {f.name} {item.get('id')}: {st['words']} words, {st['avg_sentence_len']} words/sentence, "
                  f"FK {st['fk_grade']}")
            for e in errs:
                print("     -", e)
            bad += bool(errs)
    print(f"{len(ids)} passages, {bad} with problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
