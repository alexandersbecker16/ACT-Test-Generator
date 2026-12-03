"""Parameterized mathematics item generators.

Every generator draws fresh numbers, computes the answer, and builds
distractors from the specific mistakes students make on that kind of problem
(sign errors, inverted ratios, forgetting a step, ...).  Generators are
grouped by the slot they fill so the test keeps the reference form's
difficulty ramp and reporting-category mix."""
from __future__ import annotations

import math
from fractions import Fraction as Fr
from itertools import permutations

from ..lang import morph
from ..lang.lexicon import FIRST_NAMES_F, FIRST_NAMES_M

SQ = "√"
PI = "π"
TIMES = "×"
MINUS = "−"


# --------------------------------------------------------------------------- formatting

def num(x) -> str:
    if isinstance(x, Fr):
        if x.denominator == 1:
            return num(x.numerator)
        s = f"{abs(x.numerator)}/{x.denominator}"
        return (MINUS if x < 0 else "") + s
    if isinstance(x, float):
        if abs(x - round(x)) < 1e-9:
            x = int(round(x))
        else:
            s = f"{x:,.2f}".rstrip("0").rstrip(".")
            return s.replace("-", MINUS)
    s = f"{x:,}" if abs(x) >= 10000 else str(x)
    return s.replace("-", MINUS)


def money(x) -> str:
    return f"${x:,.2f}"


def poly(terms: list[tuple[int, str]]) -> str:
    """terms: (coef, monomial) e.g. (3, 'x^2'), (-4, 'x'), (5, '')."""
    out = ""
    for c, m in terms:
        if c == 0:
            continue
        sign = MINUS if c < 0 else "+"
        a = abs(c)
        body = (str(a) if (a != 1 or not m) else "") + m
        out += (("" if sign == "+" else MINUS) if not out else f" {sign} ") + body
    return out or "0"


def name(rng) -> str:
    return rng.choice(FIRST_NAMES_F + FIRST_NAMES_M)


def simplify_root(n: int) -> tuple[int, int]:
    c, r = 1, n
    k = 2
    while k * k <= r:
        while r % (k * k) == 0:
            c *= k
            r //= k * k
        k += 1
    return c, r


def root_str(c: int, r: int) -> str:
    if r == 1:
        return str(c)
    return (str(c) if c != 1 else "") + f"{SQ}{r}"


# --------------------------------------------------------------------------- choice helpers

