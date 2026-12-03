"""Reading test generator.

Four passages: literary narrative, informational (humanities), paired
informational passages, and informational (natural science).

* The literary narrative is composed by :mod:`story` from a plot archetype,
  a setting, a narrator and a cast, so its events, not just its names,
  change from form to form.
* The informational passages draw on curated topic banks
  (:mod:`humanities`, :mod:`natsci`, :mod:`paired`), each topic with its own
  paragraphs, and vary openings, optional paragraphs and phrasing.

Every passage carries the same nine-question mix as the corresponding
passage of the reference form (see ``PASSAGE_STYLES``), and every answer is
traceable to a specific paragraph."""
from __future__ import annotations

import re

from ..lang.realize import R, cap, ordinal_word
from ..model import Passage, Question, Section
from . import expansions, humanities, natsci, paired as paired_mod, settings, story

DIRECTIONS = ("There are several passages in this test. Each passage is accompanied by several questions. After "
              "reading a passage, choose the best answer to each question and fill in the corresponding oval on "
              "your answer document. You may refer to the passages as often as necessary.")


def Q(stem, correct, wrongs, category, style, rng, keep_order=False):
    opts = [correct] + [w for w in dict.fromkeys(wrongs) if w != correct][:3]
    assert len(opts) == 4, (stem, opts)
    if keep_order:
        opts.sort(key=lambda s: (len(s), s))
    else:
        rng.shuffle(opts)
    return Question(stem=stem, choices=opts, answer=opts.index(correct), category=category, style=style)


def year_distractors(right, seen, rng):
    out = [y for y in dict.fromkeys(seen) if y != right]
    for off in rng.sample([-25, -15, -10, 8, 12, 20, 30], 7):
        if len(out) >= 3:
            break
        if right + off not in out and right + off != right and right + off <= 2024:
            out.append(right + off)
    return out[:3]


import re as _re


def capitalize_sentences(text: str) -> str:
    text = _re.sub(r'(^|[.!?]["\u201d]?\s+|^["\u201c])([a-z])', lambda m: m.group(1) + m.group(2).upper(), text)
    return text


JOINABLE = ("The ", "This ", "That ", "It ", "They ", "He ", "She ", "His ", "Her ", "Their ", "Its ", "Most ",
            "Many ", "Some ", "Such ", "These ", "Those ", "People ", "Ideas ", "Nobody ", "Nothing ", "Every ",
            "Each ", "What ", "No ", "There ", "Few ", "We ", "I ")


def combine(text: str, rng, rate: float = 0.55, max_len: int = 26, names=()) -> str:
    """Join some pairs of short adjacent sentences into one longer sentence."""
    if '"' in text or "\u201c" in text:
        return text
    joinable = JOINABLE + tuple(n + " " for n in names)
    parts = _re.split(r"(?<=[a-z0-9)][.])\s+(?=[A-Z])", text)
    out = []
    i = 0
    while i < len(parts):
        cur = parts[i]
        if i + 1 < len(parts):
            nxt = parts[i + 1]
            n1, n2 = len(cur.split()), len(nxt.split())
            busy = lambda s: ";" in s or ", and " in s or ", but " in s or s.count(",") >= 3
            if (n1 + n2 <= max_len + 12 and n1 < max_len and nxt.startswith(joinable) and cur.endswith(".")
                    and not busy(cur) and not busy(nxt) and ":" not in cur[-40:] and rng.random() < rate):
                first_word = nxt.split()[0]
                lowered = nxt if (first_word in ("I",) or first_word in names) else nxt[0].lower() + nxt[1:]
                glue = rng.choice(["; ", ", and "]) if " and " not in cur + nxt else "; "
                out.append(cur[:-1] + glue + lowered)
                i += 2
                continue
        out.append(cur)
        i += 1
    return " ".join(out)




