"""Reading test generator.

Four passages: literary narrative, informational (history), paired
informational passages, and informational (natural science).  Each builder
writes the passage from a fact model and derives its nine questions from the
same model, so every answer is traceable to a specific paragraph."""
from __future__ import annotations

from ..lang import morph
from ..lang.lexicon import FIRST_NAMES_F, FIRST_NAMES_M, LAST_NAMES, POLYSEMES, RELATIVES
from ..model import Passage, Question, Section
from . import topics

DIRECTIONS = ("There are several passages in this test. Each passage is accompanied by several questions. After "
              "reading a passage, choose the best answer to each question and fill in the corresponding oval on "
              "your answer document. You may refer to the passages as often as necessary.")


def Q(stem, correct, wrongs, category, style, rng, keep_order=False):
    opts = [correct] + [w for w in dict.fromkeys(wrongs) if w != correct][:3]
    assert len(opts) == 4, (stem, opts)
    if keep_order:
        opts.sort(key=lambda s: (len(s), s))
    else:
        rng.shuffle(opts)
    return Question(stem=stem, choices=opts, answer=opts.index(correct), category=category, style=style)


def vocab_q(word, sense, para_no, rng, category="CS"):
    senses = POLYSEMES[word]
    wrong = [s for s, _ in senses if s != sense]
    return Q(f"As it is used in paragraph {para_no}, the word *{word}* most nearly means:", sense + ".",
             [w + "." for w in wrong], category, "vocab", rng)


def year_distractors(right, seen, rng):
    out = [y for y in dict.fromkeys(seen) if y != right]
    for off in rng.sample([-25, -15, -10, 8, 12, 20, 30], 7):
        if len(out) >= 3:
            break
        if right + off not in out and right + off != right and right + off <= 2024:
            out.append(right + off)
    return out[:3]


def other(items, key, exclude):
    return [d[key] for d in items if d[key] != exclude]


import re as _re


def capitalize_sentences(text: str) -> str:
    text = _re.sub(r'(^|[.!?]["\u201d]?\s+|^["\u201c])([a-z])', lambda m: m.group(1) + m.group(2).upper(), text)
    return text


JOINABLE = ("The ", "This ", "That ", "It ", "They ", "He ", "She ", "His ", "Her ", "Their ", "Its ", "Most ",
            "Many ", "Some ", "Such ", "These ", "Those ", "People ", "Ideas ", "Nobody ", "Nothing ", "Every ",
            "Each ", "What ", "No ", "There ", "Few ", "We ", "I ")


def combine(text: str, rng, rate: float = 0.55, max_len: int = 26, names=()) -> str:
    """Join some pairs of short adjacent sentences into one longer sentence."""
    if '"' in text or "\u201c" in text:
        return text
    joinable = JOINABLE + tuple(n + " " for n in names)
    parts = _re.split(r"(?<=[a-z0-9)][.])\s+(?=[A-Z])", text)
    out = []
    i = 0
    while i < len(parts):
        cur = parts[i]
        if i + 1 < len(parts):
            nxt = parts[i + 1]
            n1, n2 = len(cur.split()), len(nxt.split())
            busy = lambda s: ";" in s or ", and " in s or ", but " in s or s.count(",") >= 3
            if (n1 + n2 <= max_len + 12 and n1 < max_len and nxt.startswith(joinable) and cur.endswith(".")
                    and not busy(cur) and not busy(nxt) and ":" not in cur[-40:] and rng.random() < rate):
                first_word = nxt.split()[0]
                lowered = nxt if (first_word in ("I",) or first_word in names) else nxt[0].lower() + nxt[1:]
                glue = rng.choice(["; ", ", and "]) if " and " not in cur + nxt else "; "
                out.append(cur[:-1] + glue + lowered)
                i += 2
                continue
        out.append(cur)
        i += 1
    return " ".join(out)


def person(rng, g=None):
    g = g or rng.choice("fm")
    first = rng.choice(FIRST_NAMES_F if g == "f" else FIRST_NAMES_M)
    he, him, his = (morph.pronoun("s", g, c) for c in ("subj", "obj", "poss"))
    return dict(first=first, last=rng.choice(LAST_NAMES), g=g, he=he, He=he.capitalize(), him=him, his=his,
                His=his.capitalize())


