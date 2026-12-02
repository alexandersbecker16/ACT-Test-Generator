"""Literary narrative generator.

A story is assembled from four independent choices:

* a **plot archetype** (an apprenticeship, a last day before a place closes,
  a cherished object, a costly mistake, a competition, a discovered secret,
  a newcomer finding a place);
* a **setting** from :mod:`settings` (bakery, boatyard, orchard, ...);
* a **narrator** (first person or third person limited);
* a **cast** (names, genders, the companion's relationship and temperament).

Each archetype is a sequence of beats.  Beats are written with ``[a|b]``
alternatives so the same beat comes out differently from form to form, and
each beat records the facts that questions are later built from (the
narrator's opening attitude, a simile, a line of dialogue and its tone, the
cue the expert notices, the point of a paragraph, what the ending implies).
"""
from __future__ import annotations

from ..lang.realize import R, cap
from . import settings as S_

TRAITS = {
    "reluctant": "reluctant to be there and eager for the day to end.",
    "nostalgic": "wistful about a place that is about to change hands.",
    "superstitious": "privately convinced that a particular object brings good luck.",
    "eager": "anxious to prove that the job can be trusted to a beginner.",
    "anxious": "nervous about how the work will be judged in public.",
    "impatient": "bored by the chore and impatient to finish it.",
    "lonely": "lonely and unsure of a place in a new town.",
}

THEMES = {
    "apprentice": "a young person's growing appreciation for a skill through time spent with an expert.",
    "closing": "an adult's return to a familiar place on the eve of its sale and what the place has meant.",
    "object": "an ordinary object that takes on special importance to the person who owns it.",
    "mistake": "a beginner's serious mistake and the unexpected response it receives.",
    "performance": "a young person's experience of having work judged and what the experience teaches.",
    "discovery": "a discovery that changes how a young person understands an older relative.",
    "newcomer": "a newcomer's gradual sense of belonging through shared work.",
}

TONE_WRONGS = ["angry and defensive.", "apologetic and uncertain.", "long-winded and technical.",
               "openly hostile.", "tearful and sentimental.", "cold and dismissive.", "boastful and exaggerated.",
               "deliberately confusing.", "anxious and hurried."]


class Story:
    def __init__(self):
        self.paras: list[str] = []
        self.mains: list[tuple[int, str, list[str]]] = []
        self.f: dict = {}
        self.used: set = set()

    def add(self, text: str, main=None) -> int:
        self.paras.append(text)
        n = len(self.paras)
        if main:
            self.mains.append((n, main[0], main[1]))
        return n


def _cast(rng, narration, archetype):
    pg = rng.choice("fm")
    pname = rng.choice(S_.FIRST_F if pg == "f" else S_.FIRST_M)
    # opposite-gender companion in third person keeps pronouns unambiguous
    cg = ("m" if pg == "f" else "f") if narration == "third" else rng.choice("fm")
    rel_f = ["grandmother", "aunt", "great-aunt", "grandmother"]
    rel_m = ["grandfather", "uncle", "great-uncle", "grandfather"]
    employer = archetype in ("mistake", "newcomer") or (archetype == "performance" and rng.random() < 0.4)
    cfirst = rng.choice(S_.FIRST_F if cg == "f" else S_.FIRST_M)
    while cfirst == pname:
        cfirst = rng.choice(S_.FIRST_F if cg == "f" else S_.FIRST_M)
    sur = rng.choice(S_.SURNAMES)
    if narration == "first":
        V = dict(N="I", n="I", Np="My", np="my", no="me", nr="myself", QN="the narrator", QNp="the narrator's",
                 nname=pname, we="we", We="We", us="us", our="our", mine="mine")
    else:
        sp = {"f": ("she", "her", "her", "herself"), "m": ("he", "him", "his", "himself")}[pg]
        V = dict(N=pname, n=sp[0], Np=sp[2].capitalize(), np=sp[2], no=sp[1], nr=sp[3], QN=pname, QNp=pname + "'s",
                 nname=pname, we="they", We="They", us="them", our="their", mine={"f": "hers", "m": "his"}[pg])
    cp = {"f": ("she", "her", "her", "herself"), "m": ("he", "him", "his", "himself")}[cg]
    if employer:
        title = {"f": rng.choice(["Mrs.", "Ms."]), "m": "Mr."}[cg]
        C = f"{title} {sur}"
        QC = C
        rel = "employer" if archetype != "newcomer" else "neighbor"
    else:
        rel = rng.choice(rel_f if cg == "f" else rel_m)
        if rel in ("aunt", "uncle") and rng.random() < 0.5:
            C = f"{rel.capitalize()} {cfirst}"
            QC = C
        else:
            C = f"{V['np']} {rel}"
            QC = f"{V['QNp']} {rel}"
    V.update(C=C, Cc=cap(C), cs=cp[0], Cs=cp[0].capitalize(), co=cp[1], cp=cp[2], Cp=cp[2].capitalize(), cr=cp[3],
             QC=QC, rel=rel, cfirst=cfirst)
    return V


def _vars(rng, S, narration, archetype):
    V = dict(S)
    V.update(_cast(rng, narration, archetype))
    V["age"] = rng.choice(["thirteen", "fourteen", "fifteen", "sixteen"])
    V["years"] = rng.choice(["thirty", "thirty-five", "forty", "nearly fifty"])
    V["season"] = rng.choice(["late October", "early March", "the middle of July", "a gray week in November",
                              "the first warm week of May", "late August"])
    V["plan"] = rng.choice(["a trip to the lake with friends", "a birthday party across town", "a long afternoon of doing nothing at all",
                            "a movie that everyone at school had already seen", "a pickup game at the park"])
    V["vehicle"] = rng.choice(S_.SIMILE_VEHICLES)
    V["perceive"] = "listening" if S["key"] in ("bakery", "piano", "bees", "clocks", "violins") else "watching"
    V["Obj"] = cap(S["obj"])
    V["Tool"] = cap(S["tool"])
    V["Tool_s"] = cap(S["tool_s"])
    V["Place_s"] = cap(S["place_s"])
    V["Obj_desc"] = cap(S["obj_desc"])
    V["Modern"] = cap(S["modern"])
    return V


def _simile(st, n, thing, V, others):
    st.f["simile"] = (n, thing, V["vehicle"], others)


# ------------------------------------------------------------------------------------------- shared beats
# Interchangeable descriptive and reflective paragraphs.  Archetypes call
# ``extra`` at points where a pause in the action fits; which beat is used,
# and whether one is used at all, varies from form to form.

