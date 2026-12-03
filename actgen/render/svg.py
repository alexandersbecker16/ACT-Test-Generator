"""Dependency-free SVG charts for Science figures."""
from __future__ import annotations

import math
from html import escape

DASHES = ["", "6 4", "2 3", "10 3 2 3"]
MARKERS = ["circle", "square", "triangle", "diamond"]


def _nice_step(span: float, target: int = 6) -> float:
    raw = span / target
    mag = 10 ** math.floor(math.log10(raw)) if raw > 0 else 1
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag:
            return m * mag
    return 10 * mag


def _marker(kind, x, y):
    if kind == "circle":
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#000"/>'
    if kind == "square":
        return f'<rect x="{x - 3.5:.1f}" y="{y - 3.5:.1f}" width="7" height="7" fill="#fff" stroke="#000"/>'
    if kind == "triangle":
        return f'<polygon points="{x:.1f},{y - 4.5:.1f} {x - 4:.1f},{y + 3.5:.1f} {x + 4:.1f},{y + 3.5:.1f}" fill="#000"/>'
    return f'<polygon points="{x:.1f},{y - 4.5:.1f} {x + 4:.1f},{y:.1f} {x:.1f},{y + 4.5:.1f} {x - 4:.1f},{y:.1f}" fill="#fff" stroke="#000"/>'


def chart(fig, width=520, height=320) -> str:
    left, right, top, bottom = 70, 130 if len(fig.series) > 1 else 20, 20, 55
    pw, ph = width - left - right, height - top - bottom
    all_y = [p[1] for s in fig.series for p in s["points"]]
    y_min = min(0, min(all_y))
    y_max = max(all_y)
    step = _nice_step(y_max - y_min or 1)
    y_top = math.ceil(y_max / step) * step
    y_bot = math.floor(y_min / step) * step
    ys = lambda v: top + ph - (v - y_bot) / ((y_top - y_bot) or 1) * ph
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" class="chart" role="img" '
           f'aria-label="{escape(fig.title)}" font-family="Helvetica, Arial, sans-serif" font-size="11">']
    # grid + y axis
    v = y_bot
    while v <= y_top + 1e-9:
        y = ys(v)
        out.append(f'<line x1="{left}" x2="{left + pw}" y1="{y:.1f}" y2="{y:.1f}" stroke="#ccc" stroke-width="0.6"/>')
        lab = f"{v:g}" if abs(v) < 10000 else f"{v:,.0f}"
        out.append(f'<text x="{left - 6}" y="{y + 4:.1f}" text-anchor="end">{lab}</text>')
        v += step
    out.append(f'<line x1="{left}" x2="{left}" y1="{top}" y2="{top + ph}" stroke="#000"/>')
    out.append(f'<line x1="{left}" x2="{left + pw}" y1="{top + ph}" y2="{top + ph}" stroke="#000"/>')
    cats = [p[0] for p in fig.series[0]["points"]]
    numeric_x = fig.kind == "line" and all(isinstance(c, (int, float)) for c in cats)
    if numeric_x:
        x_lo, x_hi = min(cats), max(cats)
        xs = lambda c: left + (c - x_lo) / ((x_hi - x_lo) or 1) * pw
        for c in cats:
            out.append(f'<line x1="{xs(c):.1f}" x2="{xs(c):.1f}" y1="{top}" y2="{top + ph}" stroke="#e3e3e3" stroke-width="0.6"/>')
            out.append(f'<text x="{xs(c):.1f}" y="{top + ph + 16}" text-anchor="middle">{c:g}</text>')
    else:
        band = pw / len(cats)
        xs_cat = {c: left + band * (i + 0.5) for i, c in enumerate(cats)}
        xs = lambda c: xs_cat[c]
        for c in cats:
            out.append(f'<text x="{xs(c):.1f}" y="{top + ph + 16}" text-anchor="middle">{escape(str(c))}</text>')
    if fig.kind == "bar":
        n = len(fig.series)
        band = pw / len(cats)
        bw = band * 0.6 / n
        fills = ["#555", "#fff", "#aaa", "#ddd"]
        for si, s in enumerate(fig.series):
            for c, val in s["points"]:
                x = xs(c) - band * 0.3 + si * bw
                y0, y1 = ys(max(val, 0)), ys(min(val, 0))
                out.append(f'<rect x="{x:.1f}" y="{y0:.1f}" width="{bw:.1f}" height="{max(y1 - y0, 0.5):.1f}" '
                           f'fill="{fills[si % 4]}" stroke="#000" stroke-width="0.8"/>')
    else:
        for si, s in enumerate(fig.series):
            pts = " ".join(f"{xs(c):.1f},{ys(v):.1f}" for c, v in s["points"])
            dash = f' stroke-dasharray="{DASHES[si % 4]}"' if DASHES[si % 4] else ""
            out.append(f'<polyline points="{pts}" fill="none" stroke="#000" stroke-width="1.6"{dash}/>')
            for c, v in s["points"]:
                out.append(_marker(MARKERS[si % 4], xs(c), ys(v)))
    if len(fig.series) > 1:
        lx, ly = left + pw + 14, top + 6
        out.append(f'<text x="{lx}" y="{ly}" font-weight="bold">Key</text>')
        for si, s in enumerate(fig.series):
            y = ly + 18 * (si + 1)
            dash = f' stroke-dasharray="{DASHES[si % 4]}"' if DASHES[si % 4] and fig.kind != "bar" else ""
            if fig.kind == "bar":
                out.append(f'<rect x="{lx}" y="{y - 8}" width="14" height="10" fill="{["#555", "#fff", "#aaa", "#ddd"][si % 4]}" stroke="#000"/>')
            else:
                out.append(f'<line x1="{lx}" x2="{lx + 22}" y1="{y - 3}" y2="{y - 3}" stroke="#000" stroke-width="1.6"{dash}/>')
                out.append(_marker(MARKERS[si % 4], lx + 11, y - 3))
            out.append(f'<text x="{lx + 28}" y="{y}">{escape(s["name"])}</text>')
    out.append(f'<text x="{left + pw / 2:.1f}" y="{height - 12}" text-anchor="middle">{escape(fig.x_label)}</text>')
    out.append(f'<text transform="translate(16 {top + ph / 2:.1f}) rotate(-90)" text-anchor="middle">{escape(fig.y_label)}</text>')
    out.append("</svg>")
    return "".join(out)
