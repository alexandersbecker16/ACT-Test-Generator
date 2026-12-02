"""Small surface-realization helpers shared by the passage generators.

``R(rng, template, **vars)`` expands ``[a|b|c]`` alternatives (nestable) and
then fills ``{name}`` variables.  Alternatives let a single plan be written
out in many different ways, so two passages built from the same plan rarely
share long runs of words."""
from __future__ import annotations

import re


def expand(rng, text: str) -> str:
    """Expand ``[a|b|c]`` alternatives, innermost first."""
    pat = re.compile(r"\[([^\[\]]*)\]")
    while True:
        m = pat.search(text)
        if not m:
            return text
        opts = m.group(1).split("|")
        text = text[:m.start()] + rng.choice(opts) + text[m.end():]


def R(rng, template: str, **v) -> str:
    out = expand(rng, template)
    if v:
        out = out.format(**v)
    return tidy(out)


def tidy(s: str) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    s = re.sub(r"\.\.(?!\.)", ".", s)
    s = re.sub(r",,", ",", s)
    # capitalize sentence starts
    s = re.sub(r'(^|[.!?]["”]?\s+)([a-z])', lambda m: m.group(1) + m.group(2).upper(), s)
    s = re.sub(r'(^|[.!?]\s+)(["“])([a-z])', lambda m: m.group(1) + m.group(2) + m.group(3).upper(), s)
    return s


def cap(s: str) -> str:
    return s[:1].upper() + s[1:] if s else s


def pick(rng, seq, k=None):
    seq = list(seq)
    if k is None:
        return rng.choice(seq)
    return rng.sample(seq, k)


def ordinal_word(n: int) -> str:
    return ["zeroth", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth",
            "tenth", "eleventh", "twelfth", "thirteenth", "fourteenth", "fifteenth", "sixteenth"][n]
