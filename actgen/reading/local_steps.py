"""Step-by-step passage writing for small local models.

Small open models (7-8 billion parameters) cannot reliably produce a whole
ACT passage and nine well-formed questions in one reply.  This module breaks
the job into short requests, each of which is checked before moving on:

1. **Plan** - a title and a one-sentence plan for each paragraph.
2. **Paragraphs** - each paragraph written separately to a target length,
   with the earlier paragraphs supplied for continuity.
3. **Questions** - one request per question.  The code fixes the stem's
   wording and the paragraph it refers to (so the question type is always
   right); the model supplies the rest of the stem and the answer choices.
   Each question is validated on its own and only that question is retried.

Everything goes through :func:`local_model._call` to a model server on the
user's own machine (Ollama).  Only the standard library is used.
"""
from __future__ import annotations

import json
import re

from ..analysis import classify, textstats
from ..lang.realize import ordinal_word
from .library import KINDS, LABELS, validate

STYLE = [
    ["point_of_view", "main_idea", "inference", "other", "characterization", "detail", "paragraph_main", "other",
     "inference"],
    ["main_idea", "paragraph_main", "inference", "function", "function", "detail", "other", "function", "vocab"],
    ["detail", "vocab", "summary", "detail", "paragraph_main", "inference", "comparison", "comparison", "comparison"],
    ["relationship", "summary", "paragraph_main", "detail", "function", "detail", "other", "detail", "literal"],
]

# words with several common meanings, for vocabulary-in-context questions
POLYSEMOUS = ["sound", "plain", "settled", "check", "drew", "fair", "spare", "keen", "yield", "measured", "composed",
              "reflect", "bear", "faint", "striking", "pressed", "grave", "figure", "stock", "account", "charge",
              "record", "state", "matter", "issue", "concern", "subject", "object", "deal", "light", "bound", "cast",
              "ground", "lead", "mean", "post", "present", "pressure", "range", "rest", "run", "scale", "set", "sign",
              "spring", "stand", "strike", "temper", "term", "trace", "volume", "capital", "conduct", "content",
              "culture", "draw", "feature", "field", "form", "grasp", "hold", "interest", "mark", "nature", "order",
              "pitch", "point", "project", "quarter", "reason", "relief", "scheme", "school", "sense", "sharp",
              "spirit", "standing", "story", "strain", "system", "turn", "vision", "weight", "pursue", "appreciate",
              "command", "cultivate", "exhaust", "foster", "harbor", "observe", "register", "sustain", "address"]

PLAN = {
    0: dict(n=11, words=62, brief="an original literary short story (fiction) for a high-school reading test: a single "
            "scene or short span of time, two or three characters with inner lives, dialogue, concrete sensory detail, "
            "at least one simile, and an ending that implies rather than states"),
    1: dict(n=7, words=95, brief="an informational passage on a real, well-documented topic in history, the arts or the "
            "social sciences, like an excerpt from a serious nonfiction book, with long, well-built sentences and only "
            "facts you are sure of. Paragraph 6 must be the author's own first-person personal reflection on the topic"),
    2: dict(n=8, words=90, brief="a paired passage on one subject. Paragraphs 1-4 are Passage A, an informational "
            "article with real facts you are sure of. Paragraphs 5-8 are Passage B, a first-person personal essay by "
            "someone with direct experience of the subject, which shares some ideas with Passage A but includes "
            "something Passage A does not"),
    3: dict(n=7, words=80, brief="a popular-science magazine passage about a real, well-documented discovery or "
            "phenomenon in the natural sciences, explaining technical terms in context and using only facts you are "
            "sure of. The final paragraph must contain one figurative expression (a metaphor)"),
}


class Step:
    def __init__(self, call, log):
        self.call, self.log = call, log

    def json(self, prompt: str, tries: int = 3) -> dict | None:
        for _ in range(tries):
            try:
                return json.loads(self.call([{"role": "user", "content": prompt}], True))
            except ValueError:
                continue
        return None

    def text(self, prompt: str) -> str:
        return self.call([{"role": "user", "content": prompt}], False)


