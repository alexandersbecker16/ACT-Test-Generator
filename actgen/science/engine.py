"""Science test generator.

Seven passages modelled on the reference form: two data-representation
passages, one conflicting-viewpoints passage and four research summaries.
Data are produced by running the models in ``systems.py``; every question is
computed from the generated numbers or from the viewpoints' claim matrix."""
from __future__ import annotations

import re

from ..lang import morph
from ..model import Figure, Passage, Question, Section
from . import systems as SY

DIRECTIONS = ("There are several passages in this test. Each passage is followed by several questions. After "
              "reading a passage, choose the best answer to each question and fill in the corresponding oval on "
              "your answer document. You may refer to the passages as often as necessary. You are not permitted to "
              "use a calculator on this test.")


def mk(stem, correct, wrongs, cat, style, rng, order=None):
    opts = [correct] + [w for w in dict.fromkeys(wrongs) if w != correct][:3]
    if len(opts) < 4:
        return None
    if order == "keep":
        pass
    elif order == "numeric":
        opts.sort(key=lambda s: float(re.sub(r"[^0-9.\-]", "", s.split()[0]) or 0))
    else:
        rng.shuffle(opts)
    return Question(stem=stem, choices=opts, answer=opts.index(correct), category=cat, style=style)


def valid(q) -> bool:
    return bool(q) and len(q.choices) == 4 and len(set(q.choices)) == 4 and 0 <= q.answer < 4


def fmt(v, dec):
    if dec == 0:
        return f"{int(round(v)):,}" if abs(v) >= 1000 else str(int(round(v)))
    return f"{v:.{dec}f}"


def unit_sfx(u):
    return "" if not u else (u if u in ("%", "°", "°C") else " " + u)


# =============================================================================== experiments

class Experiment:
    def __init__(self, system, iv_key, n, rng):
        self.sys, self.iv, self.n = system, iv_key, n
        iv = system["ivs"][iv_key]
        self.levels = list(iv["levels"])
        noise = system.get("noise", 0.03)
        base = {k: v["default"] for k, v in system["ivs"].items()}
        self.values = []
        for lv in self.levels:
            d = dict(base)
            d[iv_key] = lv
            y = system["f"](d) * (1 + rng.uniform(-noise, noise))
            self.values.append(round(y, system["dv"]["decimals"]))

    def fmt_level(self, lv):
        iv = self.sys["ivs"][self.iv]
        if iv.get("categorical"):
            return str(lv)
        if not iv["unit"]:
            return f"{iv['label']} {lv}"
        return f"{lv}{unit_sfx(iv['unit'])}"

    def figure(self, n_fig, kind):
        iv, dv = self.sys["ivs"][self.iv], self.sys["dv"]
        xl = iv["desc"] + (f" ({iv['unit']})" if iv["unit"] else "")
        yl = dv["desc"] + f" ({dv['unit']})"
        pts = [(lv, v) for lv, v in zip(self.levels, self.values)]
        return Figure(kind=kind, title=f"Figure {n_fig}", x_label=xl, y_label=yl,
                      series=[{"name": dv["label"], "points": pts}])

    def table(self, n_table):
        iv, dv = self.sys["ivs"][self.iv], self.sys["dv"]
        h1 = iv["label"] + (f" ({iv['unit']})" if iv["unit"] else "")
        h2 = dv["label"] + f" ({dv['unit']})"
        rows = [[(lv.capitalize() if isinstance(lv, str) else lv), fmt(v, dv["decimals"])] for lv, v in zip(self.levels, self.values)]
        return Figure(kind="table", title=f"Table {n_table}", columns=[h1, h2], rows=rows)


def trend_word(vals):
    inc = all(b > a for a, b in zip(vals, vals[1:]))
    dec = all(b < a for a, b in zip(vals, vals[1:]))
    if inc:
        return "increased only."
    if dec:
        return "decreased only."
    k = vals.index(max(vals))
    if 0 < k < len(vals) - 1 and all(b >= a for a, b in zip(vals[:k + 1], vals[1:k + 1])) and \
            all(b <= a for a, b in zip(vals[k:], vals[k + 1:])):
        return "increased and then decreased."
    k = vals.index(min(vals))
    if 0 < k < len(vals) - 1:
        return "decreased and then increased."
    if max(vals) - min(vals) <= 0.02 * max(abs(v) for v in vals) + 1e-9:
        return "remained about the same."
    return "varied with no general trend."


TRENDS = ["increased only.", "decreased only.", "increased and then decreased.", "decreased and then increased.",
          "remained about the same."]


def q_trend(E, k, rng):
    if E.sys["ivs"][E.iv].get("categorical"):
        return None
    t = trend_word(E.values)
    if t not in TRENDS:
        return None
    dv = E.sys["dv"]["desc"]
    stem = (f"Which of the following statements about the relationship between the {E.sys['ivs'][E.iv]['desc']} and the "
            f"{dv} is consistent with the results of Experiment {k}? As the {E.sys['ivs'][E.iv]['desc']} increased, the {dv}:")
    wrongs = [x for x in TRENDS if x != t]
    rng.shuffle(wrongs)
    return mk(stem, t, wrongs[:3], "IOD", "trend", rng)