# =============================================================================== I. literary narrative

def literary(rng) -> Passage:
    C = dict(rng.choice(topics.LIT_CRAFTS))
    P = person(rng)
    rel, rg = rng.choice([("grandmother", "f"), ("grandfather", "m"), ("aunt", "f"), ("uncle", "m"), ("great-aunt", "f")])
    R = person(rng, rg)
    first = P["first"]
    he, his, him, He, His = P["he"], P["his"], P["him"], P["He"], P["His"]
    rhe, rhis, rhim, rHe, rHis = R["he"], R["his"], R["him"], R["He"], R["His"]
    Rel = f"{his} {rel}"
    age = morph.number_word(rng.choice([13, 14, 15]))
    town = rng.choice(["the town pool", "the lake", "the mall", "a friend's birthday party"])
    years = morph.number_word(rng.choice([35, 40, 45, 50]) if "grand" in rel or "great" in rel else rng.choice([15, 20, 25]))
    season = rng.choice(["late October", "early March", "the middle of July", "a gray week in November"])
    voc = rng.choice([("measured", "deliberate", f"{rHis} movements were slow and measured, as if every one had been decided in advance."),
                      ("keen", "sharp", f"Over the years, {rhe} had developed a keen ear for the smallest change."),
                      ("composed", "calm", f"Through all of it, {rhe} remained composed, never once hurrying."),
                      ("spare", "simple", f"{rHis} instructions were spare: a word here, a gesture there.")])
    paras = [
        f"{morph.cap(C['object'])} in {C['place']} {C['neglect']}. {first}, who was {age} and had come along only "
        f"because {his} mother insisted, stood just inside the door with {his} hands in {his} pockets. {He} had "
        f"planned to spend the Saturday at {town}. Instead, {he} was here, watching {Rel} set down a canvas bag and "
        f"study the {C['object_noun']} the way a doctor studies a patient.",
        f"\"Good,\" {Rel} said at last. \"It still has something to tell us.\"",
        f"It was {season}, and the room smelled of dust and of something older underneath the dust, the "
        f"particular smell of a place that had been closed up and half forgotten. A single window let in a band of "
        f"pale light that lay across the floor like a strip of paper. {first} counted the minutes on {his} phone and "
        f"tried not to think about what {his} friends were doing without {him}.",
        f"{first} did not see what was good about it. {He} had known {Rel} all {his} life, of course, but mostly as "
        f"the relative who arrived late to holidays with sawdust or flour or grease on {rhis} sleeves. {rHe} had "
        f"learned {C['craft']} from an older neighbor and had practiced it for {years} years, mostly for people who "
        f"could not afford to pay much. People in town said that {rhe} could fix almost anything, though {first} had "
        f"never been sure whether they meant it as a compliment. {voc[2]}",
        f"{rHe} opened the bag and took out {C['tool']}, handling it with the kind of care most people reserve for "
        f"photographs or old letters. {first} had expected something more modern, since every video {he} had ever "
        f"seen about {C['craft']} involved {C['modern']}, and {he} said so, a little more sharply than {he} meant to. "
        f"{Rel} turned the {C['tool_short']} over in {rhis} hand for a long moment before answering.",
        f"\"{morph.cap(C['modern'])} is fine,\" {rhe} said. \"But this has never once needed charging.\"",
        f"For the next two hours, {first} sat on an overturned crate and watched while {Rel} worked one "
        f"{C['unit']} at a time. {rHe} {C['adjust']}, waited, and adjusted again. Every so often {rhe} {C['act']} and tilted {rhis} "
        f"head, listening for what {rhe} called \"{C['sign_name']}\"—{C['sign']} that meant the work was not yet "
        f"finished. When it faded and finally disappeared, {rhe} nodded and moved on. To {first}, nothing seemed to "
        f"change at all. {He} said nothing, but {he} began to count the {C['units']} that remained: {C['count']} "
        f"{C['units']}, at least.",
        f"Somewhere in the second hour, {first} stopped checking {his} phone. {He} could not have said exactly when "
        f"it happened. The work was not exciting, not in any way that would have made sense to {his} friends, but "
        f"there was something absorbing about the patience of it, about the way {Rel} seemed to be having a long "
        f"and careful conversation with the {C['object_noun']} in a language {first} did not yet speak.",
        f"Around the middle of the afternoon, {Rel} stopped, held out the {C['tool_short']}, and told {first} that it "
        f"was {his} turn. {first} protested that {he} would only ruin it, but {Rel} shook {rhis} head and said that "
        f"most things were much harder to ruin than people imagined.",
        f"{rHe} placed {first}'s hand where {rhis} own had been and covered it for a moment. \"Small. Smaller than "
        f"you think. Now pay attention.\"",
        f"At first {first} noticed nothing at all, and {he} began to suspect that the whole thing was a kind of joke "
        f"that adults played on children. Then, underneath everything else, {he} caught it: {C['sign']}, like "
        f"{C['sign_simile']}. {He} moved so slightly that {he} was not sure {he} had moved at all, and the sound "
        f"grew worse instead of better. "
        f"\"Other way,\" {Rel} murmured. {He} eased back, and back again, until there was only {C['success']}.",
        f"{He} realized that {he} had been holding {his} breath, and {he} let it out slowly, half afraid that even "
        f"so small a movement would undo what {he} had done. Nothing changed. The {C['object_noun']}, which an hour "
        f"earlier had seemed to {him} like nothing more than an old and broken thing, now seemed almost to be "
        f"waiting, as if it too were curious about what would happen next.",
        f"When {first} finally looked up, {Rel} was not looking at {him} but at the ceiling, the way people look "
        f"when they are listening to something far away. \"There,\" {rhe} said quietly. \"Now it's right.\"",
        f"By the time they finished, it was dark outside. {Rel} {C['final']}, and the {C['object_noun']} "
        f"{C['transformed']}.",
        f"On the drive home, {Rel} asked whether {first} had been bored. {first} considered lying. \"At first,\" {he} "
        f"admitted. Then {he} held up {his} right hand, which still smelled faintly of {C['smell']}. \"Not at the end.\"",
        f"{Rel} laughed and turned up the radio, and for the rest of the drive {first} found {him}self listening, "
        f"without meaning to, for {C['sign_name']}.",
    ]
    paras[-1] = paras[-1].replace(f"{him}self", {"her": "herself", "him": "himself"}[him])
    paras = [capitalize_sentences(combine(x, rng, rate=0.8, max_len=30, names=(first,))) for x in paras]
    others = [c for c in topics.LIT_CRAFTS if c["craft"] != C["craft"]]
    qs = [
        Q("The point of view from which the passage is told is best described as that of a:",
          "third person narrator who relates the thoughts and feelings of primarily one character.",
          ["third person narrator who relates the thoughts and feelings of several characters equally.",
           "first person narrator, present in the action, who relates events as they happen.",
           "first person narrator, not present in the action, who relates events from the past."],
          "CS", "point_of_view", rng),
        Q("The passage as a whole can best be described as an exploration of:",
          f"a young person's growing appreciation for a craft through an afternoon spent with a relative.",
          [f"the history of {C['craft']} and the tools it requires.",
           f"a conflict between {first} and {his} mother over how to spend a weekend.",
           f"the differences between traditional and modern approaches to {C['craft']}."], "KID", "main_idea", rng),
        Q(f"In the first paragraph, {first} is characterized as being:",
          "reluctant to be there.", ["eager to learn the craft.", "nervous about breaking something.",
                                     f"openly angry at {Rel}."], "KID", "characterization", rng),
        Q(f"{morph.cap(Rel)}'s comment about the {C['tool_short']} in paragraph 6 most strongly suggests that {rhe} values the tool's:",
          "reliability and simplicity.", ["monetary value.", "connection to a famous craftsperson.", "modern design."],
          "KID", "inference", rng),
        Q(f"According to the passage, {Rel} listens for \"{C['sign_name']},\" which {rhe} describes as:",
          f"{C['sign']} that meant the work was not yet finished.",
          [f"{o['sign']} that meant the work was complete." for o in others[:1]] +
          [f"{o['sign']} that meant the work was not yet finished." for o in others[1:3]], "KID", "detail", rng),
        Q("One main point of the seventh paragraph is that:",
          f"{first} cannot yet hear the changes {Rel} makes and is daunted by how much work remains.",
          [f"{first} is impatient to try the work {him}self." .replace(f"{him}self", {"her": "herself", "him": "himself"}[him]),
           f"{Rel} works quickly so that they can leave before dark.",
           f"{first} immediately understands why {Rel} listens so carefully."], "KID", "paragraph_main", rng),
        vocab_q(voc[0], voc[1], 4, rng),
        Q(f"In the passage, {C['sign']} is directly compared to:", f"{C['sign_simile']}.",
          [o["sign_simile"] + "." for o in others[:3]], "CS", "detail", rng),
        Q("The last paragraph most strongly suggests that:",
          f"the afternoon has changed the way {first} pays attention.",
          [f"{first} is annoyed by the music on the radio.", f"{first} plans to stop helping {Rel}.",
           f"{Rel} is disappointed in {first}'s work."], "KID", "inference", rng),
    ]
    title = f"\"{morph.cap(C['sign_name'].replace('the ', ''))}\""
    return Passage(title=f"Passage I", label="LITERARY NARRATIVE",
                   intro=f"This story, {title}, was written for this practice test.",
                   paragraphs=paras, questions=qs, kind="literary_narrative")


