"""Reading section: question mix, answer traceability and passage originality."""
import ast
import itertools
import random
import re
import unittest
from pathlib import Path

from actgen.analysis import classify, textstats
from actgen.reading import engine

ROOT = Path(__file__).resolve().parents[1]


def sixgrams(text):
    w = re.findall(r"[a-z']+", text.lower())
    return {tuple(w[i:i + 6]) for i in range(len(w) - 5)}


class ReadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sections = [engine.build_section(random.Random(s), source="procedural") for s in range(120)]

    def test_each_passage_has_the_reference_question_mix(self):
        for sec in self.sections:
            for k, p in enumerate(sec.passages):
                got = sorted(classify.reading(q.stem) for q in p.questions)
                self.assertEqual(got, sorted(engine.PASSAGE_STYLES[k]), [q.stem for q in p.questions])

    def test_paragraph_references_exist(self):
        for sec in self.sections:
            for p in sec.passages:
                for q in p.questions:
                    for n in re.findall(r"paragraph (\d+)", q.stem):
                        self.assertLessEqual(int(n), len(p.paragraphs), q.stem)

    def test_vocab_word_appears_in_cited_paragraph(self):
        for sec in self.sections:
            for p in sec.passages:
                for q in p.questions:
                    m = re.search(r"paragraph (\d+), the word \*(\w+)\*", q.stem)
                    if m:
                        self.assertIn(m.group(2), p.paragraphs[int(m.group(1)) - 1].lower())

    def test_no_template_markup_leaks(self):
        for sec in self.sections:
            for p in sec.passages:
                text = " ".join(p.paragraphs + [q.stem + " ".join(q.choices) for q in p.questions])
                self.assertNotRegex(text, r"[{}\[\]«»]")

    def test_literary_stories_vary_in_plot_not_just_names(self):
        lits = [s.passages[0] for s in self.sections]
        self.assertGreaterEqual(len({p.meta["archetype"] for p in lits}), 7)
        self.assertGreaterEqual(len({p.meta["setting"] for p in lits}), 14)
        self.assertEqual({p.meta["narration"] for p in lits}, {"first", "third"})
        # stories with different plots share almost no 6-word sequences
        grams = [(p.meta["archetype"], sixgrams(" ".join(p.paragraphs))) for p in lits[:30]]
        sims = [len(a & b) / min(len(a), len(b)) for (x, a), (y, b) in itertools.combinations(grams, 2) if x != y]
        self.assertLess(sum(sims) / len(sims), 0.03)

    def test_informational_passages_cover_many_topics(self):
        for k, minimum in ((1, 6), (2, 5), (3, 6)):
            self.assertGreaterEqual(len({s.passages[k].meta["topic"] for s in self.sections}), minimum)

    def test_passage_length_and_difficulty_near_reference(self):
        import json
        ref = json.loads((ROOT / "actgen/data/reference_profile.json").read_text())["sections"]["reading"]["passages"]
        for k in range(4):
            stats = [textstats.stats(" ".join(s.passages[k].paragraphs)) for s in self.sections]
            for key in ("words", "avg_sentence_len", "fk_grade"):
                gen = sum(x[key] for x in stats) / len(stats)
                self.assertLess(abs(gen - ref[k][key]) / ref[k][key], 0.25, (k, key, gen, ref[k][key]))


class NoNetworkTests(unittest.TestCase):
    """The generator must run offline: no LLM, API client or network library."""

    FORBIDDEN = {"anthropic", "openai", "requests", "urllib", "http", "httpx", "socket", "aiohttp"}
    # the optional local-model client talks only to a model server on the user's own machine
    ALLOWED_FILES = {"local_model.py", "ai_setup.py"}

    def test_package_imports_only_the_standard_library(self):
        for path in (ROOT / "actgen").rglob("*.py"):
            if path.name in self.ALLOWED_FILES:
                continue
            tree = ast.parse(path.read_text())
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    names = [node.module]
                for n in names:
                    self.assertNotIn(n.split(".")[0], self.FORBIDDEN, f"{path}: imports {n}")


if __name__ == "__main__":
    unittest.main()
