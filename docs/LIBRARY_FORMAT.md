# Reading passage library: format and writing rules

The Reading library holds complete, individually written passages. Each passage
is written as a whole, with its own nine questions. **Do not reuse sentences,
plots, structures, or stock phrases from other passages.** Every passage should
read like a different author wrote it.

## Files

One passage per file:
`actgen/data/library/<kind>/<id>.json`, where `<kind>` is one of

| position | kind | label |
|---|---|---|
| Passage I | `literary_narrative` | `LITERARY NARRATIVE` |
| Passage II | `informational_humanities` | `INFORMATIONAL` |
| Passage III | `paired_informational` | `INFORMATIONAL` |
| Passage IV | `informational_natural_science` | `INFORMATIONAL` |

```json
{
  "id": "lit-weather-log",
  "kind": "literary_narrative",
  "label": "LITERARY NARRATIVE",
  "intro": "This story, “Weather Log,” was written for this practice test.",
  "paragraphs": ["First paragraph ...", "Second paragraph ..."],
  "pair_split": 5,
  "questions": [
    {"stem": "...", "choices": ["CORRECT answer first", "wrong", "wrong", "wrong"]},
    {"stem": "...", "choices": ["a", "b", "c", "d"], "fixed": true, "answer": 3}
  ]
}
```

* `pair_split` (paired passages only) = number of paragraphs in Passage A;
  the rest are Passage B. Omit it for other kinds.
* List the **correct answer first**; the generator shuffles choices. Use
  `"fixed": true` plus `"answer": <0-3>` only when choices have a natural order
  (years, numbers, the confirms / suggests / partly supports / does not support
  scale).
* Write dialogue and quotations with typographic quotes “ ” and apostrophes ’
  so the JSON needs no escaping. Never put a straight `"` inside a string.
* Questions refer to paragraphs as “paragraph 4” or “the fourth paragraph” —
  the test shows paragraph numbers, not line numbers. Paired passages number
  paragraphs continuously through A and B, but a Passage B question may say
  “the third paragraph of Passage B”.
* Intro line: say the passage “was written for this practice test.” A
  one-sentence background note may follow (as on the real test).

## Length and difficulty targets (official 2025 form)

| kind | words | avg words/sentence | Flesch–Kincaid grade |
|---|---|---|---|
| literary_narrative | 750–900 | ~20 | 7–9 |
| informational_humanities | 700–850 | 25–30 | 12–14 |
| paired_informational (A+B total) | 750–900 | 25–30 | 12–14 |
| informational_natural_science | 600–750 | 22–26 | 12–14 |

Informational passages should sound like excerpts from serious nonfiction
books and magazines (think *The Atlantic*, *Smithsonian*, popular-science
books): long, well-built sentences, specific facts, some academic vocabulary.
Literary passages should be real literary fiction: a scene, characters with
inner lives, dialogue, an image or object that carries meaning, and an ending
that implies rather than states.

**Facts must be accurate.** Informational passages are about real, well-documented
history or science; use only facts you are confident of (names, dates, numbers).
If unsure of a detail, leave it out or state it more generally. The personal
Passage B of a paired set and all literary narratives are fiction.

## The nine questions, in this exact order

Each question's stem must be phrased so the style classifier
(`actgen/analysis/classify.py`) gives the style shown. Templates that work are
given; vary the wording around them. Wrong answers must be clearly wrong
on a careful reading but plausible to a careless one (the real test often uses
details that *are* in the passage but answer a different question).

### Passage I — literary_narrative
1. point_of_view — “The point of view from which the passage is told is best described as that of a:” (choices describe first/third person, present in the action or not, one character or many)
2. main_idea — “The passage as a whole can best be described as an exploration of:”
3. inference — “… most strongly suggests that …” or “It can reasonably be inferred that …”
4. other — “In paragraph N, [character]’s response to … can best be described as:” (note: *can best **be** described as*)
5. characterization — “In the passage, [character] is characterized as …”
6. detail — “According to the passage, …”
7. paragraph_main — “One main point of the [ordinal] paragraph is that:”
8. other — “In the passage, [X] is directly compared to:” (a simile in the text; wrong choices are other things mentioned in the passage)
9. inference — “The passage most strongly suggests that …” / “The last paragraph suggests that …”

### Passage II — informational_humanities (must contain one paragraph of the author’s personal reflection, first person, that differs in kind from the rest)
1. main_idea — “The main purpose of the passage is to:”
2. paragraph_main — “The main point of the [ordinal] paragraph is that:”
3. inference — “It can reasonably be inferred from the passage that …”
4. function — “The information in paragraph N primarily functions to:”
5. function — “The [ordinal] paragraph differs from the rest of the passage in that it:”
6. detail — “According to the passage, …”
7. other — “In the passage, the author compares [X] to:”
8. function — “The author most likely mentions [detail] in order to:”
9. vocab — “As it is used in paragraph N, the word *WORD* most nearly means:” (WORD must appear in paragraph N; choose a word with several meanings)

### Passage III — paired_informational (Passage A informational, Passage B a first-person personal essay on the same subject)
1. detail — “According to Passage A, …”
2. vocab — “As it is used in paragraph N, the word *WORD* most nearly means:”
3. summary — “Based on Passage A, which statement best captures …”
4. detail — “Which of the following details does the author of Passage B highlight as …”
5. paragraph_main — “In the context of Passage B, the main point of the [ordinal] paragraph is that …”
6. inference — “Based on Passage B, it can reasonably be inferred that …”
7. comparison — “Compared to Passage A, Passage B focuses more on:”
8. comparison — “Which of the following elements of Passage B is NOT included in Passage A?”
9. comparison — “The authors of both passages would most likely agree that …”

### Passage IV — informational_natural_science
1. relationship — “In the context of the passage, how does [finding] relate to [theory/idea]?” (use `fixed` with choices in the order: confirms / suggests it is accurate / supports it in some ways but not others / does not support)
2. summary — “Which of the following statements best summarizes … as it is presented in the [ordinal] paragraph?”
3. paragraph_main — “The main purpose of the [ordinal] paragraph is to:”
4. detail — “According to the passage, …”
5. function — “In the context of the passage, the statement in paragraph N that … mainly serves to:”
6. detail — “According to the passage, …”
7. other — “In the context of the passage, the detail that … provides support for the claim that:”
8. detail — “According to the passage, …”
9. literal — “Based on the passage, the phrase “PHRASE” (paragraph N) is most likely meant to be read:” (PHRASE must appear verbatim; choices: “literally; …” ×2 and “figuratively; …” ×2)

**Classifier pitfalls.** The classifier checks rules in this order:
point_of_view, vocab (“most nearly means”), literal (“meant to be read”),
comparison (“compared to passage”, “both passages”, “passages a and b”),
paragraph_main (“main point/purpose/idea of the … paragraph”), main_idea
(“main purpose of the passage”, “passage as a whole”), function (“functions
to”, “serves to”, “most likely mentions/includes/describes”, “in order to”,
“differs from the rest”), summary (“best summarizes”, “best captures”),
relationship (“relate to”, “relationship”), characterization (“characteriz”,
“best described as”), inference (“inferred”, “suggests”, “would most likely”,
“view(s) … as”), detail (“according to”, “which of the following details”,
“highlight”). So: never put “suggest”, “infer”, “view”, “relate”,
“characterize”, “serves”, “most likely” or “in order to” in a detail or
“other” stem, and don’t write “main point of the passage” in a question that is
meant to be a detail.

## Check your work

```
python -m actgen.reading.check_library actgen/data/library/<kind>/<id>.json
```

must print `OK` for every passage. Fix every problem it reports.