def _clean_para(t: str) -> str:
    t = re.sub(r"^\s*(paragraph\s*\d+\s*[:.\-]?|#+.*\n)", "", t.strip(), flags=re.I)
    t = re.sub(r"^\**[A-Z][^.:!?\n]{3,70}:\**\s+(?=[A-Z])", "", t.strip())      # drop "Heading: " prefixes
    t = t.replace('"', "”").strip()
    t = re.sub(r"(^|[\s(\[—])”", r"\1“", t)      # opening quotes
    return re.sub(r"\s+", " ", t)


def _grams(t: str, n: int = 5) -> set:
    w = re.findall(r"[a-z']+", t.lower())
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def _overlap(t: str, earlier: list[str]) -> float:
    """Largest share of this paragraph's 5-word sequences found in any earlier paragraph."""
    g = _grams(t)
    if not g or not earlier:
        return 0.0
    return max(len(g & _grams(e)) / len(g) for e in earlier)


def write_text(st: Step, pos, seed_topic: str, min_words: int = 500, max_words: int = 1050) -> dict | None:
    cfg = PLAN[pos]
    narr = ""
    if pos == 0:
        narr = st.extra.get("narration")
        narr = f" Narrate it in the {narr} person{', past tense, as someone who took part in the events' if narr == 'first' else ', limited to one character'}."
    plan = st.json(
        f"Plan {cfg['brief']}. The subject should involve {seed_topic}.{narr} Reply with JSON only: "
        f"{{\"title\": \"...\", \"plans\": [{cfg['n']} strings, one sentence each describing what paragraph 1, 2, ... "
        f"will say]}}")
    if not plan or len(plan.get("plans", [])) < cfg["n"]:
        return None
    plans = plan["plans"][:cfg["n"]]
    paras: list[str] = []
    for k, p in enumerate(plans, 1):
        so_far = "\n\n".join(paras) if paras else "(none yet)"
        for _try in range(3):
            t = st.text(
                f"You are writing {cfg['brief']}.{narr}\nTitle: {plan.get('title', '')}\nPlan:\n"
                + "\n".join(f"{i}. {x}" for i, x in enumerate(plans, 1))
                + f"\n\nParagraphs written so far:\n{so_far}\n\nWrite paragraph {k} now, about {cfg['words']} words, "
                f"following its plan and moving the passage forward. Every sentence must be new: do not repeat or "
                f"rephrase sentences from earlier paragraphs. Do not use headings, titles or lists. Make sure every "
                f"number and fact agrees with the earlier paragraphs. Reply with the paragraph text only.")
            t = _clean_para(t)
            title = str(plan.get("title", "")).strip().rstrip(".")
            if title and t.lower().startswith(title.lower()):
                t = t[len(title):].lstrip(" .:—-")          # the model sometimes repeats the title as a heading
            if len(textstats.words(t)) >= 25 and _overlap(t, paras) < 0.15:
                break
            st.log(f"    paragraph {k}: repeated earlier text or too short; rewriting")
        else:
            return None
        paras.append(t)
        st.log(f"    paragraph {k}/{cfg['n']}: {len(textstats.words(t))} words")
    total = len(textstats.words(" ".join(paras)))
    while total > max_words:                      # too long: drop the last sentence of the longest paragraph
        k = max(range(len(paras)), key=lambda i: len(textstats.words(paras[i])))
        sents = re.split(r"(?:(?<=[.!?])|(?<=[.!?][\"”’]))\s+(?=[A-Z\"“])", paras[k])
        if len(sents) < 3:
            break
        paras[k] = " ".join(sents[:-1])
        total = len(textstats.words(" ".join(paras)))
    if not min_words <= total <= max_words:
        st.log(f"    {total} words in all; outside {min_words}-{max_words}, starting over")
        return None
    return {"title": plan.get("title", "Untitled"), "paragraphs": paras, "topic": seed_topic}


