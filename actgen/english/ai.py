"""English passages written by the local open-weight model (see ``actgen/ai_setup.py``).

The model never has to produce ACT markup itself:

1. It writes a clean, correct essay paragraph by paragraph.
2. For each question the code picks a sentence and asks for one small edit:
   a span copied from the sentence plus three faulty versions (grammar,
   wordiness, vagueness, tone), a transition with three illogical
   alternatives, a paragraph ending with three off-purpose alternatives, or an
   extra sentence for an add-or-not question.
3. The code places the underline (showing either the correct or a faulty
   version), builds the choices with NO CHANGE first, numbers everything, and
   checks each item by having the model answer it blind, twice, with the
   choices in different orders.

The result is validated exactly like a hand-written library passage.
"""
from __future__ import annotations

import re

from ..analysis import textstats
from ..reading import local_steps as LS
from . import library

TOPICS = ["an inventor few people remember", "a small museum", "a migrating animal", "a regional food", "a bridge",
          "a musician", "a summer job", "a public park", "a scientific instrument", "a festival", "a river",
          "an early aviator", "a lighthouse keeper", "a type of cloud", "a bookshop", "a family tradition",
          "a forgotten sport", "a desert plant", "a city's subway", "a printing press", "a community garden",
          "a chess player", "a glacier", "a radio station", "a school robotics team", "a historic hotel"]

GRAMMAR_ERRORS = ["subject-verb agreement", "verb tense or verb form", "pronoun case or pronoun agreement",
                  "comma use (a missing or misplaced comma around a nonessential phrase)",
                  "apostrophe or possessive form", "a comma splice or run-on sentence",
                  "a misplaced or dangling modifier", "faulty parallel structure", "comparative or superlative form"]
KLA = {"redundancy": ("Which choice is least redundant in context?",
                      "three wordier versions that repeat an idea already expressed (e.g. 'returned back again')"),
       "precision": ("Which choice is clearest and most precise in context?",
                     "three vaguer or less precise versions (e.g. 'did a thing about it')"),
       "tone": ("Which choice most effectively maintains the essay’s tone?",
                "three versions in a clearly too-casual or slangy tone")}

TRANSITIONS = {"contrast": ["However", "Nevertheless", "Even so", "Still"],
               "cause": ["As a result", "Therefore", "Consequently", "For this reason"],
               "addition": ["Moreover", "In addition", "Furthermore", "Also"],
               "example": ["For example", "For instance"],
               "time": ["Later", "Eventually", "Afterward", "Soon"]}
COMPATIBLE = {("addition", "example"), ("example", "addition"), ("time", "addition"), ("addition", "time"),
              ("cause", "time"), ("time", "cause")}       # pairs too close to serve as clearly wrong answers

PLAN = {"long": dict(n=4, words=72), "short": dict(n=3, words=62)}   # aim mid-range; the model lands within ~15%


def _essay(st, length, rng):
    cfg = PLAN[length]
    LS.PLAN["eng_" + length] = dict(n=cfg["n"], words=cfg["words"], brief=(
        "a polished essay for the ACT English test: clear, mature, magazine-style prose with varied, fairly long "
        "sentences and precise vocabulary. Use only facts you are sure of (or make it a personal narrative)"))
    body = LS.write_text(st, "eng_" + length, rng.choice(TOPICS), min_words=170 if length == "short" else 245,
                         max_words=295 if length == "short" else 395)
    return body


def _span_item(st, sent, kind, rng):
    """Return (span, faulty_versions) for a sentence, or None."""
    if kind == "grammar":
        err = rng.choice(GRAMMAR_ERRORS)
        want = f"three different INCORRECT versions of that span, each containing an error in {err}"
    else:
        want = KLA[kind][1]
    for _ in range(3):
        d = st.json(f"Sentence: {sent}\n\nCopy a span of 2 to 8 consecutive words EXACTLY as it appears in this "
                    f"sentence, then write {want}. Each version replaces only that span and must differ from the "
                    "others. Reply with JSON only: {\"span\": \"...\", \"versions\": [\"...\", \"...\", \"...\"]}")
        if not d:
            continue
        span, vers = str(d.get("span", "")).strip(), [str(v).strip() for v in d.get("versions", [])][:3]
        if (span and span in sent and len(span.split()) <= 10 and len(vers) == 3 and len(set(vers)) == 3
                and span not in vers and all(v and "⟦" not in v and len(v.split()) <= 16 for v in vers)):
            if kind == "redundancy" and not all(len(v.split()) >= len(span.split()) + 2 for v in vers):
                continue                       # redundant versions must actually be wordier
            return span, vers
    return None


