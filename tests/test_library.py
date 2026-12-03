"""Hand-written passage library and the optional local-model source."""
import json
import os
import random
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from actgen.analysis import classify
from actgen.reading import engine, library, local_model


class LibraryTests(unittest.TestCase):
    def test_every_library_passage_is_valid(self):
        for pos, kind in enumerate(library.KINDS):
            for item in library.load(kind):
                self.assertEqual(library.validate(item, pos), [], item["id"])

    def test_ids_are_unique(self):
        ids = [it["id"] for k in library.KINDS for it in library.load(k)]
        self.assertEqual(len(ids), len(set(ids)))

    def test_library_section_matches_reference_mix(self):
        if not all(library.load(k) for k in library.KINDS):
            self.skipTest("library empty")
        for s in range(20):
            sec = engine.build_section(random.Random(s), source="library")
            for k, p in enumerate(sec.passages):
                self.assertEqual(p.meta.get("source"), "library")
                self.assertEqual([classify.reading(q.stem) for q in p.questions], engine.PASSAGE_STYLES[k])

    def test_tracking_avoids_repeats_until_library_is_used_up(self):
        kind = library.KINDS[0]
        n = len(library.load(kind))
        if n < 2:
            self.skipTest("library too small")
        with tempfile.TemporaryDirectory() as d:
            os.environ["ACTGEN_STATE"] = os.path.join(d, "used.json")
            try:
                rng = random.Random(1)
                seen = [library.choose(kind, rng, track=True)["id"] for _ in range(n)]
                self.assertEqual(len(set(seen)), n)
                self.assertEqual(library.remaining(kind), 0)
            finally:
                del os.environ["ACTGEN_STATE"]


class FakeOllama(BaseHTTPRequestHandler):
    replies: list = []

    def log_message(self, *a):
        pass

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"models": []}')

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        content = FakeOllama.replies.pop(0)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps({"message": {"content": content}}).encode())


class LocalModelTests(unittest.TestCase):
    def test_bad_draft_is_retried_and_good_draft_accepted(self):
        items = library.load("informational_natural_science")
        if not items:
            self.skipTest("library empty")
        good = {k: v for k, v in items[0].items() if k in ("paragraphs", "questions")}
        good["title"] = "Test"
        bad = dict(good, questions=good["questions"][:5])
        FakeOllama.replies = [json.dumps(bad), json.dumps(good)]
        srv = HTTPServer(("127.0.0.1", 0), FakeOllama)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{srv.server_port}"
        try:
            self.assertTrue(local_model.available(url))
            item = local_model.write_passage(3, random.Random(0), url=url, log=lambda *a: None, steps=False)
            self.assertIsNotNone(item)
            self.assertEqual(library.validate(item, 3), [])
            self.assertEqual(FakeOllama.replies, [])
        finally:
            srv.shutdown()

    def test_unreachable_model_falls_back(self):
        self.assertFalse(local_model.available("http://127.0.0.1:9", timeout=0.5))
        sec = engine.build_section(random.Random(0), source="local", url="http://127.0.0.1:9", log=lambda *a: None)
        self.assertEqual(len(sec.all_questions()), 36)



class EnglishLibraryTests(unittest.TestCase):
    def test_every_english_passage_is_valid(self):
        from actgen.english import library as elib
        for item in elib.load():
            self.assertEqual(elib.validate(item), [], item["id"])

    def test_english_section_from_library_has_reference_mix(self):
        from collections import Counter
        from actgen.english import engine as eng, library as elib
        if elib.choose_set(random.Random(0), track=False) is None:
            self.skipTest("English library cannot fill a section yet")
        for s in range(10):
            sec = eng.build_section(random.Random(s))
            self.assertTrue(all(p.meta.get("source") == "library" for p in sec.passages))
            self.assertEqual([len(p.questions) for p in sec.passages], [10, 5, 10, 10, 5, 10])
            self.assertEqual(Counter(q.category for q in sec.all_questions() if q.scored),
                             Counter({"CSE": 17, "POW": 15, "KLA": 8}))
            nums = [q.number for q in sec.all_questions()]
            self.assertEqual(nums, list(range(1, 51)))
            text = " ".join(p for psg in sec.passages for p in psg.paragraphs)
            for q in sec.all_questions():
                if not q.meta.get("whole_passage"):
                    self.assertRegex(text, rf"⟦(U|BOX) {q.number}[|⟧]")


