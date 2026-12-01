"""English morphology: verb conjugation, pronouns, plurals, articles."""
from __future__ import annotations

IRREGULAR = {
    # lemma: (past, past participle, 3rd-singular present, present participle)
    "be": ("was", "been", "is", "being"),
    "have": ("had", "had", "has", "having"),
    "do": ("did", "done", "does", "doing"),
    "go": ("went", "gone", "goes", "going"),
    "begin": ("began", "begun", "begins", "beginning"),
    "build": ("built", "built", "builds", "building"),
    "bring": ("brought", "brought", "brings", "bringing"),
    "choose": ("chose", "chosen", "chooses", "choosing"),
    "come": ("came", "come", "comes", "coming"),
    "draw": ("drew", "drawn", "draws", "drawing"),
    "drive": ("drove", "driven", "drives", "driving"),
    "fall": ("fell", "fallen", "falls", "falling"),
    "find": ("found", "found", "finds", "finding"),
    "fly": ("flew", "flown", "flies", "flying"),
    "forget": ("forgot", "forgotten", "forgets", "forgetting"),
    "give": ("gave", "given", "gives", "giving"),
    "grow": ("grew", "grown", "grows", "growing"),
    "hold": ("held", "held", "holds", "holding"),
    "keep": ("kept", "kept", "keeps", "keeping"),
    "know": ("knew", "known", "knows", "knowing"),
    "lead": ("led", "led", "leads", "leading"),
    "leave": ("left", "left", "leaves", "leaving"),
    "lose": ("lost", "lost", "loses", "losing"),
    "make": ("made", "made", "makes", "making"),
    "meet": ("met", "met", "meets", "meeting"),
    "rise": ("rose", "risen", "rises", "rising"),
    "run": ("ran", "run", "runs", "running"),
    "see": ("saw", "seen", "sees", "seeing"),
    "sell": ("sold", "sold", "sells", "selling"),
    "send": ("sent", "sent", "sends", "sending"),
    "set": ("set", "set", "sets", "setting"),
    "show": ("showed", "shown", "shows", "showing"),
    "sing": ("sang", "sung", "sings", "singing"),
    "sit": ("sat", "sat", "sits", "sitting"),
    "speak": ("spoke", "spoken", "speaks", "speaking"),
    "spend": ("spent", "spent", "spends", "spending"),
    "stand": ("stood", "stood", "stands", "standing"),
    "take": ("took", "taken", "takes", "taking"),
    "teach": ("taught", "taught", "teaches", "teaching"),
    "tell": ("told", "told", "tells", "telling"),
    "think": ("thought", "thought", "thinks", "thinking"),
    "throw": ("threw", "thrown", "throws", "throwing"),
    "understand": ("understood", "understood", "understands", "understanding"),
    "win": ("won", "won", "wins", "winning"),
    "write": ("wrote", "written", "writes", "writing"),
    "draw up": ("drew up", "drawn up", "draws up", "drawing up"),
    "say": ("said", "said", "says", "saying"),
    "hear": ("heard", "heard", "hears", "hearing"),
    "feel": ("felt", "felt", "feels", "feeling"),
    "pay": ("paid", "paid", "pays", "paying"),
    "lay": ("laid", "laid", "lays", "laying"),
    "put": ("put", "put", "puts", "putting"),
    "read": ("read", "read", "reads", "reading"),
    "ride": ("rode", "ridden", "rides", "riding"),
    "shine": ("shone", "shone", "shines", "shining"),
    "sleep": ("slept", "slept", "sleeps", "sleeping"),
    "swim": ("swam", "swum", "swims", "swimming"),
    "wear": ("wore", "worn", "wears", "wearing"),
    "become": ("became", "become", "becomes", "becoming"),
    "break": ("broke", "broken", "breaks", "breaking"),
    "catch": ("caught", "caught", "catches", "catching"),
    "cut": ("cut", "cut", "cuts", "cutting"),
    "eat": ("ate", "eaten", "eats", "eating"),
    "get": ("got", "gotten", "gets", "getting"),
    "hide": ("hid", "hidden", "hides", "hiding"),
    "let": ("let", "let", "lets", "letting"),
    "shake": ("shook", "shaken", "shakes", "shaking"),
    "spin": ("spun", "spun", "spins", "spinning"),
    "steal": ("stole", "stolen", "steals", "stealing"),
    "strike": ("struck", "struck", "strikes", "striking"),
    "wake": ("woke", "woken", "wakes", "waking"),
}