EXTRAS = {
    "memory": [
        "Years before, when {N} was small enough to be lifted onto a stool to watch, {C} had let {no} hold {tool} for a whole "
        "afternoon without using it, simply so that {n} could get used to the weight of it. {N} had forgotten that afternoon "
        "entirely until now, and the memory returned with a [strange|startling] completeness: the stool, the light, the smell of "
        "{smell}, and {C} humming something tuneless under {cp} breath.",
        "{N} had a [dim|single, sharp] memory of coming to {place_s} as a very young child, holding someone's hand, and being told "
        "not to touch anything. {N} had obeyed so completely that {n} had touched nothing at all, not even the [door|railing], and "
        "{n} remembered being [disappointed|relieved] when it was time to leave without understanding which of the two {n} felt.",
    ],
    "close": [
        "{N} [studied|looked hard at] {obj} for a long time. Up close it was [less impressive|more complicated] than it had seemed "
        "from across the room: there were [scratches|marks] that only made sense if you knew what had caused them, and [repairs|patches] "
        "on top of older repairs, each one the record of some afternoon like this one, when someone had decided it was worth the "
        "trouble to keep it going.",
        "What struck {N} most about {obj} was how much attention it had already absorbed. It had been [handled|looked after] by "
        "people who had never met one another, across years that none of them could have imagined, and each of them had left it "
        "a little different and, if they had been careful, a little better than they had found it.",
    ],
    "hands": [
        "{N} had always noticed {C}'s hands before anything else about {co}. They were [broad|narrow] and [scarred|weathered] across "
        "the knuckles, and they moved with an economy that seemed almost [careless|lazy] until {n} tried to copy it, at which point "
        "it became clear that every motion had been [worked out|settled] long ago and that nothing about it was careless at all.",
        "There was a particular way {C} had of standing while {cs} worked, with {cp} weight on one foot and {cp} head tipped a "
        "little to one side, as if the work were a person telling {co} a long story and {cs} did not want to miss the end of it. "
        "{N} had seen that posture [all {np} life|for years] without once wondering what it meant.",
    ],
    "place": [
        "{Place_s} had been there [longer than anyone could say|since before the war], and it showed. The floorboards dipped where "
        "generations of feet had stood in the same places, the light switches were the old kind that turned rather than flipped, "
        "and the [walls|rafters] held {smell} so deeply that {N} [suspected|was fairly sure] the smell would outlast the building.",
        "In the corner hung a calendar [three|five|eleven] years out of date, and on the shelf beneath it sat a radio that played "
        "only one station, faintly, as though from very far away. Nothing in {place_s} had been arranged for visitors; everything "
        "was where it was because that was where it was needed, and the effect was [oddly|unexpectedly] restful.",
    ],
    "sound": [
        "For a long time the only sound was {sound}. {N} had not known that a room could be so full and so quiet at the same time. "
        "Outside, a [car|truck] passed and a dog barked somewhere down the road, and the sounds seemed to arrive from another "
        "world, one in which people were in a hurry and nothing needed to be done carefully.",
        "{N} had expected the work to be [noisy|dramatic], but most of it was [waiting|watching]. {C} {step}, and then did nothing "
        "for what seemed a very long time, and then {step} again. Between those moments there was only {sound} and, under it, the "
        "[slow|steady] breathing of two people paying attention to the same thing.",
    ],
    "thought": [
        "{N} thought about school, which would start again [soon|in a few weeks], and about the version of {nr} that people there "
        "knew: quick, a little sarcastic, uninterested in anything that took longer than a song. That version did not seem to fit "
        "in {place_s}, and {N} was [surprised|faintly alarmed] to find that {n} did not entirely miss it.",
        "It occurred to {N}, not for the first time, that most of the adults {n} knew spent their days doing things they could not "
        "explain to anyone else. {C} was different. Whatever {cs} did here, {cs} could have shown it to a child, and the child "
        "would have understood at once whether it had been done well.",
    ],
    "weather": [
        "Outside, the weather [turned|shifted] the way it does in {season}, the [light|sky] going from white to gray to a thin, "
        "watery gold. Neither of {us} remarked on it. Inside {place_s}, the change showed only in the [window|light on the floor], "
        "which [lengthened|faded] by degrees until {C} reached up, without looking, and switched on the lamp.",
        "The [afternoon|morning] wore on. A delivery truck came and went; somebody's phone rang [twice|three times] and stopped. "
        "{N} had the sense, which {n} would remember for years afterward, of time moving at two speeds at once: quickly in the "
        "world outside and very slowly in the small space where the work was being done.",
    ],
}


def extra(rng, V, st, allowed=None):
    used = st.used
    kinds = [k for k in EXTRAS if k not in used and (allowed is None or k in allowed)]
    if not kinds or rng.random() < 0.12:
        return
    k = rng.choice(kinds)
    used.add(k)
    st.add(R(rng, rng.choice(EXTRAS[k]), **V))


# ------------------------------------------------------------------------------------------- archetypes

