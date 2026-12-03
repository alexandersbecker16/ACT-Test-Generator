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

CONNECTIVE = (r"^(However|Still|Yet|But|Thus|Therefore|Moreover|Furthermore|In addition|Additionally|Also|"
              r"Meanwhile|Indeed|Nevertheless|Nonetheless|Consequently|As a result|For example|For instance|"
              r"Similarly|Likewise|In fact|Then|Later|Eventually|Afterward|Soon|Instead|Finally|Ultimately|"
              r"In contrast|On the other hand|Even so|Today|Now),\s+")
PLAN = {"long": dict(n=4, words=72), "short": dict(n=3, words=62)}   # aim mid-range; the model lands within ~15%


def _essay(st, length, rng, avoid_topics=()):
    cfg = PLAN[length]
    LS.PLAN["eng_" + length] = dict(n=cfg["n"], words=cfg["words"], brief=(
        "a polished essay for the ACT English test: clear, mature, magazine-style prose with varied, fairly long "
        "sentences and precise vocabulary. Use only facts you are sure of (or make it a personal narrative)"))
    body = LS.write_text(st, "eng_" + length, rng.choice([t for t in TOPICS if t not in set(avoid_topics)] or TOPICS), min_words=170 if length == "short" else 245,
                         max_words=295 if length == "short" else 395)
    return body


# Errors made by code: each wrong version is wrong whatever the context, so no model check is needed.
AGREE = {"is": "are", "are": "is", "was": "were", "were": "was", "has": "have", "have": "has", "does": "do"}
NONFINITE = {"is": ["be", "being", "been", "to be"], "are": ["be", "being", "been", "to be"],
             "was": ["be", "being", "been", "to be"], "were": ["be", "being", "been", "to be"], "has": ["having", "to have", "be having"],
             "have": ["having", "to have", "be having"], "does": ["doing", "to do", "be doing"]}
POSSESSIVE = {"its": ["it's", "its'", "their"], "their": ["there", "they're", "its"]}
SINGULAR, PLURAL = {"it", "he", "she", "this", "that"}, {"they", "we", "these", "those"}


def _rule_grammar(sent: str, rng):
    """(span, faulty_versions) made by replacing one word with forms that are wrong in any context, or None.
    A main verb becomes a non-finite form (be / being / to have); its/their become the usual confusions; the
    agreement swap (is -> are) is used only after a pronoun whose number is certain."""
    words = sent.split()
    spots = [i for i, w in enumerate(words) if i > 0 and w.lower() in {**NONFINITE, **POSSESSIVE}]
    if not spots:
        return None
    i = rng.choice(spots)
    lo, hi = max(0, i - rng.randint(1, 2)), min(len(words), i + rng.randint(2, 3))
    if any(re.search(r"[.,;:!?”\"]$", w) for w in words[lo:hi - 1]):
        return None                                 # keep the span inside one clause
    w, prev = words[i].lower(), words[i - 1].lower()
    if w in POSSESSIVE:
        subs = POSSESSIVE[w]
    else:
        subs = rng.sample(NONFINITE[w], 3)
        if (prev in SINGULAR and w in ("is", "was", "has", "does")) or (prev in PLURAL and w in ("are", "were", "have")):
            subs = [AGREE[w]] + rng.sample(subs, 2)
    vers = [" ".join(words[lo:i] + [v] + words[i + 1:hi]) for v in subs]
    span = " ".join(words[lo:hi])
    return (span, vers) if len(set(vers)) == 3 and span not in vers else None


def _rule_comma(sent: str, rng):
    """A 3-4 word stretch inside a clause, with a comma or semicolon dropped where none can go."""
    words = sent.split()
    stop = {"and", "but", "or", "which", "who", "that", "because", "while", "although", "when", "however"}
    starts = [i for i in range(1, len(words) - 4)
              if all(re.fullmatch(r"[a-z’']+", w) and w not in stop and not w.endswith("ly") for w in words[i:i + 4])]
    if not starts:
        return None
    i = rng.choice(starts)
    a, b, c, d = words[i:i + 4]
    span = f"{a} {b} {c} {d}"
    vers = [f"{a}, {b} {c} {d}", f"{a} {b}, {c} {d}", f"{a} {b} {c}; {d}"]
    return span, vers


def _edit_distance(x: str, y: str) -> int:
    prev = list(range(len(y) + 1))
    for i, cx in enumerate(x, 1):
        cur = [i]
        for j, cy in enumerate(y, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (cx != cy)))
        prev = cur
    return prev[-1]