def numeric(stem, correct, wrongs, rng, fmt=num, spread=None, **kw):
    """Build a numeric item: distinct values, sorted ascending as on the ACT.

    The correct answer's rank is chosen at random, so keys are not biased toward
    the middle choices; error-based distractors are preferred over filler values."""
    wrongs = [w for w in dict.fromkeys(wrongs) if w != correct and fmt(w) != fmt(correct)]
    step0 = spread or max(1, abs(correct) // 10 if isinstance(correct, int) else 1)
    target = rng.randrange(4)
    below = [w for w in wrongs if float(w) < float(correct)]
    above = [w for w in wrongs if float(w) > float(correct)]
    k = 1
    while len(below) < target and k < 12:
        cand = correct - k * step0
        if (cand > 0 or correct <= 0) and cand not in below:
            below.append(cand)
        k += 1
    k = 1
    while len(above) < 3 - target and k < 12:
        cand = correct + k * step0
        if cand not in above:
            above.append(cand)
        k += 1
    if len(below) >= target and len(above) >= 3 - target:
        below = sorted(below, key=float)[-target:] if target else []
        above = sorted(above, key=float)[:3 - target]
        vals = sorted(below + [correct] + above, key=float)
        shown = [fmt(v) for v in vals]
        if len(set(shown)) == 4:
            return dict(stem=stem, choices=shown, answer=vals.index(correct), **kw)
    vals = [correct]
    for w in wrongs:
        if w not in vals and (not isinstance(w, (int, float, Fr)) or w > -10**12):
            vals.append(w)
        if len(vals) == 4:
            break
    step = spread or max(1, abs(correct) // 10 if isinstance(correct, int) else 1)
    k = 1
    while len(vals) < 4:
        for cand in (correct + k * step, correct - k * step):
            if cand not in vals and len(vals) < 4 and (cand > 0 or correct <= 0):
                vals.append(cand)
        k += 1
    vals = sorted(vals[:4], key=float)
    choices = [fmt(v) for v in vals]
    return dict(stem=stem, choices=choices, answer=vals.index(correct), **kw)


def textual(stem, correct, wrongs, rng, keep_order=False, **kw):
    opts = [correct] + [w for w in dict.fromkeys(wrongs) if w != correct][:3]
    assert len(opts) == 4, (stem, opts)
    if not keep_order:
        rng.shuffle(opts)
    return dict(stem=stem, choices=opts, answer=opts.index(correct), **kw)


# =========================================================================== generators
# Each returns a dict with stem, choices, answer and optional table/figure.

def mean_missing_value(rng):
    while True:
        scores = [rng.choice(range(55, 101, 5)) for _ in range(4)]
        mean = rng.randint(70, 88)
        x = 5 * mean - sum(scores)
        if 50 <= x <= 100 and x not in scores:
            break
    who = name(rng)
    stem = (f"{who} took 4 tests and scored {', '.join(map(str, scores[:3]))}, and {scores[3]}. {who} then took "
            f"a 5th test and scored x. The mean of all 5 test scores is {mean}. What is the value of x?")
    return numeric(stem, x, [round(sum(scores) / 4, 1), mean, round((sum(scores) + mean) / 5, 1)], rng)


def venn_count(rng):
    animals = rng.choice([("sheep", "cows", "pigs"), ("apples", "pears", "plums"), ("soccer", "tennis", "swimming")])
    kind = {"sheep": "farms raising", "apples": "orchards growing", "soccer": "students playing"}[animals[0]]
    r = {k: rng.randint(1, 14) for k in ("a", "b", "c", "ab", "ac", "bc", "abc")}
    total = sum(r.values())
    noun = {"farms raising": "farms", "orchards growing": "orchards", "students playing": "students"}[kind]
    table = [["Region of the Venn diagram", f"Number of {noun}"],
             [f"{animals[0]} only", r["a"]], [f"{animals[1]} only", r["b"]], [f"{animals[2]} only", r["c"]],
             [f"{animals[0]} and {animals[1]} only", r["ab"]], [f"{animals[0]} and {animals[2]} only", r["ac"]],
             [f"{animals[1]} and {animals[2]} only", r["bc"]], ["all three", r["abc"]]]
    stem = (f"A Venn diagram shows {total} {kind} {animals[0]}, {animals[1]}, and {animals[2]}. The number in each "
            f"region of the diagram is listed in the table below. How many of the {total} {noun} do NOT include "
            f"{animals[1]}?")
    correct = r["a"] + r["c"] + r["ac"]
    wrongs = [r["a"] + r["c"], total - r["b"], r["a"] + r["c"] + r["ac"] + r["abc"]]
    return numeric(stem, correct, wrongs, rng, table=table)


def probability_interpretation(rng):
    colors = rng.sample(["red", "blue", "green", "yellow", "orange", "purple"], 4)
    n = rng.choice([400, 500, 600, 800])
    e = n // 4
    lo, hi = colors[0], colors[1]
    low = e - rng.randint(e // 4, e // 3)
    high = e + rng.randint(e // 4, e // 3)
    m1 = e + rng.randint(-5, 5)
    m2 = n - low - high - m1
    counts = {lo: low, hi: high, colors[2]: m1, colors[3]: m2}
    table = [["Section", "Number of times landed"]] + [[c.capitalize(), counts[c]] for c in colors]
    who = name(rng)
    stem = (f"{who} designs a spinner with exactly 4 sections: {', '.join(colors[:3])}, and {colors[3]}. The spinner "
            f"is supposed to have a 25% chance of landing on each section. {who} spins it {n} times, with the "
            f"results shown in the table. Based on these results, which of the following changes would be the best fix?")
    correct = f"Increase the area of the {lo} section by decreasing the area of the {hi} section."
    wrongs = [f"Decrease the area of the {lo} section by increasing the area of the {hi} section.",
              f"Increase the area of the {lo} section by decreasing the area of any of the other three sections.",
              f"Decrease the area of the {hi} section; it does not matter which section's area is increased."]
    return textual(stem, correct, wrongs, rng, table=table)


def isosceles_angle(rng):
    v = round(rng.randint(100, 750) * 0.2, 1)   # even tenths keep (180 - v) / 2 exact
    base = round((180 - v) / 2, 1)
    stem = (f"In △ABC, ∠A and ∠C are congruent, and the measure of ∠B is {v}°. "
            f"What is the measure of ∠A?")
    return numeric(stem, base, [round(v / 2, 1), v, round(180 - v, 1)], rng, fmt=lambda x: f"{x}°")


def factor_quadratic(rng):
    while True:
        r1, r2 = rng.randint(-9, 9), rng.randint(-9, 9)
        if r1 and r2 and r1 != -r2 and r1 != r2 and abs(r1 * r2) > 4:
            break
    b, c = -(r1 + r2), r1 * r2
    expr = poly([(1, "x^2"), (b, "x"), (c, "")])
    f = lambda p, q: f"(x {'+' if -p > 0 else MINUS} {abs(p)})(x {'+' if -q > 0 else MINUS} {abs(q)})"
    correct = f(r1, r2)
    wrongs = [f(-r1, -r2), f(r1, -r2), f(c if abs(c) < 40 else r1 * 2, 1 if c > 0 else -1)]
    wrongs = [w for w in wrongs if w != correct and w != f(r2, r1)]
    while len(wrongs) < 3:
        wrongs.append(f(r1 + 1, r2 - 1))
    return textual(f"For all real values of x, which of the following expressions is equivalent to {expr}?", correct, wrongs, rng)


def matrix_scalar(rng):
    k = rng.randint(2, 6)
    m = [[rng.randint(-6, 6) for _ in range(2)] for _ in range(2)]
    fm = lambda mm: "[" + "; ".join(" ".join(num(v) for v in row) for row in mm) + "]"
    correct = fm([[k * v for v in row] for row in m])
    wrongs = [fm([[k + v for v in row] for row in m]), fm([[k * v for v in m[0]], m[1]]),
              fm([[-k * v if i == 0 else k * v for i, v in enumerate(row)] for row in m])]
    return textual(f"Matrix M is the 2 {TIMES} 2 matrix {fm(m)}, written row by row. Which of the following matrices is equal to {k}M?", correct, wrongs, rng)


def common_divisor_groups(rng):
    while True:
        g = rng.choice([6, 8, 9, 10, 12, 14, 15])
        a, b = g * rng.randint(2, 5), g * rng.randint(3, 8)
        if a != b and math.gcd(a, b) == g:
            break
    who = name(rng)
    stem = (f"{who} bought {a} tickets and {b} snack vouchers and gave all of them to the members of a club. "
            f"Each member received the same number of tickets and the same number of snack vouchers. Which of the "
            f"following could be the number of members in the club?")
    divs = [d for d in range(2, g + 1) if g % d == 0]
    correct = rng.choice(divs)
    wrongs = [d for d in range(2, b + 1) if (a % d == 0) != (b % d == 0)]
    rng.shuffle(wrongs)
    wrongs = wrongs[:2] + [a + b if (a + b) % g else a * 2]
    return numeric(stem, correct, wrongs, rng)


def radical_simplify(rng):
    while True:
        k = rng.choice([15, 20, 24, 27, 30, 35, 40])
        d = rng.choice([45, 60, 72, 90, 96, 108, 120, 150])
        c, r = simplify_root(k * d)
        if c > 1 and r > 1 and r < 60:
            break
    stem = (f"The initial speed, in miles per hour, of a car that skids to a stop can be estimated by multiplying the "
            f"length of the skid, in feet, by {k} and then taking the square root of the product. According to this "
            f"method, what is the estimated speed of a car that makes a {d}-foot skid?")
    correct = root_str(c, r)
    cs, rs = simplify_root(k + d)
    wrongs = [root_str(cs, rs) if rs > 1 else f"{SQ}{k + d}", root_str(k, simplify_root(d)[1] * simplify_root(d)[0] ** 2),
              root_str(c * 2, r) if (c * 2) ** 2 * r != k * d else root_str(c + 1, r)]
    return textual(stem, correct, wrongs, rng)


def literal_equation(rng):
    a, b, c = rng.randint(2, 9), rng.randint(2, 9), rng.randint(1, 9)
    while a == b:
        b = rng.randint(2, 9)
    stem = f"The variables x and y are related by the equation {a}y = {b}x {MINUS} {c}. Which of the following expresses x in terms of y?"
    correct = f"({a}y + {c})/{b}"
    wrongs = [f"({a}y {MINUS} {c})/{b}", f"({a}/{b})y {MINUS} {c}", f"({b}y + {c})/{a}"]
    return textual(stem, correct, wrongs, rng)


def unit_rate_conversion(rng):
    v = rng.choice([15, 30, 45, 60, 75])
    vehicle = rng.choice(["boat", "train", "cyclist", "car"])
    correct = v * 22 // 15
    stem = (f"A {vehicle} is traveling at a speed of {v} miles per hour. What is the {vehicle}'s speed in feet per "
            f"second? (Note: 1 mile = 5,280 feet)")
    wrongs = [v, round(v * 3600 / 5280), v * 5280 // 60 // 60 + v // 15 * 0 + (correct // 2)]
    return numeric(stem, correct, wrongs, rng)


def evaluate_quadratic_model(rng):
    v, h0, t = rng.choice([20, 25, 30, 35]), rng.choice([10, 20, 30, 45, 55]), rng.choice([2, 3])
    h = round(-4.9 * t * t + v * t + h0, 1)
    stem = (f"An object is launched upward at {v} meters per second from a platform {h0} meters tall. Its height, "
            f"h(t) meters, t seconds after launch is modeled by h(t) = {MINUS}4.9t^2 + {v}t + {h0}. What is the "
            f"height, in meters, of the object {t} seconds after launch?")
    wrongs = [round(4.9 * t * t + v * t + h0, 1), round(-4.9 * t + v * t + h0, 1), round(-4.9 * t * t + v * t, 1)]
    return numeric(stem, h, wrongs, rng)


def probability_primes(rng):
    n = rng.choice([20, 25, 30, 40, 50])
    kind = rng.choice(["prime", "mult", "square"])
    if kind == "prime":
        good = [k for k in range(2, n + 1) if all(k % d for d in range(2, int(k ** .5) + 1))]
        what = "a prime number"
    elif kind == "mult":
        m = rng.choice([4, 6, 7, 8])
        good = list(range(m, n + 1, m))
        what = f"a multiple of {m}"
    else:
        good = [k * k for k in range(1, int(n ** .5) + 1)]
        what = "a perfect square"
    p = Fr(len(good), n)
    stem = (f"The whole numbers 1 through {n} are each written on a separate card, and the cards are placed in a bag. "
            f"One card will be drawn at random. What is the probability that the number on the card is {what}?")
    wrongs = [Fr(1, n), Fr(len(good) + 1, n), Fr(1, len(good)) if len(good) > 1 else Fr(2, n), Fr(len(good), n - len(good))]
    return numeric(stem, p, wrongs, rng)


TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41), (12, 35, 37)]


def trig_ratio(rng):
    a, b, c = rng.choice(TRIPLES)
    if rng.random() < 0.5:
        a, b = b, a
    stem = (f"For an angle with measure θ in a right triangle, sin θ = {a}/{c} and tan θ = {a}/{b}. "
            f"What is the value of cos θ?")
    correct = Fr(b, c)
    return textual(stem, f"{b}/{c}", [f"{c}/{b}", f"{a}/{b}" if a != b else "1", f"{b}/{a}"], rng)


def system_special_case(rng):
    a, c1 = rng.randint(2, 6), rng.randint(1, 9)
    k = rng.choice([2, 3])
    if rng.random() < 0.6:
        c2 = k * c1 + rng.randint(1, 5)
        stem = (f"Which of the following values, if any, is the y-value of the solution to the system of equations "
                f"below?\n\n{a}x {MINUS} y = {c1}\n\n{MINUS}{k * a}x + {k}y = {c2}")
        correct = "There is no such value for y."
        wrongs = [num(c1), num(c2 - c1), num(c2)]
    else:
        x, y = rng.randint(1, 6), rng.randint(-5, 8)
        c1 = a * x - y
        b2 = rng.randint(1, 4)
        c2 = x + b2 * y
        stem = (f"Which of the following values, if any, is the y-value of the solution to the system of equations "
                f"below?\n\n{a}x {MINUS} y = {num(c1)}\n\nx + {b2}y = {num(c2)}")
        correct = num(y)
        wrongs = [num(x), num(-y) if y else "1", "There is no such value for y."]
    return textual(stem, correct, wrongs, rng, keep_order=False)


def binomial_cube(rng):
    a = rng.randint(2, 7)
    s = rng.choice([1, -1])
    sa = s * a
    correct = poly([(1, "y^3"), (3 * sa, "y^2"), (3 * a * a, "y"), (sa ** 3, "")])
    wrongs = [poly([(1, "y^3"), (sa ** 3, "")]), poly([(1, "y^3"), (3 * sa, "y"), (sa ** 3, "")]),
              poly([(1, "y^3"), (2 * sa, "y"), (a * a, "")])]
    stem = f"Which of the following expressions is equivalent to (y {'+' if s > 0 else MINUS} {a})^3?"
    return textual(stem, correct, wrongs, rng)


def ratio_partition(rng):
    r = rng.choice([(5, 3, 2), (4, 3, 1), (6, 3, 1), (7, 2, 1), (3, 2, 1), (5, 4, 1)])
    unit = rng.randint(6, 30)
    total = unit * sum(r)
    want = rng.choice(["smallest", "largest"])
    correct = unit * (min(r) if want == "smallest" else max(r))
    stem = (f"The sum of 3 positive integers is {total}, and the ratio of the integers is {r[0]}:{r[1]}:{r[2]}. "
            f"What is the value of the {want} of the integers?")
    wrongs = [unit * r[1], total // len(r), unit * (max(r) if want == "smallest" else min(r)), unit]
    return numeric(stem, correct, wrongs, rng)


def polynomial_subtract(rng):
    a1, b1, c1, a2, b2, c2 = (rng.randint(-6, 6) or 1 for _ in range(6))
    P = [(a1, "x^2"), (b1, "xy"), (c1, "y^2")]
    Q = [(a2, "x^2"), (b2, "xy"), (c2, "y^2")]
    diff = [(a1 - a2, "x^2"), (b1 - b2, "xy"), (c1 - c2, "y^2")]
    wrong1 = [(a1 + a2, "x^2"), (b1 + b2, "xy"), (c1 + c2, "y^2")]
    wrong2 = [(a1 - a2, "x^2"), (b1 + b2, "xy"), (c1 - c2, "y^2")]
    wrong3 = [(a1 + a2, "x^2"), (b1 - b2, "xy"), (c1 + c2, "y^2")]
    stem = f"Which of the following expressions is equivalent to ({poly(P)}) {MINUS} ({poly(Q)})?"
    return textual(stem, poly(diff), [poly(wrong1), poly(wrong2), poly(wrong3)], rng)


def complex_roots(rng):
    a, b = rng.randint(2, 9), rng.randint(2, 9)
    while a == b:
        b = rng.randint(2, 9)
    stem = f"Given i = {SQ}({MINUS}1), what is {SQ}{a * a} + {SQ}({MINUS}{b * b})?"
    correct = f"{a} + {b}i"
    return textual(stem, correct, [f"{a + b}i", f"{a} {MINUS} {b}i", f"i{SQ}{a * a + b * b}" if rng.random() < .5 else num(a - b)], rng)


def arithmetic_nth_term(rng):
    t1, d, n = rng.randint(2, 12), rng.randint(3, 14), rng.randint(20, 40)
    terms = [t1 + k * d for k in range(5)]
    stem = (f"The first 5 terms of an arithmetic sequence are {', '.join(map(str, terms[:4]))}, and {terms[4]}. "
            f"Let t_n represent the nth term of the sequence. What is the value of t_{n}?")
    correct = t1 + (n - 1) * d
    return numeric(stem, correct, [t1 + n * d, n * d, t1 + (n - 2) * d], rng)


def similar_shadows(rng):
    post_h = rng.choice([3.0, 4.0, 5.0, 6.0])
    post_s = rng.choice([1.5, 2.0, 2.4, 2.5, 3.2])
    tall_s = round(post_s * rng.choice([2.5, 3, 3.5, 3.75, 4, 5]), 1)
    tall_h = round(post_h * tall_s / post_s, 1)
    obj = rng.choice(["flagpole", "tree", "light pole"])
    stem = (f"At a certain time of day, a {obj} casts a {tall_s}-foot-long shadow and a nearby {post_h}-foot-tall fence "
            f"post casts a {post_s}-foot-long shadow. Both are vertical and on level ground. What is the height, in "
            f"feet, of the {obj}?")
    wrongs = [round(post_s * tall_s / post_h, 1), round(tall_s + post_h - post_s, 1), round(tall_s * post_h / 2, 1)]
    return numeric(stem, tall_h, wrongs, rng, fmt=lambda x: f"{x:.1f}")


SHARED_LEG = {12: [(5, 13), (9, 15), (16, 20), (35, 37)], 24: [(7, 25), (10, 26), (18, 30), (32, 40)],
              15: [(8, 17), (20, 25), (36, 39)], 20: [(15, 25), (21, 29), (48, 52)], 16: [(12, 20), (30, 34), (63, 65)]}


def rectangle_pythagorean(rng):
    L = rng.choice(list(SHARED_LEG))
    (de, ce), (ae, be) = rng.sample(SHARED_LEG[L], 2)
    stem = (f"In rectangle ABCD, point E lies on side AD, and segments BE and CE divide the rectangle into 3 triangles. "
            f"Given DE = {de} centimeters, BE = {be} centimeters, and CE = {ce} centimeters, what is the length, in "
            f"centimeters, of BC?")
    correct = de + ae
    return numeric(stem, correct, [v for v in (ae, L, be - de, ce + de, ce) if v > 0 and v != correct], rng)


def ratio_unit_conversion(rng):
    p, q = rng.choice([(3, 32), (5, 32), (3, 16), (1, 8), (3, 40), (5, 48)])
    gal = rng.choice([2, 3, 4, 5])
    cups = gal * 16
    correct = Fr(cups * p, q)
    stem = (f"In a certain cleaning solution, the ratio of concentrate to water is {p}:{q}. How many cups of concentrate "
            f"should be added to {gal} gallons of water to make the solution in this ratio? "
            f"(Note: 4 cups = 1 quart; 4 quarts = 1 gallon)")
    wrongs = [Fr(gal * p, q), Fr(gal * 4 * p, q), correct * 4]
    fmt = lambda x: num(x) if x.denominator == 1 else (f"{x.numerator // x.denominator} {x.numerator % x.denominator}/{x.denominator}" if x > 1 else num(x))
    return numeric(stem, correct, wrongs, rng, fmt=fmt)


def sci(x: float) -> str:
    e = int(math.floor(math.log10(abs(x))))
    m = round(x / 10 ** e)
    if m == 10:
        m, e = 1, e + 1
    return f"{m} {TIMES} 10^{e}"


def exponential_estimate(rng):
    a, b, c, t = rng.randint(2, 9), rng.choice([2, 3]), rng.randint(1, 9), rng.choice([3, 4, 5])
    val = a * math.exp(b * t) + c
    stem = (f"A quantity is modeled by the function f(t) = {a}e^({b}t) + {c}, where t is measured in hours. Which of "
            f"the following numbers is closest to the value of f({t})?")
    correct = sci(val)
    wrongs = [sci(a * math.e * b * t + c), sci((a * math.e) ** (b * t)), sci(a * math.exp(t) + c)]
    wrongs = [w for w in wrongs if w != correct]
    while len(wrongs) < 3:
        wrongs.append(sci(val * 1000 * (len(wrongs) + 1)))
    opts = [correct] + wrongs[:3]
    keyf = lambda s: float(s.split()[0]) * 10 ** int(s.split("^")[1])
    opts = sorted(dict.fromkeys(opts), key=keyf)
    while len(opts) < 4:
        opts.append(sci(val / 1000))
        opts = sorted(dict.fromkeys(opts), key=keyf)
    return dict(stem=stem, choices=opts, answer=opts.index(correct))


def degrees_to_radians(rng):
    d = rng.choice([20, 36, 40, 72, 80, 100, 135, 150, 160, 225, 240, 300])
    r = Fr(d, 180)
    fmt = lambda f: (f"{f.numerator}{PI}/{f.denominator}" if f.denominator != 1 else f"{f.numerator}{PI}").replace("1" + PI, PI) if f.numerator == 1 else (f"{f.numerator}{PI}/{f.denominator}" if f.denominator != 1 else f"{f.numerator}{PI}")
    inv = Fr(180, d)
    correct = fmt(r)
    wrongs = [fmt(inv), f"{d * 2}{PI}", fmt(Fr(d, 360))]
    return textual(f"Which of the following expresses {d}° in radians?", correct, wrongs, rng)


def function_transformation(rng):
    k = rng.randint(2, 7)
    a = rng.randint(2, 9)
    f = rng.choice([f"{MINUS}{a}x^2", f"{a}x^3", f"{a}|x|", f"{a}{SQ}x"])
    forms = {
        f"f(x) {MINUS} {k}": f"shifted downward {k} coordinate units.",
        f"f(x) + {k}": f"shifted upward {k} coordinate units.",
        f"f(x + {k})": f"shifted left {k} coordinate units.",
        f"f(x {MINUS} {k})": f"shifted right {k} coordinate units.",
        f"{k}f(x)": f"stretched vertically by a factor of {k}.",
    }
    target = rng.choice(list(forms))
    correct = forms[target]
    others = [v for kf, v in forms.items() if kf != target]
    rng.shuffle(others)
    stem = (f"Let the function f be defined as f(x) = {f}. In the standard (x,y) coordinate plane, the graph of "
            f"y = f(x) undergoes a transformation such that the result is the graph of y = {target}. Under this "
            f"transformation, the graph of y = f(x) is:")
    return textual(stem, correct, others[:3], rng)


def solve_for_variable_root(rng):
    n = rng.choice([2, 3, 4])
    stem = (f"For all positive values of a, b, c, and d, when (1/{n})ab^2 + c = d, which of the following expressions "
            f"is equal to b?")
    correct = f"{SQ}[{n}(d {MINUS} c)/a]"
    wrongs = [f"{SQ}[a(d {MINUS} c)/{n}]", f"{SQ}[({n}d {MINUS} c)/a]", f"{SQ}[(d {MINUS} c)/({n}a)]"]
    return textual(stem, correct, wrongs, rng)


def conditional_probability_table(rng):
    rows = rng.choice([["Car", "Truck", "Other"], ["Grade 9", "Grade 10", "Grade 11"], ["Morning", "Afternoon", "Evening"]])
    cols = rng.choice([["White", "Black", "Red", "Other"], ["Pizza", "Salad", "Sandwich", "Soup"]])
    data = [[rng.randint(20, 240) for _ in cols] for _ in rows]
    tot_r = [sum(r) for r in data]
    tot_c = [sum(data[i][j] for i in range(3)) for j in range(4)]
    T = sum(tot_r)
    table = [[""] + cols + ["Total"]] + [[rows[i]] + data[i] + [tot_r[i]] for i in range(3)] + [["Total"] + tot_c + [T]]
    i, j = rng.randrange(3), rng.randrange(4)
    v = data[i][j]
    stem = (f"The table summarizes {T:,} observations by category. What is the probability that a randomly selected "
            f"observation from the {rows[i]} row is in the {cols[j]} column?")
    f = lambda a, b: f"{a:,}/{b:,}"
    return textual(stem, f(v, tot_r[i]), [f(v, tot_c[j]), f(v, T), f(tot_r[i], T)], rng, table=table)


def inscribed_hexagon(rng):
    d = rng.choice([8, 10, 12, 14, 16, 18, 20, 24])
    stem = (f"A regular hexagon is inscribed in a circle, so that all 6 of its vertices lie on the circle. The circle "
            f"has a diameter of {d} inches. What is the perimeter, in inches, of the hexagon?")
    correct = num(3 * d)
    return textual(stem, correct, [num(6 * d), f"{num(3 * d // 2)}{SQ}3", f"{num(3 * d)}{SQ}3"], rng)


def arithmetic_series_salary(rng):
    s = rng.choice([30000, 34000, 36000, 40000, 42000])
    n = rng.choice([4, 5])
    r = rng.choice([1200, 1360, 1500, 1800])
    last = s + (n - 1) * r
    total = n * (s + last) // 2
    who = name(rng)
    stem = (f"{who} earns ${s:,} in the 1st year at a job and receives a raise of the same dollar amount each year, "
            f"earning ${last:,} in the {morph.ordinal(n)} year. What is the total of {who}'s earnings during the "
            f"first {n} years?")
    return numeric(stem, total, [n * s, n * last, total + r], rng, fmt=lambda x: f"${x:,}")


def circle_line_points(rng):
    r = rng.choice([5, 10, 13, 15, 17])
    case = rng.choice(["inside", "tangent", "outside", "inside"])
    k = {"inside": rng.randint(1, r - 1), "tangent": r, "outside": r + rng.randint(1, 4)}[case]
    correct = {"inside": 4, "tangent": 2, "outside": 0}[case]
    line = rng.choice(["y = 0", "x = 0"])
    stem = (f"In the standard (x,y) coordinate plane, how many points are both {r} coordinate units from the origin "
            f"and {k} coordinate units from the line {line}?")
    return dict(stem=stem, choices=["0", "1", "2", "4"], answer=["0", "1", "2", "4"].index(str(correct)))


def triangle_side_order(rng):
    a, b, c = rng.choice(["ABC", "PQR", "XYZ", "DEF"])
    order = [a, b, c]
    rng.shuffle(order)          # order[0] < order[1] < order[2] in angle measure
    opp = {a: b + c, b: a + c, c: a + b}
    correct = ", ".join(opp[v] for v in order)
    wrongs = [", ".join(opp[v] for v in reversed(order)), ", ".join(opp[v] for v in (order[1], order[0], order[2])),
              ", ".join(opp[v] for v in (order[0], order[2], order[1]))]
    stem = (f"In △{a}{b}{c}, the measure of ∠{order[0]} is less than the measure of ∠{order[1]}, and the "
            f"measure of ∠{order[1]} is less than the measure of ∠{order[2]}. What is the correct ordering "
            f"of the side lengths, from least to greatest?")
    return textual(stem, correct, wrongs, rng)


def fraction_whole(rng):
    while True:
        f1, f2 = rng.choice([Fr(1, 3), Fr(1, 4), Fr(1, 5), Fr(1, 6)]), rng.choice([Fr(1, 2), Fr(1, 3), Fr(1, 4)])
        rest = 1 - f1 - f2
        if rest > 0 and f1 != f2:
            total = rest.denominator * rng.randint(2, 5) * 4
            left = rest * total
            if left.denominator == 1 and left >= 8:
                c1 = rng.randint(int(left) // 3, 2 * int(left) // 3)
                c2 = int(left) - c1
                break
    items = rng.choice([("pies", ["apple", "pecan", "cherry", "peach"]), ("muffins", ["blueberry", "bran", "corn", "lemon"])])
    noun, kinds = items
    stem = (f"A bakery sells exactly 4 kinds of {noun}: {', '.join(kinds[:3])}, and {kinds[3]}. Of the {noun} sold on "
            f"Saturday, {f1.numerator}/{f1.denominator} were {kinds[0]}, {f2.numerator}/{f2.denominator} were {kinds[1]}, "
            f"{c1} were {kinds[2]}, and {c2} were {kinds[3]}. How many {noun} were sold in total on Saturday?")
    return numeric(stem, total, [c1 + c2, int((c1 + c2) / (f1 + f2)) if (c1 + c2) / (f1 + f2) != total else total * 2,
                                 (c1 + c2) * 2], rng)


def quadrilateral_angles(rng):
    while True:
        a, b, c, d = rng.randint(2, 5), rng.randint(-10, 20), rng.randint(1, 3), rng.randint(-10, 20)
        if a != c and (360 - 2 * (b + d)) % (2 * (a + c)) == 0:
            x = (360 - 2 * (b + d)) // (2 * (a + c))
            if x > 0 and a * x + b > 0 and c * x + d > 0:
                break
    sgn = lambda v: f"+ {v}" if v >= 0 else f"{MINUS} {abs(v)}"
    stem = (f"In a certain quadrilateral, 2 opposite angles each measure ({a}x {sgn(b)})°. The other 2 opposite "
            f"angles each measure ({c}x {sgn(d)})°. What is the value of x?")
    wrongs = [(180 - b - d) // (a + c) if (180 - b - d) // (a + c) != x else x + 3, a * x + b, c * x + d]
    return numeric(stem, x, wrongs, rng)


def recursive_sequence(rng):
    a1 = rng.randint(1, 5)
    kind = rng.choice(["sq", "lin"])
    g = (lambda n: (n - 1) ** 2) if kind == "sq" else (lambda n: 2 * n)
    seq = [a1]
    for n in range(2, 7):
        seq.append(seq[-1] + g(n))
    rule = "(n " + MINUS + " 1)^2" if kind == "sq" else "2n"
    stem = (f"The first 4 terms of a sequence are shown in the table. The sequence is defined by a_1 = {a1} and "
            f"a_n = a_(n{MINUS}1) + {rule} for n ≥ 2. What is the sixth term, a_6, of this sequence?")
    table = [["a_1", "a_2", "a_3", "a_4"], seq[:4]]
    return numeric(stem, seq[5], [seq[4], seq[5] + g(7), seq[3] + 2 * (seq[3] - seq[2])], rng, table=table)


def integers_between(rng):
    while True:
        p, q = rng.randint(20, 90), rng.choice([3, 4, 6, 7])
        r, s = rng.randint(20, 90), rng.choice([2, 3, 5])
        lo, hi = -Fr(p, q), Fr(r, s)
        if lo.denominator > 1 and hi.denominator > 1:
            break
    count = math.floor(hi) - math.ceil(lo) + 1
    stem = f"On the real number line, how many integers are greater than {MINUS}{p}/{q} and less than {r}/{s}?"
    return numeric(stem, count, [count - 1, count + 1, math.floor(hi) - math.floor(-lo)], rng)


def probability_rules(rng):
    rel = rng.choice(["mutually exclusive", "independent"])
    if rel == "mutually exclusive":
        stem = ("During a particular experiment, 2 events, A and B, can each occur. Events A and B are mutually "
                "exclusive during this experiment. Which of the following probabilities must be 0?")
        return textual(stem, "P(A and B)", ["P(A)", "P(B)", "P(A or B)"], rng, keep_order=True)
    pa, pb = rng.choice([Fr(2, 5), Fr(1, 3), Fr(3, 4), Fr(1, 2)]), rng.choice([Fr(1, 2), Fr(1, 4), Fr(2, 3)])
    stem = f"Events A and B are independent, P(A) = {num(pa)}, and P(B) = {num(pb)}. What is P(A and B)?"
    return numeric(stem, pa * pb, [pa + pb - pa * pb, (pa + pb) / 2, abs(pa - pb) or Fr(1, 10)], rng)


def polynomial_zeros(rng):
    while True:
        r = rng.sample([-4, -3, -2, -1, 1, 2, 3, 4, 5], 3)
        if len({abs(v) for v in r}) == 3:
            break
    b = -sum(r)
    c = r[0] * r[1] + r[0] * r[2] + r[1] * r[2]
    d = -r[0] * r[1] * r[2]
    given = r[0]
    expr = poly([(1, "x^3"), (b, "x^2"), (c, "x"), (d, "")])
    fac = f"(x {MINUS} {given})" if given > 0 else f"(x + {-given})"
    fmt = lambda vals: ", ".join(num(v) for v in sorted(vals[:-1])) + ", and " + num(sorted(vals)[-1]) if len(vals) == 3 else ""
    srt = lambda vals: sorted(vals)
    show = lambda vals: (lambda s: f"{num(s[0])}, {num(s[1])}, and {num(s[2])}")(srt(vals))
    correct = show(r)
    wrongs = [show([-v for v in r]), show([r[0], -r[1], -r[2]]), show([-r[0], r[1], r[2]])]
    stem = f"The polynomial function p(x) = {expr} has {fac} as one of its linear factors. What are all and only the zeros of p?"
    return textual(stem, correct, wrongs, rng)


def median_frequency(rng):
    while True:
        vals = sorted(rng.sample(range(1, 10), 5))
        freq = [rng.randint(2, 6) for _ in vals]
        data = [v for v, f in zip(vals, freq) for _ in range(f)]
        n = len(data)
        med = Fr(data[(n - 1) // 2] + data[n // 2], 2)
        if med.denominator == 1 or rng.random() < 0.3:
            break
    who = name(rng)
    table = [["Distance (miles)", "Number of days"]] + [[v, f] for v, f in zip(vals, freq)]
    stem = (f"{who} rode a bike every day for {n} days. The table shows each distance ridden and the number of days that "
            f"distance was ridden. What is the median daily distance, in miles, for the {n} days?")
    wrongs = [Fr(vals[2]), Fr(sum(data), n).limit_denominator(4), Fr(vals[0] + vals[-1], 2)]
    return numeric(stem, med, wrongs, rng, fmt=lambda x: num(float(x)), table=table)


def mean_frequency_sample(rng):
    ks = [1, 2, 3, 4][:rng.choice([3, 4])]
    while True:
        cnt = [rng.randint(5, 50) for _ in ks]
        total = sum(cnt)
        if total in (100, 200) or rng.random() < 0.02:
            break
        cnt[-1] += (100 - total) if total < 100 else (200 - total if total < 200 else 0)
        if sum(cnt) in (100, 200) and cnt[-1] > 0:
            break
    total = sum(cnt)
    mean = Fr(sum(k * c for k, c in zip(ks, cnt)), total)
    table = [["Number of cities toured"] + ks, ["Number of tourists"] + cnt]
    stem = (f"A tourism office randomly selected {total} tourists and asked how many cities each had toured. The table "
            f"shows the results. Based on these data, what is the best estimate of the mean number of cities toured by "
            f"all tourists?")
    return numeric(stem, mean, [Fr(sum(ks), len(ks)), Fr(ks[cnt.index(max(cnt))]), Fr(sum(cnt), len(cnt)) / 10],
                   rng, fmt=lambda x: num(float(round(x, 2))), table=table)


def root_domain(rng):
    k = rng.choice([3, 4, 5, 6])
    lead = {3: "∛", 4: "∜"}.get(k, f"{k}th root of ")
    stem = (f"Given the equation {'the ' + str(k) + 'th root of x' if k > 4 else lead + 'x'} = y, where y is a real "
            f"number, what must be true of x? x is:")
    correct = "a nonnegative real number." if k % 2 == 0 else "any real number."
    opts = ["an even real number.", "a rational number.", "an integer.", correct]
    if k % 2 == 1:
        opts[0] = "a nonnegative real number."
    return dict(stem=stem, choices=opts, answer=3)


def max_expression_bounds(rng):
    m = sorted(rng.sample(range(1, 8), 2))
    n = sorted(rng.sample(range(2, 9), 2))
    p = sorted(rng.sample(range(4, 13), 2))
    best = Fr(m[1], n[0] * p[0])
    stem = (f"Given that {m[0]} ≤ m ≤ {m[1]}, {n[0]} ≤ n ≤ {n[1]}, and {p[0]} ≤ p ≤ {p[1]}, "
            f"what is the greatest possible value of (m/n)(1/p)?")
    return numeric(stem, best, [Fr(m[1], n[1] * p[1]), Fr(m[0], n[0] * p[0]), Fr(m[1], n[1] * p[0])], rng)


def std_dev_compare(rng):
    c = rng.randint(3, 7)
    spread = rng.randint(3, 5)
    sets = [[c - spread, c - spread, c + spread, c + spread],
            [c - spread, c - 1, c + 1, c + spread],
            [c - 1, c, c, c + 1],
            [c, c, c, c]]
    which = rng.choice(["largest", "smallest"])
    correct_set = sets[0] if which == "largest" else sets[3]
    opts = [", ".join(map(str, s)) for s in sets]
    rng.shuffle(opts)
    stem = f"Each of the following data sets contains exactly 4 values. Which of the data sets has the {which} standard deviation?"
    return dict(stem=stem, choices=opts, answer=opts.index(", ".join(map(str, correct_set))))


def cylinder_displacement(rng):
    d = rng.choice([8, 10, 12, 14, 16, 18, 20])
    h = rng.choice([1, 2, 3, 4])
    r = d // 2
    vol = r * r * h
    stem = (f"A cylindrical tank has an inside diameter of {d} inches. When a stone is placed in the tank, the water level "
            f"rises {h} inches. What is the volume of the stone, in cubic inches?")
    return numeric(stem, vol, [d * h, d * d * h, 2 * r * h], rng, fmt=lambda x: f"{x}{PI}")


def composition_table(rng):
    perms = [list(p) for p in permutations(range(1, 6))]
    f, g, h = (rng.choice(perms) for _ in range(3))
    a = rng.randint(1, 5)
    target = h[f[g[a - 1] - 1] - 1]
    table = [["x", "f(x)", "g(x)", "h(x)"]] + [[x, f[x - 1], g[x - 1], h[x - 1]] for x in range(1, 6)]
    stem = (f"The table gives values of f(x), g(x), and h(x) for all positive integers x ≤ 5. Given "
            f"h(f(g(a))) = {target}, where a is a positive integer less than or equal to 5, what is the value of a?")
    others = [v for v in range(1, 6) if v != a]
    rng.shuffle(others)
    vals = sorted([a] + others[:3])
    return dict(stem=stem, choices=[str(v) for v in vals], answer=vals.index(a), table=table)


def expected_value(rng):
    k = rng.choice([2, 3, 4])
    w1, w2 = rng.choice([(1, 2), (2, 5), (3, 6), (1, 4), (2, 3)])
    ev = Fr(k * w1 + w2, k + 1)
    stem = (f"Each time Coin C is tossed, it lands faceup or facedown. The probability of landing faceup is {k} times "
            f"the probability of landing facedown. In a certain game, a player wins ${w1:.2f} when the coin lands "
            f"faceup and ${w2:.2f} when it lands facedown. To the nearest cent, what is the expected value of each toss?")
    wrongs = [Fr(w1 + w2, 2), Fr(w1 + k * w2, k + 1), Fr(k * w1 + w2, k)]
    return numeric(stem, ev, wrongs, rng, fmt=lambda x: money(float(x)))


# --------------------------------------------------------------------------- extra generators for variety

def percent_change(rng):
    old = rng.choice([40, 50, 60, 80, 120, 150, 200])
    pct = rng.choice([10, 15, 20, 25, 30, 40])
    up = rng.random() < 0.5
    new = old * (100 + pct) // 100 if up else old * (100 - pct) // 100
    item = rng.choice(["jacket", "bicycle", "concert ticket", "pair of shoes"])
    stem = (f"The price of a {item} changed from ${old} to ${new}. By what percent did the price "
            f"{'increase' if up else 'decrease'}?")
    wrongs = [round(abs(new - old) / new * 100, 1), abs(new - old), pct * 2]
    return numeric(stem, pct, wrongs, rng, fmt=lambda x: f"{num(x)}%")


def linear_slope(rng):
    x1, y1 = rng.randint(-6, 6), rng.randint(-6, 6)
    dx, dy = rng.choice([1, 2, 3, 4]), rng.randint(-8, 8) or 3
    x2, y2 = x1 + dx, y1 + dy
    m = Fr(dy, dx)
    stem = (f"In the standard (x,y) coordinate plane, what is the slope of the line that passes through the points "
            f"({num(x1)},{num(y1)}) and ({num(x2)},{num(y2)})?")
    wrongs = [Fr(dx, dy), -m, Fr(y2 + y1, x2 + x1) if x2 + x1 else m + 1]
    return numeric(stem, m, wrongs, rng)


def circle_area_from_circumference(rng):
    r = rng.randint(3, 12)
    stem = f"A circle has a circumference of {2 * r}{PI} centimeters. What is the area of the circle, in square centimeters?"
    return numeric(stem, r * r, [2 * r, 4 * r * r, r], rng, fmt=lambda x: f"{x}{PI}")


def absolute_value_equation(rng):
    a, b = rng.randint(1, 9), rng.randint(2, 12)
    stem = f"What is the sum of the solutions of the equation |x {MINUS} {a}| = {b}?"
    return numeric(stem, 2 * a, [a + b, 2 * b, a], rng)


def exponent_rules(rng):
    a, b, c = rng.randint(2, 6), rng.randint(2, 6), rng.randint(2, 4)
    stem = f"Which of the following expressions is equivalent to (x^{a} · x^{b})^{c}?"
    return textual(stem, f"x^{(a + b) * c}", [f"x^{a * b * c}", f"x^{a + b + c}", f"x^{a * b + c}"], rng)


# --------------------------------------------------------------------------- slot plan

# (generators, reporting category, difficulty) for each of the 45 positions,
# following the reference form's topic ramp.  Alternates keep tests varied.
PLAN = [
    ([mean_missing_value, percent_change], "IES", 1),
    ([venn_count], "S", 1),
    ([probability_interpretation], "IES", 2),
    ([isosceles_angle], "IES", 1),
    ([factor_quadratic], "A", 1),
    ([matrix_scalar], "N", 1),
    ([common_divisor_groups], "N", 2),
    ([radical_simplify], "N", 2),
    ([literal_equation], "A", 2),
    ([unit_rate_conversion], "IES", 2),
    ([evaluate_quadratic_model], "IES", 2),
    ([probability_primes], "S", 2),
    ([trig_ratio], "G", 2),
    ([system_special_case], "IES", 3),
    ([binomial_cube, exponent_rules], "A", 3),
    ([ratio_partition], "IES", 2),
    ([polynomial_subtract], "A", 2),
    ([complex_roots], "N", 3),
    ([arithmetic_nth_term], "F", 2),
    ([similar_shadows, circle_area_from_circumference], "G", 2),
    ([rectangle_pythagorean], "IES", 3),
    ([ratio_unit_conversion], "IES", 3),
    ([exponential_estimate], "F", 3),
    ([degrees_to_radians], "F", 2),
    ([function_transformation], "F", 2),
    ([solve_for_variable_root], "A", 3),
    ([conditional_probability_table], "S", 3),
    ([inscribed_hexagon], "G", 3),
    ([arithmetic_series_salary], "F", 3),
    ([circle_line_points], "G", 4),
    ([triangle_side_order], "G", 3),
    ([fraction_whole], "IES", 3),
    ([quadrilateral_angles], "IES", 3),
    ([recursive_sequence], "IES", 3),
    ([integers_between], "IES", 4),
    ([probability_rules], "S", 3),
    ([polynomial_zeros, absolute_value_equation], "A", 4),
    ([median_frequency], "IES", 3),
    ([mean_frequency_sample], "S", 3),
    ([root_domain, linear_slope], "F", 4),
    ([max_expression_bounds], "IES", 4),
    ([std_dev_compare], "IES", 3),
    ([cylinder_displacement], "IES", 4),
    ([composition_table], "F", 4),
    ([expected_value], "S", 4),
]
UNSCORED = {7, 16, 29, 40}
