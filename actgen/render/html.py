"""Print-ready HTML booklet and answer key."""
from __future__ import annotations

import re
from html import escape

from .. import scoring
from ..model import Passage, Question, Section, Test, letters_for
from . import svg

CSS = """
@page { size: letter; margin: 0.6in; }
body { font-family: 'Times New Roman', Georgia, serif; font-size: 11pt; line-height: 1.45; color: #000; max-width: 8.2in; margin: 0 auto; }
h1 { font-size: 22pt; text-align: center; margin: 0.2in 0 0.05in; }
h2.section { font-size: 16pt; text-align: center; border-top: 3px solid #000; border-bottom: 1px solid #000; padding: 6px 0; margin-top: 0.3in; page-break-before: always; }
.sub { text-align: center; font-weight: bold; }
.directions { border: 1px solid #000; padding: 8px 12px; margin: 10px 0 16px; font-size: 10pt; }
.passage-label { font-weight: bold; margin-top: 18px; }
.passage-title { text-align: center; font-weight: bold; font-size: 12pt; margin: 6px 0 10px; }
.intro { font-style: italic; font-size: 10pt; border-bottom: 1px solid #999; padding-bottom: 4px; margin-bottom: 8px; }
.eng { width: 100%; border-collapse: collapse; }
.eng td { vertical-align: top; }
.eng td.text { width: 56%; padding-right: 0.25in; border-right: 1px solid #999; }
.eng td.qs { padding-left: 0.2in; font-size: 10pt; }
.eng .text p { text-indent: 1.5em; margin: 0 0 8px; line-height: 2.0; }
.eng .pnum { text-align: center; text-indent: 0 !important; margin: 4px 0 !important; }
u { text-underline-offset: 2px; }
sub.n { font-size: 8pt; font-weight: bold; vertical-align: -0.6em; margin-left: 1px; }
.box { display: inline-block; border: 1px solid #000; padding: 0 4px; font-size: 9pt; font-weight: bold; }
.q { break-inside: avoid; margin: 0 0 12px; }
.q .stem b { margin-right: 4px; }
.q ol { list-style: none; padding-left: 1.2em; margin: 3px 0 0; }
.q li { text-indent: -1.2em; padding-left: 1.2em; }
.q blockquote { margin: 4px 0 4px 1.5em; font-style: normal; }
.cols { column-count: 2; column-gap: 0.35in; }
.read p { text-indent: 1.5em; margin: 0 0 6px; }
.read .pno { font-size: 8pt; color: #444; margin-right: 4px; }
table.data { border-collapse: collapse; margin: 6px auto 12px; font-size: 10pt; }
table.data th, table.data td { border: 1px solid #000; padding: 2px 8px; text-align: center; }
.figtitle { text-align: center; font-weight: bold; font-size: 10pt; margin-top: 8px; }
.chart { display: block; margin: 0 auto 10px; max-width: 5.6in; }
.sci h4 { margin: 10px 0 2px; }
.end { text-align: right; font-weight: bold; margin-top: 10px; }
.note { font-style: italic; margin: 4px 0; }
.key table { border-collapse: collapse; font-size: 9.5pt; }
.key td, .key th { border: 1px solid #000; padding: 1px 6px; text-align: center; }
.keygrid { display: grid; grid-template-columns: repeat(4, auto); gap: 14px; align-items: start; }
"""


def _md_inline(s: str) -> str:
    s = escape(s)
    s = re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
    return s


def _markup(s: str) -> str:
    s = escape(s)
    s = re.sub(r"⟦U (\d+)\|(.+?)⟧", r'<u>\2</u><sub class="n">\1</sub>', s)
    s = re.sub(r"⟦BOX (\d+)⟧", r'<span class="box">\1</span>', s)
    s = re.sub(r"⟦PT ([A-D])⟧", r"<b>[\1]</b>", s)
    return s