# Per-passage question styles of the reference form (classifier labels).
PASSAGE_STYLES = [
    ["point_of_view", "main_idea", "inference", "other", "characterization", "detail", "paragraph_main", "other", "inference"],
    ["main_idea", "paragraph_main", "inference", "function", "function", "detail", "other", "function", "vocab"],
    ["detail", "vocab", "summary", "detail", "paragraph_main", "inference", "comparison", "comparison", "comparison"],
    ["relationship", "summary", "paragraph_main", "detail", "function", "detail", "other", "detail", "literal"],
]


def para_of(paras, needle):
    pat = re.compile(r"\b" + re.escape(needle.lower()) + r"\b")
    for i, t in enumerate(paras, 1):
        if pat.search(t.lower()):
            return i
    raise ValueError(f"{needle!r} not found")


ordp = ordinal_word


# =============================================================================== I. literary narrative

POV = {
    "first": ("first person narrator who took part in the events and recounts them afterward.",
              ["first person narrator who observes the events but does not take part in them.",
               "third person narrator who relates the thoughts and feelings of several characters equally.",
               "third person narrator who relates the thoughts and feelings of primarily one character."]),
    "third": ("third person narrator who relates the thoughts and feelings of primarily one character.",
              ["third person narrator who relates the thoughts and feelings of many characters.",
               "first person narrator who takes part in the events as they happen.",
               "first person narrator who recounts events that the narrator only heard about."]),
}

# answer choices that would be arguably right for a given archetype / trait are never used as distractors
THEME_CLASH = {"apprentice": {"newcomer", "mistake", "performance"}, "newcomer": {"apprentice"},
               "mistake": {"apprentice"}, "performance": {"apprentice"}}
TRAIT_CLASH = {"eager": {"anxious"}, "anxious": {"eager"}, "reluctant": {"impatient"}, "impatient": {"reluctant"}}
TONE_SETS = {"half-truths.": ["absolute truths.", "outright lies.", "vague generalizations."]}


def literary(rng) -> Passage:
    st, V, arch, nar, S, title_word = story.build(rng)
    paras = [capitalize_sentences(combine(x, rng, rate=0.5, max_len=24, names=(V["nname"],))) for x in st.paras]
    f = st.f
    themes = [t for k, t in story.THEMES.items() if k != arch and k not in THEME_CLASH.get(arch, set())]
    trait_wrong = [t for k, t in story.TRAITS.items() if k != f["trait"] and k not in TRAIT_CLASH.get(f["trait"], set())]
    rn, rdesc, rtone = f["reply"]
    tone_wrong = TONE_SETS.get(rtone) or rng.sample([t for t in story.TONE_WRONGS if t != rtone], 3)
    sn, sthing, svehicle, sothers = f["simile"]
    others = rng.sample([o for o in settings.SETTINGS if o["key"] != S["key"]], 3)
    key = "sign_means" if f.get("detail_kind") == "means" else "sign"
    dwrong = [o[key] + "." for o in others]
    dcorrect = f["detail"][1] if f["detail"][1].endswith(".") else f["detail"][1] + "."
    mn, mcorrect, mwrong = rng.choice(st.mains)
    qs = [
        Q("The point of view from which the passage is told is best described as that of a:", POV[nar][0], POV[nar][1],
          "CS", "point_of_view", rng),
        Q("The passage as a whole can best be described as an exploration of:", story.THEMES[arch],
          rng.sample(themes, 3), "KID", "main_idea", rng),
        Q(f["inf1"][0], f["inf1"][1], f["inf1"][2], "KID", "inference", rng),
        Q(f"In paragraph {rn}, {rdesc} can best be described as:", rtone, tone_wrong, "CS", "other", rng),
        Q(f"In the opening paragraphs, {V['QN']} is characterized as:", story.TRAITS[f["trait"]],
          rng.sample(trait_wrong, 3), "KID", "characterization", rng),
        Q(f["detail"][0], dcorrect, dwrong, "KID", "detail", rng),
        Q(f"One main point of the {ordp(mn)} paragraph is that:", cap(mcorrect), [cap(w) for w in mwrong],
          "KID", "paragraph_main", rng),
        Q(f"In the passage, {sthing} is directly compared to:", svehicle + ".", [o + "." for o in sothers], "CS", "other", rng),
        Q(f["ending"][0], cap(f["ending"][1]), [cap(w) for w in f["ending"][2]], "KID", "inference", rng),
    ]
    return Passage(title="Passage I", label="LITERARY NARRATIVE",
                   intro=f"This story, \"{title_word},\" was written for this practice test.",
                   paragraphs=paras, questions=qs, kind="literary_narrative",
                   meta={"archetype": arch, "narration": nar, "setting": S["key"]})


