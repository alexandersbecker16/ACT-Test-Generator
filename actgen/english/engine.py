"""Assemble the English test from generated passages."""
from __future__ import annotations

import re

from ..model import Passage, Question, Section
from ..lang import morph
from ..lang.lexicon import WORD_CHOICE
from . import genres, slots as S

U0, U1 = "\x01", "\x02"
NO_CHANGE = "No Change"

DIRECTIONS = (
    "In the passages that follow, certain words and phrases are underlined and numbered. In the "
    "right-hand column, you will find alternatives for the underlined part. In most cases, you are to "
    "choose the one that best expresses the idea, makes the statement appropriate for standard written "
    "English, or is worded most consistently with the style and tone of the passage as a whole. If you "
    "think the original version is best, choose \"No Change.\" You will also find questions about a "
    "section of the passage, or about the passage as a whole. These questions do not refer to an "
    "underlined portion of the passage, but rather are identified by a number or numbers in a box. "
    "Read each passage through once before you begin to answer the questions that accompany it.")


# --------------------------------------------------------------------------- text helpers

def _cap_first(s: str) -> str:
    for i, ch in enumerate(s):
        if ch.isalpha():
            return s[:i] + ch.upper() + s[i + 1:]
        if ch not in (U0, U1, '"', "“", " "):
            return s
    return s


def _cap_after_period(s: str) -> str:
    return re.sub(r"([.?!][\"”]?\s+[\x01\x02]*)([a-z])", lambda m: m.group(1) + m.group(2).upper(), s)


def _tidy(s: str) -> str:
    s = re.sub(r"\b([Aa]) (?=[\x01\x02\u27e6]*(?:U \d+\|)?[aeioAEIO](?!ne\b|nce\b))", r"\1n ", s)
    s = re.sub(r" +", " ", s)
    s = re.sub(r" ([,.;:])", r"\1", s)
    s = s.replace(",,", ",").replace(",.", ".")
    return s


def _expand(s: str, left: int, right: int) -> str:
    """Move the underline sentinels outward by whole words."""
    i, j = s.index(U0), s.index(U1)
    for _ in range(left):
        k = i
        while k > 0 and s[k - 1] == " ":
            k -= 1
        while k > 0 and s[k - 1] not in " ":
            k -= 1
        if k == i:
            break
        s = s[:k] + U0 + s[k:i] + s[i + 1:]
        i = k
    j = s.index(U1)
    for _ in range(right):
        k = j + 1
        while k < len(s) and s[k] == " ":
            k += 1
        while k < len(s) and s[k] not in " ":
            k += 1
        word = s[j + 1:k]
        stripped = word.rstrip(".,;:!?\"”")
        k = j + 1 + len(stripped)
        if k == j + 1:
            break
        s = s[:j] + s[j + 1:k] + U1 + s[k:]
        j = s.index(U1)
    return s


def _span(s: str) -> str:
    return s[s.index(U0) + 1:s.index(U1)].strip()


# --------------------------------------------------------------------------- sentences

class Sent:
    def __init__(self, raw: str, para: int, idx: int, rng=None):
        main, _, follow = raw.partition(">>")
        self.segs = S.parse(main.strip())
        for seg in self.segs:
            if isinstance(seg, S.Slot) and seg.kind == "tr":
                from ..lang.lexicon import TRANSITIONS
                seg.chosen = (rng.choice if rng else (lambda xs: xs[0]))(TRANSITIONS[seg.args[0]])
        self.follow = follow.strip() or None
        self.para, self.idx = para, idx
        self.tested: dict[int, tuple[int, str]] = {}    # seg index -> (number, displayed text)
        self.box_after: int | None = None
        self.point_after: str | None = None

    def slots(self):
        return [(i, s) for i, s in enumerate(self.segs) if isinstance(s, S.Slot)]

    def _at_end(self, i: int) -> bool:
        for nxt in self.segs[i + 1:]:
            if isinstance(nxt, S.Slot):
                return False
            if nxt.strip():
                return nxt.lstrip()[:1] in (".", "?", "!")
        return True

    def text(self, override: dict[int, str] | None = None, mark: int | None = None) -> str:
        override = override or {}
        out = []
        for i, seg in enumerate(self.segs):
            if isinstance(seg, str):
                out.append(seg)
                continue
            t = override.get(i, seg.correct(self._at_end(i)))
            out.append(U0 + t + U1 if i == mark else t)
        s = "".join(out)
        s = _cap_after_period(_cap_first(s))
        return s

    def underline(self, i: int, variant: str) -> tuple[str, str]:
        """(full sentence with sentinels, underlined span) for slot i rendered as `variant`."""
        slot = self.segs[i]
        s = self.text({i: variant}, mark=i)
        left, right = slot.context
        s = _expand(s, left, right)
        # the visible span never starts or ends with a space
        span = _span(s)
        return s, span