def _spelling_only(span: str, v: str) -> bool:
    """True when a version just misspells a word (the ACT does not test spelling).  Changes of inflection
    (fair/fairs, require/required, its/it's) are grammar and are kept."""
    a, b = span.split(), v.split()
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if x == y:
            continue
        xl, yl = x.lower().strip(".,;:"), y.lower().strip(".,;:")
        if xl.replace("’", "'").replace("'", "") == yl.replace("’", "'").replace("'", ""):
            continue                                          # apostrophe errors are grammar
        stem = lambda t: re.sub(r"(ies|es|s|ed|ing|d)$", "", t)
        if stem(xl) == stem(yl) or xl[:-1] == yl or yl[:-1] == xl:
            continue                                          # inflection
        if _edit_distance(xl, yl) <= 2 or (x[:1].isupper() and y[:1].isupper()):
            return True
    return False


def _span_item(st, sent, kind, rng):
    """Return (span, faulty_versions) for a sentence, or None."""
    if kind == "grammar" and rng.random() < 0.45:
        r = (_rule_grammar if rng.random() < 0.6 else _rule_comma)(sent, rng)
        if r:
            return r + (True,)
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
            before, _, after = sent.partition(span)
            nxt = (re.findall(r"[\w’']+", after) or [""])[0].lower()
            prv = (re.findall(r"[\w’']+", before) or [""])[-1].lower()
            ends = lambda v: ((re.findall(r"[\w’']+", v) or [""])[0].lower(), (re.findall(r"[\w’']+", v) or [""])[-1].lower())
            if any((nxt and ends(v)[1] == nxt and ends(span)[1] != nxt) or (prv and ends(v)[0] == prv and ends(span)[0] != prv)
                   for v in vers):
                continue                       # a version spills past the span and would duplicate a word
            if kind == "redundancy" and not all(len(v.split()) >= len(span.split()) + 2 for v in vers):
                continue                       # redundant versions must actually be wordier
            if kind == "grammar" and not all(_near(span, v) and not _spelling_only(span, v) for v in vers):
                continue                       # an error version changes a word or two, not the wording
            return span, vers, False
    return None


def _near(a: str, b: str) -> bool:
    wa, wb = a.lower().split(), b.lower().split()
    return abs(len(wa) - len(wb)) <= 2 and len(set(wa) ^ set(wb)) <= 3


def _more_correct(st, right: str, wrong: str) -> bool:
    """Small models call nearly any sentence grammatical, but they can say which of two is correct.
    Ask in both orders so a habit of answering "A" cannot pass a bad item."""
    for x, y, want in ((right, wrong, "A"), (wrong, right, "B")):
        d = st.json(f"A. {x}\nB. {y}\n\nOne of these sentences contains a grammar or usage error (word form, "
                    "agreement, article, tense, pronoun, punctuation). Which sentence is correct? "
                    "Reply with JSON only: {\"answer\": \"A\"}")
        if str((d or {}).get("answer", "")).strip()[:1].upper() != want:
            return False
    return True


def _blind(st, context: str, question: str, options: list[str], right: int) -> bool:
    letters = "ABCD"
    for order in ([3, 1, 0, 2], [1, 2, 3, 0]):
        shown = [options[i] for i in order]
        d = st.json(f"{context}\n\n{question}\n" + "\n".join(f"{letters[k]}. {o}" for k, o in enumerate(shown))
                    + "\n\nWhich ONE choice is best? Reply with JSON only: {\"answer\": \"A\"}")
        if not d or str(d.get("answer", "")).strip()[:1].upper() != letters[order.index(right)]:
            return False
    return True


def _third_person(phrase: str) -> str:
    """'discuss the plan' -> 'discusses the plan'; '' if the phrase does not start with a lowercase verb."""
    w, _, rest = phrase.partition(" ")
    if not re.fullmatch(r"[a-z]+", w) or w in ("the", "a", "an", "it", "this", "its"):
        return ""
    if w.endswith(("ss", "sh", "ch", "x", "zz")):
        w += "es"
    elif re.search(r"[^aeiou]y$", w):
        w = w[:-1] + "ies"
    elif not w.endswith("s"):
        w += "s"
    return f"{w} {rest}".strip()


def _add_checks(st, ctx, sent, new, relevant, does, nope) -> bool:
    """Small models pick choice A whatever it says, so check the add-a-sentence item with simpler questions:
    the add/don't-add decision (asked two ways) and which description fits the sentence (both orders)."""
    q = f"{ctx}\n\nProposed sentence to add after \"{sent}\": {new}\n\n"
    for ask, want in (("Should the writer add this sentence? A good addition stays on the paragraph's focus.",
                       relevant),
                      ("Would adding this sentence distract from the paragraph's focus?", not relevant)):
        d = st.json(q + ask + " Reply with JSON only: {\"answer\": \"yes\"} or {\"answer\": \"no\"}")
        if not d or str(d.get("answer", "")).strip().lower().startswith("y") != want:
            return False
    for a, b in ((does, nope), (nope, does)):
        d = st.json(q + f"Which describes the proposed sentence?\nA. It {a}.\nB. It {b}.\n"
                    "Reply with JSON only: {\"answer\": \"A\"}")
        if not d or str(d.get("answer", "")).strip()[:1].upper() != ("A" if a == does else "B"):
            return False
    return True


