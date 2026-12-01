"""Data model for a generated test."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any

ODD_LETTERS = "ABCD"
EVEN_LETTERS = "FGHJ"


def letters_for(number: int) -> str:
    return ODD_LETTERS if number % 2 == 1 else EVEN_LETTERS


@dataclass
class Question:
    stem: str
    choices: list[str]
    answer: int                      # index into choices
    category: str                    # ACT reporting category (POW, CSE, A, IES, KID, IOD, ...)
    style: str                       # generator's own label for the question style
    difficulty: int = 2              # 1 (easy) .. 5 (hard)
    explanation: str = ""
    number: int = 0
    scored: bool = True
    quote: str | None = None         # boxed sentence quoted under the stem (English/Reading)
    table: list[list[str]] | None = None   # small table shown with the stem
    stem_after: str | None = None    # text shown after the quote/table (e.g. "Should the writer...")
    meta: dict[str, Any] = field(default_factory=dict)

    @property
    def answer_letter(self) -> str:
        return letters_for(self.number)[self.answer]


@dataclass
class Figure:
    kind: str                        # "table", "bar", "line", "scatter"
    title: str
    columns: list[str] = field(default_factory=list)
    rows: list[list[Any]] = field(default_factory=list)
    x_label: str = ""
    y_label: str = ""
    series: list[dict] = field(default_factory=list)   # for charts: {"name":..., "points":[(x,y),...]}
    note: str = ""


@dataclass
class Passage:
    title: str
    label: str = ""                  # e.g. "LITERARY NARRATIVE"
    intro: str = ""                  # italic source line / introduction
    paragraphs: list[str] = field(default_factory=list)   # may contain markup, see render
    blocks: list[Any] = field(default_factory=list)       # science: ordered text/figure blocks
    questions: list[Question] = field(default_factory=list)
    kind: str = ""
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass
class Section:
    name: str
    title: str
    minutes: int
    directions: str
    passages: list[Passage] = field(default_factory=list)
    questions: list[Question] = field(default_factory=list)   # passage-less sections (math)

    def all_questions(self) -> list[Question]:
        if self.passages:
            return [q for p in self.passages for q in p.questions]
        return list(self.questions)


@dataclass
class Test:
    seed: int
    sections: list[Section]

    def to_dict(self) -> dict:
        return asdict(self)