# --------------------------------------------------------------------------- items

def _slot_item(sent: Sent, i: int, rng, position: int):
    slot: S.Slot = sent.segs[i]
    if slot.kind == "w":
        entry = WORD_CHOICE[" ".join(slot.args)]
        slot.mode = "precision" if entry[1] is None else ("tone" if entry[2] is None else
                                                          ("tone" if rng.random() < 0.6 else "precision"))
    at_end = sent._at_end(i)
    right = slot.correct(at_end)
    wrongs = slot.wrongs(rng, at_end)
    right_span = sent.underline(i, right)[1]
    wrong_spans = []
    for w in wrongs:
        sp = sent.underline(i, w)[1]
        if sp != right_span and sp not in wrong_spans:
            wrong_spans.append(sp)
    if len(wrong_spans) < 3:
        return None
    wrong_spans = wrong_spans[:3]
    if position == 0:
        shown = right
        choices = [NO_CHANGE] + wrong_spans
    else:
        shown = wrongs[[sent.underline(i, w)[1] for w in wrongs].index(wrong_spans[0])]
        rest = wrong_spans[1:]
        choices = [NO_CHANGE] + rest[:]
        choices.insert(position, right_span)
        choices = choices[:4]
    stem, style = slot.stem(rng)
    return dict(kind="slot", sent=sent, seg=i, shown=shown, choices=choices, answer=position,
                stem=stem, style=style, category=slot.category,
                explain=f"The correct version is “{right_span}.”")


def _revise_item(sent: Sent, i: int, rng):
    """'The writer is considering revising the underlined word to X' (KLA)."""
    slot: S.Slot = sent.segs[i]
    entry = WORD_CHOICE[" ".join(slot.args)]
    right = entry[0]
    use_informal = entry[1] is not None and rng.random() < 0.5
    alt = rng.choice(entry[1] if use_informal else entry[2])
    why = ("the original word maintains the essay's formal, informative tone." if use_informal
           else "the original word more precisely conveys the intended meaning.")
    wrong_yes = [f"Yes, because the revision makes the sentence more concise.",
                 f"Yes, because the revision more precisely conveys the intended meaning.",
                 f"Yes, because the revision maintains the essay's formal, informative tone."]
    wrong_no = ["No, because the revision introduces a grammatical error.",
                "No, because the original word repeats an idea stated earlier."]
    yes = rng.sample(wrong_yes, 2)
    no = [f"No, because {why}", rng.choice(wrong_no)]
    rng.shuffle(no)
    choices = yes + no
    stem = f"The writer is considering revising the underlined portion to \u201c{alt}.\u201d Should the writer make this revision?"
    return dict(kind="slot", sent=sent, seg=i, shown=right, choices=choices, answer=choices.index(f"No, because {why}"),
                stem=stem, style="revise", category="KLA", explain=f"\u201c{right}\u201d is the better choice.")


def _delete_item(sent: Sent, i: int, rng, position: int, pool: list[str]):
    slot: S.Slot = sent.segs[i]
    func = slot.list_arg()[0]
    wrong = [f for f in pool if f != func]
    rng.shuffle(wrong)
    choices = wrong[:3]
    choices.insert(position, func)
    scope = rng.choice(["sentence", "paragraph", "essay"])
    stem = (f"If the writer were to delete the underlined portion (adjusting the punctuation as needed), "
            f"the {scope} would primarily lose:")
    return dict(kind="slot", sent=sent, seg=i, shown=slot.correct(sent._at_end(i)), choices=choices,
                answer=position, stem=stem, style="delete", category="POW", delete=True,
                explain=f"The underlined portion is {func}.")