def _blind(st, context: str, question: str, options: list[str], right: int) -> bool:
    letters = "ABCD"
    for order in ([3, 1, 0, 2], [1, 2, 3, 0]):
        shown = [options[i] for i in order]
        d = st.json(f"{context}\n\n{question}\n" + "\n".join(f"{letters[k]}. {o}" for k, o in enumerate(shown))
                    + "\n\nWhich ONE choice is best? Reply with JSON only: {\"answer\": \"A\"}")
        if not d or str(d.get("answer", "")).strip()[:1].upper() != letters[order.index(right)]:
            return False
    return True


def _slots(mix):
    pow_, kla, cse = mix
    kla_kinds = ["redundancy", "precision", "tone"][:kla] if kla <= 3 else ["redundancy"] * kla
    pow_kinds = (["transition", "goal", "add", "transition"])[:pow_]
    return ["grammar"] * cse + kla_kinds + pow_kinds


def write_passage(length: str, mix: tuple, rng, call, log=print) -> dict | None:
    st = LS.Step(call, log)
    st.extra = {"narration": "first"}
    log(f"  writing a {length} English essay...")
    body = _essay(st, length, rng)
    if not body:
        return None
    paras = body["paragraphs"]
    sents = [textstats.sentences(p) for p in paras]
    slots = _slots(mix)
    rng.shuffle(slots)
    # candidate sentence positions, never the same sentence twice
    pos = [(pi, si) for pi, ss in enumerate(sents) for si in range(len(ss))]
    rng.shuffle(pos)
    used = set()
    items = []                       # (pi, si, kind, data)
    for kind in slots:
        log(f"    question ({kind})...")
        got = None
        for (pi, si) in pos:
            if (pi, si) in used:
                continue
            if kind == "transition" and si == 0:
                continue
            if kind == "goal" and si != len(sents[pi]) - 1:
                continue
            sent = sents[pi][si]
            ctx = f"Paragraph:\n{paras[pi]}"
            if kind in ("grammar", "redundancy", "precision", "tone"):
                r = _span_item(st, sent, kind, rng)
                if not r:
                    continue
                span, vers = r
                opts = [sent.replace(span, v, 1) for v in vers]
                question = ("Which version of the sentence is most grammatically correct?" if kind == "grammar"
                            else KLA[kind][0])
                if not _blind(st, ctx, question, [sent] + opts, 0):
                    continue
                got = dict(kind=kind, span=span, right=span, wrong=vers)
            elif kind == "transition":
                prev = sents[pi][si - 1]
                d = st.json(f"Sentence 1: {prev}\nSentence 2: {sent}\n\nHow does sentence 2 relate to sentence 1? "
                            "Choose exactly one: contrast, cause, addition, example, time. "
                            "Reply with JSON only: {\"relation\": \"...\"}")
                rel = str((d or {}).get("relation", "")).strip().lower()
                if rel not in TRANSITIONS:
                    continue
                best = rng.choice(TRANSITIONS[rel])
                pool = [w for r in TRANSITIONS if r != rel and (rel, r) not in COMPATIBLE for w in TRANSITIONS[r]]
                bad = rng.sample(pool, 3)
                first = sent if re.match(r"(I\b|[A-Z][a-z]+ [A-Z]|[A-Z]{2})", sent) else sent[0].lower() + sent[1:]
                # Small models judge transitions poorly in multiple-choice form, so instead check that
                # the relationship is identified consistently when asked a second, differently worded way.
                d2 = st.json(f"First: {prev}\nThen: {sent}\n\nWhich word best names the connection from the first "
                             "sentence to the second: contrast, cause, addition, example, or time? Reply with JSON "
                             "only: {\"connection\": \"...\"}")
                if str((d2 or {}).get("connection", "")).strip().lower() != rel:
                    continue
                sents[pi][si] = f"{best}, {first}"
                got = dict(kind=kind, span=best + ",", right=best + ",", wrong=[b + "," for b in bad])
            elif kind == "goal":
                d = st.json(f"{ctx}\n\nThe last sentence of this paragraph is: {sent}\nWrite three other sentences "
                            "that are accurate and on the same subject but would NOT conclude this paragraph "
                            "well (they introduce a side detail or a new topic). Reply with JSON only: "
                            "{\"alternatives\": [\"...\", \"...\", \"...\"]}")
                alts = [str(a).strip() for a in (d or {}).get("alternatives", [])][:3]
                if len(alts) < 3 or len(set(alts)) < 3 or not _blind(
                        st, ctx.replace(sent, "_____"), "Which sentence best concludes the paragraph?", [sent] + alts, 0):
                    continue
                got = dict(kind=kind, span=sent, right=sent, wrong=alts)
            elif kind == "add":
                relevant = rng.random() < 0.5
                d = st.json(f"{ctx}\n\nWrite one accurate sentence that could be inserted right after this sentence: "
                            f"\"{sent}\". The new sentence should be "
                            + ("clearly relevant: it adds a specific supporting detail." if relevant else
                               "accurate but clearly off-topic for this paragraph (a distracting side detail).")
                            + " Then give two reasons that begin 'Yes, because' and two that begin 'No, because'. "
                              "In the list that matches the right decision, put the TRUE reason first and a "
                              "plausible but wrong reason second. Reply with JSON only: {\"sentence\": \"...\", "
                              "\"yes\": [\"Yes, because ...\", \"Yes, because ...\"], "
                              "\"no\": [\"No, because ...\", \"No, because ...\"]}")
                yes = [str(x).strip() for x in (d or {}).get("yes", [])][:2]
                no = [str(x).strip() for x in (d or {}).get("no", [])][:2]
                if (not d or not d.get("sentence") or len(yes) < 2 or len(no) < 2
                        or not all(x.lower().startswith("yes") for x in yes)
                        or not all(x.lower().startswith("no") for x in no) or len(set(yes + no)) < 4):
                    continue
                good, bad = (yes, no) if relevant else (no, yes)
                right, wrong = good[0], [good[1]] + bad
                if not _blind(st, ctx + f"\n\nProposed sentence to add after \"{sent}\": {d['sentence']}",
                              "Should the writer add it?", [right] + wrong, 0):
                    continue
                got = dict(kind=kind, quote=str(d["sentence"]).strip(), right=right, wrong=wrong)
            if got:
                used.add((pi, si))
                got.update(pi=pi, si=si)
                items.append(got)
                break
        if not got:
            log(f"    could not make a {kind} question")
            return None
    return _assemble(body["title"], length, sents, items, rng)