# =============================================================================== II. history

def history(rng) -> Passage:
    H = dict(rng.choice(topics.HISTORIES))
    others = [h for h in topics.HISTORIES if h["key"] != H["key"]]
    cap = morph.cap
    plain_sent = ("The flaws of the old arrangement, obvious as they seem in hindsight, were plain only to the few "
                  "people whose work forced them to confront it every day.")
    p = []
    p.append(f"Before {H['era']}, {H['before']}. The arrangement may strike modern readers as hopelessly "
             f"impractical, but it reflected a world in which most people lived, worked, and traveled within a "
             f"remarkably small area. As a consequence of the old practice, {H['before_detail']}. {plain_sent}")
    p.append(f"For most of history, this patchwork of local customs caused surprisingly little trouble, largely because the "
             f"pace of ordinary life gave people few occasions to notice it. In earlier times, {H['harmless']}, "
             f"and few people saw much reason to replace a familiar custom with an unfamiliar system. "
             f"{H['texture']}. People adapted to such inconveniences, as people usually do, and the customs of one "
             f"generation were handed down, largely unquestioned, to the next.")
    p.append(f"Then, within the span of a single generation, {H['catalyst']} changed the picture in ways that few "
             f"people had anticipated. {cap(H['catalyst_detail'])}. {H['shift']} "
             f"{H['danger_lead']} {H['danger']}. Problems that had once seemed merely annoying were now impossible "
             f"to ignore, and the search for a better arrangement acquired a new urgency.")
    p.append(f"It is worth pausing to consider why the old practice had survived for so long. Customs that work "
             f"tolerably well rarely attract reformers, and a system that everyone already understands has an "
             f"enormous advantage over one that exists only on paper, however elegant the new one may be. "
             f"Changing a shared habit requires persuading thousands of people, each of whom must give up "
             f"something familiar in exchange for a benefit that may not be apparent for years. The reformers who "
             f"eventually succeeded understood this, and they framed the change not as an abstract improvement but "
             f"as a practical answer to problems people were already experiencing.")
    if H["early_idea_who"] != H["actor"]:
        p.append(f"Proposals for reform circulated for years among the small community of people who understood the "
                 f"problem best, though most of them attracted little public notice. In {H['early_idea_year']}, {H['early_idea_who']}, "
                 f"{H['early_idea_role']}, {H['early_idea']}. The idea attracted attention, and in hindsight it "
                 f"contained the seeds of the eventual solution, but it did not settle the matter. Ideas, however "
                 f"sensible, rarely spread on their own; they need someone with the position, the patience, and "
                 f"the stubbornness to put them into practice.")
        p.append(f"That someone was {H['actor']}, {H['actor_role']}. Building on earlier proposals, "
                 f"{H['actor'].split()[-1]} saw a simpler path than the reformers who had come before. In "
                 f"{H['adopt_year']}, {H['adopt_what']}. The practical result was striking: {H['adopt_scene']}.")
    else:
        p.append(f"The person who changed the situation was {H['actor']}, {H['early_idea_role']} {H['actor_role']}. "
                 f"In {H['early_idea_year']}, {H['actor'].split()[-1]} {H['early_idea']}. That same year, "
                 f"{H['adopt_what']}. The practical result was striking: {H['adopt_scene']}.")
    p.append(f"Not everyone welcomed the change, which struck some observers as an intrusion into matters that had "
             f"always been settled locally. {cap(H['resistance'])}, and debates about the new system filled "
             f"newspaper columns, lecture halls, and meetings for years. Yet most people adopted it within a "
             f"relatively short time, if only because so much of ordinary life had come to depend on it. "
             f"{H['spread']}.")
    p.append(f"Official recognition, as so often happens, lagged well behind everyday practice. It was not until "
             f"{H['official_year']} that {H['official_what']}. By then, what had begun as a controversial "
             f"experiment had long since hardened into a habit that few people thought to question.")
    p.append(f"I find it remarkable how quickly an innovation can disappear into ordinary life. We rarely stop to "
             f"think about {H['subject']}; it simply seems to be the way things are, as natural and inevitable as "
             f"the weather. Yet {H['legacy']}. Behind every system we take for granted is a set of choices made by "
             f"particular people trying to solve particular problems, and those choices could easily have been "
             f"made differently.")
    p = [combine(x, rng, rate=0.8, max_len=30) for x in p]
    n_cat = 3
    n_res = len(p) - 2
    n_reflect = len(p)
    o_roles = [o["actor_role"] for o in others]
    qs = [
        Q("The main purpose of the passage is to:",
          f"explain how and why {H['subject']} came to be widely adopted.",
          [f"compare {H['subject']} with similar systems in other countries.",
           f"describe the life and career of {H['actor']} in detail.",
           f"argue that {H['subject']} should be replaced with a newer system."], "CS", "main_idea", rng),
        Q(f"The main point of the {morph.ordinal(n_cat)} paragraph is that:",
          H["shift_q"],
          [f"the old practice had already been abandoned before {H['era']}.",
           "officials quickly passed laws to address the situation.",
           f"most people preferred the old practice to any new system."], "KID", "paragraph_main", rng),
        Q("It can reasonably be inferred from the passage that the old practice lasted as long as it did mainly because:",
          "for a long time its drawbacks caused little practical harm.",
          ["government officials required it by law.", "no one had ever proposed an alternative.",
           "it was more accurate than any later system."], "KID", "inference", rng),
        Q(f"The detail that {H['before_detail']} (paragraph 1) primarily functions to:",
          "illustrate a specific consequence of the old practice.",
          ["introduce the main criticism of the new system.", "explain why reform was unnecessary.",
           "provide evidence that the old practice was the most efficient one."], "CS", "function", rng),
        Q(f"Paragraph {n_reflect} differs from the rest of the passage in that it:",
          "presents the author's personal reflection on the change.",
          ["presents statistics about the change.", "describes opposition to the change.",
           "predicts how the system will change in the future."], "CS", "function", rng),
        Q(f"According to the passage, {H['official_what']} in:", f"{H['official_year']}.",
          [f"{y}." for y in year_distractors(H['official_year'], [H['early_idea_year'], H['adopt_year']], rng)],
          "KID", "detail", rng, keep_order=True),
        Q(f"According to the passage, {H['actor']} is best described as someone who:",
          "acted to put a practical system into use.",
          ["opposed the change at first.", "was mainly responsible for official recognition of the change.",
           "preferred the old practice to any new system."], "KID", "detail", rng),
        Q("The author most likely refers to \"a set of choices made by particular people\" in the last paragraph to suggest that:",
          "familiar systems are the result of human decisions rather than natural facts.",
          ["the people involved have been forgotten unfairly.", "most innovations fail to solve their problems.",
           "the system will soon be replaced."], "CS", "function", rng),
        vocab_q("plain", "obvious", 1, rng),
    ]
    return Passage(title="Passage II", label="INFORMATIONAL",
                   intro=f"This passage, \"{H['title']},\" was written for this practice test.",
                   paragraphs=p, questions=qs, kind="informational_humanities")