ADD_YES_RIGHT = "Yes, because it provides a specific detail that supports the paragraph's point about {focus}."
ADD_YES_WRONG = ["Yes, because it introduces the main idea of the essay.",
                 "Yes, because it explains a term used earlier in the paragraph.",
                 "Yes, because it shows how the essay's subject compares with other examples."]
ADD_NO_RIGHT = "No, because it shifts the focus away from {focus}."
ADD_NO_WRONG = ["No, because it contradicts information given earlier in the paragraph.",
                "No, because it repeats information already provided in the paragraph.",
                "No, because it is too general to support any point in the essay."]


def _add_item(sent: Sent, focus: str, tangent: str | None, rng):
    relevant = sent.follow is not None and (tangent is None or rng.random() < 0.5)
    quote = sent.follow if relevant else tangent
    if relevant:
        choices = [morph.cap(ADD_YES_RIGHT.format(focus=focus)), rng.choice(ADD_YES_WRONG),
                   rng.choice(ADD_NO_WRONG[:2]), f"No, because it distracts from the paragraph's discussion of {focus}."]
        order = [0, 1] if rng.random() < 0.5 else [1, 0]
        choices = [choices[k] for k in order] + choices[2:]
        answer = order.index(0)
    else:
        yes = rng.sample(ADD_YES_WRONG, 2)
        no_wrong = rng.choice(ADD_NO_WRONG)
        no_right = ADD_NO_RIGHT.format(focus=focus)
        nos = [no_right, no_wrong] if rng.random() < 0.5 else [no_wrong, no_right]
        choices = yes + nos
        answer = 2 + nos.index(no_right)
    stem = "At this point, the writer is considering adding the following accurate sentence:"
    return dict(kind="add", sent=sent, quote=quote, choices=choices, answer=answer, stem=stem,
                stem_after="Should the writer make this addition here?", style="add", category="POW",
                explain=("The sentence supports the paragraph's focus." if relevant
                         else "The sentence is off topic for this paragraph."))


def _placement_item(sentences: list[Sent], target: Sent, rng):
    candidates = [s for s in sentences if s is not target and s.box_after is None]
    by_para: dict[int, list[Sent]] = {}
    for s in candidates:
        by_para.setdefault(s.para, []).append(s)
    paras = [p for p in by_para if p != target.para]
    rng.shuffle(paras)
    others = [rng.choice(by_para[p]) for p in paras[:3]]
    while len(others) < 3:
        extra = [s for s in candidates if s not in others]
        others.append(rng.choice(extra))
    spots = sorted(others + [target], key=lambda s: (s.para, s.idx))
    for letter, s in zip("ABCD", spots):
        s.point_after = letter
    answer = spots.index(target)
    choices = [f"Point {l} in Paragraph {s.para + 1}." for l, s in zip("ABCD", spots)]
    return dict(kind="whole", quote=target.follow, choices=choices, answer=answer,
                stem="The writer wants to add the following sentence to the essay:",
                stem_after=rng.choice(["The sentence would most logically be placed at:",
                                       "For the sake of logic and cohesion, the sentence should be placed at:"]),
                style="placement", category="POW", explain="The sentence elaborates on the sentence before that point.")


