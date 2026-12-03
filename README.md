# ACT Test Generator

Generates complete, full-length ACT-style practice tests (English, Mathematics,
Reading, and Science). **No API calls and no usage tokens**: Math and
Science are composed at run time from rules and models, and English and Reading
passages come from libraries of individually written passages (Reading can be
topped up by a free language model running on your own computer). Pure Python standard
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
| **English** | 6 essays (4 long with 10 questions, 2 short with 5) with underlined items | Essays come from a library of 60 individually written passages (profiles, histories, narratives, science, arguments), each with its own underlined portions and questions and the reference form's category mix (`docs/ENGLISH_LIBRARY_FORMAT.md`). If the library cannot fill a section, a rule-based composer builds one instead. |
| **Math** | 45 problems on the reference form's topic ramp | 50 parameterized generators draw new numbers, compute the answer exactly (with `fractions`), and build distractors from the specific mistakes students make (sign errors, inverted ratios, missing a step, unsimplified radicals). The key's position is randomized. |
| **Reading** | Literary narrative, informational (humanities), paired passages, informational (natural science) | Passages come from a library of complete, individually written passages (see below), each with nine questions in the reference form's question order for that passage (point of view, main idea, paragraph function, detail, inference, vocabulary in context, comparison, figurative language). Every library passage is checked by `python -m actgen.reading.check_library`. |
| **Science** | 2 data-representation, 1 conflicting-viewpoints, 4 research-summary passages | Experiments are run on small models of real phenomena (enzyme activity, pendulums, seedling growth, brine-shrimp hatching, ...) with realistic noise to produce tables and SVG graphs. Questions are computed from the data (trends, interpolation, ratios, averages, controlled and dependent variables, predictions). Viewpoint questions are computed from a claim matrix. |

## Choosing where passages come from: library or AI

English and Reading passages can come from two sources, and you can switch
between them each time you generate a test:

| `--passages` | What you get |
|---|---|
| `library` (default) | Passages written by Claude and checked against the official form: 100 English essays and 73 Reading passages, enough for about 15 different tests. Instant. |
| `ai` | New passages written on the spot by a free **open-weight model running on your own computer** (Qwen2.5-7B through [Ollama](https://ollama.com)). Unlimited, but several minutes per passage, and less polished than the library. |
| `mixed` | Library passages you have not seen yet; once they run out, AI-written ones. |
| `rules` | The original rule-based composer (fast, but passages are recombined from templates). |

```
python -m actgen --passages library
python -m actgen --passages ai
python -m actgen                    # in a terminal, asks which one you want
```

Without `--seed`, used library passages are remembered in `~/.actgen/used.json`
so you do not see the same passage twice; `--library-status` shows what is left
and `--reset-library` starts over.

### About the AI model (not stored in this repository)

> **Note:** the AI model is **not** in this GitHub repository. Its files are
> about 6 GB, far above GitHub's 100 MB file limit. The generator downloads
> it automatically the first time you choose `--passages ai` (or run
> `python -m actgen --setup-ai`) and keeps it in a `models/` folder next to the
> code. That folder is listed in `.gitignore`, so it is never committed.

What the setup does, once:

1. Downloads [Ollama](https://github.com/ollama/ollama) (the free program that
   runs open models locally) from GitHub into `models/ollama/`, unless Ollama
   is already installed. Linux and macOS are automatic; on Windows, install
   Ollama from https://ollama.com first.
2. Starts the Ollama server in the background.
3. Downloads the model (`qwen2.5:7b`, about 4.7 GB) into `models/ollama/models/`,
   from the Ollama registry or, if that is blocked, from Hugging Face.

Because AI passages take several minutes each on a typical computer, finished
ones are saved in `models/ai_pool/` the moment they pass their checks. An
interrupted run loses at most the passage in progress, and you can write
passages ahead of time:

```
python -m actgen --pregenerate-ai 3     # write 3 tests' worth of AI passages now (resumable)
python -m actgen --passages ai          # later: uses the saved passages instantly
```

No account, API key or usage tokens are involved, and once downloaded the model
runs offline. `python -m actgen --ai-status` shows whether it is ready and how many AI passages are saved. To
remove it, delete the `models/` folder. To use a different model:
`--model llama3.1:8b` (any Ollama model works).

**How AI passages are kept usable.** A 7-billion-parameter model cannot write
an ACT passage and its questions in one go, so the generator works in small
steps: it plans the passage, writes it paragraph by paragraph (rewriting any
paragraph that repeats earlier text), and writes each question separately,
with the code fixing the question type, wording and paragraph reference. Every
answer key is confirmed by having the model answer the question blind, twice,
with the choices shuffled, and the finished passage must pass the same
validator as the library. If the model cannot finish a passage, a library
passage is used for that slot. Expect plainer writing and the occasional
factual slip in AI-written nonfiction.

To add passages to the libraries, follow [`docs/LIBRARY_FORMAT.md`](docs/LIBRARY_FORMAT.md) (Reading) and
[`docs/ENGLISH_LIBRARY_FORMAT.md`](docs/ENGLISH_LIBRARY_FORMAT.md) (English), then run
`python -m actgen.reading.check_library`.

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
  ai_setup.py           downloads/starts the open-weight model into ./models (gitignored)
  model.py              Test / Section / Passage / Question / Figure
  lang/                 morphology (conjugation, pronouns, articles) and word banks
  english/              passage library loader, AI passage writer (ai.py), rule-based composer
  math/                 parameterized item generators and the 45-slot plan
  reading/              passage library loader, AI passage writer (local_steps.py), rule-based composer
  science/              experiment models, datasets, viewpoint claim matrices
  render/               HTML (with SVG charts) and Markdown renderers
  analysis/             readability, question-style classifier, reference comparison
  scoring.py            raw-to-scale conversion, composite and STEM scores
  data/library/         the hand-written English and Reading passages (JSON, one file each)
  data/reference_profile.json   numbers derived from the reference form (no ACT text)
models/                 the AI model, downloaded on first use (not in git)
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