# =============================================================================== II. humanities

def splice(paras, key, extra, rate):
    """Insert a topic's extra paragraphs after their anchor roles."""
    out = list(paras)
    for k, after, role, txt in extra:
        if k != key or rng_skip(rate):
            continue
        roles = [r for r, _ in out]
        if after in roles:
            out.insert(roles.index(after) + 1, (role, txt))
    return out


_RNG = [None]


def rng_skip(rate):
    return _RNG[0].random() > rate


def history(rng) -> Passage:
    T = rng.choice(humanities.TOPICS)
    q = T["q"]
    _RNG[0] = rng
    paras = splice(T["paras"], T["key"], expansions.HUMANITIES, 0.9)
    keep = [(role, txt) for role, txt in paras if not (role in T["optional"] and rng.random() < 0.5)]
    texts = [R(rng, txt) for _, txt in keep]
    roles = [role for role, _ in keep]
    if rng.random() < 0.5:
        texts[0] = rng.choice(T["openers"]) + " " + texts[0]
    reflect = R(rng, T["reflect"])
    if len(texts) >= 5 and rng.random() < 0.35:
        texts.insert(len(texts) - 1, reflect)
        roles.insert(len(roles) - 1, "reflect")
    else:
        texts.append(reflect)
        roles.append("reflect")
    texts = [combine(t, rng, rate=0.9, max_len=40) for t in texts]
    idx = {r: i + 1 for i, r in enumerate(roles)}
    vword, vright, vwrong = q["vocab"]
    vpara = para_of(texts, vword)
    dstem, dright, dwrong, dkeep = q["detail"]
    qs = [
        Q("The main purpose of the passage is to:", q["main"][0], q["main"][1], "CS", "main_idea", rng),
        Q(f"The main point of the {ordp(idx[q['pmain'][0]])} paragraph is that:", cap(q["pmain"][1]),
          [cap(w) for w in q["pmain"][2]], "KID", "paragraph_main", rng),
        Q(q["infer"][0], q["infer"][1], q["infer"][2], "KID", "inference", rng),
        Q(f"The information in the {ordp(idx[q['func1'][0]])} paragraph primarily functions to:", q["func1"][1], q["func1"][2],
          "CS", "function", rng),
        Q(f"The {ordp(idx['reflect'])} paragraph differs from the rest of the passage in that it:",
          f"presents the author's personal reflection on {q['reflect_topic']}.",
          ["provides statistics that support the author's argument.", "describes opposition to a change in detail.",
           "predicts how the subject will change in the future."], "CS", "function", rng),
        Q(dstem, dright, dwrong, "KID", "detail", rng, keep_order=dkeep),
        Q(q["compare"][0], q["compare"][1], q["compare"][2], "KID", "other", rng),
        Q(q["func2"][0], q["func2"][1], q["func2"][2], "CS", "function", rng),
        Q(f"As it is used in paragraph {vpara}, the word *{vword}* most nearly means:", vright, vwrong, "CS", "vocab", rng),
    ]
    return Passage(title="Passage II", label="INFORMATIONAL",
                   intro=f"This passage, \"{T['title']},\" was written for this practice test. {T['note']}",
                   paragraphs=texts, questions=qs, kind="informational_humanities", meta={"topic": T["key"]})