def _purpose_item(info: dict, rng):
    true = rng.random() < 0.5
    goal = info["purpose_true"] if true else rng.choice(info["purpose_false"])
    summ = info["summary"]
    right = (f"Yes, because it focuses on {summ}." if true else f"No, because it focuses instead on {summ}.")
    yes_wrong = [f"Yes, because it explains how {summ} compares with similar examples.",
                 "Yes, because it presents statistics that support a broad argument.",
                 "Yes, because it describes the subject's influence on later generations in detail."]
    no_wrong = ["No, because it presents only one side of a debate.",
                "No, because it focuses mainly on a single dramatic event.",
                f"No, because it does not explain why {summ.split(' of ')[-1]} is important."]
    if true:
        yes = [right, rng.choice(yes_wrong)]
        rng.shuffle(yes)
        choices = yes + rng.sample(no_wrong, 2)
        answer = choices.index(right)
    else:
        no = [right, rng.choice(no_wrong)]
        rng.shuffle(no)
        choices = rng.sample(yes_wrong, 2) + no
        answer = choices.index(right)
    stem = f"Suppose the writer's primary purpose had been to {goal}. Would this essay accomplish that purpose?"
    return dict(kind="whole", choices=choices, answer=answer, stem=stem, style="purpose", category="POW",
                explain="The essay's actual focus is " + summ + ".")


# --------------------------------------------------------------------------- passage

def build_passage(genre: str, rng, n_items: int, mix: dict, positions: list[int], short: bool) -> Passage:
    info = genres.GENRES[genre](rng, short=short)
    sents: list[Sent] = []
    for pi, p in enumerate(info["paragraphs"]):
        for si, raw in enumerate(p["sentences"]):
            sents.append(Sent(genres.alts(rng, raw), pi, si, rng))

    want = dict(mix)
    items = []
    used_sents: set[int] = set()

    def take(kinds, n, category, priority=(), same_sentence_ok=False):
        pool = [(k, s, i) for k, s in enumerate(sents) for i, sl in s.slots()
                if sl.kind in kinds and (same_sentence_ok or k not in used_sents)
                and i not in s.tested and not any(it.get("sent") is s and it.get("seg") == i for it in items)]
        rng.shuffle(pool)
        pool.sort(key=lambda t: 0 if t[1].segs[t[2]].kind in priority else 1)
        got = 0
        for k, s, i in pool:
            if got >= n:
                break
            if k in used_sents and not same_sentence_ok:
                continue
            if any(it.get("sent") is s and abs(it.get("seg", -9) - i) <= 1 for it in items):
                continue
            pos = positions.pop() if positions else rng.randrange(4)
            kind = s.segs[i].kind
            if kind == "nrdel":
                it = _delete_item(s, i, rng, pos, info["func_pool"])
            elif kind == "w" and rng.random() < 0.2:
                it = _revise_item(s, i, rng)
                positions.append(pos)
            else:
                it = _slot_item(s, i, rng, pos)
            if it is None:
                positions.append(pos)
                continue
            items.append(it)
            used_sents.add(k)
            got += 1
        return got

    # passage-level POW items first so they can claim sentences
    whole = None
    pow_needed = want["POW"]
    if n_items >= 10:
        followers = [s for s in sents if s.follow]
        if followers and rng.random() < 0.8:
            target = rng.choice(followers)
            whole = ("placement", target)
        else:
            whole = ("purpose", None)
        pow_needed -= 1
    if pow_needed >= 2 and rng.random() < 0.5:
        cands = [k for k, s in enumerate(sents) if k not in used_sents and k > 0]
        k = rng.choice(cands)
        s = sents[k]
        focus = info["paragraphs"][s.para]["focus"]
        tangent = rng.choice(info["tangents"]) if info["tangents"] else None
        if whole and whole[0] == "placement" and s is whole[1]:
            s.follow, saved = None, s.follow
        it = _add_item(s, focus, tangent, rng)
        s.box_after = -1
        items.append(it)
        pow_needed -= 1

    got = take({"tr", "goal", "nrdel"}, pow_needed, "POW", priority=("nrdel",) if rng.random() < 0.7 else ())
    short_pow = pow_needed - got
    got_k = take({"w", "red", "pat"}, want["KLA"], "KLA", priority=("red", "pat") if rng.random() < 0.6 else ())
    short_k = want["KLA"] - got_k
    take(S.CSE_KINDS, want["CSE"] + short_pow + short_k, "CSE")
    # top up from anything left if still short
    total_needed = n_items - (1 if whole else 0)
    if len(items) < total_needed:
        take(S.CSE_KINDS | S.KLA_KINDS | {"tr", "goal"}, total_needed - len(items), "any")
    if len(items) < total_needed:
        take(S.CSE_KINDS | S.KLA_KINDS | {"tr", "goal"}, total_needed - len(items), "any", same_sentence_ok=True)

    if whole:
        if whole[0] == "placement":
            witem = _placement_item(sents, whole[1], rng)
        else:
            witem = _purpose_item(info, rng)
    # order by position in passage
    def pos_key(it):
        s = it["sent"]
        return (s.para, s.idx, it.get("seg", 99))
    items.sort(key=pos_key)
    if whole:
        items.append(witem)
    items = items[:n_items]

    passage = Passage(title=info["title"], kind=genre)
    passage.meta["numbered_paragraphs"] = bool(whole and whole[0] == "placement")
    passage.meta["items"] = items
    passage.meta["sents"] = sents
    passage.meta["info"] = info
    return passage


