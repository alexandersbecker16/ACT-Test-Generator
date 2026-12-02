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


if __name__ == "__main__":
    unittest.main()
