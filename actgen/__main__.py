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
from pathlib import Path

from .generator import generate
from .render import html, markdown


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="actgen", description="Generate a full ACT practice test (no API or usage tokens needed).")
    ap.add_argument("--seed", type=int, default=None, help="seed for a reproducible form")
    ap.add_argument("--out", default="out", help="output directory")
    ap.add_argument("--formats", default="html,md,json", help="comma-separated: html, md, json")
    ap.add_argument("--pdf", action="store_true", help="also write PDFs with wkhtmltopdf")
    ap.add_argument("--sections", default="english,math,reading,science")
    ap.add_argument("--reading-source", default="auto", choices=["auto", "library", "local", "procedural"],
                    help="where Reading passages come from: auto (unused hand-written passages, then a local model "
                         "if running, then rule-based), library, local (Ollama on this computer), or procedural")
    ap.add_argument("--model", default=None, help="local model name for --reading-source local/auto (default llama3.1:8b)")
    ap.add_argument("--ollama-url", default=None, help="Ollama server URL (default http://localhost:11434)")
    ap.add_argument("--library-status", action="store_true", help="show how many unused library passages remain")
    ap.add_argument("--reset-library", action="store_true", help="forget which library passages have been used")
    ap.add_argument("--compare", action="store_true", help="print a style/difficulty comparison with the reference form")
    ap.add_argument("--runs", type=int, default=10, help="number of forms to average when comparing")
    args = ap.parse_args(argv)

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

    test = generate(args.seed, tuple(args.sections.split(",")), reading_source=args.reading_source,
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
    print(f"seed {test.seed}: wrote " + ", ".join(str(out / w) for w in written))


if __name__ == "__main__":
    main()
