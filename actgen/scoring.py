"""Raw-to-scale conversion and composite scoring.

Generated forms are not statistically equated, so these tables (taken from
the score scale of the 2025-2026 practice form used as the reference) give an
estimate rather than an exact score."""
from __future__ import annotations

ENGLISH = {40: 36, 39: 35, 38: 35, 37: 33, 36: 31, 35: 29, 34: 28, 33: 27, 32: 26, 31: 25, 30: 24, 29: 23, 28: 22,
           27: 22, 26: 21, 25: 20, 24: 20, 23: 19, 22: 18, 21: 17, 20: 16, 19: 15, 18: 15, 17: 14, 16: 13, 15: 13,
           14: 12, 13: 11, 12: 11, 11: 10, 10: 10, 9: 10, 8: 9, 7: 8, 6: 7, 5: 7, 4: 6, 3: 5, 2: 3, 1: 2, 0: 1}
MATH = {41: 36, 40: 36, 39: 35, 38: 34, 37: 34, 36: 33, 35: 32, 34: 31, 33: 30, 32: 29, 31: 29, 30: 28, 29: 27,
        28: 27, 27: 26, 26: 25, 25: 24, 24: 23, 23: 22, 22: 21, 21: 20, 20: 19, 19: 19, 18: 18, 17: 17, 16: 17,
        15: 17, 14: 16, 13: 16, 12: 15, 11: 15, 10: 15, 9: 14, 8: 14, 7: 13, 6: 13, 5: 12, 4: 11, 3: 9, 2: 7, 1: 5, 0: 1}
READING = {27: 36, 26: 35, 25: 34, 24: 32, 23: 30, 22: 28, 21: 26, 20: 25, 19: 24, 18: 23, 17: 22, 16: 21, 15: 20,
           14: 18, 13: 17, 12: 16, 11: 15, 10: 14, 9: 13, 8: 12, 7: 12, 6: 11, 5: 10, 4: 9, 3: 7, 2: 5, 1: 3, 0: 1}
SCIENCE = {34: 36, 33: 35, 32: 34, 31: 33, 30: 32, 29: 31, 28: 30, 27: 29, 26: 28, 25: 27, 24: 26, 23: 25, 22: 25,
           21: 24, 20: 23, 19: 23, 18: 22, 17: 21, 16: 20, 15: 19, 14: 18, 13: 18, 12: 17, 11: 16, 10: 15, 9: 14,
           8: 12, 7: 12, 6: 11, 5: 10, 4: 9, 3: 7, 2: 6, 1: 3, 0: 1}
TABLES = {"english": ENGLISH, "math": MATH, "reading": READING, "science": SCIENCE}


def scale(section: str, raw: int) -> int:
    return TABLES[section][raw]


def score(test, answers: dict[str, dict[int, str]]) -> dict:
    """answers: section name -> {question number: letter}.  Returns raw/scale scores."""
    out = {}
    for sec in test.sections:
        given = answers.get(sec.name, {})
        raw = sum(1 for q in sec.all_questions() if q.scored and given.get(q.number, "").upper() == q.answer_letter)
        out[sec.name] = {"raw": raw, "scale": scale(sec.name, raw)}
    if all(k in out for k in ("english", "math", "reading")):
        out["composite"] = round((out["english"]["scale"] + out["math"]["scale"] + out["reading"]["scale"]) / 3)
    if "science" in out and "math" in out:
        out["stem"] = round((out["math"]["scale"] + out["science"]["scale"]) / 2)
    return out