def _table(rows, header=True) -> str:
    out = ['<table class="data">']
    for i, r in enumerate(rows):
        tag = "th" if header and i == 0 else "td"
        out.append("<tr>" + "".join(f"<{tag}>{escape(str(c))}</{tag}>" for c in r) + "</tr>")
    out.append("</table>")
    return "".join(out)


def _question(q: Question) -> str:
    letters = letters_for(q.number)
    stem = _md_inline(q.stem).replace("\n\n", "<br>")
    parts = [f'<div class="q"><div class="stem"><b>{q.number}.</b> {stem}</div>']
    if q.quote:
        parts.append(f"<blockquote>{escape(q.quote)}</blockquote>")
    if q.table:
        parts.append(_table(q.table, header=not isinstance(q.table[0][1], (int, float))))
    if q.stem_after:
        parts.append(f"<div>{escape(q.stem_after)}</div>")
    parts.append("<ol>" + "".join(f"<li><b>{l}.</b> {_md_inline(c)}</li>" for l, c in zip(letters, q.choices)) + "</ol></div>")
    return "".join(parts)


def _english(sec: Section) -> str:
    out = []
    for p in sec.passages:
        out.append(f'<div class="passage-label">{escape(p.label)}</div><div class="passage-title">{escape(p.title)}</div>')
        paras = []
        for i, t in enumerate(p.paragraphs, 1):
            if p.meta.get("numbered_paragraphs"):
                paras.append(f'<p class="pnum">[{i}]</p>')
            paras.append(f"<p>{_markup(t)}</p>")
        qs = []
        for q in p.questions:
            if q.meta.get("whole_passage"):
                qs.append(f'<div class="note">Question {q.number} asks about the preceding passage as a whole.</div>')
            qs.append(_question(q))
        out.append(f'<table class="eng"><tr><td class="text">{"".join(paras)}</td><td class="qs">{"".join(qs)}</td></tr></table>')
    return "".join(out)


def _math(sec: Section) -> str:
    return '<div class="cols">' + "".join(_question(q) for q in sec.questions) + "</div>"


def _reading(sec: Section) -> str:
    out = []
    for p in sec.passages:
        out.append(f'<div class="passage-label">{escape(p.title)}</div>')
        out.append(f'<div class="intro"><b>{escape(p.label)}:</b> {escape(p.intro)}</div>')
        split = p.meta.get("pair_split")
        paras = []
        for i, t in enumerate(p.paragraphs, 1):
            if split is not None and i == 1:
                paras.append("<h4>Passage A</h4>")
            if split is not None and i == split + 1:
                paras.append("<h4>Passage B</h4>")
            paras.append(f'<p><span class="pno">{i}</span>{escape(t)}</p>')
        out.append(f'<div class="read cols">{"".join(paras)}</div>')
        out.append('<div class="cols">' + "".join(_question(q) for q in p.questions) + "</div>")
    return "".join(out)


def _figure(fig) -> str:
    if fig.kind == "table":
        return f'<div class="figtitle">{escape(fig.title)}</div>' + _table([fig.columns] + fig.rows)
    return f'<div class="figtitle">{escape(fig.title)}</div>' + svg.chart(fig)


def _science(sec: Section) -> str:
    out = []
    for p in sec.passages:
        out.append(f'<div class="passage-label">{escape(p.title)}</div><div class="sci">')
        for kind, b in p.blocks:
            if kind == "text":
                out.append(f"<p>{escape(b)}</p>")
            elif kind == "heading":
                out.append(f"<h4>{escape(b)}</h4>")
            else:
                out.append(_figure(b))
        out.append("</div>")
        out.append('<div class="cols">' + "".join(_question(q) for q in p.questions) + "</div>")
    return "".join(out)


RENDER = {"english": _english, "math": _math, "reading": _reading, "science": _science}