STEMS = {"grammar": ("Which choice makes the sentence most grammatically acceptable?", "CSE"),
         "transition": ("Which transition word or phrase is most logical in context?", "POW"),
         "goal": ("Given that all the choices are accurate, which one best concludes the paragraph?", "POW"),
         "redundancy": (KLA["redundancy"][0], "KLA"), "precision": (KLA["precision"][0], "KLA"),
         "tone": (KLA["tone"][0], "KLA")}


def _assemble(title, length, sents, items, rng) -> dict | None:
    items.sort(key=lambda it: (it["pi"], it["si"]))
    questions = []
    for k, it in enumerate(items, 1):
        pi, si = it["pi"], it["si"]
        s = sents[pi][si]
        if it["kind"] == "add":
            sents[pi][si] = f"{s} ⟦BOX {k}⟧"
            choices = [it["right"]] + it["wrong"]
            rng.shuffle(choices)
            questions.append({"stem": "At this point, the writer is considering adding the following accurate sentence:",
                              "quote": it["quote"], "stem_after": "Should the writer make this addition here?",
                              "choices": choices, "answer": choices.index(it["right"]), "category": "POW"})
            continue
        show_right = rng.random() < 0.25
        shown = it["right"] if show_right else it["wrong"][0]
        sents[pi][si] = s.replace(it["span"], f"⟦U {k}|{shown}⟧", 1)
        others = [it["right"]] + it["wrong"]
        others.remove(shown)
        rng.shuffle(others)
        choices = ["NO CHANGE"] + others
        answer = 0 if show_right else choices.index(it["right"])
        stem, cat = STEMS[it["kind"]]
        questions.append({"stem": stem, "choices": choices, "answer": answer, "category": cat})
    item = {"id": f"ai-eng-{rng.randrange(10**9)}", "title": title, "genre": "ai", "length": length,
            "paragraphs": [" ".join(ss) for ss in sents], "questions": questions}
    errs = library.validate(item)
    return None if errs else item