def apprentice(rng, V, st):
    r = lambda t: R(rng, t, **V)
    st.f["trait"] = "reluctant"
    st.add(r(rng.choice([
        "It was {season}, and {C} had [asked|told] {no} to come along to {place}. {N} was {age} and had [other plans|plans of {np} own]: "
        "{plan}. Instead, {n} stood just inside the door with {np} hands in {np} pockets, watching {C} set down a canvas bag and "
        "study {obj} the way a doctor studies a patient. {N} [checked the time|looked at {np} phone] [twice|three times] before "
        "anyone said a word.",
        "{N} had not wanted to come. {C} had [asked|insisted] at breakfast, and {np} mother had given {no} the look that meant the "
        "question was already settled, so at {age} {n} found {nr} [riding|sitting] in the passenger seat on the way to {place} "
        "instead of [heading off to|thinking about] {plan}. {N} [said almost nothing|kept {np} answers to a single word] the "
        "whole way there.",
    ])))
    n = st.add(r("{Place_s} smelled of {smell}, and [under that|beneath it] was the [particular|peculiar] smell of a place that had been "
                 "[closed up|left alone] [for too long|longer than it should have been]. {Obj_desc}. "
                 "To {no} it looked like {vehicle}, [patient and a little sad|forgotten and faintly hopeful]. [A single window|One dusty window] "
                 "let in a band of pale light, and {N} [counted the minutes|watched the light creep across the floor] and tried not to think "
                 "about what {np} friends were doing without {no}."))
    _simile(st, n, V["obj"], V, [V["tool"], "a doctor", "a band of pale light"])
    st.add(r("{N} had known {C} [all {np} life|for as long as {n} could remember], but mostly as the relative who arrived late to "
             "holidays with [sawdust|flour|grease|dust] on {cp} sleeves. {Cs} had learned {craft} from an older neighbor and had "
             "{career} for {years} years, [mostly for people who could not afford to pay much|usually for little more than the "
             "pleasure of it]. People in town said that {cs} could fix almost anything, though {N} had never been sure whether they "
             "meant it as a compliment."))
    extra(rng, V, st)
    n = st.add(r("{Cs} opened the bag and took out {tool}, handling it with the kind of care most people reserve for photographs or "
                 "old letters. {N} had expected something more modern, since every video {n} had ever seen about {craft} involved "
                 "{modern}, and {n} said so, a little more sharply than {n} meant to. {C} turned {tool_s} over in {cp} hand "
                 "before answering. \"{Modern} is fine,\" {cs} said [mildly|without looking up]. \"But this has never once needed charging.\""))
    st.f["reply"] = (n, f"{V['QC']}'s response to {V['QNp']} remark about {V['modern']}", "dry and unbothered.")
    st.f["inf1"] = (f"{cap(V['QC'])}'s comment about {V['tool_s']} in paragraph {n} most strongly suggests that {V['cs']} values the tool's:",
                    "reliability and simplicity.", ["monetary value.", "modern design.", f"connection to a famous {V['worker']}."])
    n = st.add(r("For the next [two hours|hour and a half], {N} sat on an overturned crate and watched while {C} {task_past}. "
                 "Every so often {cs} {step} and tilted {cp} head, {perceive} for what {cs} called \"the tell\": "
                 "{sign}, which meant that {sign_means}—or that it was not yet. To {N}, nothing seemed to change at all. "
                 "{N} said nothing, but {n} began to [count|estimate] how much work remained, and the number was not encouraging."),
               main=(f"{V['QN']} cannot yet notice what {V['QC']} notices and is discouraged by how much work remains.",
                     [f"{V['QN']} is impatient to try the work without help.", f"{V['QC']} works quickly so that they can leave early.",
                      f"{V['QN']} immediately understands why {V['QC']} works so carefully."]))
    st.f["detail"] = (f"According to the passage, {V['QC']} could tell that {V['sign_means']} by noticing:", V["sign"])
    st.add(r("Somewhere in the [second hour|middle of the afternoon], {N} stopped checking the time. {N} could not have said exactly "
             "when it happened. The work was not exciting, not in any way that would have made sense to {np} friends, but there was "
             "something absorbing about the patience of it, about the way {C} seemed to be having a long and careful conversation "
             "with {obj} in a language {N} did not yet speak."))
    extra(rng, V, st)
    st.add(r("Then {C} [stopped|straightened up], held out {tool_s}, and told {no} that it was {np} turn. {N} protested that {n} "
             "would only ruin it, but {C} shook {cp} head and said that most things were much harder to ruin than people imagined. "
             "{Cs} [guided|placed] {np} hand where {cp} own had been. \"Small,\" {cs} said. \"Smaller than you think. Now pay attention.\""))
    st.add(r("At first {N} noticed nothing at all, and {n} began to suspect that the whole thing was a kind of joke that adults "
             "played on children. Then, underneath everything else, {n} caught it: {sign}. {N} [tried again|adjusted], so slightly "
             "that {n} was not sure {n} had moved at all, and then again, until at last {success}. {N} realized that {n} had been "
             "holding {np} breath, and {n} let it out slowly, half afraid that even so small a movement would undo what {n} had done."))
    extra(rng, V, st, allowed=['weather', 'thought', 'place'])
    st.add(r("By the time {we} finished, it was dark outside. On the drive home, {C} asked whether {N} had been bored. {N} "
             "considered lying. \"At first,\" {n} admitted. Then {n} looked down at {np} hands, which still smelled faintly of "
             "{smell}. \"Not at the end.\""))
    st.add(r("{C} laughed and turned up the radio, and for the rest of the drive {N} found {nr} {perceive} for "
             "{sign} in everything—in the hum of the engine, in the [rhythm|pattern] of the road—without quite meaning to."))
    st.f["ending"] = ("The last paragraph most strongly suggests that:",
                      f"the afternoon has changed the way {V['QN']} pays attention.",
                      [f"{V['QN']} is annoyed by the music on the radio.", f"{V['QN']} plans to stop helping {V['QC']}.",
                       f"{V['QC']} is disappointed in {V['QNp']} work."])