def booklet(test: Test) -> str:
    total = sum(len(s.all_questions()) for s in test.sections)
    mins = sum(s.minutes for s in test.sections)
    body = [f"<h1>ACT Practice Test</h1><div class=\"sub\">Generated form {test.seed} &middot; {total} questions "
            f"&middot; {mins} minutes</div>",
            '<div class="directions">This booklet contains tests in English, mathematics, reading, and science. '
            "Calculators may be used on the mathematics test only. Your score on each test is based only on the number "
            "of questions you answer correctly; there is no penalty for guessing. Work on each test only during the time "
            "allowed for it. Some questions in each test are unscored practice items, just as on the real ACT.</div>"]
    for i, sec in enumerate(test.sections, 1):
        n = len(sec.all_questions())
        body.append(f'<h2 class="section">{i} &nbsp; {sec.title.upper()} TEST</h2>'
                    f'<div class="sub">{sec.minutes} Minutes&mdash;{n} Questions</div>'
                    f'<div class="directions"><b>DIRECTIONS:</b> {escape(sec.directions)}</div>')
        body.append(RENDER[sec.name](sec))
        body.append(f'<div class="end">END OF TEST {i}<br>STOP! DO NOT TURN THE PAGE UNTIL TOLD TO DO SO.</div>')
    return _page(f"ACT Practice Test {test.seed}", "".join(body))


def answer_key(test: Test) -> str:
    body = [f"<h1>Answer Key &amp; Scoring</h1><div class=\"sub\">Generated form {test.seed}</div>"]
    cats = {"english": "POW = Production of Writing, KLA = Knowledge of Language, CSE = Conventions of Standard English",
            "math": "A = Algebra, F = Functions, G = Geometry, N = Number &amp; Quantity, S = Statistics &amp; Probability "
                    "(together: Preparing for Higher Math); IES = Integrating Essential Skills",
            "reading": "KID = Key Ideas &amp; Details, CS = Craft &amp; Structure, IKI = Integration of Knowledge &amp; Ideas",
            "science": "IOD = Interpretation of Data, SIN = Scientific Investigation, EMI = Evaluation of Models, "
                       "Inferences &amp; Experimental Results"}
    grid = ['<div class="keygrid key">']
    for sec in test.sections:
        rows = "".join(f"<tr><td>{q.number}</td><td><b>{q.answer_letter}</b></td>"
                       f"<td>{q.category if q.scored else 'Not scored'}</td></tr>" for q in sec.all_questions())
        grid.append(f"<div><h3>{sec.title}</h3><table><tr><th>#</th><th>Key</th><th>Category</th></tr>{rows}</table></div>")
    grid.append("</div>")
    body.append("".join(grid))
    body.append("<h3>Reporting categories</h3><ul>" + "".join(f"<li><b>{k.title()}:</b> {v}</li>" for k, v in cats.items()) + "</ul>")
    body.append("<h3>Raw score to scale score</h3><p>Count only scored questions. This form has not been equated by ACT, "
                "so the conversion gives an estimate. Composite = average of English, Mathematics, and Reading scale "
                "scores, rounded; STEM = average of Mathematics and Science.</p>")
    rows = [["Scale", "English (of 40)", "Math (of 41)", "Reading (of 27)", "Science (of 34)"]]
    for s in range(36, 0, -1):
        row = [s]
        for t in (scoring.ENGLISH, scoring.MATH, scoring.READING, scoring.SCIENCE):
            r = sorted(k for k, v in t.items() if v == s)
            row.append("—" if not r else (str(r[0]) if r[0] == r[-1] else f"{r[0]}–{r[-1]}"))
        rows.append(row)
    body.append('<div class="key">' + _table(rows) + "</div>")
    explain = []
    for sec in test.sections:
        for q in sec.all_questions():
            if q.explanation:
                explain.append(f"<li><b>{sec.title} {q.number} ({q.answer_letter}).</b> {escape(q.explanation)}</li>")
    if explain:
        body.append("<h3>Explanations (English)</h3><ul>" + "".join(explain) + "</ul>")
    return _page(f"Answer Key {test.seed}", "".join(body))


def _page(title, body):
    return (f"<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>{escape(title)}</title>"
            f"<style>{CSS}</style></head><body>{body}</body></html>")
