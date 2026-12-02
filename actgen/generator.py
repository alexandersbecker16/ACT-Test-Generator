"""Top-level entry point: build a complete practice test from a seed."""
from __future__ import annotations

import random

from .english import engine as english
from .math import engine as math_
from .model import Test
from .reading import engine as reading
from .science import engine as science


def generate(seed: int | None = None, sections=("english", "math", "reading", "science"),
             reading_source: str = "library", model: str | None = None, url: str | None = None,
             track: bool | None = None, log=print) -> Test:
    """Build a test.

    reading_source chooses where English and Reading passages come from:
    ``library`` (hand-written), ``local`` (the open-weight model on this
    computer), ``auto`` (library until used up, then the model) or
    ``procedural`` (rule-based).  Without a seed, library passages already
    seen are avoided (tracked in ~/.actgen)."""
    if track is None:
        track = seed is None
    seed = random.randrange(1, 10**9) if seed is None else seed
    from functools import partial
    eng_source = {"procedural": "procedural", "local": "ai", "auto": "mixed"}.get(reading_source, reading_source)
    builders = {"english": partial(english.build_section, source=eng_source, track=track, model=model, url=url,
                                   log=log), "math": math_.build_section,
                "reading": partial(reading.build_section, source=reading_source, track=track, model=model, url=url,
                                   log=log),
                "science": science.build_section}
    out = {}
    # Reading is built first so the English section can avoid repeating one of its topics
    order = sorted(sections, key=lambda n: 0 if n == "reading" else 1)
    for name in order:
        if name == "english" and "reading" in out:
            used = {p.meta.get("topic") for p in out["reading"].passages} - {None}
            builders["english"] = partial(builders["english"], avoid_topics=tuple(used))
        # each section gets its own stream so changing one generator does not reshuffle the others
        rng = random.Random(f"{seed}:{name}")
        for attempt in range(25):
            try:
                out[name] = builders[name](rng)
                break
            except (AssertionError, RuntimeError, IndexError, ValueError):
                rng = random.Random(f"{seed}:{name}:{attempt}")
        else:
            raise RuntimeError(f"could not build {name}")
    return Test(seed=seed, sections=[out[n] for n in sections])