# =============================================================================== III. paired

def paired(rng) -> Passage:
    T = rng.choice(paired_mod.TOPICS)
    A = [R(rng, t) for t in T["A"]]
    if rng.random() < 0.5:
        A.append(R(rng, T["a_optional"]))
    A = [combine(t, rng, rate=0.9, max_len=40) for t in A]
    B, h = paired_mod.build_b(rng, T)
    B = [combine(t, rng, rate=0.8, max_len=34) for t in B]
    vword, vright, vwrong = T["a_vocab"]
    vpara = para_of(A, vword)
    bn, bcorrect, bwrong = h["pmain"]
    b_only = T["b"]["b_only"] if h["frame"] == "participation" else f"An account of the author's first experience of {T['thing']}"
    qs = [
        Q(T["a_detail"][0], T["a_detail"][1], T["a_detail"][2], "KID", "detail", rng),
        Q(f"As it is used in paragraph {vpara}, the word *{vword}* most nearly means:", vright, vwrong, "CS", "vocab", rng),
        Q(T["a_summary"][0], T["a_summary"][1], T["a_summary"][2], "KID", "summary", rng),
        Q(h["bdetail"][0], h["bdetail"][1], h["bdetail"][2], "KID", "detail", rng),
        Q(f"In the context of Passage B, the main point of the {ordp(bn)} paragraph is that the author:", bcorrect, bwrong,
          "KID", "paragraph_main", rng),
        Q(h["infer"][0], h["infer"][1], h["infer"][2], "KID", "inference", rng),
        Q("Compared to Passage A, Passage B focuses more on:", f"the author's personal experience with {T['topic']}.",
          T["a_focus"], "IKI", "comparison", rng),
        Q("Which of the following elements of Passage B is NOT included in Passage A?", b_only,
          T["shared"] + [f"A reference to {T['topic']}"], "IKI", "comparison", rng),
        Q(f"The authors of both passages would most likely agree that {T['topic']}:", T["agree"][0], T["agree"][1],
          "IKI", "comparison", rng),
    ]
    return Passage(title="Passage III", label="INFORMATIONAL",
                   intro=f"Passage A, \"{T['a_title']},\" and Passage B, a personal essay, were written for this practice test.",
                   paragraphs=A + B, questions=qs, kind="paired_informational",
                   meta={"pair_split": len(A), "topic": T["key"], "b_frame": h["frame"]})


# =============================================================================== IV. natural science

def discovery(rng) -> Passage:
    T = rng.choice(natsci.TOPICS)
    q = T["q"]
    texts, roles = [], []
    _RNG[0] = rng
    for role, txt in splice(T["paras"], T["key"], expansions.NATSCI, 1.0):
        t = R(rng, txt)
        if role == "today" and roles and roles[-1] == "accept" and rng.random() < 0.5:
            texts[-1] = texts[-1] + " " + t          # fold the closing sentences into one paragraph
            roles[-1] = "today"
            continue
        texts.append(t)
        roles.append(role)
    texts = [combine(t, rng, rate=0.5, max_len=30) for t in texts]
    idx = {r: i + 1 for i, r in enumerate(roles)}
    _, p1, p2 = T["figurative"]
    phrase = p1 if p1 in texts[-1] else p2
    x, y, ri = q["relationship"]
    rel_opts = [cap(o.format(x=x, y=y)) for o in natsci.REL_OPTIONS]
    srole, sobj, sright, swrong = q["summary"]
    frole, fquote, fright, fwrong = q["function"]
    d = q["details"]

    def det(k):
        item = d[k]
        return Q(item[0], item[1], item[2], "KID", "detail", rng, keep_order=len(item) > 3 and item[3])

    qs = [
        Question(stem=f"In the context of the passage, how does {x} relate to {y}?", choices=rel_opts, answer=ri,
                 category="IKI", style="relationship"),
        Q(f"Which of the following statements best summarizes {sobj} as it is presented in the {ordp(idx[srole])} paragraph?",
          sright, swrong, "KID", "summary", rng),
        Q(f"The main purpose of the {ordp(idx[q['pmain'][0]])} paragraph is to:", q["pmain"][1], q["pmain"][2],
          "CS", "paragraph_main", rng),
        det(0),
        Q(f"In the context of the passage, the statement in the {ordp(idx[frole])} paragraph that {fquote} mainly serves to:",
          fright, fwrong, "CS", "function", rng),
        det(1),
        Q(f"In the context of the passage, the detail that {q['support'][0]} provides support for the claim that:",
          q["support"][1], q["support"][2], "IKI", "other", rng),
        det(2),
        Q(f"Based on the passage, the phrase \"{phrase}\" (last paragraph) is most likely meant to be read:",
          q["literal"][0], q["literal"][1], "CS", "literal", rng),
    ]
    return Passage(title="Passage IV", label="INFORMATIONAL",
                   intro=f"This passage, \"{T['title']},\" was written for this practice test. {T['note']}",
                   paragraphs=texts, questions=qs, kind="informational_natural_science", meta={"topic": T["key"]})


