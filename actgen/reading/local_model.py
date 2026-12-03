"""Optional: have a language model running on your own computer write new passages.

This uses `Ollama <https://ollama.com>`_, a free program that runs open-source
models locally, so no API key, account or usage tokens are involved:

    # one-time setup
    ollama pull qwen2.5:7b           # ~4.7 GB download; any instruction model works
    # then
    python -m actgen --reading-source local

Every passage the model writes is checked with the same validator as the
written library (length, nine questions in the reference order, question
styles, four distinct choices, cited paragraphs and words present).  If a
draft fails, the problems are sent back to the model and it tries again; if
it keeps failing, the generator falls back to the library.

Only the Python standard library is used.  Requests go to the URL you give
(default ``http://localhost:11434``), i.e. your own machine.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request

from .library import KINDS, LABELS, validate

DEFAULT_URL = "http://localhost:11434"
from ..ai_setup import DEFAULT_MODEL  # noqa: E402  (one place to change the model)

STEMS = [
    ["The point of view from which the passage is told is best described as that of a:",
     "The passage as a whole can best be described as an exploration of:",
     "The passage most strongly suggests that ...",
     "In paragraph N, [character]'s response to ... can best be described as:",
     "In the passage, [character] is characterized as ...",
     "According to the passage, ...",
     "One main point of the [ordinal] paragraph is that:",
     "In the passage, [X] is directly compared to:",
     "The last paragraph most strongly suggests that ..."],
    ["The main purpose of the passage is to:",
     "The main point of the [ordinal] paragraph is that:",
     "It can reasonably be inferred from the passage that ...",
     "The information in paragraph N primarily functions to:",
     "The [ordinal] paragraph differs from the rest of the passage in that it:",
     "According to the passage, ...",
     "In the passage, the author compares [X] to:",
     "The author most likely mentions [detail] in order to:",
     "As it is used in paragraph N, the word *WORD* most nearly means:"],
    ["According to Passage A, ...",
     "As it is used in paragraph N, the word *WORD* most nearly means:",
     "Based on Passage A, which statement best captures ...",
     "Which of the following details does the author of Passage B highlight as ...",
     "In the context of Passage B, the main point of the [ordinal] paragraph is that ...",
     "Based on Passage B, it can reasonably be inferred that ...",
     "Compared to Passage A, Passage B focuses more on:",
     "Which of the following elements of Passage B is NOT included in Passage A?",
     "The authors of both passages would most likely agree that ..."],
    ["In the context of the passage, how does [finding] relate to [idea]?",
     "Which of the following statements best summarizes ... as it is presented in the [ordinal] paragraph?",
     "The main purpose of the [ordinal] paragraph is to:",
     "According to the passage, ...",
     "In the context of the passage, the statement in paragraph N that ... mainly serves to:",
     "According to the passage, ...",
     "In the context of the passage, the detail that ... provides support for the claim that:",
     "According to the passage, ...",
     "Based on the passage, the phrase \"PHRASE\" (paragraph N) is most likely meant to be read:"],
]

BRIEFS = [
    "an original literary short story (fiction) of 750-900 words: a single scene or a short span of time, characters with "
    "inner lives, dialogue, concrete detail, at least one simile, and an ending that implies rather than states. Choose "
    "an unusual setting and situation of your own.",
    "an informational passage of 700-850 words on a real, well-documented topic in history, the arts or the social "
    "sciences, written like an excerpt from a serious nonfiction book, with long, well-built sentences. Exactly one "
    "paragraph must be the author's first-person personal reflection. Use only facts you are sure of.",
    "a paired passage: Passage A (about 450 words, informational, real facts only) and Passage B (about 400 words, a "
    "first-person personal essay on the same subject). Set \"pair_split\" to the number of paragraphs in Passage A.",
    "an informational natural-science passage of 600-750 words on a real, well-documented discovery or phenomenon, "
    "written like popular-science magazine writing, explaining technical terms in context. Include one figurative phrase.",
]

TOPIC_SEEDS = [
    ["a lighthouse", "a wedding rehearsal", "a citizenship exam", "a lost dog", "a power outage", "a chess tournament",
     "a hospital waiting room", "a first apartment", "a family reunion", "a broken-down car", "a school play", "a move"],
    ["an invention", "a building", "a language", "a public institution", "a food", "an art movement",
     "a sport", "a map", "a profession", "a law", "a musical instrument", "a holiday"],
    ["a public space", "a hobby", "a technology", "a form of music", "a neighborhood institution", "a tradition"],
    ["an animal behavior", "a geological process", "a discovery in astronomy", "a disease", "a plant",
     "an ecosystem", "a physical phenomenon", "a fossil", "a scientific instrument"],
]


def _prompt(position: int, rng) -> str:
    stems = "\n".join(f"{i + 1}. {s}" for i, s in enumerate(STEMS[position]))
    return (
        f"Write {BRIEFS[position]} The subject should involve {rng.choice(TOPIC_SEEDS[position])}.\n\n"
        "Then write exactly nine ACT Reading questions about it, in this order, using these question stems "
        "(fill in the bracketed parts and the ellipses; keep the key wording):\n"
        f"{stems}\n\n"
        "Each question has four answer choices. List the CORRECT choice FIRST. Wrong choices must be clearly wrong "
        "on a careful reading. Questions that cite \"paragraph N\" must use the real paragraph number (counting from 1).\n\n"
        "Reply with JSON only, in this shape:\n"
        "{\"title\": \"...\", \"paragraphs\": [\"...\", \"...\"], "
        + ("\"pair_split\": 4, " if position == 2 else "")
        + "\"questions\": [{\"stem\": \"...\", \"choices\": [\"correct\", \"wrong\", \"wrong\", \"wrong\"]}]}"
    )


def _call(url: str, model: str, messages: list[dict], timeout: float, as_json: bool = True) -> str:
    payload = {"model": model, "messages": messages, "stream": False, "options": {"temperature": 0.8}}
    if as_json:
        payload["format"] = "json"
    body = json.dumps(payload).encode()
    req = urllib.request.Request(url.rstrip("/") + "/api/chat", data=body, headers={"Content-Type": "application/json"})
    for attempt in range(3):                     # ride out brief server hiccups (e.g. a model reload)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())["message"]["content"]
        except urllib.error.HTTPError as e:
            if e.code < 500 or attempt == 2:
                raise
            import time
            time.sleep(5 * (attempt + 1))


def available(url: str = DEFAULT_URL, timeout: float = 2.0) -> bool:
    try:
        with urllib.request.urlopen(url.rstrip("/") + "/api/tags", timeout=timeout):
            return True
    except (urllib.error.URLError, OSError, ValueError):
        return False


def _questions_only(errs: list[str]) -> bool:
    return all(e.startswith("Q") for e in errs)


def write_passage(position: int, rng, model: str = DEFAULT_MODEL, url: str = DEFAULT_URL, tries: int = 2,
                  timeout: float = 1800.0, log=print, steps: bool = True) -> dict | None:
    """Write a passage with the local model.  By default this uses the step-by-step
    method in :mod:`local_steps`, which small models handle far more reliably;
    ``steps=False`` asks for the whole passage in one reply."""
    if steps:
        from . import local_steps
        call = lambda msgs, as_json: _call(url, model, msgs, timeout, as_json)
        for attempt in range(1, tries + 1):
            try:
                item = local_steps.write_passage(position, rng, call, log=log,
                                                 topic=rng.choice(TOPIC_SEEDS[position]))
            except (urllib.error.URLError, OSError, ValueError, KeyError) as e:
                log(f"  local model: attempt {attempt} failed ({e})")
                continue
            if item:
                return item
            log(f"  local model: attempt {attempt} did not pass the checks; starting over")
        return None
    return _write_whole(position, rng, model, url, tries, timeout, log)


def _write_whole(position: int, rng, model: str = DEFAULT_MODEL, url: str = DEFAULT_URL, tries: int = 5,
                 timeout: float = 1800.0, log=print) -> dict | None:
    """Ask the local model for a passage; return a validated library-format dict, or None.

    A draft whose only problems are in its questions is repaired by asking for
    the nine questions again (a short reply that cannot damage the passage);
    otherwise the whole passage is requested again with the problems listed."""
    messages = [{"role": "user", "content": _prompt(position, rng)}]
    item = None
    for attempt in range(1, tries + 1):
        try:
            text = _call(url, model, messages, timeout)
            reply = json.loads(text)
        except (urllib.error.URLError, OSError, ValueError, KeyError) as e:
            log(f"  local model: attempt {attempt} failed ({e})")
            continue
        if item is not None and "paragraphs" not in reply and "questions" in reply:
            item = {**item, "questions": reply["questions"]}           # question-only repair
        else:
            item = {**reply, "id": f"local-{rng.randrange(10**9)}", "kind": KINDS[position],
                    "label": LABELS.get(KINDS[position], "INFORMATIONAL"),
                    "intro": f"This passage, \u201c{reply.get('title', 'Untitled')},\u201d was written for this practice test."}
        errs = validate(item, position)
        if not errs:
            log(f"  local model: attempt {attempt} passed all checks")
            return item
        log(f"  local model: attempt {attempt} had {len(errs)} problem(s):")
        for e in errs:
            log(f"    - {e}")
        if _questions_only(errs):
            numbered = "\n".join(f"{i + 1}. {p}" for i, p in enumerate(item.get("paragraphs", [])))
            stems = "\n".join(f"{i + 1}. {s}" for i, s in enumerate(STEMS[position]))
            messages = [{"role": "user", "content":
                         "Here is a reading passage with numbered paragraphs:\n\n" + numbered +
                         "\n\nYour earlier questions about it had these problems:\n- " + "\n- ".join(errs) +
                         "\n\nWrite all nine questions again, in this order, keeping each stem's key wording:\n" + stems +
                         "\n\nList the correct choice first. Reply with JSON only: "
                         "{\"questions\": [{\"stem\": \"...\", \"choices\": [\"correct\", \"wrong\", \"wrong\", \"wrong\"]}]}"}]
        else:
            messages += [{"role": "assistant", "content": text},
                         {"role": "user", "content": "Fix these problems and reply with the full corrected JSON only:\n- "
                          + "\n- ".join(errs)}]
    return None
