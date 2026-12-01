"""Classify question stems into ACT question styles.

The same rules are applied to the reference form and to generated tests, so
the style mix of the two can be compared directly."""
from __future__ import annotations

import re

ENGLISH_RULES = [
    ("pattern", r"pattern"),
    ("placement", r"placed|best placement|placement for"),
    ("delete", r"delete"),
    ("add", r"considering adding|wants to add|if added"),
    ("revise", r"considering revising"),
    ("redundancy", r"redundant"),
    ("tone", r"\btone\b"),
    ("precision", r"clearest and most (precise|concise)|most precise"),
    ("transition", r"transition"),
    ("goal", r"given that all the choices|wants to|best accomplish|best (helps|emphasiz|conclud|introduc|support)|most (effectively|clearly) (build|lead|conclud|support)"),
    ("grammar", r"grammatically acceptable"),
]

READING_RULES = [
    ("point_of_view", r"point of view"),
    ("vocab", r"most nearly means"),
    ("literal", r"meant to be read"),
    ("comparison", r"compared to passage|both passages|authors of both|passage [ab] .*not included|elements of passage|passages? a and b"),
    ("paragraph_main", r"main (point|purpose|idea) of the .*paragraph|one main point of the"),
    ("main_idea", r"main (purpose|point|idea) of the passage|passage as a whole|primary purpose"),
    ("function", r"functions? to|serves? to|most likely (mentions|includes|describes|calls|uses)|in order to|differs from the rest"),
    ("summary", r"best summarizes|best captures"),
    ("relationship", r"relate to|relationship"),
    ("characterization", r"characteriz|best described as"),
    ("inference", r"inferred|suggests? that|most strongly suggests|would most likely|views? .* as"),
    ("detail", r"according to|which of the following details|highlight"),
]

SCIENCE_RULES = [
    ("viewpoint", r"\b(student|scientist|hypothes[ie]s)\s*\d|which of (the )?(students|scientists)|students? \d|scientists? \d|which (student|scientist)"),
    ("design", r"dependent variable|independent variable|held constant|control|in what order|intended|designed|most likely (released|placed|used) .* in order to|variable was|procedure"),
    ("claim", r"claim|consistent with|supported by|support (this|the)"),
    ("outside", r"suppose|assume|properly considered|which of the following explains|more acidic|sink or float"),
    ("interpolate", r"would most likely|most likely have|if .* had been|between"),
    ("trend", r"as .* (increased|decreased)|trend|linear region"),
    ("calculate", r"how many|total|ratio|average|fraction|percent|expression|mass of|moles|closest to"),
    ("read_data", r"based on (table|figure)|according to"),
]


def _classify(stem: str, rules) -> str:
    s = stem.lower()
    for name, pat in rules:
        if re.search(pat, s):
            return name
    return "other"


def english(stem: str) -> str:
    return _classify(stem, ENGLISH_RULES)


def reading(stem: str) -> str:
    return _classify(stem, READING_RULES)


def science(stem: str) -> str:
    return _classify(stem, SCIENCE_RULES)


def classify(section: str, stem: str) -> str:
    return {"english": english, "reading": reading, "science": science}.get(
        section, lambda s: "math")(stem)