# Common wrong past participles students use ("had went"): used for distractors.
FALSE_PARTICIPLE = {lemma: forms[0] for lemma, forms in IRREGULAR.items() if forms[0] != forms[1] and lemma != "be"}


def _regular_past(v: str) -> str:
    if v.endswith("e"):
        return v + "d"
    if v.endswith("y") and v[-2:-1] not in "aeiou":
        return v[:-1] + "ied"
    if len(v) >= 3 and v[-1] in "bdgmnprt" and v[-2] in "aeiou" and v[-3] not in "aeiou" \
            and v in DOUBLE_FINAL:
        return v + v[-1] + "ed"
    return v + "ed"


DOUBLE_FINAL = {"stop", "plan", "ship", "drop", "admit", "commit", "permit", "control", "refer", "occur", "prefer", "grab", "chat", "map", "step", "travel"}


def _regular_s(v: str) -> str:
    if v.endswith(("s", "sh", "ch", "x", "z", "o")):
        return v + "es"
    if v.endswith("y") and v[-2:-1] not in "aeiou":
        return v[:-1] + "ies"
    return v + "s"


def _ing(v: str) -> str:
    if v.endswith("ie"):
        return v[:-2] + "ying"
    if v.endswith("e") and not v.endswith("ee"):
        return v[:-1] + "ing"
    if v in DOUBLE_FINAL:
        return v + v[-1] + "ing"
    return v + "ing"


def forms(lemma: str) -> dict:
    head, _, rest = lemma.partition(" ")
    tail = (" " + rest) if rest else ""
    if lemma in IRREGULAR:
        past, pp, s, ing = IRREGULAR[lemma]
    elif head in IRREGULAR:
        past, pp, s, ing = (f + tail for f in IRREGULAR[head])
    else:
        past = _regular_past(head) + tail
        pp = past
        s = _regular_s(head) + tail
        ing = _ing(head) + tail
    return {"base": lemma, "past": past, "pp": pp, "s": s, "ing": ing}


def conjugate(lemma: str, tense: str, number: str = "s", person: int = 3) -> str:
    """tense: past, present, presperf, pastperf, future, progressive_past."""
    f = forms(lemma)
    plural = number == "p"
    if lemma == "be":
        if tense == "past":
            return "were" if plural or person == 2 else "was"
        if tense == "present":
            return "are" if plural or person == 2 else ("am" if person == 1 else "is")
    if tense == "past":
        return f["past"]
    if tense == "present":
        return f["base"] if plural or person in (1, 2) else f["s"]
    if tense == "presperf":
        return ("have " if plural or person in (1, 2) else "has ") + f["pp"]
    if tense == "pastperf":
        return "had " + f["pp"]
    if tense == "future":
        return "will " + f["base"]
    if tense == "progressive_past":
        return ("were " if plural else "was ") + f["ing"]
    raise ValueError(tense)