def q_interp(E, k, rng):
    iv = E.sys["ivs"][E.iv]
    if iv.get("categorical"):
        return None
    pairs = [(i, i + 1) for i in range(len(E.levels) - 1)
             if isinstance(E.levels[i], (int, float)) and E.values[i] != E.values[i + 1]]
    if not pairs:
        return None
    i, j = rng.choice(pairs)
    a, b = E.levels[i], E.levels[j]
    mid = round((a + b) / 2, 2)
    if isinstance(a, int) and isinstance(b, int) and (a + b) % 2 == 0:
        mid = (a + b) // 2
    va, vb = sorted([E.values[i], E.values[j]])
    dv, d = E.sys["dv"], E.sys["dv"]["decimals"]
    u = unit_sfx(dv["unit"])
    allv = sorted(set(E.values))
    ranges = [f"Less than {fmt(allv[0], d)}{u}"]
    ranges += [f"Between {fmt(a_, d)}{u} and {fmt(b_, d)}{u}" for a_, b_ in zip(allv, allv[1:])]
    ranges += [f"Greater than {fmt(allv[-1], d)}{u}"]
    correct = f"Between {fmt(va, d)}{u} and {fmt(vb, d)}{u}"
    if correct not in ranges:
        return None
    ci = ranges.index(correct)
    target = rng.randrange(4)
    lo = min(max(0, ci - target), len(ranges) - 4)
    opts = ranges[lo:lo + 4]
    if correct not in opts or len(opts) < 4:
        return None
    stem = (f"Suppose Experiment {k} had included one more {E.sys['unit_desc']} in which the {iv['desc']} was "
            f"{mid}{unit_sfx(iv['unit'])}. Based on the results of Experiment {k}, the {dv['desc']} for that "
            f"{E.sys['unit_desc']} would most likely have been:")
    return Question(stem=stem, choices=[o + "." for o in opts], answer=opts.index(correct), category="IOD", style="interpolate")


def q_extreme(E, k, rng):
    which = rng.choice(["greatest", "least"])
    v = max(E.values) if which == "greatest" else min(E.values)
    if E.values.count(v) > 1 or len(E.levels) < 4:
        return None
    lv = E.levels[E.values.index(v)]
    iv = E.sys["ivs"][E.iv]
    opts = [E.fmt_level(x) for x in E.levels]
    correct = E.fmt_level(lv)
    others = [o for o in opts if o != correct]
    rng.shuffle(others)
    chosen = sorted([correct] + others[:3], key=opts.index)
    stem = (f"Based on the results of Experiment {k}, which of the following values of {iv['desc']} tested in that "
            f"experiment resulted in the {which} {E.sys['dv']['desc']}?")
    return Question(stem=stem, choices=chosen, answer=chosen.index(correct), category="IOD", style="read_data")


def q_ratio(E, k, rng):
    if E.sys.get("signed"):
        return None
    vals = [(lv, v) for lv, v in zip(E.levels, E.values) if v > 0]
    if len(vals) < 3:
        return None
    (l1, v1), (l2, v2) = sorted(rng.sample(vals, 2), key=lambda t: -t[1])
    r = v1 / v2
    if r < 1.3:
        return None
    rr = round(r * 2) / 2 if r < 6 else round(r)
    stem = (f"Based on the results of Experiment {k}, the {E.sys['dv']['desc']} measured for {E.fmt_level(l1)} was "
            f"approximately how many times as great as the {E.sys['dv']['desc']} measured for {E.fmt_level(l2)}?")
    cands = sorted({rr, round(1 / r, 2) if r > 2 else rr + 2, rr * 2, max(0.5, rr - 1) if rr > 1.5 else rr + 1, rr + 1})
    cands = [c for c in cands if c != rr][:3] + [rr]
    cands = sorted(set(cands))
    if len(cands) < 4:
        return None
    sh = [f"{c:g}" for c in cands]
    return Question(stem=stem, choices=sh, answer=sh.index(f"{rr:g}"), category="IOD", style="calculate")


def q_constant(exps, rng):
    a, b = rng.sample(range(len(exps)), 2)
    Ea, Eb = exps[a], exps[b]
    sysd = Ea.sys
    correct = sysd["ivs"][Eb.iv]["label"]
    wrongs = [sysd["ivs"][Ea.iv]["label"], sysd["dv"]["label"],
              next(v["label"] for k, v in sysd["ivs"].items() if k not in (Ea.iv, Eb.iv)) if len(sysd["ivs"]) > 2 else "Number of trials"]
    stem = (f"Consider the procedures of Experiments {min(a, b) + 1} and {max(a, b) + 1}. Which of the following variables "
            f"was held constant in Experiment {a + 1} but was varied in Experiment {b + 1}?")
    return mk(stem, correct, wrongs, "SIN", "design", rng)