def closing(rng, V, st):
    r = lambda t: R(rng, t, **V)
    st.f["trait"] = "nostalgic"
    V = dict(V, child=rng.choice(["nine", "ten", "eleven"]))
    r = lambda t: R(rng, t, **V)
    st.add(r(rng.choice([
        "The [letter|phone call] came in {season}: {C} had sold {place_s}. The new owners would take possession at the end of the "
        "month, and if {N} wanted to see the place [one more time|before it changed], {n} had better come soon. {N} [drove|took the "
        "train] up the following weekend, telling {nr} the whole way that it was only a building and that {n} was too old to be "
        "sentimental about [a building|a few rooms full of tools].",
        "{N} heard about the sale [from a cousin|in a two-line email] before {C} ever mentioned it. {Place_s} was going to new "
        "owners at the end of the month. {N} had not set foot there in [six|nearly eight|almost ten] years, and {n} was surprised by "
        "how quickly {n} [cleared {np} calendar|rearranged an entire week] to go back.",
    ])))
    st.add(r("{N} had been {child} the first summer {n} spent there. {C} had put {no} to work [sweeping|sorting|carrying] before "
             "teaching {no} anything at all, and only after weeks of that had {cs} let {no} try {task_ing}. {N} remembered the "
             "[heat|cold] of those mornings, {sound}, and the feeling of being trusted with something that mattered, which was "
             "not a feeling {n} had often had at {child}."))
    st.add(r("The road up was the same and not the same. A gas station {N} remembered had become a [bank|pharmacy], and a field "
             "where {n} had once watched a hot-air balloon come down was now a row of identical houses. {N} found {nr} slowing "
             "at every turn, as though {n} needed to confirm that the next one would still be there, and was oddly grateful "
             "each time that it was."))
    extra(rng, V, st, allowed=['hands', 'place', 'sound', 'weather', 'close'])
    n = st.add(r("Now the place was half empty. Boxes stood along the walls, labeled in {cp} square handwriting, and the shelves "
                 "[had been|were] cleared down to bare wood. {Obj_desc} remained where it had always been, too heavy or too old to move. In the "
                 "late light the room looked like {vehicle}, [full of the evidence of something that had already ended|quiet in a way "
                 "that did not seem permanent]."))
    _simile(st, n, "the half-empty room", V, ["a box of tools", "a sheet of instructions", "a summer morning"])
    st.add(r("{C} was [older|thinner] than {N} remembered, and slower getting out of a chair, but {cs} was working when {N} "
             "arrived, as if nothing were [about to change|different]. {Cs} {task_past}. {Cs} did not stop to say hello; {cs} only "
             "nodded toward {tool_s} on the bench, which was {cp} way of saying that {N} should make {nr} useful."))
    extra(rng, V, st, allowed=['hands', 'place', 'sound', 'weather', 'close', 'memory'])
    n = st.add(r("{We} worked [side by side|together] for most of an hour before {N} asked the question {n} had been carrying all the "
                 "way there. \"Aren't you sad about it?\" {C} [considered this|did not answer right away]. \"Sad is for things that "
                 "are finished,\" {cs} said at last, and went back to work."))
    st.f["reply"] = (n, f"{V['QC']}'s answer to {V['QNp']} question about the sale", "brief and deflecting.")
    vw = rng.choice([("woman", "she", "her", "She"), ("man", "he", "his", "He")])
    n = st.add(R(rng, "Late in the afternoon, a {vw} {N} did not recognize knocked on the open door. {vS} had grown up down the "
                 "road, {vs} said, and had heard about the sale. {vS} wanted to say that {vp} father had bought every one of "
                 "{vp} childhood [birthday presents|winter coats] with money he earned helping out at {place_s}, and that {vs} "
                 "had never forgotten it. {vS} stayed only a few minutes. After {vs} left, {C} was quiet for a long time.",
                 **dict(V, vw=vw[0], vs=vw[1], vp=vw[2], vS=vw[3])),
               main=(f"{place_noun(V)} meant more to people in the community than {V['QN']} had realized.",
                     [f"the new owners plan to change {V['place_s']} completely.", f"{V['QC']} regrets the decision to sell.",
                      f"a former neighbor wants to buy {V['place_s']}."]))
    st.add(r("When {we} had finished, {N} watched for {sign} the way {C} had taught {no} [years before|all those summers ago], "
                 "and {n} saw it, or thought {n} did. {C} looked over {np} shoulder and grunted, which from {co} was the highest "
                 "praise. \"You didn't forget,\" {cs} said."))
    extra(rng, V, st, allowed=['hands', 'place', 'sound', 'weather', 'close'])
    st.f["detail"] = (f"According to the passage, {V['QC']} had taught {V['QN']} to tell that {V['sign_means']} by noticing:", V["sign"])
    n = st.add(r("At the door, {C} pressed {tool_s} into {np} hands. {N} started to refuse—{n} lived in an apartment, {n} had no "
                 "use for it—but {C} closed {cp} fingers over {mine}. \"The building was never the point,\" {cs} said. \"Take it.\""))
    st.f["inf1"] = (f"By giving {V['tool_s']} to {V['QN']} in paragraph {n}, {V['QC']} most strongly suggests that {V['cs']} believes:",
                    "the skill and the relationship matter more than the building.",
                    [f"{V['QN']} should open a new {V['worker']}'s shop.", "the tool is too valuable to sell with the building.",
                     f"{V['QN']} has forgotten how to use it."])
    st.add(r("{N} drove [home|back to the city] with {tool_s} on the seat beside {no}. {N} had expected to feel [the sale|the "
             "loss] as a kind of ending, but [somewhere along the highway|by the time the lights of the city appeared] {n} realized "
             "that {n} was already wondering where in {np} small apartment {n} might find room to [work|practice]."))
    st.f["ending"] = ("The last paragraph most strongly suggests that:",
                      f"{V['QN']} has begun to think of the skill as something that can continue elsewhere.",
                      [f"{V['QN']} regrets having visited {V['place_s']}.", f"{V['QN']} plans to buy {V['place_s']} back.",
                       f"{V['QN']} intends to sell {V['tool_s']}."])


def place_noun(V):
    return cap(V["place_s"])


