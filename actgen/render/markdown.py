"""Plain Markdown rendering (underlined portions shown as **[n] text**)."""
from __future__ import annotations

import re

from ..model import Question, Test, letters_for


def _markup(s: str) -> str:
    s = re.sub(r"⟦U (\d+)\|(.+?)⟧", r"**[\1] \2**", s)
    s = re.sub(r"⟦BOX (\d+)⟧", r"[\1]", s)
    s = re.sub(r"⟦PT ([A-D])⟧", r"[\1]", s)
    return s


def _table(rows) -> str:
    rows = [[str(c) for c in r] for r in rows]
    out = ["| " + " | ".join(rows[0]) + " |", "|" + " --- |" * len(rows[0])]
    out += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(out)


def _q(q: Question) -> str:
    out = [f"**{q.number}.** {q.stem}"]
    if q.quote:
        out.append(f"> {q.quote}")
    if q.table:
        out.append(_table(q.table))
    if q.stem_after:
        out.append(q.stem_after)
    out.append("\n".join(f"- {l}. {c}" for l, c in zip(letters_for(q.number), q.choices)))
    return "\n\n".join(out)


def booklet(test: Test) -> str:
    out = [f"# ACT Practice Test (generated form {test.seed})"]
    for i, sec in enumerate(test.sections, 1):
        out.append(f"## Test {i}: {sec.title} ({sec.minutes} minutes, {len(sec.all_questions())} questions)")
        out.append(f"**Directions:** {sec.directions}")
        if sec.name == "math":
            out += [_q(q) for q in sec.questions]
        for p in sec.passages:
            out.append(f"### {p.label or p.title}: {p.title if p.label else ''}".rstrip(": "))
            if p.intro:
                out.append(f"*{p.intro}*")
            if sec.name == "science":
                for kind, b in p.blocks:
                    if kind == "text":
                        out.append(b)
                    elif kind == "heading":
                        out.append(f"**{b}**")
                    elif b.kind == "table":
                        out.append(f"**{b.title}**\n\n" + _table([b.columns] + b.rows))
                    else:
                        cols = [b.x_label] + [s["name"] for s in b.series]
                        xs = [pt[0] for pt in b.series[0]["points"]]
                        rows = [[x] + [s["points"][k][1] for s in b.series] for k, x in enumerate(xs)]
                        out.append(f"**{b.title}** ({b.kind} graph; y-axis: {b.y_label})\n\n" + _table([cols] + rows))
            else:
                split = p.meta.get("pair_split")
                for k, t in enumerate(p.paragraphs, 1):
                    if split is not None and k == 1:
                        out.append("**Passage A**")
                    if split is not None and k == split + 1:
                        out.append("**Passage B**")
                    prefix = f"[{k}] " if (p.meta.get("numbered_paragraphs") or sec.name == "reading") else ""
                    out.append(prefix + _markup(t))
            for q in p.questions:
                if q.meta.get("whole_passage"):
                    out.append(f"*Question {q.number} asks about the preceding passage as a whole.*")
                out.append(_q(q))
        out.append(f"*End of Test {i}.*")
    return "\n\n".join(out) + "\n"


def answer_key(test: Test) -> str:
    out = [f"# Answer key (generated form {test.seed})"]
    for sec in test.sections:
        out.append(f"## {sec.title}")
        rows = [["#", "Answer", "Category"]] + [[q.number, q.answer_letter, q.category if q.scored else "Not scored"]
                                                 for q in sec.all_questions()]
        out.append(_table(rows))
    return "\n\n".join(out) + "\n"