def q_dependent(exps, rng):
    k = rng.randrange(len(exps))
    E = exps[k]
    correct = E.sys["dv"]["label"]
    wrongs = [v["label"] for v in E.sys["ivs"].values()][:3]
    stem = (f"In Experiment {k + 1}, the {E.sys['ivs'][E.iv]['desc']} was deliberately changed from one "
            f"{E.sys['unit_desc']} to the next. Which of the following was a dependent variable in Experiment {k + 1}?")
    return mk(stem, correct, wrongs, "SIN", "design", rng)


def q_total(exps, rng):
    k = rng.randrange(len(exps))
    E = exps[k]
    m = re.match(r"(\d+)\s+(.*)", E.sys["sample"])
    if not m:
        return None
    each, what = int(m.group(1)), m.group(2)
    total = each * len(E.levels)
    stem = (f"Each {E.sys['unit_desc']} in Experiment {k + 1} received {E.sys['sample']}. Based on the description of "
            f"the experiment, what was the total number of {what} used in Experiment {k + 1}?")
    vals = sorted({total, each, each * (len(E.levels) - 1), total * 2})
    if len(vals) < 4:
        return None
    sh = [f"{v:,}" for v in vals]
    return Question(stem=stem, choices=sh, answer=sh.index(f"{total:,}"), category="SIN", style="calculate")


def q_same(exps, rng):
    a, b = rng.sample(range(len(exps)), 2)
    Ea, Eb = exps[a], exps[b]
    d = Ea.sys["ivs"][Ea.iv]["default"]
    target = Eb.fmt_level(Eb.sys["ivs"][Eb.iv]["default"])
    opts = [Ea.fmt_level(x) for x in Ea.levels]
    correct = Ea.fmt_level(d)
    others = [o for o in opts if o != correct]
    rng.shuffle(others)
    chosen = sorted([correct] + others[:3], key=opts.index)
    noun = Ea.sys["unit_desc"]
    stem = (f"Consider the {target} {noun} in Experiment {b + 1}. In Experiment {a + 1}, the {noun} with which "
            f"{Ea.sys['ivs'][Ea.iv]['desc']} was tested under exactly the same conditions as that {noun}?")
    return Question(stem=stem, choices=[f"The {c} {noun}" for c in chosen], answer=chosen.index(correct),
                    category="SIN", style="design")


def q_claim(E, k, rng):
    iv = E.sys["ivs"][E.iv]
    if iv.get("categorical") or len(E.levels) < 3:
        return None
    i, j = 0, len(E.levels) - 1
    va, vb = E.values[i], E.values[j]
    if va == vb:
        return None
    claim = "increases" if rng.random() < 0.5 else "decreases"
    true = (vb > va) == (claim == "increases")
    dv = E.sys["dv"]
    d = dv["decimals"]
    u = unit_sfx(dv["unit"])
    stem = (f"A student claimed that increasing the {iv['desc']} from {E.fmt_level(E.levels[i])} to "
            f"{E.fmt_level(E.levels[j])} {claim} the {dv['desc']}. Is this claim consistent with the results of "
            f"Experiment {k}?")
    rise = vb > va
    fact = f"the {dv['desc']} {'increased' if rise else 'decreased'} from {fmt(va, d)}{u} to {fmt(vb, d)}{u}"
    wrongfact = f"the {dv['desc']} {'decreased' if rise else 'increased'} from {fmt(va, d)}{u} to {fmt(vb, d)}{u}"
    opts = [f"Yes; {fact if true else wrongfact}.", f"Yes; {wrongfact if true else fact}.",
            f"No; {wrongfact if true else fact}.", f"No; {fact if true else wrongfact}."]
    correct = opts[0] if true else opts[3]
    yes, no = opts[:2], opts[2:]
    rng.shuffle(yes)
    rng.shuffle(no)
    opts = yes + no
    return Question(stem=stem, choices=opts, answer=opts.index(correct), category="EMI", style="claim")


def q_predict(exps, rng):
    """If Experiment b were repeated with Experiment a's IV at another level, higher or lower?"""
    if len(exps) < 2:
        return None
    a, b = rng.sample(range(len(exps)), 2)
    Ea, Eb = exps[a], exps[b]
    d0 = Ea.sys["ivs"][Ea.iv]["default"]
    others = [lv for lv in Ea.levels if lv != d0]
    if not others:
        return None
    lv = rng.choice(others)
    v_def = Ea.values[Ea.levels.index(d0)]
    v_new = Ea.values[Ea.levels.index(lv)]
    if v_def == v_new:
        return None
    dv = Ea.sys["dv"]
    dd = dv["decimals"]
    diff = abs(v_new - v_def)
    higher = v_new > v_def
    u = unit_sfx(dv["unit"])
    fake = diff * 2 if diff * 2 != diff else diff + 1
    rel = lambda up: "greater" if up else "less"
    opt = lambda word, up, amount: (f"{word}; in Experiment {a + 1}, the {dv['desc']} for {Ea.fmt_level(lv)} was "
                                    f"{fmt(amount, dd)}{u} {rel(up)} than for {Ea.fmt_level(d0)}.")
    lows = [opt("Lower", False, diff), opt("Lower", False, fake)]
    highs = [opt("Higher", True, diff), opt("Higher", True, fake)]
    rng.shuffle(lows)
    rng.shuffle(highs)
    choices = lows + highs
    correct = choices[2] if higher else choices[0]
    stem = (f"Suppose Experiment {b + 1} were repeated, except that the {Ea.sys['ivs'][Ea.iv]['desc']} was "
            f"{Ea.fmt_level(lv)} instead of {Ea.fmt_level(d0)}. Based on Experiment {a + 1}, would the "
            f"{dv['desc']} values most likely have been higher or lower?")
    return Question(stem=stem, choices=choices, answer=choices.index(correct), category="EMI", style="predict")