def render_passage(passage: Passage, first_number: int) -> None:
    """Number the items and produce paragraph strings with underline markup."""
    items = passage.meta.pop("items")
    sents: list[Sent] = passage.meta.pop("sents")
    info = passage.meta.pop("info")
    n = first_number
    questions = []
    whole_note = None
    for it in items:
        it["number"] = n
        if it["kind"] == "slot":
            it["sent"].tested[it["seg"]] = (n, it["shown"])
        elif it["kind"] == "add":
            it["sent"].box_after = n
        elif it["kind"] == "whole":
            whole_note = n
        q = Question(stem=it["stem"], choices=it["choices"], answer=it["answer"], category=it["category"],
                     style=it["style"], number=n, quote=it.get("quote"), stem_after=it.get("stem_after"),
                     explanation=it.get("explain", ""))
        if it["kind"] == "whole":
            q.meta["whole_passage"] = True
        questions.append(q)
        n += 1

    paragraphs: list[str] = []
    cur = -1
    buf: list[str] = []
    for s in sents:
        if s.para != cur:
            if buf:
                paragraphs.append(" ".join(buf))
            buf, cur = [], s.para
        text = _render_sentence(s)
        if s.box_after and s.box_after > 0:
            text += f" ⟦BOX {s.box_after}⟧"
        if s.point_after:
            text += f" ⟦PT {s.point_after}⟧"
        buf.append(text)
    if buf:
        paragraphs.append(" ".join(buf))
    passage.paragraphs = paragraphs
    passage.questions = questions
    if whole_note:
        passage.meta["whole_note"] = whole_note


def _render_sentence(s: Sent) -> str:
    if not s.tested:
        return _tidy(s.text())
    overrides = {i: shown for i, (num, shown) in s.tested.items()}
    out = []
    # render with sentinels around every tested slot, one at a time
    text = None
    for i, (num, shown) in sorted(s.tested.items()):
        full, _ = s.underline(i, shown)
        # recompute with all overrides so other tested slots show their displayed form
        full = s.text(overrides, mark=i)
        left, right = s.segs[i].context
        full = _expand(full, left, right)
        a, b = full.index(U0), full.index(U1)
        if s.segs[i].kind == "nrdel":
            inner = full[a + 1:b]
            lead = len(inner) - len(inner.lstrip(",;: "))
            inner2 = inner.rstrip(",")
            full = full[:a] + inner[:lead] + U0 + inner2[lead:] + U1 + inner[len(inner2):] + full[b + 1:]
            a, b = full.index(U0), full.index(U1)
        inner = full[a + 1:b]
        lead = inner[:len(inner) - len(inner.lstrip())]
        trail = inner[len(inner.rstrip()):]
        text = full[:a] + lead + f"⟦U {num}|" + inner.strip() + "⟧" + trail + full[b + 1:]
    return _tidy(text)


# --------------------------------------------------------------------------- section

PLAN = [("profile", 10, False), ("institution", 5, True), ("narrative", 10, False),
        ("argument", 10, False), ("nature", 5, True), ("craft", 10, False)]


SLOT_MIX = [("long", (4, 2, 4)), ("short", (2, 1, 2)), ("long", (3, 2, 5)), ("long", (4, 2, 4)),
            ("short", (2, 1, 2)), ("long", (4, 2, 4))]


