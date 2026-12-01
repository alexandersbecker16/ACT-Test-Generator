"""Top-level entry point: build a complete practice test from a seed."""
from __future__ import annotations

import random

from .english import engine as english
from .math import engine as math_
from .model import Test
from .reading import engine as reading
from .science import engine as science


def generate(seed: int | None = None, sections=("english", "math", "reading", "science")) -> Test:
    seed = random.randrange(1, 10**9) if seed is None else seed
    builders = {"english": english.build_section, "math": math_.build_section,
                "reading": reading.build_section, "science": science.build_section}
    out = []
    for i, name in enumerate(sections):
        # each section gets its own stream so changing one generator does not reshuffle the others
        rng = random.Random(f"{seed}:{name}")
        for attempt in range(25):
            try:
                out.append(builders[name](rng))
                break
            except (AssertionError, RuntimeError, IndexError, ValueError):
                rng = random.Random(f"{seed}:{name}:{attempt}")
        else:
            raise RuntimeError(f"could not build {name}")
    return Test(seed=seed, sections=out)
