"""Compare generated tests with the reference profile.

Profiles are computed with the same classifier and readability measures that
``tools/build_reference_profile.py`` applied to the reference form, so the
numbers are directly comparable."""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from . import classify, textstats

REF = Path(__file__).resolve().parents[1] / "data" / "reference_profile.json"


def _plain(s: str) -> str:
    s = re.sub(r"⟦U \d+\|(.+?)⟧", r"\1", s)
    return re.sub(r"⟦[^⟧]*⟧", "", s)


def profile(test) -> dict:
    out = {"sections": {}}
    letters = Counter()
    for sec in test.sections:
        qs = sec.all_questions()
        for q in qs:
            letters[q.answer_letter] += 1
        styles = Counter(classify.classify(sec.name, " ".join(filter(None, [q.stem, q.stem_after]))) for q in qs)
        d = {"questions": len(qs),
             "stem_words_mean": textstats.mean(len(textstats.words(q.stem)) for q in qs),
             "option_words_mean": textstats.mean(len(textstats.words(o)) for q in qs for o in q.choices),
             "styles": dict(styles),
             "categories": dict(Counter(q.category for q in qs if q.scored))}
        if sec.name in ("english", "reading"):
            d["passages"] = [textstats.stats(_plain(" ".join(p.paragraphs))) for p in sec.passages]
        if sec.name == "science":
            d["passage_types"] = [p.kind for p in sec.passages]
            d["figures"] = sum(1 for p in sec.passages for k, b in p.blocks if k == "figure")
        if sec.name == "math":
            d["topics"] = [q.style for q in qs]
        out["sections"][sec.name] = d
    out["answer_letters"] = dict(letters)
    return out


def _avg(dicts):
    keys = set().union(*dicts)
    return {k: sum(d.get(k, 0) for d in dicts) / len(dicts) for k in keys}


def main(runs: int = 10, seed: int = 1) -> dict:
    from ..generator import generate
    import pkgutil
    ref = json.loads(pkgutil.get_data("actgen", "data/reference_profile.json"))
    profs = [profile(generate(seed + i)) for i in range(runs)]
    report = {}
    print(f"Comparison of {runs} generated forms with {ref['source']}\n")
    for name in ("english", "math", "reading", "science"):
        R = ref["sections"][name]
        G = [p["sections"][name] for p in profs]
        print(f"== {name.upper()}")
        rows = [("questions", R["questions_parsed"], sum(g["questions"] for g in G) / runs),
                ("stem words (mean)", R["stem_words_mean"], sum(g["stem_words_mean"] for g in G) / runs),
                ("option words (mean)", R["option_words_mean"], sum(g["option_words_mean"] for g in G) / runs)]
        if "passages" in R:
            for key in ("words", "avg_sentence_len", "fk_grade", "long_word_pct"):
                rv = textstats.mean(p[key] for p in R["passages"])
                gv = textstats.mean(p[key] for g in G for p in g["passages"])
                rows.append((f"passage {key} (mean)", rv, gv))
        for label, rv, gv in rows:
            flag = "" if rv == 0 or abs(gv - rv) / abs(rv) <= 0.2 else "  <-- off by >20%"
            print(f"  {label:<28} ref {rv:>7.2f}   gen {gv:>7.2f}{flag}")
        cats_ref = ref["structure"][name]["categories"]
        cats_gen = _avg([g["categories"] for g in G])
        if name == "math":
            cats_gen = {"PHM": sum(v for k, v in cats_gen.items() if k != "IES"), "IES": cats_gen.get("IES", 0)}
        print("  categories:", ", ".join(f"{k} ref {v} gen {cats_gen.get(k, 0):.1f}" for k, v in cats_ref.items()))
        if name != "math":
            sr = R["styles"]
            sg = _avg([g["styles"] for g in G])
            keys = sorted(set(sr) | set(sg), key=lambda k: -sr.get(k, 0))
            print("  question styles (count per form):")
            for k in keys:
                print(f"    {k:<18} ref {sr.get(k, 0):>4}   gen {sg.get(k, 0):>5.1f}")
        report[name] = {"rows": rows, "categories": cats_gen}
        print()
    lr = ref.get("answer_letter_distribution", {})
    lg = _avg([p["answer_letters"] for p in profs])
    print("== ANSWER LETTERS:", ", ".join(f"{k} ref {lr.get(k, 0)} gen {lg.get(k, 0):.1f}" for k in "ABCDFGHJ"))
    ref_topics = [t for t, _ in ref["structure"]["math"]["topics"]]
    gen_topics = profs[0]["sections"]["math"]["topics"]
    match = sum(1 for a, b in zip(ref_topics, gen_topics) if a == b)
    print(f"== MATH topic-by-position match with reference ramp (form {seed}): {match}/45")
    return report


if __name__ == "__main__":
    main()