def _numbered(paras, lo=1, hi=None):
    hi = hi or len(paras)
    return "\n\n".join(f"[{i}] {paras[i - 1]}" for i in range(lo, hi + 1))


def _q(st: Step, paras, task: str, stem: str | None, style: str, cite=None, lo=1, hi=None, tries=5):
    """Ask for one question; `stem` fixed (model writes choices) or None (model writes stem too)."""
    for _ in range(tries):
        want = ('"choices": ["the correct answer", "wrong answer", "wrong answer", "wrong answer"]' if stem else
                '"stem": "...", "choices": ["the correct answer", "wrong answer", "wrong answer", "wrong answer"]')
        d = st.json(
            f"Passage (paragraphs numbered):\n\n{_numbered(paras, lo, hi)}\n\n"
            f"Write one ACT Reading multiple-choice question about this passage. {task}\n"
            + (f"The question stem is exactly: {stem}\n" if stem else "")
            + "Give four answer choices of 3-12 words each, all in the same grammatical form. The first choice must "
              "be clearly correct according to the passage; the other three must be clearly wrong on a careful "
              f"reading but tempting to a careless reader. Reply with JSON only: {{{want}}}")
        if not d:
            continue
        s = stem or str(d.get("stem", "")).strip()
        ch = [str(c).strip() for c in d.get("choices", [])][:4]
        if stem and stem.rstrip().endswith(" to:"):
            ch = [re.sub(r"^to\s+", "", c) for c in ch]                 # "is to:" + "to discuss" -> "discuss"
        if len(ch) != 4 or len(set(ch)) != 4 or not s:
            continue
        if re.search(r"[\[\]{}]|\.\.\.", s + " ".join(ch)):              # unfilled placeholders
            continue
        if any(len(textstats.words(c)) > 22 for c in ch):
            continue
        if classify.reading(s) != style:
            continue
        if cite and str(cite) not in s and ordinal_word(cite) not in s:
            continue
        seen = getattr(st, "seen", set())
        if s.lower() in seen or ch[0].lower() in seen:
            continue                                   # same question or same answer as an earlier one
        if not _answer_check(st, paras, s, ch):
            continue
        st.seen = seen | {s.lower(), ch[0].lower()}
        return {"stem": s, "choices": ch}
    return None


def _answer_check(st: Step, paras, stem: str, choices: list[str]) -> bool:
    """Take the question blind, twice, with the choices in two different orders.

    The keyed answer (listed first by the writer) must be picked both times.  A
    question with a second defensible answer, or with no clear answer, usually
    fails one of the two passes."""
    letters = "ABCD"
    for order in ([3, 1, 0, 2], [1, 2, 3, 0]):
        shown = [choices[i] for i in order]
        d = st.json(f"Passage:\n\n{_numbered(paras)}\n\nQuestion: {stem}\n"
                    + "\n".join(f"{letters[k]}. {c}" for k, c in enumerate(shown))
                    + "\n\nUsing only the passage, which ONE choice is the best answer? "
                      "Reply with JSON only: {\"answer\": \"A\"}")
        if not d or str(d.get("answer", "")).strip()[:1].upper() != letters[order.index(0)]:
            return False
    return True


def _vocab(st: Step, paras, rng, lo, hi):
    cands = []
    for i in range(lo, hi + 1):
        low = paras[i - 1].lower()
        cands += [(w, i) for w in POLYSEMOUS if re.search(rf"\b{w}\b", low)]
    if not cands:
        return None
    rng.shuffle(cands)
    for w, i in cands[:3]:
        stem = f"As it is used in paragraph {i}, the word *{w}* most nearly means:"
        q = _q(st, paras, f"It tests the meaning of the word \"{w}\" as used in paragraph {i}. The correct choice is "
                          f"a one- to three-word synonym for its meaning there; the wrong choices are other real "
                          f"meanings of \"{w}\" that do not fit this context.", stem, "vocab")
        if q:
            return q
    return None


