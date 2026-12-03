# Calibration against the reference form

The generator was tuned by repeatedly generating tests, profiling them, and
comparing the profile with the one extracted from the official 2025–2026
Enhanced ACT practice form (Form 25MC1).  The reference profile
(`actgen/data/reference_profile.json`) holds only derived numbers (counts,
lengths, readability scores, style mix); no ACT text is stored in this repo.

Reproduce with:

```
python -m actgen --compare --runs 30
```

Rebuild the reference profile from your own copy of a practice form with:

```
python tools/build_reference_profile.py QUESTIONS.pdf ANSWER_KEY.pdf
```

## What was matched

* **Structure** – section lengths (50/45/36/40), timing, unscored field-test
  positions (English 41–50, Math 7/16/29/40, Reading 1–9, Science 29–34),
  English passage rhythm (10-5-10-10-5-10 questions), Reading passage types
  (literary narrative, informational, paired, natural science) and Science
  passage types (2 data representation, 1 conflicting viewpoints, 4 research
  summaries).
* **Reporting categories** – English POW/KLA/CSE, Math PHM (A, F, G, N, S)
  and IES, Reading KID/CS/IKI, Science IOD/SIN/EMI.
* **Question styles** – classified with the same rules
  (`actgen/analysis/classify.py`) for both the reference and generated forms.
* **Difficulty** – passage length, sentence length and Flesch–Kincaid grade;
  stem length; and, for Math, the reference form's topic-by-position ramp
  (easy one-step items first, multi-step algebra, geometry and probability
  later).

## Latest comparison (30 generated forms; English and Reading from the passage libraries)

```
Comparison of 30 generated forms with d2e0bafd-25MC1_Enhanced_ACT_Just_Questions.pdf

== ENGLISH
  questions                    ref   50.00   gen   50.00
  stem words (mean)            ref   13.06   gen   11.36
  option words (mean)          ref    5.00   gen    5.35
  passage words (mean)         ref  280.67   gen  267.47
  passage avg_sentence_len (mean) ref   22.48   gen   21.97
  passage fk_grade (mean)      ref   12.12   gen   10.74
  passage long_word_pct (mean) ref   28.28   gen   24.37
  categories: POW ref 15 gen 15.0, KLA ref 8 gen 8.0, CSE ref 17 gen 17.0
  question styles (count per form):
    grammar            ref   20   gen  21.5
    transition         ref    5   gen   5.0
    redundancy         ref    4   gen   2.6
    delete             ref    4   gen   2.1
    goal               ref    4   gen   3.7
    add                ref    3   gen   3.2
    placement          ref    3   gen   1.5
    tone               ref    2   gen   2.2
    pattern            ref    2   gen   1.3
    precision          ref    2   gen   2.9
    revise             ref    1   gen   1.1
    other              ref    0   gen   3.0

== MATH
  questions                    ref   45.00   gen   45.00
  stem words (mean)            ref   33.27   gen   28.09
  option words (mean)          ref    1.40   gen    0.90  <-- off by >20%
  categories: PHM ref 25 gen 25.0, IES ref 16 gen 16.0

== READING
  questions                    ref   36.00   gen   36.00
  stem words (mean)            ref   17.58   gen   14.65
  option words (mean)          ref    7.80   gen    7.04
  passage words (mean)         ref  787.00   gen  750.78
  passage avg_sentence_len (mean) ref   25.56   gen   25.56
  passage fk_grade (mean)      ref   11.89   gen   11.88
  passage long_word_pct (mean) ref   22.15   gen   23.56
  categories: KID ref 13 gen 13.0, CS ref 9 gen 9.0, IKI ref 5 gen 5.0
  question styles (count per form):
    detail             ref    7   gen   7.0
    inference          ref    4   gen   4.0
    other              ref    4   gen   4.0
    paragraph_main     ref    4   gen   4.0
    function           ref    4   gen   4.0
    comparison         ref    3   gen   3.0
    vocab              ref    2   gen   2.0
    summary            ref    2   gen   2.0
    main_idea          ref    2   gen   2.0
    literal            ref    1   gen   1.0
    point_of_view      ref    1   gen   1.0
    characterization   ref    1   gen   1.0
    relationship       ref    1   gen   1.0

== SCIENCE
  questions                    ref   40.00   gen   40.00
  stem words (mean)            ref   28.90   gen   24.32
  option words (mean)          ref    4.57   gen    3.55  <-- off by >20%
  categories: IOD ref 16 gen 15.2, SIN ref 9 gen 8.9, EMI ref 9 gen 9.9
  question styles (count per form):
    calculate          ref   11   gen   8.0
    claim              ref    5   gen   4.7
    viewpoint          ref    5   gen   5.6
    other              ref    5   gen   6.9
    design             ref    4   gen   6.3
    outside            ref    4   gen   3.8
    interpolate        ref    3   gen   0.8
    trend              ref    2   gen   1.0
    read_data          ref    1   gen   2.8

== ANSWER LETTERS: A ref 19 gen 20.5, B ref 18 gen 22.1, C ref 23 gen 24.4, D ref 22 gen 19.0, F ref 18 gen 19.8, G ref 14 gen 22.1, H ref 16 gen 24.1, J ref 27 gen 18.9
== MATH topic-by-position match with reference ramp (form 1): 42/45
```

## Known gaps

* Reading passages come from a library of 73 individually written passages
  (18–19 per passage type; `actgen/data/library/`), each validated by
  `python -m actgen.reading.check_library`. Passage length, sentence length,
  reading level, answer-choice length, question styles and reporting
  categories all match the reference within 16%. The library supports about
  18 tests without repeats; after that, `--reading-source auto` uses a local
  model if one is running, otherwise the rule-based composer.
* English passages come from a library of 100 individually written essays
  (68 long, 32 short; `actgen/data/library/english/`, format in
  `docs/ENGLISH_LIBRARY_FORMAT.md`), enough for about 15 English sections.
  Category mix matches exactly; they read about two grade levels easier than
  the reference (Flesch–Kincaid 10.7 vs. 12.1).
* Math figures (Venn diagram, hexagon, cylinder) are described in words or
  tables rather than drawn.
* Science answer keys are slightly less likely to be the last choice (D/J),
  because some choice sets keep a fixed natural order, as the real test does.