def obj_story(rng, V, st):
    r = lambda t: R(rng, t, **V)
    st.f["trait"] = "superstitious"
    n = st.add(r("{Tool_s} was [perfect|exactly right]. It was not [especially beautiful|much to look at], and it was not the kind of "
                 "thing that would attract attention in a shop window, yet it had [a kind of|real] presence. Its handle had been worn "
                 "smooth and slightly crooked by decades of use, and it lay on the bench like {vehicle}, [modest|unassuming] and "
                 "[faintly|somehow] expectant."))
    _simile(st, n, V["tool_s"], V, [V["obj"], "a shop window", "a family photograph"])
    st.add(r("{N} worked as a {worker} now, with {np} own customers and {np} own [small|rented] space, and whenever a job "
             "mattered—a difficult repair, a new client, work that someone had driven a long way to bring—{n} [made sure|saw to it] "
             "that {tool_s} was on the bench. {N} did not always use it. Often it simply lay there while {n} {task_past}. But it "
             "was there."))
    st.add(r(rng.choice([
        "A typical day began [early|before eight], with coffee and a list. {N} {task_past}, stopping now and then to look for "
        "{sign}, which meant that {sign_means}. Most of the work was [repetitive|slow] and invisible, the kind that people notice "
        "only when it has been done badly, and {N} had long ago made peace with the fact that the better {n} did it, the less "
        "anyone would ever think about it.",
        "{N} liked the mornings best, before the phone started ringing, when {place_s} still smelled of {smell} from the day "
        "before and nothing had yet gone wrong. In those hours {n} {task_past} without hurrying, and the rhythm of it [settled|steadied] "
        "{no} in a way that nothing else quite did.",
    ])))
    st.add(r("Customers noticed it. They would [pick it up|turn it over] while they waited, and they always seemed about to say "
             "something about it, and then they did not. People who knew nothing about {craft} liked it as much as people who did. "
             "{N} suspected that they felt in it what {n} felt: the [weight|evidence] of all the hours it had already worked, the "
             "sense that it knew more than they did."))
    st.add(r("{N} would not have called {nr} superstitious. {N} did not knock on wood or avoid black cats. But {n} had noticed "
             "that the work went better when {tool_s} was nearby, and {n} saw no reason to test the theory. It was a [private|small] "
             "arrangement, and {n} had never mentioned it to anyone."))
    st.add(r("It had belonged to {C}, who had {career} for {years} years and who had handed it over on the day {cs} retired, "
             "[without ceremony|wrapped in a page of newspaper]. \"It's a good one,\" {cs} had said. \"It knows its way around "
             "{sign}.\" That was all. {N} had taken this as a joke at the time; later {n} was not so sure."))
    st.add(r("{N} remembered the first time {n} had seen {C} use it, years earlier, in a [cramped|cluttered] room that smelled "
             "of {smell}. {C} had {step} and then waited, so long that {N} had begun to fidget, and then {cs} had made a single "
             "small adjustment and stepped back. Nothing about it had looked [impressive|remarkable]. Only later, when {N} tried "
             "to do the same thing and failed for most of a year, did {n} understand how much had been in that one small motion."))
    st.f["detail"] = (f"According to the passage, {V['QC']} said that {V['tool_s']} \"knows its way around\":", V["sign"])
    n = st.add(r("Once, a customer offered to buy it. [She|He] named a price that was [more than generous|absurdly high] and seemed "
                 "embarrassed to have asked. {N} [said|explained] that it was not for sale because it was [slightly bent|older than it "
                 "looked] and would not be much use to anyone else, which was true as far as it went. {N} did not mention {C}, or "
                 "the [arrangement|luck], or the fact that {n} would not have sold it for ten times the amount."))
    st.f["reply"] = (n, f"{V['QNp']} reasons for refusing the customer's offer", "half-truths.")
    st.f["inf1"] = ("The passage most strongly suggests that one reason customers find it hard to say what they think about "
                    f"{V['tool_s']} is that:", "they sense its long history but cannot easily put that feeling into words.",
                    ["they do not want to insult its owner.", f"they think {V['QN']} should replace it.",
                     f"they assume it is too valuable to discuss."])
    n = st.add(r("Then, one evening in {season}, {N} [came home|got back] from a job across town and realized that {tool_s} was "
                 "not in {np} bag. {N} [searched the bag twice|turned the bag inside out], then the car, then the bag again. {N} had "
                 "left it on a windowsill at the house where {n} had been working, and the owners, {n} remembered with a lurch, were "
                 "leaving for a week the next morning."),
               main=(f"{V['QN']} realizes that {V['tool_s']} has been left behind and fears losing it.",
                     [f"{V['QN']} decides to stop using {V['tool_s']}.", f"a customer returns {V['tool_s']} to {V['QN']}.",
                      f"{V['QN']} discovers that {V['tool_s']} has been damaged."]))
    st.add(r("{N} drove back [in the dark|through a steady rain] and knocked until a light came on. The owner, in a bathrobe, "
             "already had {tool_s} in hand. The owner had found it and set it aside, it turned out, because it looked like the kind "
             "of thing somebody would come back for. {N} offered thanks more times than the situation required and drove home "
             "with {tool_s} [on the seat beside {no}|in {np} coat pocket], where {n} could feel it."))
    st.add(r("That night {N} called {C} and, for the first time, told {co} about the arrangement. {C} laughed for a long "
             "time. \"It was never the tool,\" {cs} said finally. \"But keep it close anyway. It doesn't hurt.\" {N} hung up and "
             "set {tool_s} on the [bench|kitchen table], where {n} could see it from bed."))
    st.f["ending"] = ("The last paragraph most strongly suggests that:",
                      f"{V['QN']} still values {V['tool_s']} even after {V['QC']} suggests that its power is imaginary.",
                      [f"{V['QN']} is embarrassed and plans to give {V['tool_s']} away.",
                       f"{V['QC']} wants {V['tool_s']} returned.", f"{V['QN']} has stopped believing in luck altogether."])
    st.f["inf_alt"] = True


def mistake(rng, V, st):
    r = lambda t: R(rng, t, **V)
    st.f["trait"] = "eager"
    st.add(r(rng.choice([
        "The summer {N} turned {age}, {n} went to work for {C} at {place}. It was the first real job {N} had ever had, and {n} "
        "[was determined|had made up {np} mind] to be [the best help|the most useful person] {C} had ever hired—quicker, "
        "more careful, never needing to be told twice.",
        "{N} had asked for the job at {place} three times before {C} finally said yes. {N} was {age}, and {n} meant to prove that "
        "{C} had made the right decision: {n} arrived early, stayed late, and never once let {C} see {no} [hesitate|unsure].",
    ])))
    n = st.add(r("{C} was not an easy person to work for. {Cs} said little and praised less, and {cs} had a way of watching that "
                 "made {N} feel like {vehicle}. {Cs} had {career} for {years} years, and [everyone in town|half the county] "
                 "brought their [trouble|work] to {co}, [usually|often] with an apology for how long they had waited."))
    extra(rng, V, st, allowed=['hands', 'place', 'close'])
    _simile(st, n, f"{V['QN']} being watched by {V['QC']}", V, [V["obj"], V["tool"], "a customer with an apology"])
    st.add(r("Over the first weeks, {N} learned the basics of {craft}. {C} {task_past}, and {N} watched and then tried, and {C} corrected "
             "{no} without comment, [moving|turning] {np} hands an inch this way or that. {Cs} taught {no} to look for {sign}, "
             "which meant that {sign_means}. By August {N} could see it nearly every time, and {n} was proud of that."))
    extra(rng, V, st, allowed=['sound', 'thought', 'weather', 'close'])
    extra(rng, V, st, allowed=['sound', 'thought', 'weather', 'hands'])
    st.f["detail"] = (f"According to the passage, {V['QC']} taught {V['QN']} that {V['sign_means']} when there was:", V["sign"])
    st.add(r("Then one [Thursday|afternoon], {C} had to leave for [an appointment|a funeral two towns over] and left {N} in charge. "
             "\"Nothing complicated,\" {cs} said on the way out. {N} [nodded|said {n} understood], already [enjoying|imagining] the "
             "feeling of being trusted with the place."))
    st.add(r("For the first half hour, everything went [well|smoothly]. {N} {task_past}, checking each step twice, and {n} "
             "allowed {nr} to imagine {C} returning to find the work finished and the place in order, and to imagine the small, "
             "approving nod that {cs} would give, which {N} had seen {co} give other people but had never yet received {nr}."))
    n = st.add(r("It took less than an hour for things to go wrong: {N} {mistake}, and by the time {n} realized what {n} had done, {ruin}. "
                 "{N} stood [looking at it|staring] for a long moment, as though looking hard enough might reverse it."),
               main=(f"a moment of carelessness leads {V['QN']} to make a costly mistake.",
                     [f"{V['QN']} discovers a mistake that {V['QC']} made years before.",
                      f"{V['QN']} handles an emergency calmly and well.", f"{V['QC']} returns early and catches {V['QN']} resting."]))
    st.add(r("The next two hours were among the longest of {np} life, partly because {n} tried to [fix|repair] the damage and only made it worse. "
             "{N} composed several speeches in {np} head, each beginning with an excuse and ending with an offer to quit. {N} "
             "considered, briefly and shamefully, saying nothing at all."))
    extra(rng, V, st, allowed=['thought', 'weather'])
    n = st.add(r("When {C} came back, {N} told {co} everything at once, in a rush, without any of the excuses. {C} looked at "
                 "the damage for a long time, and then, to {np} astonishment, {cs} laughed—not unkindly, but as though {cs} had been "
                 "reminded of something. \"Well,\" {cs} said. \"Now you're a real {worker}.\""))
    st.f["reply"] = (n, f"{V['QC']}'s reaction to {V['QNp']} confession", "calm and unexpectedly amused.")
    n = st.add(R(rng, "Then {cs} told a story {N} had never heard. When {cs} was about {N_age} and working for the {worker} who taught "
                 "{co}, {cs} had made a mistake so much worse that the old {worker} had not spoken to {co} for two days. \"And then "
                 "on the third day,\" {C} said, \"[she|he] handed me the same job and stood there while I did it again.\"", **dict(V, N_age=V["age"])))
    st.f["inf1"] = (f"{cap(V['QC'])}'s story in paragraph {n} most strongly suggests that {V['cs']} wants {V['QN']} to understand that:",
                    "even skilled people made serious mistakes when they were learning.",
                    ["the mistake will cost a great deal of money.", f"{V['QN']} should look for a different job.",
                     f"{V['QC']}'s teacher was an unfair employer."])
    st.add(r("The next morning, {C} handed {N} the same job and stood there while {n} did it again. {N} {step}, then waited, "
             "then looked for {sign}, and when at last {success}, {C} said nothing at all, which {N} had learned by then was "
             "[the point|a kind of praise]."))
    st.add(r("Years later, {N} still [kept|had] a reminder of that afternoon [on a shelf|in a drawer]. {N} did not keep it out of "
             "shame. {N} kept it because it marked the day {n} stopped trying to look like someone who never made mistakes and "
             "started, instead, to learn."))
    st.f["ending"] = ("The last paragraph most strongly suggests that:",
                      f"{V['QN']} has come to see the mistake as an important part of learning.",
                      [f"{V['QN']} is still ashamed of the mistake.", f"{V['QN']} never worked for {V['QC']} again.",
                       f"{V['QC']} never forgave the mistake."])


