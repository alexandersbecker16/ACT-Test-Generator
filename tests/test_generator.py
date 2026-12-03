import random
import re
import unittest
from collections import Counter
from fractions import Fraction

from actgen import generate
from actgen.analysis import compare
from actgen.math import items as M
from actgen.render import html, markdown

SEEDS = range(1, 26)


class StructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tests = [generate(s) for s in SEEDS]

    def test_section_sizes_match_the_enhanced_act(self):
        for t in self.tests:
            sizes = {s.name: len(s.all_questions()) for s in t.sections}
            self.assertEqual(sizes, {"english": 50, "math": 45, "reading": 36, "science": 40}, t.seed)

    def test_scored_counts(self):
        for t in self.tests:
            scored = {s.name: sum(q.scored for q in s.all_questions()) for s in t.sections}
            self.assertEqual(scored, {"english": 40, "math": 41, "reading": 27, "science": 34}, t.seed)

    def test_every_question_has_four_distinct_choices_and_a_valid_key(self):
        for t in self.tests:
            for s in t.sections:
                for q in s.all_questions():
                    self.assertEqual(len(q.choices), 4, (t.seed, s.name, q.number, q.stem))
                    self.assertEqual(len(set(q.choices)), 4, (t.seed, s.name, q.number, q.choices))
                    self.assertIn(q.answer, range(4))
                    self.assertIn(q.answer_letter, "ABCD" if q.number % 2 else "FGHJ")

    def test_numbering_is_sequential(self):
        for t in self.tests:
            for s in t.sections:
                self.assertEqual([q.number for q in s.all_questions()], list(range(1, len(s.all_questions()) + 1)))

    def test_reporting_categories(self):
        for t in self.tests:
            sec = {s.name: s for s in t.sections}
            math = Counter(q.category for q in sec["math"].all_questions() if q.scored)
            self.assertEqual(math["IES"], 16)
            self.assertEqual(sum(math.values()) - math["IES"], 25)
            reading = Counter(q.category for q in sec["reading"].all_questions() if q.scored)
            self.assertEqual(reading, Counter({"KID": 13, "CS": 9, "IKI": 5}))
            english = Counter(q.category for q in sec["english"].all_questions() if q.scored)
            self.assertTrue(12 <= english["POW"] <= 18 and 5 <= english["KLA"] <= 11 and 13 <= english["CSE"] <= 21,
                            (t.seed, english))

    def test_english_underlines_are_numbered_and_balanced(self):
        for t in self.tests:
            eng = t.sections[0]
            for p in eng.passages:
                text = " ".join(p.paragraphs)
                self.assertEqual(text.count("⟦"), text.count("⟧"))
                marked = {int(n) for n in re.findall(r"⟦(?:U|BOX) (\d+)", text)}
                for q in p.questions:
                    if not q.meta.get("whole_passage"):
                        self.assertIn(q.number, marked, (t.seed, q.number, q.stem))

    def test_no_change_appears_only_in_english_underline_items(self):
        for t in self.tests:
            for s in t.sections[1:]:
                for q in s.all_questions():
                    self.assertNotIn("No Change", q.choices)

    def test_generation_is_deterministic(self):
        a, b = generate(77), generate(77)
        self.assertEqual(a.to_dict(), b.to_dict())

    def test_renderers_include_every_question(self):
        t = self.tests[0]
        page = html.booklet(t)
        md = markdown.booklet(t)
        for s in t.sections:
            for q in s.all_questions():
                self.assertIn(f"<b>{q.number}.</b>", page)
                self.assertIn(f"**{q.number}.**", md)
        self.assertIn("<svg", page)
        self.assertNotIn("⟦", page)


class MathCorrectnessTests(unittest.TestCase):
    """Recompute answers for generators whose stems carry all the numbers."""

    def _ans(self, d):
        return d["choices"][d["answer"]]

    def test_mean_missing_value(self):
        for s in range(200):
            d = M.mean_missing_value(random.Random(s))
            nums = [int(x) for x in re.findall(r"\d+", d["stem"].split("scored")[1].split(" then ")[0])]
            mean = int(re.search(r"mean of all 5 test scores is (\d+)", d["stem"]).group(1))
            self.assertEqual(self._ans(d), str(5 * mean - sum(nums)))

    def test_arithmetic_nth_term(self):
        for s in range(200):
            d = M.arithmetic_nth_term(random.Random(s))
            terms = [int(x) for x in re.findall(r"(\d+)(?:,| and)", d["stem"])[:2]]
            n = int(re.search(r"value of t_(\d+)", d["stem"]).group(1))
            self.assertEqual(self._ans(d), str(terms[0] + (n - 1) * (terms[1] - terms[0])))

    def test_composition_table(self):
        for s in range(200):
            d = M.composition_table(random.Random(s))
            t = {row[0]: row[1:] for row in d["table"][1:]}
            target = int(re.search(r"h\(f\(g\(a\)\)\) = (\d)", d["stem"]).group(1))
            a = int(self._ans(d))
            self.assertEqual(t[t[t[a][1]][0]][2], target)

    def test_expected_value(self):
        for s in range(200):
            d = M.expected_value(random.Random(s))
            k = int(re.search(r"is (\d) times", d["stem"]).group(1))
            w1, w2 = (float(x) for x in re.findall(r"\$(\d+\.\d\d)", d["stem"]))
            self.assertAlmostEqual(float(self._ans(d).strip("$")), (k * w1 + w2) / (k + 1), places=2)

    def test_integers_between(self):
        for s in range(200):
            d = M.integers_between(random.Random(s))
            p, q, r, t = (int(x) for x in re.findall(r"(\d+)/(\d+)", d["stem"].replace("−", ""))[0] +
                          re.findall(r"(\d+)/(\d+)", d["stem"])[1])
            lo, hi = -Fraction(p, q), Fraction(r, t)
            count = sum(1 for k in range(-200, 200) if lo < k < hi)
            self.assertEqual(self._ans(d), str(count))


class CalibrationTests(unittest.TestCase):
    def test_profile_stays_close_to_reference(self):
        profs = [compare.profile(generate(s)) for s in range(1, 9)]
        eng_words = sum(p["words"] for pr in profs for p in pr["sections"]["english"]["passages"]) / (6 * 8)
        read_words = sum(p["words"] for pr in profs for p in pr["sections"]["reading"]["passages"]) / (4 * 8)
        self.assertTrue(200 <= eng_words <= 340, eng_words)
        self.assertTrue(600 <= read_words <= 900, read_words)


if __name__ == "__main__":
    unittest.main()