# =============================================================================== section

SOURCES = ("auto", "library", "local", "procedural")


def build_section(rng, source: str = "library", track: bool = False, model: str | None = None,
                  url: str | None = None, log=print) -> Section:
    """Build the Reading section.

    source:
      * ``library``    – hand-written passages (default); procedural only if the library is empty.
      * ``auto``       – unused library passages first; once a passage type has been used up
                         (tracked across runs), a local model if one is running, else procedural.
      * ``local``      – a model running on this computer (see :mod:`local_model`); falls back to the library.
      * ``procedural`` – the rule-based composer in this module.
    """
    from . import library, local_model
    builders = [literary, history, paired, discovery]
    passages = []
    local_ok = None
    for pos, kind in enumerate(library.KINDS):
        p = None
        want_local = source == "local" or (source == "auto" and track and library.remaining(kind) == 0)
        if want_local:
            if local_ok is None:
                local_ok = local_model.available(url or local_model.DEFAULT_URL)
                if not local_ok:
                    from .. import ai_setup
                    local_ok = ai_setup.ensure(model or local_model.DEFAULT_MODEL, url or local_model.DEFAULT_URL,
                                               install=False)
                if not local_ok:
                    log("local model not reachable (is Ollama running?); using the passage library instead")
            from .. import ai_pool
            item = ai_pool.take(kind)
            if item:
                log(f"Passage {'I II III IV'.split()[pos]}: using a finished AI passage from the pool")
            elif local_ok:
                log(f"asking the local model for Passage {'I II III IV'.split()[pos]}...")
                item = local_model.write_passage(pos, rng, model=model or local_model.DEFAULT_MODEL,
                                                 url=url or local_model.DEFAULT_URL, log=log)
                if item:
                    ai_pool.put(kind, item)            # saved at once, so an interruption does not lose it
                    item = ai_pool.take(kind) or item
            if item:
                p = library.to_passage(item, pos, rng)
                p.meta["source"] = "ai"
        if p is None and source != "procedural" and not (source == "auto" and track and library.remaining(kind) == 0):
            item = library.choose(kind, rng, track, [q.meta.get("topic") for q in passages])
            if item:
                p = library.to_passage(item, pos, rng)
        if p is None:
            p = builders[pos](rng)
        passages.append(p)
    n = 1
    for k, p in enumerate(passages):
        p.title = f"Passage {'I II III IV'.split()[k]}"
        for q in p.questions:
            q.number = n
            q.scored = n >= 10
            n += 1
    return Section(name="reading", title="Reading", minutes=40, directions=DIRECTIONS, passages=passages)