def performance(rng, V, st):
    r = lambda t: R(rng, t, **V)
    st.f["trait"] = "anxious"
    st.add(r(rng.choice([
        "On the morning of {event}, {N} [woke before the alarm|was awake long before it was light] and lay still, going over "
        "everything that could go wrong. The list was long. {N} was {age}, and {n} had never entered anything in {np} life "
        "except a spelling bee, which {n} preferred not to think about.",
        "{N} had been [dreading|thinking about] {event} for six weeks, and now that the morning had come {n} could not eat. "
        "{N} was {age}. {Np} entry, {entry}, sat [wrapped in a towel|packed in a box] by the door, and {n} kept checking on it "
        "as though it might have changed overnight.",
    ])))
    st.add(r("The idea had been {C}'s. {Cs} had {career} for {years} years and had [won|entered] the same competition more times "
             "than anyone could count, and when {cs} suggested that {N} try, {n} had said yes before {n} thought about what it "
             "meant. All summer they had worked on {entry}. {C} taught {no} the basics of {craft}, and {cs} taught {no} to look for {sign}, "
             "which meant that {sign_means}."))
    extra(rng, V, st, allowed=['hands', 'thought', 'memory', 'close', 'sound'])
    extra(rng, V, st, allowed=['hands', 'thought', 'memory', 'close', 'sound'])
    st.f["detail"] = (f"According to the passage, {V['QC']} taught {V['QN']} that {V['sign_means']} when there was:", V["sign"])
    n = st.add(r("The hall was enormous and loud. Long tables stretched [from one end to the other|the length of the room], covered "
                 "with entries, and the people bending over them moved slowly and spoke in low voices, like {vehicle}. Some of "
                 "the entries were so good that {N} [felt {np} stomach drop|wanted to turn around and leave]. {N} set down {entry} in "
                 "the space with {np} number and stepped back."))
    _simile(st, n, "the people examining the entries", V, [V["entry"], "a spelling bee", "a long table"])
    n = st.add(r("It was only then that {N} noticed the flaw: a small one, nothing anyone else would see at first, but {n} saw it, "
                 "and once {n} had seen it {n} could not see anything else. {N} had missed it at home in the rush of the morning. "
                 "It was too late now to do anything about it."),
               main=(f"{V['QN']} notices a small flaw in the entry that now seems impossible to ignore.",
                     [f"{V['QN']} realizes that the entry is the best in the hall.", f"{V['QC']} points out a flaw to the judges.",
                      f"{V['QN']} decides to withdraw from the competition."]))
    n = st.add(r("{N} found {C} by the door and said, in a voice {n} did not quite recognize, that maybe {n} should take the "
                 "entry home. {C} did not argue or reassure. \"You could,\" {cs} said. \"Or you could leave it there and find out what "
                 "they think. Those are the two choices.\" Then {cs} went to get coffee."))
    st.add(r("{N} stayed where {n} was, which was itself a kind of decision. {N} watched other entrants arrive with their own "
             "work wrapped in towels and boxes and [old blankets|newspaper], some of them chatting easily with the judges as though "
             "they had known one another for years, and {n} tried to read in their faces whether they had also found [flaws|mistakes] "
             "that morning and decided, as {n} had, to say nothing about them."))
    st.f["reply"] = (n, f"{V['QC']}'s response to {V['QNp']} suggestion about taking the entry home", "steady and practical.")
    st.add(r("The judging took [most of the afternoon|three hours]. {N} [walked the aisles|sat on a folding chair] and pretended not "
             "to watch the judges, who stopped at each table, conferred, wrote something down, and moved on. They stood at {np} "
             "table longer than {n} expected, and one of them bent close and seemed to look directly at the flaw."))
    extra(rng, V, st, allowed=['thought'])
    n = st.add(r("{N} did not win. {Np} entry received [an honorable mention|third place in its class], and a small card with "
                 "[a single handwritten comment|two lines of notes]. The judge had noticed the flaw. The judge had also written "
                 "that the work showed \"real patience.\" {C} read the card twice, nodded, and put it in {cp} shirt pocket as "
                 "though it belonged to {co}."))
    st.f["inf1"] = (f"{cap(V['QC'])}'s reaction to the judge's card in paragraph {n} most strongly suggests that {V['cs']} cares most about:",
                    f"the care {V['QN']} put into the work.",
                    ["whether the entry won first place.", "what other competitors think of the entry.",
                     "the flaw the judge noticed."])
    st.add(r("On the way home, {N} [talked without stopping|could not stop talking] about the other entries—how one had been done, "
             "why another had worked—and about what {n} would do differently next year. {N} did not notice until much later that "
             "{n} had said \"next year\" without deciding to."))
    st.f["ending"] = ("The last paragraph most strongly suggests that:",
                      f"{V['QN']} has become more interested in the work than in the result.",
                      [f"{V['QN']} is still upset about losing.", f"{V['QN']} has decided never to compete again.",
                       f"{V['QC']} is disappointed by the result."])


