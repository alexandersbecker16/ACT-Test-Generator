# ACT Test Generator

Generates complete, full-length ACT-style practice tests (English, Mathematics,
Reading, and Science). **No API calls and no usage tokens**: English, Math and
Science are composed at run time from rules and models, and Reading passages
come from a library of individually written passages (optionally topped up by
a free language model running on your own computer). Pure Python standard
library; one test takes well under a second.

```
python -m actgen --seed 42 --pdf
# seed 42: wrote out/act_practice_42.html, out/act_practice_42_answer_key.html,
#          out/act_practice_42.md, ..., out/act_practice_42.pdf
```

Each form matches the 2025–2026 Enhanced ACT layout: 50 English questions
(35 min), 45 Math (50 min), 36 Reading (40 min), and an optional 40 Science
(40 min), with the same unscored field-test positions, reporting categories,
and score scale. See [`docs/CALIBRATION.md`](docs/CALIBRATION.md) for how the
style and difficulty were matched against an official practice form.

## How each section is generated

| Section | What is generated | How |
|---|---|---|
| **English** | 6 essays (profile, local history, personal narrative, argument, nature, craft) with underlined items | A random "world" (person, field, town, dates, obstacle, outcome) is realized through sentence templates that mark testable *slots*. Each slot knows its correct form and **derives errors by rule**: verb agreement and tense from a conjugation engine, comma splices and fused sentences at clause joins, broken nonessential-clause punctuation, pronoun case, apostrophes, informal or imprecise word choices, redundant phrasing, illogical transitions. Passage-level items (add a sentence, delete a phrase, sentence placement with Points A–D, writer's purpose) come from paragraph metadata. |
| **Math** | 45 problems on the reference form's topic ramp | 50 parameterized generators draw new numbers, compute the answer exactly (with `fractions`), and build distractors from the specific mistakes students make (sign errors, inverted ratios, missing a step, unsimplified radicals). The key's position is randomized. |
| **Reading** | Literary narrative, informational (humanities), paired passages, informational (natural science) | Passages come from a library of complete, individually written passages (see below), each with nine questions in the reference form's question order for that passage (point of view, main idea, paragraph function, detail, inference, vocabulary in context, comparison, figurative language). Every library passage is checked by `python -m actgen.reading.check_library`. |
| **Science** | 2 data-representation, 1 conflicting-viewpoints, 4 research-summary passages | Experiments are run on small models of real phenomena (enzyme activity, pendulums, seedling growth, brine-shrimp hatching, ...) with realistic noise to produce tables and SVG graphs. Questions are computed from the data (trends, interpolation, ratios, averages, controlled and dependent variables, predictions). Viewpoint questions are computed from a claim matrix. |

## Where Reading passages come from

| `--reading-source` | What you get |
|---|---|
| `auto` (default) | Hand-written library passages you have not seen yet. Once a passage type is used up, a local model if one is running, otherwise the rule-based composer. |
| `library` | Always the hand-written library (passages may repeat once it is used up). |
| `local` | New passages written by a model on your own computer via [Ollama](https://ollama.com); each one must pass the same checks as the library before it is used. |
| `procedural` | The rule-based composer (combines a plot, setting and narrator; curated facts for nonfiction). |

Without `--seed`, used library passages are remembered in `~/.actgen/used.json`
so you do not see the same passage twice; `--library-status` shows what is left
and `--reset-library` clears the history. With `--seed`, the form is
reproducible and nothing is recorded.

To use a local model (free, no account, runs offline after the download):

```
bash tools/setup_local_model.sh          # installs Ollama if needed and downloads qwen2.5:7b (~4.7 GB)
python -m actgen --reading-source local --sections reading
```

On macOS or Windows, install the Ollama app from https://ollama.com first; the
script then just runs `ollama pull qwen2.5:7b`. Any instruction-tuned model
works (`--model llama3.1:8b`, or a larger one if your computer can run it).

Small models can't write a whole ACT passage plus nine good questions in one
reply, so the generator works in small steps (`actgen/reading/local_steps.py`):
it plans the passage, writes it paragraph by paragraph, and writes each
question in its own request. The code fixes each question's stem and
paragraph reference, and every question is answered blind twice, with the
choices shuffled, before it is kept. On a 4-core CPU without a GPU this
takes about 8-10 minutes per passage; a recent Mac or a computer with a GPU
is several times faster.

**Quality:** model-written passages are clearly weaker than the hand-written
library. Expect plainer prose, occasional factual errors in the nonfiction
passages (a 7-billion-parameter model does not reliably know dates and
figures), and now and then a question with two defensible answers. Use them
for extra practice once the library is used up, not as a substitute for it.

To add passages to the library, follow [`docs/LIBRARY_FORMAT.md`](docs/LIBRARY_FORMAT.md).

## Usage

```
python -m actgen                          # random seed, HTML + Markdown + JSON in ./out
python -m actgen --seed 7 --pdf           # reproducible form + PDF (needs wkhtmltopdf)
python -m actgen --sections english,math  # only some sections
python -m actgen --compare --runs 30      # compare generated forms with the reference profile
```

From Python:

```python
from actgen import generate
from actgen.scoring import score

test = generate(seed=7)
for q in test.sections[1].questions[:3]:
    print(q.number, q.stem, q.choices, q.answer_letter)

score(test, {"english": {1: "A", 2: "G"}, "math": {}, "reading": {}, "science": {}})
```

Output files:

* `act_practice_<seed>.html` / `.pdf`: print-ready booklet with true underlines, boxed numbers and graphs
* `act_practice_<seed>_answer_key.html` / `.pdf`: key, reporting categories, raw-to-scale table, English explanations
* `.md`: plain Markdown version (underlined portions shown as **[n] text**)
* `.json`: the full structured test, for building other front ends

## Layout

```
actgen/
  generator.py          generate(seed) -> Test
  model.py              Test / Section / Passage / Question / Figure
  lang/                 morphology (conjugation, pronouns, articles) and word banks
  english/              slot grammar, genre templates, fact models, item engine
  math/                 parameterized item generators and the 45-slot plan
  reading/              story engine, topic banks, passage/question builders
  science/              experiment models, datasets, viewpoint claim matrices
  render/               HTML (with SVG charts) and Markdown renderers
  analysis/             readability, question-style classifier, reference comparison
  scoring.py            raw-to-scale conversion, composite and STEM scores
  data/reference_profile.json   numbers derived from the reference form (no ACT text)
tools/build_reference_profile.py
tests/                  structure, determinism, math-correctness and calibration tests
```

## Tests

```
python -m unittest -v
```

## Notes

* Scores are estimates. Generated forms are not statistically equated, so the
  raw-to-scale table borrowed from the reference form is approximate.
* "ACT" is a registered trademark of ACT Education Corp., which does not
  endorse this project. No ACT test content is included in this repository.