def wrong_verb_forms(lemma: str, tense: str, number: str, person: int = 3) -> list[str]:
    """Plausible but incorrect verb forms for the given context."""
    right = conjugate(lemma, tense, number, person)
    other_num = "p" if number == "s" else "s"
    f = forms(lemma)
    cands = []
    # agreement errors
    for t in (tense, "present", "presperf"):
        try:
            cands.append(conjugate(lemma, t, other_num, person))
        except ValueError:
            pass
    # tense-shift errors
    if tense in ("past", "pastperf"):
        cands += [conjugate(lemma, "present", number, person), conjugate(lemma, "presperf", number, person),
                  "would " + f["base"], f["ing"]]
    else:
        cands += [conjugate(lemma, "past", number, person), conjugate(lemma, "pastperf", number, person),
                  f["ing"]] + (["being " + f["pp"]] if lemma != "be" else ["been"])
    if lemma in FALSE_PARTICIPLE:
        cands.append(("has " if number == "s" else "have ") + FALSE_PARTICIPLE[lemma])
        cands.append("had " + FALSE_PARTICIPLE[lemma])
    out = []
    for c in cands:
        if c != right and c not in out:
            out.append(c)
    return out


PRONOUNS = {
    # (number, gender): subject, object, possessive adj, possessive pronoun, reflexive
    ("s", "f"): ("she", "her", "her", "hers", "herself"),
    ("s", "m"): ("he", "him", "his", "his", "himself"),
    ("s", "n"): ("it", "it", "its", "its", "itself"),
    ("p", "x"): ("they", "them", "their", "theirs", "themselves"),
    ("s", "x"): ("they", "them", "their", "theirs", "themselves"),
}
CASE_INDEX = {"subj": 0, "obj": 1, "poss": 2}


def pronoun(number: str, gender: str, case: str) -> str:
    key = (number, gender) if (number, gender) in PRONOUNS else ("p", "x")
    return PRONOUNS[key][CASE_INDEX[case]]


IRREGULAR_PLURALS = {"person": "people", "child": "children", "woman": "women", "man": "men",
                     "species": "species", "fish": "fish", "mouse": "mice", "analysis": "analyses",
                     "series": "series", "leaf": "leaves", "shelf": "shelves", "life": "lives"}


def plural(noun: str) -> str:
    if noun in IRREGULAR_PLURALS:
        return IRREGULAR_PLURALS[noun]
    if noun.endswith(("s", "sh", "ch", "x", "z")):
        return noun + "es"
    if noun.endswith("y") and noun[-2:-1] not in "aeiou":
        return noun[:-1] + "ies"
    return noun + "s"


def article(word: str) -> str:
    w = word.lower()
    if w.startswith(("hour", "honest", "heir")):
        return "an"
    if w.startswith(("uni", "use", "usu", "eu", "one", "uk")):
        return "a"
    return "an" if w[:1] in "aeiou" else "a"


def a(word: str) -> str:
    return f"{article(word)} {word}"


def possessive(noun: str) -> str:
    if noun.endswith("s") and noun.lower() == noun and not noun.endswith("ss"):
        return noun + "'"
    return noun + "'s"


NUMBER_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
                "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
                "eighteen", "nineteen", "twenty"]
TENS = {20: "twenty", 30: "thirty", 40: "forty", 50: "fifty", 60: "sixty", 70: "seventy", 80: "eighty", 90: "ninety"}


def number_word(n: int) -> str:
    if 0 <= n < len(NUMBER_WORDS):
        return NUMBER_WORDS[n]
    if n < 100:
        t, o = divmod(n, 10)
        return TENS[t * 10] + ("" if o == 0 else "-" + NUMBER_WORDS[o])
    if n % 100 == 0 and n < 1000:
        return NUMBER_WORDS[n // 100] + " hundred"
    return f"{n:,}"


def ordinal(n: int) -> str:
    special = {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth", 7: "seventh",
               8: "eighth", 9: "ninth", 10: "tenth", 11: "eleventh", 12: "twelfth"}
    return special.get(n, f"{n}th")


def cap(s: str) -> str:
    return s[:1].upper() + s[1:] if s else s


def join_list(items: list[str], conj: str = "and") -> str:
    items = list(items)
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} {conj} {items[1]}"
    return ", ".join(items[:-1]) + f", {conj} " + items[-1]