def discovery(rng, V, st):
    past = rng.choice([("an acceptance letter from a school of architecture in Chicago", "architecture school"),
                       ("an unused train ticket to New York", "a trip to New York"),
                       ("a job offer from a newspaper in Boston", "a newspaper job in Boston"),
                       ("a scholarship letter from a college of art", "art school"),
                       ("a letter offering a place in a music conservatory", "a music conservatory")])
    V = dict(V, past=past[0], past_s=past[1])
    r = lambda t: R(rng, t, **V)
    st.f["trait"] = "impatient"
    st.add(r(rng.choice([
        "The job was to clear out the storeroom at {place}, which {C} had been promising to do for [a decade|twenty years], and "
        "{N} had been [volunteered|recruited] for it without being asked. {N} was {age}. By ten in the morning {n} had decided "
        "that {n} hated cardboard boxes, mildew, and the entire concept of keeping things.",
        "{N} spent the first [Saturday|week] of {season} in the storeroom at {place}, sorting through boxes that {C} could not bear "
        "to throw away. {N} was {age} and could think of a hundred better ways to spend the day, and {n} [said so|mentioned them], "
        "at intervals, to no one in particular.",
    ])))
    n = st.add(r("The storeroom was [cold|stuffy] and [dim|narrow], lit by a single bulb. Boxes rose to the ceiling in uneven stacks "
                 "that leaned against one another like {vehicle}. Through the doorway {N} could hear {sound} as {C} worked out front, "
                 "and could smell {smell}."))
    extra(rng, V, st, allowed=['place', 'weather', 'close'])
    _simile(st, n, "the stacks of boxes", V, [V["tool"], "a single bulb", "a doorway"])
    st.add(r("Most of what {N} found was [ordinary|useless]: receipts, broken parts, [catalogs|calendars] from years before {n} was "
             "born. {N} sorted it into piles to keep and piles to throw away, and the second pile grew much faster than the first. "
             "Every so often {C} [called back|leaned in] to ask what {n} had found, and {N} answered in single words."))
    st.add(r("{C} had {career} for {years} years, and the boxes told the story of those years in no particular order: a "
             "[photograph|snapshot] of {co} as a young {worker}, squinting into the sun; a thank-you card from a customer whose name "
             "meant nothing to {N}; a newspaper clipping, brown with age, about a [flood|storm] that had closed {place_s} for a month. "
             "{N} [read|skimmed] them without much interest at first, and then, almost against {np} will, with more."))
    extra(rng, V, st, allowed=['thought', 'sound', 'memory'])
    n = st.add(r("Near the bottom of one box, under {keepsake}, {N} found an envelope [addressed to|with] {C}'s name in "
                 "[faded|careful] handwriting. Inside was {past}, dated [forty|nearly fifty] years earlier. {N} read it twice. Then "
                 "{n} carried it out front, where {C} {task_past}, and held it up."),
               main=(f"{V['QN']} finds evidence that {V['QC']} once had the chance at a very different life.",
                     [f"{V['QN']} finds a letter that {V['QC']} wrote to {V['QN']}.", f"{V['QN']} discovers that {V['place_s']} is "
                      "about to be sold.", f"{V['QN']} uncovers a valuable antique."]))
    n = st.add(r("{C} glanced at it and went back to work. \"Long time ago,\" {cs} said. When {N} asked why {cs} had never gone, "
                 "{cs} [shrugged|lifted one shoulder]. \"Somebody had to keep this place open.\" {Cs} {step} and did not say "
                 "anything else."))
    st.f["reply"] = (n, f"{V['QC']}'s first response to the envelope", "brief and almost dismissive.")
    n = st.add(r("It was not until [lunch|the end of the day] that {cs} told the rest. {Cp} own [father|mother] had fallen ill that "
                 "same summer, and the family had needed someone to run {place_s}. {Cs} had meant to go the following year, and then "
                 "the year after. \"I don't think about it much,\" {cs} said. \"I liked {past_s} as an idea. I like this as a "
                 "life.\""))
    st.f["inf1"] = (f"{cap(V['QC'])}'s account in paragraph {n} suggests that {V['cs']} views the decision not to pursue {V['past_s']} with:",
                    "acceptance rather than lasting regret.", ["bitter resentment toward the family.",
                                                               "embarrassment at having been offered the chance.",
                                                               "a determination to pursue it now."])
    st.add(r("{N} watched {co} for the rest of the afternoon in a way {n} had not before. {Cs} {task_past}, pausing to look for "
             "{sign}, which {cs} had once explained meant that {sign_means}, and {N} found {nr} trying to imagine {co} at {age} or "
             "eighteen, holding that envelope, deciding."))
    extra(rng, V, st, allowed=['hands', 'close', 'sound', 'memory'])
    st.f["detail"] = (f"According to the passage, {V['QC']} looks for {V['sign']} because it indicates that:",
                      V["sign_means"] + ".")
    st.f["detail_kind"] = "means"
    st.add(r("When {we} locked up, {N} asked whether {n} could keep the envelope. {C} looked at {no} for a moment, then nodded. "
             "{N} put it in {np} [backpack|jacket] carefully, the way {n} had seen {C} handle {tool}, as though it were something that "
             "could still break."))
    st.f["ending"] = ("The last paragraph most strongly suggests that:",
                      f"{V['QN']} has come to see {V['QC']}'s life with new respect.",
                      [f"{V['QN']} plans to attend {V['past_s']} instead.", f"{V['QC']} is angry that the envelope was found.",
                       f"{V['QN']} intends to throw the envelope away."])