def q_purpose(exps, rng):
    E = exps[0]
    others = [v["desc"] for k, v in E.sys["ivs"].items() if k != E.iv]
    if not others:
        return None
    held = others[0]
    stem = (f"In Experiment 1, the researchers changed only the {E.sys['ivs'][E.iv]['desc']} from one "
            f"{E.sys['unit_desc']} to the next. The {held} was kept the same in every {E.sys['unit_desc']} most likely "
            f"in order to:")
    correct = f"ensure that differences in the {E.sys['dv']['desc']} could be attributed to the {E.sys['ivs'][E.iv]['desc']}."
    wrongs = [f"increase the {E.sys['dv']['desc']} in every {E.sys['unit_desc']}.",
              f"test whether the {held} affects the {E.sys['dv']['desc']}.",
              f"reduce the number of {E.sys['unit_desc']}s needed."]
    return mk(stem, correct, wrongs, "SIN", "design", rng)


def q_average(E, k, rng):
    if E.sys.get("signed") or len(E.values) < 3:
        return None
    avg = sum(E.values) / len(E.values)
    d = E.sys["dv"]["decimals"]
    u = unit_sfx(E.sys["dv"]["unit"])
    step = max(abs(avg) * 0.25, 1)
    cands = sorted({round(avg - 2 * step), round(avg - step), round(avg), round(avg + step), round(avg + 2 * step)})
    cands = [c for c in cands if c >= 0]
    r = round(avg)
    if r not in cands or len(cands) < 4:
        return None
    i = cands.index(r)
    lo = max(0, min(i - rng.randint(0, 3), len(cands) - 4))
    pick = cands[lo:lo + 4]
    if r not in pick:
        return None
    stem = (f"Based on the results of Experiment {k}, the {E.sys['dv']['desc']}, averaged across all of the "
            f"{E.sys['unit_desc']}s in that experiment, is closest to which of the following?")
    sh = [f"{c}{u}" for c in pick]
    return Question(stem=stem, choices=sh, answer=pick.index(r), category="IOD", style="calculate")


def q_count_below(E, k, rng):
    vals = sorted(set(E.values))
    if len(vals) < 4:
        return None
    t = rng.choice(vals[1:-1])
    d = E.sys["dv"]["decimals"]
    u = unit_sfx(E.sys["dv"]["unit"])
    cnt = sum(1 for v in E.values if v < t)
    opts = sorted({cnt, 0 if cnt else 1, len(E.values), max(1, cnt - 1) if cnt > 1 else cnt + 1, cnt + 1})
    opts = [o for o in opts if 0 <= o <= len(E.values)]
    if cnt not in opts or len(opts) < 4:
        return None
    i = opts.index(cnt)
    lo = max(0, min(i - rng.randint(0, 3), len(opts) - 4))
    pick = opts[lo:lo + 4]
    if cnt not in pick:
        return None
    stem = (f"In Experiment {k}, how many of the {E.sys['unit_desc']}s had a {E.sys['dv']['desc']} of less than "
            f"{fmt(t, d)}{u}?")
    return Question(stem=stem, choices=[str(x) for x in pick], answer=pick.index(cnt), category="IOD", style="calculate")


def q_supported(E, k, rng):
    if len(E.levels) < 3:
        return None
    i, j = rng.sample(range(len(E.levels)), 2)
    vi, vj = E.values[i], E.values[j]
    if vi == vj:
        return None
    dv = E.sys["dv"]
    d, u = dv["decimals"], unit_sfx(dv["unit"])
    claim_gt = rng.random() < 0.5
    stmt = (f"The {dv['desc']} was {'greater' if claim_gt else 'less'} for {E.fmt_level(E.levels[i])} than for "
            f"{E.fmt_level(E.levels[j])}")
    true = (vi > vj) == claim_gt
    a = f"{fmt(vi, d)}{u}"
    b = f"{fmt(vj, d)}{u}"
    opts = [f"Yes; the {dv['desc']} was {a} for {E.fmt_level(E.levels[i])} and {b} for {E.fmt_level(E.levels[j])}.",
            f"Yes; the {dv['desc']} was {b} for {E.fmt_level(E.levels[i])} and {a} for {E.fmt_level(E.levels[j])}.",
            f"No; the {dv['desc']} was {a} for {E.fmt_level(E.levels[i])} and {b} for {E.fmt_level(E.levels[j])}.",
            f"No; the {dv['desc']} was {b} for {E.fmt_level(E.levels[i])} and {a} for {E.fmt_level(E.levels[j])}."]
    correct = opts[0] if true else opts[2]
    yes, no = opts[:2], opts[2:]
    rng.shuffle(yes)
    rng.shuffle(no)
    opts = yes + no
    stem = f"Is the statement \u201c{stmt}\u201d supported by the results of Experiment {k}?"
    return Question(stem=stem, choices=opts, answer=opts.index(correct), category="EMI", style="claim")


