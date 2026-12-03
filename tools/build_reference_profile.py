"""Build actgen/data/reference_profile.json from an official practice form.

Usage:
    python tools/build_reference_profile.py QUESTIONS.pdf [ANSWER_KEY.pdf]

Only derived statistics (counts, lengths, readability, style mix) are written.
No passage or question text from the source form is stored in the repository.
Requires the `pdftotext` command-line tool (poppler-utils).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from actgen.analysis import classify, textstats  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "actgen" / "data" / "reference_profile.json"

SECTION_MARKERS = [
    ("english", "ENGLISH TEST", "END OF TEST 1"),
    ("math", "MATHEMATICS TEST", "END OF TEST 2"),
    ("reading", "READING TEST", "END OF TEST 3"),
    ("science", "SCIENCE TEST", "END OF TEST 4"),
]

NOISE = re.compile(r"GO ON TO THE NEXT PAGE|©\d{4}|ACT Education Corp|QU0000|DO YOUR FIGURING|^\s*\d\s*$")


def pdftotext(path: str, layout: bool) -> str:
    args = ["pdftotext"] + (["-layout"] if layout else []) + [path, "-"]
    return subprocess.run(args, capture_output=True, text=True, check=True).stdout


def slice_section(text: str, start: str, end: str) -> str:
    i = text.index(start)
    j = text.index(end, i)
    return text[i:j]


def parse_questions(section_text: str, expected: int) -> list[dict]:
    """Pull question stems and options out of the raw (non-layout) text."""
    lines = [l for l in section_text.splitlines() if not NOISE.search(l)]
    qs: dict[int, dict] = {}
    cur = None
    mode = None
    for line in lines:
        m = re.match(r"^\s*(\d{1,2})\.\s+(.*)$", line)
        if m and 1 <= int(m.group(1)) <= expected and int(m.group(1)) not in qs:
            n = int(m.group(1))
            cur = {"n": n, "stem": m.group(2), "options": []}
            qs[n] = cur
            mode = "stem"
            continue
        o = re.match(r"^\s*([A-DFGHJ])\.\s+(.*)$", line)
        if o and cur is not None:
            cur["options"].append(o.group(2))
            mode = "opt"
            continue
        if cur is None or not line.strip():
            continue
        if mode == "stem" and len(cur["stem"]) < 400:
            cur["stem"] += " " + line.strip()
        elif mode == "opt" and cur["options"] and len(cur["options"]) < 4:
            cur["options"][-1] += " " + line.strip()
    return [qs[k] for k in sorted(qs)]


def english_passages(layout_text: str) -> list[str]:
    sec = slice_section(layout_text, "ENGLISH TEST", "END OF TEST 1")
    chunks = re.split(r"\n\s*PASSAGE [IVX]+\s*\n", sec)[1:]
    out = []
    for ch in chunks:
        keep = []
        for line in ch.splitlines():
            if NOISE.search(line):
                continue
            left = line[:62].rstrip()
            if re.fullmatch(r"\s*[\d\s\[\]]*", left):
                continue
            if re.match(r"\s*\d{1,2}\.\s", left) or re.match(r"\s*[A-DFGHJ]\.\s", left):
                continue
            keep.append(left.strip())
        out.append(" ".join(keep))
    return out


def reading_passages(raw: str) -> list[str]:
    sec = slice_section(raw, "READING TEST", "END OF TEST 3")
    parts = re.split(r"\nPassage [IVX]+\n", sec)[1:]
    out = []
    for p in parts:
        body = re.split(r"\n\s*1?\d\.\s|\n\s*[23]\d\.\s", p)[0]
        body = re.sub(r"\n\d{1,2}\s", "\n", body)            # line numbers
        body = re.sub(r"-\n", "", body)
        body = "\n".join(l for l in body.splitlines()
                         if not NOISE.search(l) and not re.search(r"©|adapted from|is from the|Used by permission", l))
        out.append(body)
    return out


def main(qpdf: str, keypdf: str | None) -> None:
    raw = pdftotext(qpdf, layout=False)
    layout = pdftotext(qpdf, layout=True)
    profile: dict = {"source": Path(qpdf).name, "sections": {}}
    expected = {"english": 50, "math": 45, "reading": 36, "science": 40}

    for name, start, end in SECTION_MARKERS:
        qs = parse_questions(slice_section(raw, start, end), expected[name])
        styles = Counter(classify.classify(name, q["stem"]) for q in qs)
        profile["sections"][name] = {
            "questions_parsed": len(qs),
            "stem_words_mean": textstats.mean(len(textstats.words(q["stem"])) for q in qs),
            "option_words_mean": textstats.mean(
                len(textstats.words(o)) for q in qs for o in q["options"]),
            "styles": dict(styles),
        }

    eng = english_passages(layout)
    profile["sections"]["english"]["passages"] = [textstats.stats(p) for p in eng]
    rd = reading_passages(raw)
    profile["sections"]["reading"]["passages"] = [textstats.stats(p) for p in rd]

    # Structural facts read off the form by hand (no text reproduced).
    profile["structure"] = {
        "english": {"time_min": 35, "questions": 50, "scored": 40,
                    "unscored": list(range(41, 51)),
                    "questions_per_passage": [10, 5, 10, 10, 5, 10],
                    "categories": {"POW": 15, "KLA": 8, "CSE": 17}},
        "math": {"time_min": 50, "questions": 45, "scored": 41,
                 "unscored": [7, 16, 29, 40],
                 "categories": {"PHM": 25, "IES": 16},
                 "topics": [
                     ["mean_missing_value", 1], ["venn_count", 1], ["probability_interpretation", 2],
                     ["isosceles_angle", 1], ["factor_quadratic", 1], ["matrix_scalar", 1],
                     ["common_divisor_groups", 2], ["radical_simplify", 2], ["literal_equation", 2],
                     ["unit_rate_conversion", 2], ["evaluate_quadratic_model", 2], ["probability_primes", 2],
                     ["trig_ratio", 2], ["system_special_case", 3], ["binomial_cube", 3],
                     ["ratio_partition", 2], ["polynomial_subtract", 2], ["complex_roots", 3],
                     ["arithmetic_nth_term", 2], ["similar_shadows", 2], ["rectangle_pythagorean", 3],
                     ["ratio_unit_conversion", 3], ["exponential_estimate", 3], ["degrees_to_radians", 2],
                     ["function_transformation", 2], ["solve_for_variable_root", 3],
                     ["conditional_probability_table", 3], ["inscribed_hexagon", 3],
                     ["arithmetic_series_salary", 3], ["circle_line_points", 4], ["triangle_side_order", 3],
                     ["fraction_whole", 3], ["quadrilateral_angles", 3], ["recursive_sequence", 3],
                     ["integers_between", 4], ["probability_rules", 3], ["polynomial_zeros", 4],
                     ["median_frequency", 3], ["mean_frequency_sample", 3], ["root_domain", 4],
                     ["max_expression_bounds", 4], ["std_dev_compare", 3], ["cylinder_displacement", 4],
                     ["composition_table", 4], ["expected_value", 4]]},
        "reading": {"time_min": 40, "questions": 36, "scored": 27,
                    "unscored": list(range(1, 10)),
                    "passage_types": ["literary_narrative", "informational_humanities",
                                      "paired_informational", "informational_natural_science"],
                    "categories": {"KID": 13, "CS": 9, "IKI": 5}},
        "science": {"time_min": 40, "questions": 40, "scored": 34,
                    "unscored": list(range(29, 35)),
                    "passages": [
                        {"type": "data_representation", "questions": 5, "tables": 3, "figures": 1},
                        {"type": "conflicting_viewpoints", "questions": 6, "viewpoints": 4, "figures": 0},
                        {"type": "research_summaries", "questions": 6, "experiments": 2, "tables": 2},
                        {"type": "research_summaries", "questions": 6, "experiments": 2, "tables": 1, "figures": 2},
                        {"type": "data_representation", "questions": 5, "tables": 1, "figures": 1},
                        {"type": "research_summaries", "questions": 6, "experiments": 3, "figures": 3},
                        {"type": "research_summaries", "questions": 6, "experiments": 2, "tables": 2, "figures": 1}],
                    "categories": {"IOD": 16, "SIN": 9, "EMI": 9}},
    }

    if keypdf:
        key = pdftotext(keypdf, layout=True)
        letters = re.findall(r"^\s{2,6}(\d{1,2})\s+([A-DFGHJ])\b", key, re.M)
        dist = Counter(l for _, l in letters)
        profile["answer_letter_distribution"] = dict(sorted(dist.items()))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(profile, indent=2))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