def newcomer(rng, V, st):
    town = rng.choice(["Marlow", "Port Ellery", "Cedar Falls", "Halden", "North Fork", "Bellwood", "Ashby"])
    V = dict(V, town=town, rel="neighbor")
    r = lambda t: R(rng, t, **V)
    st.f["trait"] = "lonely"
    st.add(r(rng.choice([
        "{N} and {np} family moved to {town} in {season}, [too late|well after the start of the year] to make friends the easy "
        "way. {N} was {age}. In the first month, {n} spoke to perhaps four people who were not related to {no}, and two of "
        "them were [cashiers|bus drivers].",
        "In {town}, everyone seemed to have known everyone else since kindergarten. {N}, who was {age} and had arrived in {season} "
        "with a single suitcase and a box of books, spent most afternoons on the front steps of the rented house, watching the "
        "street and pretending to read.",
    ])))
    n = st.add(r("The town itself was [small|narrow] and [quiet|slow], with one main street that emptied out by six. After the "
                 "noise of the city, it felt to {N} like {vehicle}. {N} missed [buses|crowds|the sound of traffic] more than {n} "
                 "would have guessed."))
    st.add(r("{Np} parents were busy [with new jobs|unpacking and starting work] and kept asking, with a brightness that "
             "fooled no one, whether {n} had met anyone yet. {N} learned to answer [vaguely|with a shrug], and to spend the long "
             "afternoons walking the same few streets until {n} knew every [porch|mailbox] and every dog that barked from behind a "
             "fence, though not one of the people who lived there."))
    _simile(st, n, V["town"], V, [V["obj"], "a box of books", "a rented house"])
    st.add(R(rng, "{C}, who ran {place} [two doors down|across the street], had been watching. {N} learned this later. At the time {n} "
             "knew only that a {worker} with {sign_hands} came by one afternoon and asked, without introduction, whether {n} was "
             "busy. {N} [admitted|said] that {n} was not.", **V, sign_hands=rng.choice(["flour-dusted hands", "grease-stained hands",
                                                                                     "rough, scarred hands", "ink-stained fingers"])))
    n = st.add(r("\"Good,\" {C} said. \"I need help.\" When {N} asked why {cs} needed help from someone who knew nothing about "
                 "{craft}, {cs} [shrugged|looked at {no} as though the question were strange]. \"Because I have two hands and this "
                 "place needs four,\" {cs} said. \"And because nobody who knows anything wants to work for what I pay.\""))
    st.f["reply"] = (n, f"{V['QC']}'s explanation of why {V['cs']} needs help", "blunt but good-humored.")
    st.f["inf1"] = (f"The passage suggests that one reason {V['QC']} invited {V['QN']} to help was that {V['cs']} had noticed that {V['QN']}:",
                    "seemed to have no one to spend time with.", ["already knew a great deal about the work.",
                                                                    "needed money for school.", "had been sent by a teacher."])
    st.add(r("So {N} learned the basics of {craft}. {C} {task_past}, and {N} watched and tried and failed and tried again. {C} taught {no} to "
             "look for {sign}, which meant that {sign_means}. {N} could not see it for weeks, and then one afternoon {n} could, "
             "and {n} [felt absurdly proud|could not stop smiling]."))
    extra(rng, V, st, allowed=['hands', 'sound', 'place', 'close'])
    extra(rng, V, st, allowed=['hands', 'sound', 'place', 'close'])
    st.f["detail"] = (f"According to the passage, {V['QC']} taught {V['QN']} that {V['sign_means']} when there was:", V["sign"])
    n = st.add(r("Over the [fall|winter|following months], {N} came [most afternoons|every day after school]. People stopped in—"
                 "[customers|neighbors], children sent on errands, old friends of {C}'s who stayed to talk—and slowly they began "
                 "to know {no}. A woman from the [library|post office] asked about {np} [old city|school]. A boy {np} age showed "
                 "{no} a shortcut to the river."),
               main=(f"{V['QN']} gradually becomes part of the life of {V['place_s']} and the people around it.",
                     [f"{V['QN']} decides that {V['town']} will never feel like home.", f"{V['QC']} hires a second helper to replace {V['QN']}.",
                      f"{V['QN']} spends most afternoons alone on the front steps."]))
    st.add(r("One evening in [December|early spring], someone {N} barely knew called {np} name across the street, and {n} "
             "realized that {n} had stopped [counting|keeping track of] the people {n} spoke to. {N} could not have said when "
             "that had happened."))
    extra(rng, V, st, allowed=['weather'])
    st.add(r("That night, {N} [wrote|started a message] to a friend from {np} old school. {N} meant to describe {town}, but {n} "
             "found {nr} writing instead about {place_s}: about {sound}, about {smell}, about {sign}. \"You'd have to see it,\" "
             "{n} wrote at last. \"Come visit, and I'll show you.\""))
    st.f["ending"] = ("The last paragraph most strongly suggests that:",
                      f"{V['QN']} has begun to feel at home in {V['town']}.",
                      [f"{V['QN']} wants to move back to the old city.", f"{V['QN']} is no longer in contact with old friends.",
                       f"{V['QN']} plans to stop working at {V['place_s']}."])


ARCHETYPES = {"apprentice": apprentice, "closing": closing, "object": obj_story, "mistake": mistake,
              "performance": performance, "discovery": discovery, "newcomer": newcomer}


def _vary_name(para, V):
    """In third person, alternate repeated sentence-initial names with the pronoun.

    The companion always has the other gender in third-person stories, so the
    pronoun stays unambiguous."""
    import re
    name, pron = V["N"], V["n"].capitalize()
    count = [0]

    def sub(m):
        count[0] += 1
        return m.group(1) + (pron if count[0] % 2 == 0 else name) + m.group(2)
    return re.sub(r"((?:^|[.!?]\s+))" + re.escape(name) + r"(\s)", sub, para)


def build(rng):
    """Return (paragraphs, facts, vars, archetype, narration, title)."""
    archetype = rng.choice(list(ARCHETYPES))
    narration = rng.choice(["first", "third"])
    pool = [x for x in S_.SETTINGS if not (archetype == "performance" and x.get("no_contest"))]
    S = dict(rng.choice(pool))
    V = _vars(rng, S, narration, archetype)
    st = Story()
    ARCHETYPES[archetype](rng, V, st)
    if narration == "third":
        st.paras = [_vary_name(p, V) for p in st.paras]
    title_word = {"apprentice": "The Tell", "closing": "Last Day", "object": "Keepsake", "mistake": "The Same Job",
                  "performance": "Honorable Mention", "discovery": "The Envelope", "newcomer": "Four Hands"}[archetype]
    return st, V, archetype, narration, S, title_word