def q_outside(system, rng):
    stem, correct, wrongs = rng.choice(system["outside"])
    stem = f"The experiments in the passage involved {system['subject']}. {stem}"
    return mk(stem, correct, wrongs, "IOD", "outside", rng)


def research(rng, n_exp, n_q, used: set) -> Passage:
    choices = [s for s in SY.SYSTEMS if s["key"] not in used and len(s["ivs"]) >= n_exp and s["key"] != "cooling"]
    system = rng.choice(choices)
    used.add(system["key"])
    iv_keys = list(system["ivs"])
    rng.shuffle(iv_keys)
    iv_keys = iv_keys[:n_exp]
    exps = [Experiment(system, k, i + 1, rng) for i, k in enumerate(iv_keys)]
    word = "Study" if system.get("organism") and rng.random() < 0.4 else "Experiment"
    blocks = [("text", system["intro"])]
    defaults = {k: v["default"] for k, v in system["ivs"].items()}
    n_fig = n_tab = 0
    for i, E in enumerate(exps):
        iv = system["ivs"][E.iv]
        others = [f"{v['desc']} of {exps[0].fmt_level(v['default']) if False else (str(v['default']) + unit_sfx(v['unit']) if not v.get('categorical') else v['default'])}"
                  for k, v in system["ivs"].items() if k != E.iv]
        lv_list = morph.join_list([E.fmt_level(x) for x in E.levels])
        as_fig = (not iv.get("categorical") and len(E.levels) >= 4 and rng.random() < 0.45)
        if as_fig:
            n_fig += 1
            where = f"Figure {n_fig}"
            fig = E.figure(n_fig, rng.choice(["line", "bar"]))
        else:
            n_tab += 1
            where = f"Table {n_tab}"
            fig = E.table(n_tab)
        if i == 0:
            first = (f"Each of {len(E.levels)} {system['unit_desc']}s received {system['sample']}."
                     if system["sample"][:1].isdigit() else f"{morph.cap(morph.number_word(len(E.levels)))} {system['unit_desc']}s were conducted.")
            txt = (f"{first} The {system['unit_desc']}s differed only in {iv['desc']}: {lv_list}. All other "
                   f"conditions were kept the same ({morph.join_list(others)}). {system['setup']} The results are "
                   f"shown in {where}.")
        else:
            txt = (f"The procedures of {word} 1 were repeated, except that the {system['ivs'][exps[0].iv]['desc']} was "
                   f"kept at {exps[0].fmt_level(defaults[exps[0].iv])} and the {iv['desc']} was varied: {lv_list}. "
                   f"The results are shown in {where}.")
        blocks.append(("heading", f"{word} {i + 1}"))
        blocks.append(("text", txt))
        blocks.append(("figure", fig))
    sin_gens = [lambda: q_constant(exps, rng), lambda: q_dependent(exps, rng), lambda: q_total(exps, rng),
                lambda: q_same(exps, rng), lambda: q_purpose(exps, rng)]
    gens = [lambda: q_trend(exps[0], 1, rng), lambda: q_interp(exps[0], 1, rng), lambda: q_constant(exps, rng),
            lambda: q_predict(exps, rng), lambda: q_claim(exps[-1], len(exps), rng), lambda: q_dependent(exps, rng),
            lambda: q_total(exps, rng), lambda: q_extreme(exps[-1], len(exps), rng), lambda: q_same(exps, rng),
            lambda: q_trend(exps[-1], len(exps), rng), lambda: q_interp(exps[-1], len(exps), rng),
            lambda: q_ratio(exps[0], 1, rng), lambda: q_purpose(exps, rng), lambda: q_outside(system, rng),
            lambda: q_average(exps[-1], len(exps), rng), lambda: q_count_below(exps[0], 1, rng),
            lambda: q_supported(exps[0], 1, rng), lambda: q_ratio(exps[-1], len(exps), rng)]
    qs = []
    styles = []
    sin_order = list(range(len(sin_gens)))
    rng.shuffle(sin_order)
    for gi in sin_order:
        if sum(1 for q in qs if q.category == "SIN") >= 2:
            break
        try:
            q = sin_gens[gi]()
        except (ValueError, IndexError, ZeroDivisionError, StopIteration):
            q = None
        if valid(q) and q.stem not in [x.stem for x in qs]:
            qs.append(q)
            styles.append(q.style + str(gi))
    order = list(range(len(gens)))
    rng.shuffle(order)
    for gi in order:
        if len(qs) >= n_q:
            break
        try:
            q = gens[gi]()
        except (ValueError, IndexError, ZeroDivisionError, StopIteration):
            q = None
        if valid(q) and q.stem not in [x.stem for x in qs] and styles.count(q.style) < (1 if q.style == "trend" else 2):
            qs.append(q)
            styles.append(q.style)
    rng.shuffle(qs)
    if word == "Study":
        for q in qs:
            q.stem = q.stem.replace("Experiment", "Study")
            q.choices = [c.replace("Experiment", "Study") for c in q.choices]
    return Passage(title="", blocks=blocks, questions=qs, kind="research_summaries", meta={"system": system["key"]})


