# English passage library: format and writing rules

Each English passage is a complete, individually written essay with its own
underlined portions and questions, modeled on the ACT English test. **Every
passage must be original in subject, structure and voice. Do not reuse
sentences, plots or stock phrasing from other passages.**

## File

One passage per file: `actgen/data/library/english/<id>.json`

```json
{
  "id": "eng-a-mary-anning",
  "title": "The Fossil Hunter of Lyme Regis",
  "genre": "profile",
  "length": "long",
  "paragraphs": [
    "Mary Anning was born in 1799 in Lyme Regis, ⟦U 1|a town on the southern coast of England⟧ ...",
    "... ⟦PT A⟧ ... ⟦BOX 7⟧ ..."
  ],
  "questions": [
    {"stem": "Which choice makes the sentence most grammatically acceptable?",
     "choices": ["NO CHANGE", "...", "...", "..."], "answer": 2, "category": "CSE",
     "explanation": "The nonessential phrase must be set off by commas on both sides."}
  ]
}
```

* `length`: `"long"` = exactly **10 questions**, 280–360 words of essay text;
  `"short"` = exactly **5 questions**, 190–260 words.
* `genre`: a free label (profile, history, narrative, nature, argument, …).
* Use typographic quotes “ ” and apostrophes ’ in all text; never a straight `"`
  inside a string.
* `answer` is the index (0–3) of the correct choice. **Vary it**: across a
  passage the correct answers should be spread over all four positions, and
  NO CHANGE should be correct for roughly 1 in 5 underlined items.
* `explanation`: one sentence saying why the answer is right (shown in the
  answer key).

### Markup inside paragraphs (numbers are local: 1 … 10 or 1 … 5)

* `⟦U k|underlined text⟧` — the underlined portion for question k, exactly as
  printed in the passage (it may contain an error, or be correct, in which case
  NO CHANGE is the answer).
* `⟦BOX k⟧` — a numbered box marking a spot (used for “add a sentence here”
  questions, placed right after the sentence in question).
* `⟦PT A⟧ ⟦PT B⟧ ⟦PT C⟧ ⟦PT D⟧` — the four candidate points for a
  sentence-placement question (all four must appear).
* Placement questions and whole-passage (purpose) questions have **no** `⟦U⟧` or
  `⟦BOX⟧` marker. Every other question k has exactly one marker numbered k.
* Questions are listed in order 1 … n and markers appear in the passage in
  the same order (purpose questions come last).

## Question types (use these stems word for word)

| style | category | stem (and extra fields) | first choice |
|---|---|---|---|
| grammar | CSE | `Which choice makes the sentence most grammatically acceptable?` | `NO CHANGE` |
| transition | POW | `Which choice provides the most logical transition at this point in the essay?` or `Which transition word or phrase is most logical in context?` | `NO CHANGE` |
| redundancy | KLA | `Which choice is least redundant in context?` | `NO CHANGE` |
| precision | KLA | `Which choice is clearest and most precise in context?` | `NO CHANGE` |
| tone | KLA | `Which choice most effectively maintains the essay’s tone?` | `NO CHANGE` |
| pattern | KLA | `Which choice best maintains the stylistic pattern of descriptions established earlier in the sentence?` | `NO CHANGE` |
| revise | KLA | `The writer is considering revising the underlined portion to “…”. Should the writer make this revision?` (choices: Yes/No, because …) | — |
| goal | POW | `Given that all the choices are accurate, which one best [states the goal]?` (e.g. `…best introduces the paragraph’s main idea?`, `…best concludes the essay by …?`) | — |
| delete | POW | `If the writer were to delete the underlined portion (adjusting the punctuation as needed), the paragraph would primarily lose:` | — |
| add | POW | stem `At this point, the writer is considering adding the following accurate sentence:`, `"quote": "<the sentence>"`, `"stem_after": "Should the writer make this addition here?"` (choices: Yes, because… ×2 / No, because… ×2); marker `⟦BOX k⟧` | — |
| placement | POW | stem `The writer wants to add the following sentence to the essay:`, `"quote": "<sentence>"`, `"stem_after": "The sentence would most logically be placed at:"`, choices `"Point A in Paragraph 2."` … `"Point D in Paragraph 4."`; needs ⟦PT A⟧–⟦PT D⟧ in the text | — |
| purpose (whole) | POW | `Suppose the writer’s primary purpose had been to [goal]. Would this essay accomplish that purpose?`, `"whole": true`, choices Yes, because… ×2 / No, because… ×2; always the last question | — |

**Grammar (CSE) items** must test the conventions the ACT tests: comma use
with nonessential elements and introductory phrases, semicolons and colons,
comma splices and fragments, subject–verb agreement, verb tense and form,
pronoun case and agreement, apostrophes and possessives, modifier placement,
parallel structure, comparative/superlative forms, and idioms. The three wrong
choices should be plausible errors of the same kind (e.g. four punctuation
variants of the same words).

## Required mix per passage

| length | POW | KLA | CSE |
|---|---|---|---|
| long, variant 1 | 4 | 2 | 4 |
| long, variant 2 | 3 | 2 | 5 |
| short | 2 | 1 | 2 |

A good long passage: 4–5 grammar items, 1 transition, 2 KLA items (two
different types), and 2–3 of goal / delete / add / placement / purpose. A good
short passage: 2 grammar items, 1 KLA item, 2 POW items. Across your set, use
every question type at least once.

## Writing quality and difficulty

The official form's English essays average ~280 words, ~22 words per
sentence, Flesch–Kincaid grade ~12, with about 28% of words seven letters or
longer: mature, informative magazine-style prose (profiles of real people,
histories of places, inventions and institutions, science and nature,
personal narratives, arguments). Nonfiction must use only facts you are sure
of. Errors appear **only** in underlined portions; everything else must be
correct, polished English.

## Check your work

```
python -m actgen.reading.check_library actgen/data/library/english/<id>.json
```

must print `OK` for every file. Fix every problem it reports.