# =============================================================================== III. paired

def paired(rng) -> Passage:
    T = dict(rng.choice(topics.PAIRED))
    narr = person(rng)
    age = morph.number_word(rng.choice([15, 16, 17]))
    cap = morph.cap
    A = [
        f"{cap(T['topic'])} are hardly a new feature of American communities, although they are often described "
        f"as if they were. {T['a_history']}. {T['a_stat']}. Seen in this light, the current enthusiasm is less an "
        f"invention than a revival of an old and recurring idea.",
        f"For a time, many of these efforts faded from public view, displaced by changing tastes and by the "
        f"growth of suburbs. {T['a_revival']}. What began as a modest way to make use of neglected spaces soon "
        f"became something larger: a means by which residents could reshape their surroundings without waiting "
        f"for permission or funding from distant authorities.",
        f"Researchers in fields ranging from public health to urban planning have since documented benefits that "
        f"extend well beyond the obvious. In particular, "
        f"{T['a_benefit']}. Because such projects bring people of different ages, occupations, and backgrounds "
        f"into regular contact, they can function as informal community centers, places where neighbors who "
        f"might otherwise never meet discover shared concerns.",
        f"Yet these projects are often vulnerable in ways that their supporters are reluctant to acknowledge. "
        f"{cap(T['a_threat'])}. The situation highlights a tension at the heart of the movement: "
        f"{T['a_tension']}. Any honest account of their success must reckon with that tension rather than "
        f"celebrate their achievements alone.",
        f"None of this suggests that the movement is doomed, or that its supporters have been naive about the "
        f"obstacles they face. On the contrary, the most durable projects have "
        f"tended to be those whose organizers planned for these vulnerabilities from the beginning, securing "
        f"agreements with property owners, cultivating relationships with local officials, and recruiting younger "
        f"participants who could carry the work forward. Enthusiasm may launch a project, but only careful "
        f"planning sustains one.",
    ]
    B = [
        f"For as long as I could remember, {T['b_site']} had been nothing but {T['b_before']}. {T['b_dare']} "
        f"Nobody stayed long, and nobody seemed to expect that it would ever be anything else.",
        f"The summer I turned {age}, {T['b_leader']} decided that something should change. There were phone calls "
        f"and letters and meetings I was not invited to, and then one morning there was a sign-up sheet taped to "
        f"every door on the block asking for one Saturday of work from every household.",
        f"I gave one Saturday because my mother made me. I gave the next because I wanted to see what would happen. "
        f"We {T['b_task']}. A neighbor I had never heard say more than \"good morning\" turned out to know "
        f"everything about {T['b_expert_skill']} and would not stop talking about it, and by the end of the "
        f"summer I had learned more from him than from a year of school.",
        f"What surprised me most was not the finished {T['place_word']}, though it was better than I had imagined. "
        f"It was what happened around it: {T['b_surprise']}. People who had lived side by side for years, nodding "
        f"politely and nothing more, were finally talking to one another.",
        f"Not everything went smoothly. There were arguments about schedules and money, and one neighbor "
        f"complained so often that we began to joke about it. But even the arguments felt different from before. "
        f"People were disagreeing about something they shared, which, I eventually realized, is not the same thing "
        f"as having nothing to say to one another at all.",
        f"I am in college now, {T['b_now']}, and I have read the research about what projects like ours do for a "
        f"neighborhood. It all rings true, and I can cite the studies if anyone asks. But no study can capture what "
        f"it felt like the first time I walked past that spot and saw it full of people I knew.",
    ]
    A = [combine(x, rng, rate=0.8, max_len=30) for x in A]
    B = [combine(x, rng, rate=0.5) for x in B]
    paras = [("A", t) for t in A] + [("B", t) for t in B]
    qs = [
        Q("According to Passage A, one reason these community projects can be vulnerable is that:",
          T["a_threat_q"],
          ["they rarely attract volunteers after the first year.", "they are opposed by most researchers.",
           "they cannot be adapted to different neighborhoods."], "KID", "detail", rng),
        Q(
            "As it is used in paragraph 3, the word *informal* most nearly means:", "unofficial.",
            ["impolite.", "temporary.", "secret."], "CS", "vocab", rng),
        Q("Based on Passage A, which statement best captures the tension the author identifies in the fourth paragraph?",
          morph.cap(T["a_tension"]) + ".",
          ["Such projects succeed only when governments pay for them.", "Such projects appeal mainly to older residents.",
           "Such projects rarely last more than a single season."], "KID", "summary", rng),
        Q("Which of the following details does the narrator of Passage B highlight as the most surprising result of the project?",
          T["b_surprise_q"],
          [f"The size of the finished {T['place_word']}", "The number of volunteers who signed up",
           f"The cost of building the {T['place_word']}"], "KID", "detail", rng),
        Q("In the context of Passage B, the main point of the eighth paragraph is that the narrator:",
          "moved from reluctance to curiosity as the work revealed unexpected things about the neighbors.",
          ["regretted volunteering for the project.", "was more interested in the work's difficulty than in its results.",
           "had trouble persuading neighbors to help."], "KID", "paragraph_main", rng),
        Q("Based on Passage B, it can reasonably be inferred that the narrator views the experience as:",
          "an influence on later interests and a lasting memory.",
          ["a chore that the narrator still regrets.", "less meaningful than the research the narrator has read.",
           "important mainly for its practical results."], "KID", "inference", rng),
        Q("Compared to Passage A, Passage B focuses more on:",
          f"a firsthand experience of creating one {T['place_word']}.",
          [f"the history of {T['topic']}.", "conflicts over who owns the land.", f"research about {T['topic']}."],
          "IKI", "comparison", rng),
        Q("Which of the following elements of Passage A is NOT included in Passage B?",
          "A historical account of earlier projects of this kind",
          [f"A description of preparing a site for a {T['place_word']}", "A reference to research on such projects",
           "A mention of neighbors interacting with one another"], "IKI", "comparison", rng),
        Q(f"The authors of both passages would most likely agree that {T['topic']}:",
          "can strengthen connections among neighbors.",
          ["are valuable mainly for economic reasons.", "should be run by city governments.",
           "were more popular in the past than they are today."], "IKI", "comparison", rng),
    ]
    return Passage(title="Passage III", label="INFORMATIONAL",
                   intro=(f"Passage A, \"{T['a_title']},\" and Passage B, a personal essay, were written for this "
                          f"practice test."),
                   paragraphs=[t for _, t in paras], questions=qs, kind="paired_informational",
                   meta={"pair_split": len(A)})


