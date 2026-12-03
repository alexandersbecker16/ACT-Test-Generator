"""Command-line interface.

    python -m actgen                       # random form, HTML + Markdown + JSON in ./out
    python -m actgen --seed 42 --pdf       # reproducible form, also a PDF (needs wkhtmltopdf)
    python -m actgen --compare --runs 20   # compare generated tests with the reference profile
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from .generator import generate
from .render import html, markdown


def pregenerate(n: int, model: str, url: str) -> None:
    """Write n tests' worth of AI passages into the pool (each saved as soon as it is finished)."""
    import random
    from . import ai_pool, ai_setup
    from .english import ai as eng_ai
    from .english.engine import SLOT_MIX
    from .reading import library, local_model
    if not ai_setup.ensure(model, url):
        print("The open-weight model is not available.")
        return
    rng = random.Random()
    call = lambda msgs, as_json: local_model._call(url, model, msgs, 1800, as_json)
    # fill every passage type up to n; a rerun after an interruption only writes what is missing
    from collections import Counter
    ai_pool.restore()
    eng_need = Counter(ai_pool.english_key(length, mix) for length, mix in SLOT_MIX)
    for t in range(1, n + 1):
        for pos, kind in enumerate(library.KINDS):
            if ai_pool.count(kind) >= t:
                continue
            print(f"[test {t}/{n}] Reading passage {pos + 1}/4 ({kind})", flush=True)
            item = local_model.write_passage(pos, rng, model=model, url=url)
            if item:
                ai_pool.put(kind, item)
        for (length, mix) in dict.fromkeys(SLOT_MIX):
            key = ai_pool.english_key(length, mix)
            while ai_pool.count(key) < t * eng_need[key]:
                print(f"[test {t}/{n}] English {length} passage ({key})", flush=True)
                item = None
                for _ in range(4):
                    item = eng_ai.write_passage(length, mix, rng, call, avoid_topics=ai_pool.topics("english"))
                    if item:
                        break
                if item:
                    ai_pool.put(key, item)
                else:
                    print("  could not finish this passage; moving on", flush=True)
                    break
    print(ai_pool.summary())


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="actgen", description="Generate a full ACT practice test (no API or usage tokens needed).")
    ap.add_argument("--seed", type=int, default=None, help="seed for a reproducible form")
    ap.add_argument("--out", default="out", help="output directory")
    ap.add_argument("--formats", default="html,md,json", help="comma-separated: html, md, json")
    ap.add_argument("--pdf", action="store_true", help="also write PDFs with wkhtmltopdf")
    ap.add_argument("--sections", default="english,math,reading,science")
    ap.add_argument("--passages", choices=["library", "ai", "mixed", "rules"], default=None,
                    help="where English and Reading passages come from: library (hand-written by Claude, instant), "
                         "ai (written by the open-weight model on this computer), mixed (library until used up, then "
                         "ai), rules (rule-based composer). Asked interactively if omitted in a terminal.")
    ap.add_argument("--reading-source", default=None, choices=["auto", "library", "local", "procedural"],
                    help=argparse.SUPPRESS)
    ap.add_argument("--setup-ai", action="store_true",
                    help="download and start the open-weight model (stored in ./models, not in git)")
    ap.add_argument("--ai-status", action="store_true", help="show whether the open-weight model is ready")
    ap.add_argument("--pregenerate-ai", type=int, metavar="N", default=0,
                    help="have the open-weight model write N tests' worth of English and Reading passages now "
                         "(saved in ./models/ai_pool; later --passages ai runs use them instantly)")
    ap.add_argument("--model", default=None, help="open-weight model to use with --passages ai/mixed (default qwen2.5:7b)")
    ap.add_argument("--ollama-url", default=None, help="Ollama server URL (default http://localhost:11434)")
    ap.add_argument("--library-status", action="store_true", help="show how many unused library passages remain")
    ap.add_argument("--reset-library", action="store_true", help="forget which library passages have been used")
    ap.add_argument("--compare", action="store_true", help="print a style/difficulty comparison with the reference form")
    ap.add_argument("--runs", type=int, default=10, help="number of forms to average when comparing")
    args = ap.parse_args(argv)

    from . import ai_setup
    if args.setup_ai or args.ai_status:
        from . import ai_pool
        if args.setup_ai:
            ai_setup.ensure(args.model or ai_setup.DEFAULT_MODEL, args.ollama_url or ai_setup.DEFAULT_URL)
        print(ai_setup.status(args.model or ai_setup.DEFAULT_MODEL, args.ollama_url or ai_setup.DEFAULT_URL))
        print(ai_pool.summary())
        return

    if args.pregenerate_ai:
        pregenerate(args.pregenerate_ai, args.model or ai_setup.DEFAULT_MODEL, args.ollama_url or ai_setup.DEFAULT_URL)
        return

    if args.library_status or args.reset_library:
        from .reading import library
        if args.reset_library:
            library.state_path().unlink(missing_ok=True)
            print("library usage history cleared")
        from .english import library as elib
        for kind in library.KINDS:
            print(f"reading {kind:32} {library.remaining(kind):3} unused of {len(library.load(kind))}")
        print(f"english {'passages':32} {elib.remaining():3} unused of {len(elib.load())}")
        return

    if args.compare:
        from .analysis import compare
        compare.main(runs=args.runs, seed=args.seed or 1)
        return

    passages = args.passages
    if passages is None and args.reading_source is None and sys.stdin.isatty() and sys.stdout.isatty():
        print("Where should the English and Reading passages come from?\n"
              "  1) library - written by Claude, checked against the official form (instant)  [default]\n"
              "  2) ai      - written by the open-weight model on this computer (several minutes per passage)\n"
              "  3) mixed   - library passages you have not seen yet, then ai once they run out")
        choice = input("Choose 1, 2 or 3: ").strip()
        passages = {"2": "ai", "3": "mixed"}.get(choice, "library")
    source = args.reading_source or {"library": "library", "ai": "local", "mixed": "auto", "rules": "procedural",
                                     None: "library"}[passages]
    if source in ("local", "auto"):
        model, url = args.model or ai_setup.DEFAULT_MODEL, args.ollama_url or ai_setup.DEFAULT_URL
        if not ai_setup.ensure(model, url):
            print("The open-weight model is not available; using library passages instead.")
            source = "library"
    from . import ai_pool
    ai_pool.restore()                    # passages held by an interrupted earlier run go back in the pool
    test = generate(args.seed, tuple(args.sections.split(",")), reading_source=source,
                    model=args.model, url=args.ollama_url)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = f"act_practice_{test.seed}"
    fmts = set(args.formats.split(","))
    written = []
    if "html" in fmts or args.pdf:
        (out / f"{stem}.html").write_text(html.booklet(test), encoding="utf-8")
        (out / f"{stem}_answer_key.html").write_text(html.answer_key(test), encoding="utf-8")
        written += [f"{stem}.html", f"{stem}_answer_key.html"]
    if "md" in fmts:
        (out / f"{stem}.md").write_text(markdown.booklet(test), encoding="utf-8")
        (out / f"{stem}_answer_key.md").write_text(markdown.answer_key(test), encoding="utf-8")
        written += [f"{stem}.md", f"{stem}_answer_key.md"]
    if "json" in fmts:
        (out / f"{stem}.json").write_text(json.dumps(test.to_dict(), indent=1, ensure_ascii=False), encoding="utf-8")
        written.append(f"{stem}.json")
    if args.pdf:
        exe = shutil.which("wkhtmltopdf")
        if not exe:
            print("wkhtmltopdf not found; skipping PDF")
        else:
            for name in (stem, f"{stem}_answer_key"):
                subprocess.run([exe, "--quiet", "--enable-local-file-access", str(out / f"{name}.html"),
                                str(out / f"{name}.pdf")], check=False)
                written.append(f"{name}.pdf")
    ai_pool.commit()                     # only now are the AI passages this test used removed from the pool
    print(f"seed {test.seed}: wrote " + ", ".join(str(out / w) for w in written))


if __name__ == "__main__":
    main()