# =============================================================================== data representation

def datarep_chart(rng, n_q, used: set) -> Passage:
    D = rng.choice([d for d in SY.DATASETS if d["key"] not in used])
    used.add(D["key"])
    names = list(D["series"])
    keep = rng.sample(names, min(len(names), rng.choice([2, 3])))
    keep = [n for n in names if n in keep]
    xs = D["x"]["levels"]
    series = [{"name": n, "points": list(zip(xs, D["series"][n]))} for n in keep]
    xl = f"{D['x']['label'].lower()} ({D['x']['unit']})"
    yl = f"{D['y']['label'].lower()} ({D['y']['unit']})"
    fig = Figure(kind="line", title="Figure 1", x_label=xl, y_label=yl, series=series)
    blocks = [("text", D["intro"]), ("figure", fig)]
    qs = []
    yd, xu, yu = D["y"]["decimals"], D["x"]["unit"], D["y"]["unit"]
    sname = lambda n: n
    # read value
    s = rng.choice(series)
    xi = rng.randrange(1, len(xs) - 1)
    y = s["points"][xi][1]
    lo = [p[1] for p in s["points"]]
    qs.append(mk(f"According to Figure 1, when the {D['x']['label'].lower()} was {xs[xi]} {xu}, the "
                 f"{D['y']['label'].lower()} for {sname(s['name'])} was closest to which of the following values?",
                 f"{fmt(y, yd)} {yu}", [f"{fmt(v, yd)} {yu}" for v in rng.sample([v for v in lo if v != y], min(3, len(lo) - 1))],
                 "IOD", "read_data", rng, order="numeric"))
    # trend
    s2 = rng.choice(series)
    t = trend_word([p[1] for p in s2["points"]])
    if t in TRENDS:
        q = mk(f"Which of the following statements best describes the trend shown in Figure 1 for {sname(s2['name'])}? "
               f"As the {D['x']['label'].lower()} increased from {xs[0]} {xu} to {xs[-1]} {xu}, the "
               f"{D['y']['label'].lower()}:",
               t, [x for x in TRENDS if x != t][:3], "IOD", "trend", rng)
        qs.append(q)
    # which series greatest at x
    xj = rng.randrange(len(xs))
    vals = {se["name"]: se["points"][xj][1] for se in series}
    if len(series) >= 3 and len(set(vals.values())) == len(vals):
        best = max(vals, key=vals.get)
        opts = [se["name"] for se in series] + (["They were all equal"] if len(series) == 3 else [])
        qs.append(Question(stem=(f"According to Figure 1, when the {D['x']['label'].lower()} was {xs[xj]} {xu}, which "
                                 f"of the following had the greatest {D['y']['label'].lower()}?"),
                           choices=opts[:4], answer=opts.index(best), category="IOD", style="read_data"))
    # crossing
    for a in range(len(series)):
        for b in range(a + 1, len(series)):
            da = [p[1] - q[1] for p, q in zip(series[a]["points"], series[b]["points"])]
            for i in range(len(da) - 1):
                if da[i] * da[i + 1] < 0:
                    ranges = [f"Between {xs[k]} {xu} and {xs[k + 1]} {xu}" for k in range(len(xs) - 1)]
                    correct = ranges[i]
                    pick = [r for r in ranges if r != correct]
                    rng.shuffle(pick)
                    opts = sorted([correct] + pick[:3], key=ranges.index)
                    qs.append(Question(stem=(f"Based on Figure 1, at which of the following values of "
                                             f"{D['x']['label'].lower()} would {series[a]['name']} and "
                                             f"{series[b]['name']} have the same {D['y']['label'].lower()}?"),
                                       choices=[o + "." for o in opts], answer=opts.index(correct),
                                       category="IOD", style="interpolate"))
                    break
    # extrapolate beyond last x
    s3 = rng.choice(series)
    ys = [p[1] for p in s3["points"]]
    last, prev = ys[-1], ys[-2]
    step = xs[-1] - xs[-2]
    nx = xs[-1] + step
    if last != prev:
        up = last > prev
        opts = [f"Less than {fmt(min(ys), yd)} {yu}", f"Between {fmt(min(ys), yd)} {yu} and {fmt(last, yd)} {yu}",
                f"Between {fmt(last, yd)} {yu} and {fmt(last + abs(last - prev) * 3, yd)} {yu}",
                f"Greater than {fmt(last + abs(last - prev) * 3, yd)} {yu}"]
        if not up and min(ys) == last:
            opts = [f"Less than {fmt(last, yd)} {yu}", f"Between {fmt(last, yd)} {yu} and {fmt(prev, yd)} {yu}",
                    f"Between {fmt(prev, yd)} {yu} and {fmt(ys[0], yd)} {yu}", f"Greater than {fmt(ys[0], yd)} {yu}"]
            correct = opts[0]
        else:
            correct = opts[2] if up else opts[1]
        qs.append(Question(stem=(f"If the trend shown in Figure 1 continued, at {nx} {xu} the {D['y']['label'].lower()} for "
                                 f"{s3['name']} would most likely be:"), choices=[o + "." for o in opts],
                           answer=opts.index(correct), category="EMI", style="interpolate"))
    o = D["outside"]
    qs.append(mk(f"Figure 1 presents data on {D['title'].lower()}. {o[0]}", o[1], o[2], "EMI", "outside", rng))
    qs = [q for q in qs if valid(q)][:n_q]
    return Passage(title="", blocks=blocks, questions=qs, kind="data_representation", meta={"dataset": D["key"]})