# =============================================================================== IV. natural science

def discovery(rng) -> Passage:
    D = dict(rng.choice(topics.DISCOVERIES))
    others = [d for d in topics.DISCOVERIES if d["key"] != D["key"]]
    cap = morph.cap
    p = [
        f"For much of the twentieth century, scientists were confident that they understood {D['subject']}. The "
        f"standard explanation held that {D['old_view']}. The reasoning seemed sound, even obvious: "
        f"{D['old_reason']}. In practice, {D['old_practice']}. There was, however, one nagging difficulty that the "
        f"explanation never fully resolved: {D['old_problem']}.",
        f"In {D['anomaly_year']}, {D['anomaly_who']}, {D['anomaly_role']}, noticed something that did not fit: "
        f"{D['anomaly_what']}. Most colleagues, who had little reason to doubt an explanation that had served them "
        f"well for decades, were unimpressed. They assumed that {D['dismissal']}. Observations "
        f"that contradict a well-established theory are easy to explain away, particularly when the theory has "
        f"served its users well for decades, and for a time this one was explained away too.",
        f"Progress, when it finally came, depended on new collaborators and, eventually, on new tools and techniques "
        f"that had not existed when the first observation was made. {D['partner']}, "
        f"{D['partner_role']}, took up the problem, but the work was slow and frustrating, because "
        f"{D['obstacle']}. Then, in {D['turn_year']}, came a breakthrough: {D['turn_what']}.",
        f"Even so, a single observation, however intriguing, could not overturn decades of scientific agreement. "
        f"Skeptics reasonably demanded stronger evidence, and they were right to do so. That evidence arrived in "
        f"{D['proof_year']}, when {D['proof_what']}. Moreover, {D['proof_detail']}.",
        f"The episode illustrates a recurring pattern in the history of {D['field']}. An unexpected observation is "
        f"rarely enough, by itself, to change established opinion; scientists are trained to be cautious, and most "
        f"surprising results do turn out to be errors. What eventually persuades a skeptical community is an "
        f"accumulation of independent lines of evidence, each of which would be difficult to dismiss on its own "
        f"and which together become impossible to ignore.",
        f"Acceptance came gradually rather than all at once, as is typical when an established idea gives way. "
        f"{D['accept_when']}, {D['accept_what']}. The shift was later marked by {D['accept_marker']}, a sign of how "
        f"thoroughly the once-dismissed observation had been absorbed into the mainstream of {D['field']}.",
        f"Today, {D['today']}. That finding has, in turn, raised new questions, including {D['open_q']}. The story "
        f"is a reminder that science advances not only by answering questions but by discovering which questions "
        f"are worth asking. Overturning one theory, it turns out, often opens the door to many more questions.",
    ]
    p = [combine(x, rng, rate=0.7, max_len=30) for x in p]
    o_anom = [o["anomaly_role"] for o in others]
    qs = [
        Q(f"In the context of the passage, how does the observation made in {D['anomaly_year']} relate to the standard explanation described in paragraph 1?",
          "The observation challenged the standard explanation.",
          ["The observation confirmed the standard explanation.",
           "The observation supported the standard explanation in some ways but not in others.",
           "The observation had no bearing on the standard explanation."], "IKI", "relationship", rng, keep_order=True),
        Q("Which of the following statements best summarizes the events described in paragraph 3?",
          f"New work led to a breakthrough when {D['turn_what'].split(',')[0]}.",
          [f"{D['partner']} disproved the earlier observation.", "Funding for the research was withdrawn.",
           "The researchers abandoned the problem for several years."], "KID", "summary", rng),
        Q("The main purpose of the fourth paragraph is to:",
          "explain why further evidence was needed and describe the evidence that followed.",
          ["describe the life of the scientist who made the first observation.",
           "argue that the skeptics were careless.", "explain how the discovery is used today."], "CS", "paragraph_main", rng),
        Q(f"According to the passage, before {D['anomaly_year']} most scientists believed that:",
          f"{D['old_view']}.", [f"{o['old_view']}." for o in others[:3]], "KID", "detail", rng),
        Q(f"In the context of the passage, the statement in paragraph 2 that colleagues \"assumed that {D['dismissal']}\" mainly serves to:",
          "show how others explained away the observation.",
          ["prove that the observation was mistaken.", "describe the procedure used to make the observation.",
           "suggest that the observer was careless."], "CS", "function", rng),
        Q(f"According to the passage, {D['anomaly_who']} was:", f"{D['anomaly_role']}.",
          [f"{r}." for r in o_anom[:3]], "KID", "detail", rng),
        Q(f"In the context of the passage, the detail that {D['proof_detail']} provides support for the claim that:",
          f"the new explanation of {D['subject']} was correct.",
          ["the original observation had been contaminated.", "the standard explanation was still largely accurate.",
           "further research on the subject was unnecessary."], "IKI", "function", rng),
        Q(f"According to the passage, the evidence described in paragraph 4 came in:", f"{D['proof_year']}.",
          [f"{y}." for y in year_distractors(D['proof_year'], [D['anomaly_year'], D['turn_year']], rng)],
          "KID", "detail", rng, keep_order=True),
        Q("Based on the passage, the phrase \"opens the door\" (last paragraph) is most likely meant to be read:",
          "figuratively; answering one question leads researchers to new ones.",
          ["literally; laboratories expanded after the discovery.", "literally; more scientists were hired.",
           "figuratively; the new explanation was later disproved."], "CS", "literal", rng, keep_order=False),
    ]
    return Passage(title="Passage IV", label="INFORMATIONAL",
                   intro=f"This passage, \"{D['title']},\" was written for this practice test.",
                   paragraphs=p, questions=qs, kind="informational_natural_science")


# =============================================================================== section

def build_section(rng) -> Section:
    passages = [literary(rng), history(rng), paired(rng), discovery(rng)]
    n = 1
    for k, p in enumerate(passages):
        p.title = f"Passage {'I II III IV'.split()[k]}"
        for q in p.questions:
            q.number = n
            q.scored = n >= 10
            n += 1
    return Section(name="reading", title="Reading", minutes=40, directions=DIRECTIONS, passages=passages)