def build_section(rng, source: str = "library", track: bool = False, avoid_topics=(), model=None, url=None,
                  log=print) -> Section:
    """English section.

    source: ``library`` (hand-written passages), ``ai`` (written by the local
    open-weight model, falling back to the library for any passage it cannot
    finish), ``mixed`` (library until it is used up, then the model) or
    ``procedural`` (the rule-based composer)."""
    if source in ("library", "auto", "ai", "mixed", "local"):
        from . import library
        use_ai = source in ("ai", "local") or (source == "mixed" and track and library.remaining() < 6)
        chosen = library.choose_set(rng, track and not use_ai, avoid_topics)
        if use_ai:
            from . import ai
            from ..reading import local_model
            u, m = url or local_model.DEFAULT_URL, model or local_model.DEFAULT_MODEL
            call = lambda msgs, as_json: local_model._call(u, m, msgs, 1800, as_json)
            from .. import ai_pool, ai_setup
            ready = local_model.available(u) or ai_setup.ensure(m, u, install=False)
            if True:
                written, topics = [], set(avoid_topics)
                for k, (length, mix) in enumerate(SLOT_MIX):
                    key = ai_pool.english_key(length, mix)
                    item = ai_pool.take(key, avoid_topics=topics)
                    if item:
                        log(f"English passage {k + 1} of 6: using a finished AI passage from the pool")
                    elif ready:
                        log(f"English passage {k + 1} of 6 (AI)...")
                        for _ in range(2):
                            try:
                                item = ai.write_passage(length, mix, rng, call, log=log, avoid_topics=topics)
                            except (OSError, ValueError, KeyError) as e:
                                log(f"  model error: {e}")
                            if item:
                                ai_pool.put(key, item)
                                item = ai_pool.take(key, [], topics) or item
                                break
                    if not item and chosen:
                        log("  using a library passage for this slot instead")
                        item = chosen[k]
                    if item and item.get("topic"):
                        topics.add(item["topic"])
                    written.append(item)
                chosen = written if all(written) else chosen
        if chosen:
            passages, number = [], 1
            for item in chosen:
                p = library.to_passage(item, number)
                number += len(p.questions)
                passages.append(p)
            for p, item in zip(passages, chosen):
                p.meta["topic"] = item.get("topic")
            for k, p in enumerate(passages):
                p.label = f"PASSAGE {'I II III IV V VI'.split()[k]}"
            sec = Section(name="english", title="English", minutes=35, directions=DIRECTIONS, passages=passages)
            for q in sec.all_questions():
                q.scored = q.number <= 40
            return sec
    plan = list(PLAN)
    # vary the order of the long passages a little while keeping the 10-5-10-10-5-10 rhythm
    longs = [p for p in plan if p[1] == 10]
    shorts = [p for p in plan if p[1] == 5]
    rng.shuffle(longs)
    rng.shuffle(shorts)
    plan = [longs[0], shorts[0], longs[1], longs[2], shorts[1], longs[3]]
    # scored mix: POW 15, KLA 8, CSE 17 across the first five passages
    mixes = [dict(POW=4, KLA=2, CSE=4), dict(POW=2, KLA=1, CSE=2), dict(POW=3, KLA=2, CSE=5),
             dict(POW=4, KLA=2, CSE=4), dict(POW=2, KLA=1, CSE=2), dict(POW=4, KLA=2, CSE=4)]
    positions = [k % 4 for k in range(60)]
    rng.shuffle(positions)
    passages = []
    number = 1
    for (genre, n, short), mix in zip(plan, mixes):
        for attempt in range(20):
            p = build_passage(genre, rng, n, mix, positions, short)
            if len(p.meta["items"]) == n:
                break
        render_passage(p, number)
        number += len(p.questions)
        passages.append(p)
    for k, p in enumerate(passages):
        p.label = f"PASSAGE {'I II III IV V VI'.split()[k]}"
    sec = Section(name="english", title="English", minutes=35, directions=DIRECTIONS, passages=passages)
    for q in sec.all_questions():
        q.scored = q.number <= 40
    return sec