def write_questions(st: Step, pos: int, paras: list[str], rng) -> list[dict] | None:
    n = len(paras)
    mid = lambda a, b: rng.randint(a, b)
    qs = []
    if pos == 0:
        narr = st.extra["narration"]
        pov = ("first person narrator who took part in the events and recounts them afterward."
               if narr == "first" else "third person narrator who relates the thoughts and feelings of primarily one character.")
        wrong = ["first person narrator who observes the events but does not take part in them.",
                 "third person narrator who relates the thoughts and feelings of several characters equally.",
                 "first person narrator who recounts events that the narrator only heard about.",
                 "third person narrator who relates the thoughts and feelings of primarily one character."]
        qs.append({"stem": "The point of view from which the passage is told is best described as that of a:",
                   "choices": [pov] + [w for w in wrong if w != pov][:3]})
        dialog = [i for i in range(2, n + 1) if "“" in paras[i - 1]] or list(range(2, n))
        dn = rng.choice(dialog)
        pn = mid(3, n - 2)
        specs = [
            ("The passage as a whole can best be described as an exploration of:", "main_idea",
             "Ask what the story as a whole explores.", None),
            (None, "inference", "Start the stem with \"The passage most strongly suggests that\" and ask about a "
             "character's feelings or motives that are implied but not stated.", None),
            (None, "other", f"Start the stem with \"In paragraph {dn},\" and ask how a character's words or reaction "
             f"in that paragraph can best be described; the stem must end with \"can best be described as:\". The "
             f"choices are short descriptions of tone or manner.", dn),
            (None, "characterization", "Start the stem with \"In the passage,\" name a character, and include the "
             "words \"is characterized as\".", None),
            (None, "detail", "Start the stem with \"According to the passage,\" and ask about a specific stated detail.",
             None),
            (f"One main point of the {ordinal_word(pn)} paragraph is that:", "paragraph_main",
             f"Ask about the main point of paragraph {pn}.", None),
            (None, "other", "Find a simile in the passage (a comparison using \"like\" or \"as\"). The stem is \"In "
             "the passage, [the thing described] is directly compared to:\" and the correct choice is what it is "
             "compared to; wrong choices are other things mentioned in the passage.", None),
            ("The last paragraph most strongly suggests that:", "inference",
             "Ask what the final paragraph implies about a character.", None),
        ]
    elif pos == 1:
        refl = 6
        pn = rng.choice([i for i in range(2, n) if i != refl])
        fn = rng.choice([i for i in range(1, n) if i not in (refl, pn)])
        specs = [
            ("The main purpose of the passage is to:", "main_idea", "Ask for the purpose of the whole passage.", None),
            (f"The main point of the {ordinal_word(pn)} paragraph is that:", "paragraph_main",
             f"Ask about the main point of paragraph {pn}.", None),
            (None, "inference", "Start the stem with \"It can reasonably be inferred from the passage that\".", None),
            (f"The information in paragraph {fn} primarily functions to:", "function",
             f"Ask about the role paragraph {fn} plays in the passage.", None),
            (f"The {ordinal_word(refl)} paragraph differs from the rest of the passage in that it:", "function",
             f"The correct choice notes that paragraph {refl} gives the author's personal reflection.", None),
            (None, "detail", "Start the stem with \"According to the passage,\" and ask about a specific stated fact.",
             None),
            (None, "other", "Find a comparison the author makes. The stem is \"In the passage, the author compares "
             "[X] to:\" and the correct choice is what X is compared to.", None),
            (None, "function", "The stem is \"The author most likely mentions [a specific detail] in order to:\".",
             None),
            ("VOCAB", "vocab", "", None),
        ]
    elif pos == 2:
        pn = mid(6, 8)
        specs = [
            (None, "detail", "Start the stem with \"According to Passage A,\" and ask about a fact in paragraphs 1-4.",
             None),
            ("VOCAB", "vocab", "", None),
            (None, "summary", "Start the stem with \"Based on Passage A, which statement best captures\" and ask "
             "about a relationship or idea explained in Passage A.", None),
            (None, "detail", "Start the stem with \"Which of the following details does the author of Passage B "
             "highlight as\" and ask about a detail in paragraphs 5-8.", None),
            (f"In the context of Passage B, the main point of the {ordinal_word(pn - 4)} paragraph of Passage B "
             f"(paragraph {pn}) is that:", "paragraph_main", f"Ask about the main point of paragraph {pn}.", None),
            (None, "inference", "Start the stem with \"Based on Passage B, it can reasonably be inferred that\".",
             None),
            ("Compared to Passage A, Passage B focuses more on:", "comparison",
             "Passage A is paragraphs 1-4 and Passage B is paragraphs 5-8.", None),
            ("NOTIN", "comparison", "", None),
            (None, "comparison", "Start the stem with \"The authors of both passages would most likely agree that\".",
             None),
        ]
    else:
        sn, pn, fn = rng.sample(range(2, n), 3)
        specs = [
            ("REL", "relationship", "", None),
            (None, "summary", f"Start the stem with \"Which of the following statements best summarizes\" and end it "
             f"with \"as it is presented in the {ordinal_word(sn)} paragraph?\"", sn),
            (f"The main purpose of the {ordinal_word(pn)} paragraph is to:", "paragraph_main",
             f"Ask about the purpose of paragraph {pn}.", None),
            (None, "detail", "Start the stem with \"According to the passage,\" and ask about a fact in the first "
             "half of the passage.", None),
            (None, "function", f"The stem is \"In the context of the passage, the statement in paragraph {fn} that "
             f"[a short paraphrase of one statement] mainly serves to:\".", fn),
            (None, "detail", "Start the stem with \"According to the passage,\" and ask about a number, date or "
             "name stated in the passage.", None),
            (None, "other", "The stem is \"In the context of the passage, the detail that [a detail from the "
             "passage] provides support for the claim that:\".", None),
            (None, "detail", "Start the stem with \"According to the passage,\" and ask about a fact in the second "
             "half of the passage.", None),
            ("LIT", "literal", "", None),
        ]
    lo, hi = (1, 4) if pos == 2 else (1, n)
    for stem, style, task, cite in specs:
        if stem == "VOCAB":
            q = _vocab(st, paras, rng, lo, hi)
        elif stem == "REL":
            q = None
            for _try in range(3):
                d = st.json(f"Passage:\n\n{_numbered(paras)}\n\nName one finding described in this passage and one idea "
                            "or theory it bears on, and say whether the finding confirms the idea (0), suggests it is "
                            "accurate (1), supports it in some ways but not others (2), or does not support it (3). "
                            "Both must be short noun phrases of 2-9 words with no verb, such as \"the 1984 experiment\" and "
                            "\"the theory that stress causes ulcers\". Reply with JSON only: {\"finding\": \"...\", "
                            "\"idea\": \"...\", \"answer\": 0}")
                ok = lambda t: isinstance(t, str) and 2 <= len(t.split()) <= 9 and not re.search(
                    r"\b(is|are|was|were|has|had|have|did|does|impairs?|causes?|shows?|suggests?)\b", t)          # short noun phrases only
                if d and d.get("answer") in (0, 1, 2, 3) and ok(d.get("finding")) and ok(d.get("idea")):
                    x, y = d["finding"].rstrip("."), d["idea"].rstrip(".")
                    q = {"stem": f"In the context of the passage, how does {x} relate to {y}?", "fixed": True,
                         "answer": d["answer"],
                         "choices": [f"It confirms {y}.", f"It suggests that {y} is accurate.",
                                     f"It supports {y} in some ways but not others.", f"It does not support {y}."]}
                if q:
                    break
        elif stem == "NOTIN":
            # Passage B is by construction a first-person personal account and Passage A is not, so that is
            # the correct answer; the model only names things both passages contain.
            q = None
            for _try in range(3):
                d = st.json(f"Passage A:\n{_numbered(paras, 1, 4)}\n\nPassage B:\n{_numbered(paras, 5, n)}\n\n"
                            "Name three specific ideas or details that appear in BOTH Passage A and Passage B, each "
                            "as a short phrase of 4-10 words starting with \"A\" or \"An\" (for example \"A "
                            "mention of the program's early history\"). Reply with JSON only: "
                            "{\"shared\": [\"...\", \"...\", \"...\"]}")
                shared = [str(x).strip().rstrip(".") for x in (d or {}).get("shared", [])][:3]
                if len(shared) == 3 and len(set(shared)) == 3 and all(3 <= len(x.split()) <= 12 for x in shared):
                    q = {"stem": "Which of the following elements of Passage B is NOT included in Passage A?",
                         "choices": ["A first-person account of the author's own experience"] + shared}
                    break
        elif stem == "LIT":
            q = None
            for _try in range(3):
                d = st.json(f"Passage:\n\n{_numbered(paras)}\n\nQuote one figurative expression (a metaphor or idiom, 2-6 "
                            "words) exactly as it appears in the passage, give its paragraph number, and explain its "
                            "figurative meaning in under 12 words. Reply with JSON only: {\"phrase\": \"...\", "
                            "\"paragraph\": 7, \"meaning\": \"...\", \"literal_misreadings\": [\"...\", \"...\"], "
                            "\"wrong_figurative\": \"...\"}")
                if d and d.get("phrase") and d["phrase"].lower() in " ".join(paras).lower():
                    lits = [str(x) for x in d.get("literal_misreadings", [])][:2]
                    if len(lits) == 2 and d.get("meaning") and d.get("wrong_figurative"):
                        q = {"stem": f"Based on the passage, the phrase “{d['phrase']}” (paragraph "
                                     f"{next((i for i, p in enumerate(paras, 1) if d['phrase'].lower() in p.lower()), n)}) is most likely meant to be read:",
                             "choices": [f"figuratively; {d['meaning'].rstrip('.')}.", f"literally; {lits[0].rstrip('.')}.",
                                         f"literally; {lits[1].rstrip('.')}.",
                                         f"figuratively; {d['wrong_figurative'].rstrip('.')}."]}
                if q:
                    break
        else:
            q = _q(st, paras, task, stem, style, cite=cite)
        if not q:
            st.log(f"    question {len(qs) + 1}: could not get a valid {style} question")
            return None
        st.log(f"    question {len(qs) + 1}: ok ({style})")
        qs.append(q)
    return qs


def write_passage(pos: int, rng, call, log=print, topic: str = "") -> dict | None:
    st = Step(call, log)
    st.extra = {"narration": rng.choice(["first", "third"])}
    log("  planning and writing paragraphs...")
    body = write_text(st, pos, topic)
    if not body:
        return None
    log("  writing questions...")
    qs = write_questions(st, pos, body["paragraphs"], rng)
    if not qs:
        return None
    item = {"id": f"local-{rng.randrange(10**9)}", "kind": KINDS[pos], "label": LABELS.get(KINDS[pos], "INFORMATIONAL"),
            "intro": f"This passage, “{body['title']},” was written for this practice test.",
            "paragraphs": body["paragraphs"], "questions": qs, "topic": topic or None}
    if pos == 2:
        item["pair_split"] = 4
    errs = validate(item, pos)
    for e in errs:
        log(f"    - {e}")
    return None if errs else item
