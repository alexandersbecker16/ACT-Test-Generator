"""Slot grammar for English passages.

A passage sentence is written as a template in which testable spots are
marked with ``[[kind args]]``.  Every slot can render its correct form and
can *generate* incorrect alternatives from rules (verb morphology, clause
punctuation, pronoun case, register shifts, ...).  The English generator
turns slots into questions; untested slots simply render correctly.

Slot kinds
----------
v LEMMA TENSE NUM        verb form (agreement / tense)              CSE
j KIND                   join between independent clauses           CSE
nr TEXT                  nonessential element set off by commas       CSE
sv                       boundary between subject and verb            CSE
rel KIND                 relative pronoun after a noun                CSE
pro CASE NUM GENDER      personal pronoun                            CSE
cs GENDER NOUN           compound subject "She and her colleagues"    CSE
poss NOUN NUM            possessive noun                             CSE
ser A|B|C                series punctuation                          CSE
dash TEXT                paired dashes                               CSE
colon                    colon before a list or explanation           CSE
tr RELATION              sentence-initial transition                 POW
w KEY                    word choice: tone or precision               KLA
red KEY                  concise phrase vs redundant wording          KLA
nrdel FUNC|TEXT          deletable detail; asks what is lost          POW
goal DESC|RIGHT|W1|W2|W3 writer's-goal item                           POW
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from ..lang import morph
from ..lang.lexicon import REDUNDANCY, TRANSITIONS, TRANSITION_GROUP, WORD_CHOICE

SLOT_RE = re.compile(r"\[\[(.+?)\]\]")

CSE_KINDS = {"v", "j", "nr", "sv", "rel", "pro", "cs", "poss", "ser", "dash", "colon"}
KLA_KINDS = {"w", "red", "pat"}
POW_KINDS = {"tr", "nrdel", "goal"}


@dataclass
class Slot:
    kind: str
    args: list[str]
    mode: str = ""               # for "w": "tone" | "precision"
    chosen: str = ""             # resolved correct form (e.g. picked transition)
    meta: dict = field(default_factory=dict)

    # ---------------------------------------------------------------- render
    def correct(self, at_end: bool = False) -> str:
        k, a = self.kind, self.args
        if k == "v":
            lemma, tense, num = a[0].replace("_", " "), a[1], a[2]
            person = int(a[3]) if len(a) > 3 else 3
            return morph.conjugate(lemma, tense, num, person)
        if k == "j":
            return {"semi": "; ", "period": ". ", "and": ", and ", "but": ", but ", "so": ", so ",
                    "colon": ": ", "yet": ", yet "}[a[0]]
        if k == "nr":
            return ", " + " ".join(a) + ("" if at_end else ",")
        if k == "nrdel":
            return ", " + self.text_arg() + ("" if at_end else ",")
        if k == "sv":
            return " "
        if k == "rel":
            return {"pnr": ", who", "tnr": ", which", "tr": " that", "pr": " who", "place": ", where",
                    "when": ", when"}[a[0]]
        if k == "pro":
            return morph.pronoun(a[1], a[2], a[0])
        if k == "cs":
            g, noun = a[0], " ".join(a[1:])
            return f"{morph.pronoun('s', g, 'subj')} and {morph.pronoun('s', g, 'poss')} {noun}"
        if k == "poss":
            noun, num = a[0].replace("_", " "), (a[1] if len(a) > 1 else "s")
            return morph.possessive(noun) if num == "s" else noun + "'"
        if k == "ser":
            items = self.list_arg()
            return ", ".join(items[:-1]) + ", and " + items[-1]
        if k == "dash":
            return "—" + " ".join(a) + "—"
        if k == "colon":
            return ": "
        if k == "tr":
            return self.chosen + ", "
        if k == "w":
            return WORD_CHOICE[" ".join(a)][0]
        if k == "red":
            return " ".join(a)
        if k == "goal":
            return self.list_arg()[1]
        if k == "pat":
            return self.list_arg()[0]
        raise ValueError(k)

    def list_arg(self) -> list[str]:
        return [s.strip() for s in " ".join(self.args).split("|")]

    def text_arg(self) -> str:
        parts = self.list_arg()
        return parts[-1]

    # ---------------------------------------------------------------- errors
    def wrongs(self, rng, at_end: bool = False) -> list[str]:
        """Return at least three incorrect alternatives for this slot."""
        k, a = self.kind, self.args
        right = self.correct(at_end)
        out: list[str] = []
        if k == "v":
            lemma, tense, num = a[0].replace("_", " "), a[1], a[2]
            person = int(a[3]) if len(a) > 3 else 3
            cands = morph.wrong_verb_forms(lemma, tense, num, person)
            # prefer one agreement error, one tense error, one form error
            rng.shuffle(cands)
            out = cands
        elif k == "j":
            if a[0] in ("semi", "period", "colon"):
                out = [", ", " ", " and, "]
                if a[0] == "colon":
                    out = [", ", " ", "; "] if rng.random() < 0.5 else [", ", " ", " and, "]
            else:
                conj = a[0]
                out = [", ", " ", f" {conj}, "]
        elif k in ("nr", "nrdel"):
            text = " ".join(a) if k == "nr" else self.text_arg()
            if at_end:
                out = [" " + text, "; " + text, ": " + text]
            else:
                out = [", " + text, " " + text + ",", "—" + text + ",", "; " + text + ","]
                out = [o for o in out if o != right]
        elif k == "sv":
            out = [", ", "; ", "—"]
        elif k == "rel":
            kind = a[0]
            table = {
                "pnr": [", which", ", whom", ", she", " who,", ", they"],
                "tnr": [", who", ", it", ", that", " which,"],
                "tr": [", it", " who", ", that,", " what"],
                "pr": [" which", " whom", ", they", " whose"],
                "place": [", there", ", which", " where,", ", it"],
                "when": [", then", ", which", " when,", ", it"],
            }[kind]
            out = list(table)
        elif k == "pro":
            case, num, g = a
            table = {
                ("poss", "s", "n"): ["it's", "their", "its'"],
                ("poss", "p", "x"): ["there", "they're", "its"],
                ("poss", "s", "f"): ["hers", "their", "she's"],
                ("poss", "s", "m"): ["him", "their", "he's"],
                ("subj", "s", "f"): ["her", "they", "hers"],
                ("subj", "s", "m"): ["him", "they", "his"],
                ("subj", "p", "x"): ["them", "it", "there"],
                ("subj", "s", "n"): ["they", "its", "it's"],
                ("obj", "s", "f"): ["she", "they", "hers"],
                ("obj", "s", "m"): ["he", "they", "his"],
                ("obj", "p", "x"): ["they", "it", "theirs"],
                ("obj", "s", "n"): ["them", "its", "they"],
            }
            out = list(table[(case, num, g)])
        elif k == "cs":
            g, noun = a[0], " ".join(a[1:])
            subj, obj, poss = (morph.pronoun("s", g, c) for c in ("subj", "obj", "poss"))
            out = [f"{obj} and {poss} {noun}", f"{obj} and their {noun}",
                   f"{subj} and {poss} {morph.possessive(noun)}"]
        elif k == "poss":
            noun, num = a[0].replace("_", " "), (a[1] if len(a) > 1 else "s")
            if num == "s":
                out = [noun + "s", noun + "s'", noun]
            else:
                out = [noun, noun[:-1] + "'s" if noun.endswith("s") else noun + "'s", noun + "'s"]
        elif k == "ser":
            it = self.list_arg()
            head = ", ".join(it[:-2])
            pre = (head + ", ") if head else ""
            out = [pre + f"{it[-2]}, and, {it[-1]}",
                   (", ".join(it[:-2]) + " " if head else "") + f"{it[-2]} and, {it[-1]}",
                   ", ".join(it[:-1]) + f", and {it[-1]}".replace(", and", " and,", 1)]
            out = [o.replace(",,", ",") for o in out]
        elif k == "dash":
            t = " ".join(a)
            out = ["—" + t + ",", ", " + t + "—", "—" + t + ";"]
        elif k == "colon":
            out = ["; ", ", such as: ", " such as: "]
        elif k == "tr":
            group = TRANSITION_GROUP[a[0]]
            banned = {"C", "K"} if group in ("C", "K") else {group}
            if group == "A":
                banned |= {"S"}
            pool = [w for rel, ws in TRANSITIONS.items() if TRANSITION_GROUP[rel] not in banned for w in ws]
            rng.shuffle(pool)
            seen_groups, out = set(), []
            for w in pool:
                g = next(TRANSITION_GROUP[r] for r, ws in TRANSITIONS.items() if w in ws)
                if g in seen_groups:
                    continue
                seen_groups.add(g)
                out.append(w + ", ")
        elif k == "w":
            entry = WORD_CHOICE[" ".join(a)]
            out = list((entry[1] if self.mode == "tone" else entry[2]) or entry[2] or entry[1])
        elif k == "red":
            out = list(REDUNDANCY[" ".join(a)])
        elif k == "goal":
            out = self.list_arg()[2:]
        elif k == "pat":
            out = self.list_arg()[1:]
        out = [o for o in dict.fromkeys(out) if o != right]
        rng.shuffle(out) if k not in ("v",) else None
        return out[:3] if len(out) >= 3 else out

    # ------------------------------------------------------------- metadata
    @property
    def category(self) -> str:
        if self.kind in CSE_KINDS:
            return "CSE"
        if self.kind in KLA_KINDS:
            return "KLA"
        return "POW"

    @property
    def context(self) -> tuple[int, int]:
        """Number of neighbouring words pulled into the underline (left, right)."""
        return {
            "j": (1, 1), "sv": (1, 1), "rel": (1, 1), "pro": (0, 1), "poss": (0, 1),
            "nr": (0, 1), "dash": (0, 0), "colon": (1, 1), "v": (0, 0), "cs": (0, 0),
        }.get(self.kind, (0, 0))

    def stem(self, rng) -> tuple[str, str]:
        """(question stem, style label)."""
        k = self.kind
        if k in CSE_KINDS:
            return "Which choice makes the sentence most grammatically acceptable?", "grammar"
        if k == "w":
            if self.mode == "tone":
                return rng.choice(["Which choice most effectively maintains the essay's tone?",
                                   "Which choice is most consistent with the style and tone of the essay?"]), "tone"
            return "Which choice is clearest and most precise in context?", "precision"
        if k == "red":
            return ("Which choice is least redundant in context?" if rng.random() < 0.85
                    else "Which choice is clearest and most concise in context?"), "redundancy"
        if k == "tr":
            return rng.choice(["Which transition word or phrase is most logical in context?",
                               "Which choice provides the most logical transition at this point in the essay?"]), "transition"
        if k == "pat":
            return ("Which choice best maintains the stylistic pattern of descriptions established earlier in the "
                    "sentence?"), "pattern"
        if k == "goal":
            desc = self.list_arg()[0]
            verb, _, rest = desc.partition(" ")
            d3 = morph.forms(verb)["s"] + (" " + rest if rest else "")
            frame = rng.choice(["Given that all the choices are accurate, which one best {d3}?",
                                "Which choice best {d3}?",
                                "The writer wants to {d}. Which choice best accomplishes this goal?"])
            return frame.format(d=desc, d3=d3), "goal"
        raise ValueError(k)


def parse(template: str) -> list:
    """Split a filled template into text strings and Slot objects."""
    out: list = []
    pos = 0
    for m in SLOT_RE.finditer(template):
        if m.start() > pos:
            out.append(template[pos:m.start()])
        parts = m.group(1).split()
        kind = parts[0]
        args = parts[1:]
        slot = Slot(kind, args)
        out.append(slot)
        pos = m.end()
    if pos < len(template):
        out.append(template[pos:])
    return out