def datarep_tables(rng, n_q, used: set) -> Passage:
    """Tables plus a bar figure built from one system (no procedure described)."""
    choices = [s for s in SY.SYSTEMS if s["key"] not in used and any(v.get("categorical") for v in s["ivs"].values())]
    system = rng.choice(choices)
    used.add(system["key"])
    cat = next(k for k, v in system["ivs"].items() if v.get("categorical"))
    nums = [k for k, v in system["ivs"].items() if not v.get("categorical")]
    exps = [Experiment(system, k, i + 1, rng) for i, k in enumerate(nums[:2])]
    bar = Experiment(system, cat, 3, rng)
    iv = system["ivs"][cat]
    dv = system["dv"]
    fig = Figure(kind="bar", title="Figure 1", x_label=iv["desc"],
                 y_label=f"{dv['label'].lower()} ({dv['unit']})",
                 series=[{"name": dv["label"], "points": [(str(l).capitalize(), v) for l, v in zip(bar.levels, bar.values)]}])
    blocks = [("text", system["intro"] + " " + system["setup"])]
    for i, E in enumerate(exps):
        others = morph.join_list([f"{v['desc']} {v['default']}{unit_sfx(v['unit'])}" if not v.get("categorical") else f"{v['desc']} {v['default']}"
                                  for k, v in system["ivs"].items() if k != E.iv])
        blocks.append(("text", f"Table {i + 1} shows the {dv['desc']} for different values of {system['ivs'][E.iv]['desc']} ({others})."))
        blocks.append(("figure", E.table(i + 1)))
    blocks.append(("text", f"Figure 1 shows the {dv['desc']} under different conditions of {iv['desc']}."))
    blocks.append(("figure", fig))
    qs = []
    for gen in (lambda: q_extreme(exps[0], 1, rng), lambda: q_ratio(exps[0], 1, rng),
                lambda: q_interp(exps[1], 2, rng) if len(exps) > 1 else None,
                lambda: q_trend(exps[1], 2, rng) if len(exps) > 1 else None,
                lambda: q_bar(bar, rng), lambda: q_outside(system, rng)):
        q = gen()
        if valid(q):
            q.stem = q.stem.replace("Experiment 1", "Table 1").replace("Experiment 2", "Table 2").replace(
                "the results of Table", "Table").replace("Based on Table", "Based on Table")
            q.category = "IOD" if q.style != "outside" else "EMI"
            qs.append(q)
    return Passage(title="", blocks=blocks, questions=qs[:n_q], kind="data_representation", meta={"system": system["key"]})


def q_bar(E, rng):
    pts = list(zip(E.levels, E.values))
    hi = max(pts, key=lambda t: t[1])
    lo = min(pts, key=lambda t: t[1])
    stem = (f"Based on Figure 1, of the conditions shown, the {E.sys['dv']['desc']} was greatest when the "
            f"{E.sys['ivs'][E.iv]['desc']} was which of the following?")
    opts = [str(l).capitalize() for l, _ in pts][:4]
    if str(hi[0]).capitalize() not in opts:
        return None
    if len(opts) < 4:
        opts.append(f"The {E.sys['dv']['desc']} was the same for all of them")
    return Question(stem=stem, choices=opts, answer=opts.index(str(hi[0]).capitalize()), category="IOD", style="read_data")


# =============================================================================== conflicting viewpoints

