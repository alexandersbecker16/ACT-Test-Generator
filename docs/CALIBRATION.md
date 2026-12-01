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

## Latest comparison (30 generated forms)

```
Comparison of 30 generated forms with d2e0bafd-25MC1_Enhanced_ACT_Just_Questions.pdf

== ENGLISH
  questions                    ref   50.00   gen   50.00
  stem words (mean)            ref   13.06   gen   10.79
  option words (mean)          ref    5.00   gen    3.79  <-- off by >20%
  passage words (mean)         ref  280.67   gen  250.47
  passage avg_sentence_len (mean) ref   22.48   gen   21.04
  passage fk_grade (mean)      ref   12.12   gen   10.01
  passage long_word_pct (mean) ref   28.28   gen   23.43
  categories: POW ref 15 gen 15.1, KLA ref 8 gen 8.7, CSE ref 17 gen 16.2
  question styles (count per form):
    grammar            ref   20   gen  20.1
    transition         ref    5   gen   5.2
    goal               ref    4   gen   3.8
    delete             ref    4   gen   3.1
    redundancy         ref    4   gen   5.2
    placement          ref    3   gen   3.2
    add                ref    3   gen   2.9
    tone               ref    2   gen   1.5
    precision          ref    2   gen   2.0
    pattern            ref    2   gen   1.6
    revise             ref    1   gen   0.7
    other              ref    0   gen   0.8

== MATH
  questions                    ref   45.00   gen   45.00
  stem words (mean)            ref   33.27   gen   28.09
  option words (mean)          ref    1.40   gen    0.90  <-- off by >20%
  categories: PHM ref 25 gen 25.0, IES ref 16 gen 16.0

== READING
  questions                    ref   36.00   gen   36.00
  stem words (mean)            ref   17.58   gen   14.24
  option words (mean)          ref    7.80   gen    7.37
  passage words (mean)         ref  787.00   gen  722.36
  passage avg_sentence_len (mean) ref   25.56   gen   20.82
  passage fk_grade (mean)      ref   11.89   gen   10.20
  passage long_word_pct (mean) ref   22.15   gen   24.45
  categories: KID ref 13 gen 13.0, CS ref 9 gen 9.0, IKI ref 5 gen 5.0
  question styles (count per form):
    detail             ref    7   gen   7.0
    function           ref    4   gen   3.0
    inference          ref    4   gen   5.0
    paragraph_main     ref    4   gen   4.0
    other              ref    4   gen   2.0
    comparison         ref    3   gen   3.0
    vocab              ref    2   gen   3.0
    main_idea          ref    2   gen   2.0
    summary            ref    2   gen   2.0
    literal            ref    1   gen   1.0
    relationship       ref    1   gen   1.0
    point_of_view      ref    1   gen   1.0
    characterization   ref    1   gen   2.0

== SCIENCE
  questions                    ref   40.00   gen   40.00
  stem words (mean)            ref   28.90   gen   24.32
  option words (mean)          ref    4.57   gen    3.55  <-- off by >20%
  categories: IOD ref 16 gen 15.2, SIN ref 9 gen 8.9, EMI ref 9 gen 9.9
  question styles (count per form):
    calculate          ref   11   gen   8.0
    viewpoint          ref    5   gen   5.6
    other              ref    5   gen   6.9
    claim              ref    5   gen   4.7
    outside            ref    4   gen   3.8
    design             ref    4   gen   6.3
    interpolate        ref    3   gen   0.8
    trend              ref    2   gen   1.0
    read_data          ref    1   gen   2.8

== ANSWER LETTERS: A ref 19 gen 20.6, B ref 18 gen 22.5, C ref 23 gen 24.1, D ref 22 gen 18.7, F ref 18 gen 19.9, G ref 14 gen 22.4, H ref 16 gen 23.2, J ref 27 gen 19.4
== MATH topic-by-position match with reference ramp (form 1): 42/45
```

## Known gaps

* Generated passages read at about grade 10 (Flesch–Kincaid) vs. about grade 12
  on the reference; reading sentences average ~21 words vs. ~25.  They are
  within 20% but still slightly easier.
* Underlined portions in English are a little shorter than on the real test
  (shorter answer choices).
* Math figures (Venn diagram, hexagon, cylinder) are described in words or
  tables rather than drawn.
* Science answer keys are slightly less likely to be the last choice (D/J),
  because some choice sets keep a fixed natural order, as the real test does.