class LocalStepsTests(unittest.TestCase):
    def test_every_passage_type_asks_nine_questions_in_reference_order(self):
        from unittest import mock
        from actgen.reading import local_steps as L

        def fake_q(st, paras, task, stem, style, **k):
            return {"stem": stem or style, "choices": list("abcd"), "style": style}

        class Stub:
            extra = {"narration": "third"}

            def json(self, prompt, tries=3):
                return {"answer": 1, "finding": "the first finding", "idea": "the main idea", "phrase": "x y",
                        "paragraph": 2, "meaning": "m", "literal_misreadings": ["a", "b"], "wrong_figurative": "w",
                        "shared": ["A mention of the early history", "A reference to local volunteers",
                                   "A description of the main building"]}

            def log(self, *a):
                pass

        paras = ["x y text “quoted” here"] * 11
        with mock.patch.object(L, "_q", fake_q), \
                mock.patch.object(L, "_vocab", lambda *a, **k: {"stem": "v", "choices": list("abcd"), "style": "vocab"}):
            for pos, n in enumerate([11, 7, 8, 7]):
                qs = L.write_questions(Stub(), pos, paras[:n], random.Random(pos))
                self.assertEqual(len(qs), 9, pos)
                for q, want in zip(qs, L.STYLE[pos]):
                    if "style" in q:
                        self.assertEqual(q["style"], want, (pos, q))


class TrimTests(unittest.TestCase):
    def test_overlong_text_is_trimmed_not_rejected(self):
        from actgen.reading import local_steps as LS
        para = " ".join(f"Sentence number {i} says something about the river and its long history." for i in range(12))
        replies = iter(['{"title": "River", "plans": ["a", "b"]}', para, para.replace("river", "bridge")
                        .replace("history", "builders").replace("says something", "tells")])

        class St:
            extra = {}
            def json(self, prompt): return json.loads(next(replies))
            def text(self, prompt): return next(replies)
            def log(self, msg): pass
        LS.PLAN["test"] = dict(n=2, words=60, brief="a test")
        out = LS.write_text(St(), "test", "rivers", min_words=100, max_words=200)
        self.assertIsNotNone(out)
        from actgen.analysis import textstats
        self.assertLessEqual(len(textstats.words(" ".join(out["paragraphs"]))), 200)


class AIGuardTests(unittest.TestCase):
    def test_grammar_versions_must_be_near_copies(self):
        from actgen.english import ai
        self.assertTrue(ai._near("a summer fair in 2018", "an summer fair in 2018"))
        self.assertFalse(ai._near("a silent preserver", "a quiet protector of everything here"))

    def test_pool_skips_repeated_topics(self):
        from actgen import ai_pool
        ai_pool.put("t_key", {"id": "x1", "topic": "city parks"})
        ai_pool.put("t_key", {"id": "x2", "topic": "glaciers"})
        self.assertEqual(ai_pool.take("t_key", avoid_topics={"city parks"})["id"], "x2")
        self.assertIn("city parks", ai_pool.topics("t_"))
        self.assertEqual(ai_pool.take("t_key")["id"], "x1")
        ai_pool.restore()                                  # an interrupted run gives its passages back
        self.assertEqual(ai_pool.count("t_key"), 2)
        ai_pool.take("t_key"); ai_pool.commit()            # a finished run removes them for good
        self.assertEqual(ai_pool.count("t_key"), 1)


if __name__ == "__main__":
    unittest.main()
