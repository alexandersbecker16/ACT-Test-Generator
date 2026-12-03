"""Assemble the Mathematics test."""
from __future__ import annotations

from ..model import Question, Section
from . import items

DIRECTIONS = (
    "Solve each problem, choose the correct answer, and then fill in the corresponding oval on your answer "
    "document. Do not linger over problems that take too much time. Solve as many as you can; then return to the "
    "others in the time you have left for this test. You are permitted to use a calculator on this test. Unless "
    "otherwise stated: illustrative figures are not necessarily drawn to scale, geometric figures lie in a plane, "
    "the word \"line\" indicates a straight line, and the word \"average\" indicates arithmetic mean.")


def build_section(rng) -> Section:
    qs = []
    for n, (gens, cat, diff) in enumerate(items.PLAN, start=1):
        gen = gens[0] if len(gens) == 1 or rng.random() < 0.6 else rng.choice(gens[1:])
        for _ in range(50):
            try:
                d = gen(rng)
            except (AssertionError, ZeroDivisionError, IndexError, ValueError):
                continue
            if len(set(d["choices"])) == 4:
                break
        else:
            raise RuntimeError(f"generator {gen.__name__} failed")
        q = Question(stem=d["stem"], choices=d["choices"], answer=d["answer"], category=cat,
                     style=gen.__name__, difficulty=diff, number=n, table=d.get("table"),
                     scored=n not in items.UNSCORED)
        qs.append(q)
    return Section(name="math", title="Mathematics", minutes=50, directions=DIRECTIONS, questions=qs)