def _slots(mix):
    pow_, kla, cse = mix
    kla_kinds = ["redundancy", "precision", "tone"][:kla] if kla <= 3 else ["redundancy"] * kla
    pow_kinds = (["transition", "goal", "add", "transition"])[:pow_]
    return ["grammar"] * cse + kla_kinds + pow_kinds


def write_passage(length: str, mix: tuple, rng, call, log=print, avoid_topics=()) -> dict | None:
    st = LS.Step(call, log)
    st.extra = {"narration": "first"}
    log(f"  writing a {length} English essay...")
    body = _essay(st, length, rng, avoid_topics)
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
                span, vers, by_rule = r
                opts = [sent.replace(span, v, 1) for v in vers]
                question = ("Which version of the sentence is most grammatically correct?" if kind == "grammar"
                            else KLA[kind][0])
                if by_rule:
                    pass                       # code-made errors are wrong in any context; no model check needed
                elif kind == "grammar" and not all(_more_correct(st, sent, o) for o in opts):
                    continue                   # every wrong version must contain a real error
                if not by_rule and not _blind(st, ctx, question, [sent] + opts, 0):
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
                body_ = re.sub(CONNECTIVE, "", sent, count=1)
                if body_ == sent and re.search(r"\b(however|therefore|nevertheless|moreover|furthermore|thus|"
                                               r"consequently|instead|also|still)\b", " ".join(sent.split()[:6]), re.I):
                    continue                   # a connective already inside the sentence would double up
                sent = body_[:1].upper() + body_[1:]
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
                d = st.json(f"{ctx}\n\nWrite one TRUE sentence (no invented facts) that could be inserted right after "
                            f"this sentence: \"{sent}\". The new sentence should be "
                            + ("clearly relevant: it adds a specific supporting detail." if relevant else
                               "true but clearly off-topic for this paragraph (a distracting side detail).")
                            + " Reply with JSON only: {\"sentence\": \"...\"}")
                new = str((d or {}).get("sentence", "")).strip()
                if not new:
                    continue
                d = st.json(f"{ctx}\n\nA writer is thinking about adding this sentence after \"{sent}\":\n{new}\n\n"
                            "Answer three things. focus: the paragraph's main focus (3-10 words). does: "
                            + ("what the new sentence adds to the paragraph" if relevant else
                               "how the new sentence drifts away from the paragraph's focus")
                            + " (start with a present-tense verb ending in -s, such as 'explains', 6-15 words). "
                              "does_not: something the new sentence clearly does NOT do (start with a present-tense "
                              "verb ending in -s, 6-15 words). Reply with JSON only: "
                              "{\"focus\": \"...\", \"does\": \"...\", \"does_not\": \"...\"}")
                if not d or not all(str(d.get(k, "")).strip() for k in ("focus", "does", "does_not")):
                    continue
                d["sentence"] = new
                def low(x):
                    t = str(x).strip().rstrip(".")
                    return t[:1].lower() + t[1:] if re.match(r"[A-Z][a-z]+s\b", t) else t
                focus, does, nope = str(d["focus"]).strip().rstrip("."), low(d["does"]), low(d["does_not"])
                does, nope = _third_person(does), _third_person(nope)
                if not does or not nope:
                    continue
                first_word = focus.split()[0]
                if first_word[:1].isupper() and not re.search(r"[a-z,;] " + re.escape(first_word) + r"\b", paras[pi]):
                    focus = focus[0].lower() + focus[1:]   # keep capitals only for names the paragraph capitalizes
                if relevant:
                    right = f"Yes, because it {does}."
                    wrong = [f"Yes, because it {nope}.", f"No, because it strays from the paragraph's focus on {focus}.",
                             "No, because it repeats information already given in the paragraph."]
                else:
                    right = f"No, because it {does}."
                    wrong = [f"No, because it {nope}.", f"Yes, because it adds a relevant detail about {focus}.",
                             "Yes, because it provides a smooth transition to the next sentence."]
                if len(set([right] + wrong)) < 4 or not _add_checks(st, ctx, sent, d["sentence"], relevant, does, nope):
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
    out = _assemble(body["title"], length, sents, items, rng)
    if out:
        out["topic"] = body.get("topic")
    return out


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