def viewpoints(rng, n_q) -> Passage:
    V = rng.choice(SY.VIEWPOINTS)
    who = V["who"]
    names = [f"{who} {i + 1}" for i in range(len(V["views"]))]
    blocks = [("text", V["intro"])]
    for nm, (txt, _) in zip(names, V["views"]):
        blocks.append(("heading", nm))
        blocks.append(("text", txt))
    M = [c for _, c in V["views"]]
    qs = []
    claims = list(V["claims"])
    rng.shuffle(claims)
    n = len(names)

    def setname(idx):
        if not idx:
            return f"None of the {who.lower()}s"
        if len(idx) == n:
            return f"All of the {who.lower()}s" if n > 2 else f"Both {names[0]} and {names[1]}"
        if len(idx) == 1:
            return f"{names[idx[0]]} only"
        return " and ".join([", ".join(f"{who}s {i + 1}" if k == 0 else str(i + 1) for k, i in enumerate(idx[:-1]))
                             .replace(f"{who}s ", f"{who}s ", 1), str(idx[-1] + 1)]) + " only"

    import itertools
    subsets = [list(c) for r in range(0, n + 1) for c in itertools.combinations(range(n), r)]
    # agreement questions
    for c in claims[:2]:
        idx = [i for i in range(n) if M[i].get(c)]
        if not idx or len(idx) == n:
            continue
        correct = setname(idx)
        wrongs = [setname(s) for s in subsets if s != idx and s]
        rng.shuffle(wrongs)
        qs.append(mk(f"Based on the passage, which of the {who.lower()}s explicitly state(s) or clearly imply that "
                     f"{V['claims'][c]}?", correct, wrongs, "EMI", "viewpoint", rng))
    # unique explainer
    for c in claims:
        idx = [i for i in range(n) if M[i].get(c)]
        if len(idx) == 1:
            opts = names[:4] if n >= 4 else names + [f"None of the {who.lower()}s"]
            qs.append(Question(stem=(f"Suppose it were shown that {V['claims'][c]}. This finding would be most "
                                     f"consistent with the explanation given by which {who.lower()}?"),
                               choices=opts, answer=idx[0], category="EMI", style="viewpoint"))
            break
    # evidence consistency
    for ev, c, val in V["evidence"]:
        if c not in V["claims"]:
            # spin-based evidence: weakens the view that relies on rapid spinning (last view in moon)
            target = n - 1
            opts = names[:4] if n >= 4 else names + [f"None of the {who.lower()}s"]
            qs.append(Question(stem=f"Suppose {ev}. This finding would most directly weaken the explanation of which {who.lower()}?",
                               choices=opts, answer=target, category="EMI", style="viewpoint"))
            continue
        bad = [i for i in range(n) if M[i].get(c) is not None and M[i].get(c) != val]
        if len(bad) == 1:
            opts = names[:4] if n >= 4 else names + [f"None of the {who.lower()}s"]
            qs.append(Question(stem=f"The finding that {ev} is LEAST consistent with the explanation(s) of which {who.lower()}?",
                               choices=opts, answer=bad[0], category="EMI", style="viewpoint"))
    # difference question
    for a_, b_ in itertools.permutations(range(n), 2):
        diff = [c for c in claims if bool(M[a_].get(c)) and not M[b_].get(c)]
        if diff:
            c = diff[0]
            correct = f"{names[a_]} states that {V['claims'][c]}, whereas {names[b_]} does not."
            wrongs = [f"{names[b_]} states that {V['claims'][c]}, whereas {names[a_]} does not.",
                      f"both {who.lower()}s state that {V['claims'][c]}.",
                      f"neither {who.lower()} states that {V['claims'][c]}."]
            qs.append(mk(f"{names[a_]}'s explanation differs from {names[b_]}'s explanation in that:", correct,
                         wrongs, "EMI", "viewpoint", rng))
            break
    o = V["outside"]
    qs.append(mk(f"The {who.lower()}s' explanations concern {V['title'].lower()}. {o[0]}", o[1], o[2], "IOD", "outside", rng))
    qs = [q for q in qs if valid(q)]
    seen, uniq = set(), []
    for q in qs:
        if q.stem not in seen:
            uniq.append(q)
            seen.add(q.stem)
    return Passage(title="", blocks=blocks, questions=uniq[:n_q], kind="conflicting_viewpoints", meta={"topic": V["key"]})


# =============================================================================== section

def build_section(rng) -> Section:
    used: set = set()
    plan = [("tables", 5), ("cv", 6), ("research2", 6), ("research2", 6), ("chart", 5), ("research3", 6), ("research2", 6)]
    passages = []
    for kind, n in plan:
        for _ in range(30):
            if kind == "tables":
                p = datarep_tables(rng, n, used)
            elif kind == "cv":
                p = viewpoints(rng, n)
            elif kind == "chart":
                p = datarep_chart(rng, n, used)
            else:
                p = research(rng, 3 if kind == "research3" else 2, n, used)
            if len(p.questions) == n:
                break
            used.discard(p.meta.get("system")) if p.meta.get("system") else None
            used.discard(p.meta.get("dataset")) if p.meta.get("dataset") else None
        else:
            raise RuntimeError(f"could not build science passage {kind}")
        passages.append(p)
    n = 1
    for k, p in enumerate(passages):
        p.title = f"Passage {'I II III IV V VI VII'.split()[k]}"
        for q in p.questions:
            q.number = n
            q.scored = not (29 <= n <= 34)
            n += 1
    return Section(name="science", title="Science", minutes=40, directions=DIRECTIONS, passages=passages)
