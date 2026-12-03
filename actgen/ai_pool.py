"""A pool of finished AI-written passages, kept in ``<project>/models/ai_pool/`` (not in git).

Every passage the local model finishes is saved here the moment it passes
validation, and AI tests take passages from the pool first.  This means:

* an interrupted run (computer restarted, window closed) loses at most the
  passage that was being written;
* ``python -m actgen --pregenerate-ai 3`` can fill the pool ahead of time (for
  example overnight), after which ``--passages ai`` builds a test instantly.

Each pooled passage is used once.  A passage taken for a test is held aside
(renamed ``*.taken``) and deleted only by :func:`commit`, after the test has
been written; if the run is interrupted first, :func:`restore` puts it back.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from .ai_setup import PROJECT_DIR

POOL = Path(os.environ.get("ACTGEN_AI_POOL", PROJECT_DIR / "models" / "ai_pool"))


def _dir(key: str) -> Path:
    d = POOL / key
    d.mkdir(parents=True, exist_ok=True)
    return d


def english_key(length: str, mix) -> str:
    return f"english_{length}_{'-'.join(str(x) for x in mix)}"


def put(key: str, item: dict) -> None:
    (_dir(key) / f"{item['id']}.json").write_text(json.dumps(item, ensure_ascii=False, indent=1), encoding="utf-8")


def take(key: str, avoid=(), avoid_topics=()) -> dict | None:
    """Remove and return one finished passage, skipping ids in ``avoid`` and subjects in ``avoid_topics``."""
    for f in sorted(_dir(key).glob("*.json")):
        try:
            item = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            f.unlink(missing_ok=True)
            continue
        if item.get("id") in set(avoid) or (item.get("topic") and item["topic"] in set(avoid_topics)):
            continue
        f.rename(f.with_suffix(".taken"))
        return item
    return None


def commit() -> None:
    """The test was written: delete the passages it used."""
    for f in POOL.glob("*/*.taken") if POOL.exists() else []:
        f.unlink(missing_ok=True)


def restore() -> None:
    """Return passages held by an interrupted run to the pool."""
    for f in POOL.glob("*/*.taken") if POOL.exists() else []:
        f.rename(f.with_suffix(".json"))


def topics(prefix: str = "") -> set:
    """Subjects of the passages waiting in the pool (keys starting with ``prefix``)."""
    out = set()
    for f in POOL.glob(f"{prefix}*/*.json") if POOL.exists() else []:
        try:
            t = json.loads(f.read_text(encoding="utf-8")).get("topic")
        except (OSError, ValueError):
            continue
        if t:
            out.add(t)
    return out


def count(key: str) -> int:
    return len(list(_dir(key).glob("*.json"))) if (POOL / key).exists() else 0


def summary() -> str:
    if not POOL.exists():
        return "AI passage pool: empty"
    rows = [f"  {d.name:36} {count(d.name)}" for d in sorted(POOL.iterdir()) if d.is_dir()]
    return "AI passage pool (ready to use):\n" + ("\n".join(rows) if rows else "  empty")
