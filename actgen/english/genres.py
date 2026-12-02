"""English passage genres.

Each builder draws a random world (person, place, field, dates ...) and
returns paragraphs of slot templates plus the metadata the item writer needs
(paragraph focus, tangents, purpose statements).  A sentence may carry a
follow-up sentence after ``>>``; follow-ups never appear in the passage but
are used for sentence-placement and add-a-sentence items."""
from __future__ import annotations

import string

from ..lang import morph
from ..lang.lexicon import FIRST_NAMES_F, FIRST_NAMES_M, LAST_NAMES, RIVERS, STATES, TOWN_PARTS_A, \
    TOWN_PARTS_B, RELATIVES
from . import worlds


class SafeDict(dict):
    def __missing__(self, key):
        return "{" + key + "}"


def alts(rng, text: str) -> str:
    """Expand «a|b|c» phrasing alternatives (kept apart from the [[...]] slot markup)."""
    import re
    return re.sub(r"«([^«»]*)»", lambda m: rng.choice(m.group(1).split("|")), text)


def fill(template: str, V: dict) -> str:
    # two passes so that facts containing {his} etc. are resolved too
    out = string.Formatter().vformat(template, (), SafeDict(V))
    return string.Formatter().vformat(out, (), SafeDict(V))


def town(rng) -> str:
    return rng.choice(TOWN_PARTS_A) + rng.choice(TOWN_PARTS_B)


def person(rng, gender=None) -> dict:
    g = gender or rng.choice("fm")
    first = rng.choice(FIRST_NAMES_F if g == "f" else FIRST_NAMES_M)
    last = rng.choice(LAST_NAMES)
    he, him, his = (morph.pronoun("s", g, c) for c in ("subj", "obj", "poss"))
    return dict(first=first, last=last, full=f"{first} {last}", g=g, he=he, He=he.capitalize(),
                him=him, his=his, His=his.capitalize(), hers=morph.PRONOUNS[("s", g)][3])


SMALL = {"a", "an", "the", "of", "at", "on", "in", "for", "and", "to", "by", "with"}


def title_case(s: str) -> str:
    ws = s.split()
    return " ".join(w if (i and w.lower() in SMALL) else (w[:1].upper() + w[1:]) for i, w in enumerate(ws))


def para(focus: str, *sentences: str) -> dict:
    return {"focus": focus, "sentences": list(sentences)}


# =========================================================================
# 1. Profile of an innovator
# =========================================================================

def profile(rng, short: bool = False) -> dict:
    P = person(rng)
    F = dict(rng.choice(worlds.FIELDS))
    mentor = person(rng)
    V = {**P, **F, "town": town(rng), "state": rng.choice(STATES), "city2": town(rng),
         "river": rng.choice(RIVERS), "mentor": mentor["full"], "mentor_last": mentor["last"],
         "college": f"the University of {rng.choice(STATES)}",
         "age": morph.number_word(rng.choice([8, 9, 10, 11, 12])),
         "n_projects": morph.number_word(rng.choice([30, 40, 50, 60])),
         "visitors": f"{rng.choice([80, 120, 150, 200, 250]) * 1000:,}",
         "build_years": morph.number_word(rng.choice([2, 3, 4]))}
    V["Project_short"] = morph.cap(F["project_short"])
    V["a_age"] = morph.a(V["age"])
    V["a_mentor_role"] = morph.a(F["mentor_role"])
    V["a_role"] = morph.a(F["role"])
    by = rng.randint(1948, 1975)
    V.update(birth=by, grad=by + 22, proj_year=by + rng.randint(32, 40), honor_year=by + rng.randint(44, 50))
    V["honor"] = rng.choice(["a national award for public service", "one of the field's highest honors",
                             "a lifetime achievement award", "a prestigious fellowship"])
    g = P["g"]

    p1 = rng.choice([
        para("{first}'s early interest in {discipline}",
             "Growing up in {town}, {state}, «a small river town where most families worked at the paper mill|a farming town of a few thousand people|a quiet town at the edge of the county», {full} [[v spend past s]] most afternoons {early}, often staying outside until it was too dark to see.",
             "{He} rarely [[v follow past s]] the instructions that came with a kit or a recipe[[j semi]]{he} preferred to work out problems on {his} own, even when that meant failing several times first. >> Teachers soon learned to let {him} finish a project before asking any questions about it.",
             "That stubborn curiosity, which some of {his} relatives found exhausting, would eventually lead {him} to {discipline}[[nrdel a definition of the field that {first} would eventually enter|{gloss}]]."),
        para("{first}'s childhood fascination with {discipline}",
             "Long before {full} became one of the most respected {roles} in the country, {he} [[v be past s]] {a_age}-year-old in {town} who [[v spend past s]] weekends {early}.",
             "{His} parents, who [[v run past p]] a small hardware store on the town's main street, [[w encouraged]] the habit by saving broken tools and leftover materials for {him}. >> They kept an entire shelf of spare parts set aside just for {him}.",
             "[[pro subj p x]] gave {him} a workbench in the garage and plenty of room to experiment, asking only that {he} clean up before dinner."),
    ])
    p2 = rng.choice([
        para("{first}'s training as {a_role}",
             "After high school, {first} studied {discipline} at {college}, where {he} met {mentor}, {a_mentor_role} known throughout the region for {mentor_trait}.",
             "{mentor_last} [[v insist past s]] that students learn by {method}[[j period]]{first} later called that lesson the most important of {his} entire career.",
             "[[tr sequence]]{he} [[v take past s]] a job at a small {workplace} in {city2}, where {he} spent several years {apprentice_task} and learning how real projects [[red began]].",
             "The work demanded long hours, careful calculations, and [[pat constant attention to detail|a person who pays attention to detail|being attentive to details all the time|details, which needed attention]], «but {first} has said that {he} would not trade those years for anything|and {first} still describes them as the best education {he} ever received|yet {first} remembers them fondly»."),
        para("{first}'s years as an apprentice",
             "{first} [[v earn past s]] a degree in {discipline} from {college} in {grad}, graduating near the top of {his} class.",
             "Rather than join a large firm, {he} chose to work for {mentor}, {a_mentor_role} whose small {workplace} [[v be past s]] famous for {mentor_trait}.",
             "There, {he} learned the value of {method}, a habit that [[v shape presperf s]] every project {he} has taken on since.",
             "{He} also learned that the most [[w impressive]] work is often the least visible, a lesson {he} still repeats to students."),
    ])
    p3 = para("the challenges of {first}'s best-known project",
              "{first}'s breakthrough came in {proj_year}, when {he} was hired to {verb} {project}[[nrdel a detail that emphasizes the scale of the project|the largest undertaking of {his} career]].",
              "Many experts [[v doubt past p]] the plan from the start[[j semi]]{obstacle}.",
              "[[tr counter]]{proof}. >> {follow_proof}",
              rng.choice(["When {project_short} was completed, {audience} [[w praised]] its {quality}, and requests for similar projects soon arrived from other cities.",
                          "[[goal emphasize how widely the success of {project_short} was recognized|Within a year, {project_short} had been featured in newspapers across the country|{Project_short} took {build_years} years to complete|{Project_short} was the first project {first} had led on {his} own|The work began on a weekday morning]]."]))
    p4 = para("{first}'s working methods",
              "Decades later, {first} still follows {mentor_last}'s advice, even when deadlines are tight and clients [[v be present p]] impatient.",
              "{He} [[v believe present s]] that the habit forces {him} to slow down and notice details that a computer might hide, details that can determine whether a project [[w succeeds]] or fails.",
              "Colleagues describe {him} as [[w careful]] but generous[[j semi]]{he} often stays late to help younger {roles} with their work, answering questions long after the office has emptied.",
              "[[cs {g} team]] [[v complete presperf p]] more than {n_projects} projects since {grad}, and {he} has [[red planned]] each one with the same patience.")
    p5 = para("{first}'s legacy",
              "In {honor_year}, {first} received {honor}, «an honor that {he} accepted on behalf of everyone who had worked beside {him}|which {he} insisted belonged to {his} whole team|an award {he} accepted with characteristic modesty».",
              "{He} used the prize money to start a program that [[v teach present s]] {program_audience} the basics of {discipline} through hands-on projects.",
              "[[goal conclude the essay by connecting to an idea from its opening paragraph|For {first}, the program offers young people what {he} once had: {early_short}|The program meets on weekday afternoons in a rented classroom|Many {roles} work long hours to meet deadlines|{college} has also expanded its {discipline} department]].")
    paras = [p1, p2, p3, p4, p5] if not short else [p1, p3, p5]
    return finish(V, paras, title=fill("{full}: A Life in {Discipline}", {**V, "Discipline": F["discipline"].title()}),
                  tangents=[F["tangent"], "Many universities now offer degrees in more than one hundred subjects."],
                  purpose_true="describe how one person's early interests shaped a career in {discipline}",
                  purpose_false=["explain the history of {discipline} in the United States",
                                 "compare the training programs offered by several universities"],
                  summary="the life and career of {full}",
                  func_pool=["an explanation of why {first} left {town}", "a description of {first}'s family",
                             "a detail that emphasizes how long {first} studied", "an example of one of {first}'s projects",
                             "a comparison between {first} and {his} mentor"])


# =========================================================================
# 2. History of a local institution
# =========================================================================

def institution(rng, short: bool = True) -> dict:
    I = dict(rng.choice(worlds.INSTITUTIONS))
    t = town(rng)
    V = {**I, "town": t, "river": rng.choice(RIVERS)}
    V["thing"] = fill(I["thing"], V)
    V["Short"] = morph.cap(I["short"])
    founded = rng.randint(1850, 1905)
    V.update(founded=founded, declined=founded + rng.randint(55, 75), revived=founded + rng.randint(95, 115))
    paras = [
        para("the founding of {short}",
             "In {founded}, {founders} [[v open past p]] {thing} to {purpose}, «a goal that seemed modest at the time but would shape the town for generations|a modest aim that nonetheless shaped the town for generations|an ambition few people expected to last».",
             "For decades, {short}[[nr {building}]] [[v be past s]] one of the busiest places in town, «crowded from early morning until well after dark|rarely empty from opening until closing|the place where half the town seemed to pass each day». >> On some days, the line of {people} stretched around the block.",
             "Residents valued it for its convenience, its low prices, and [[pat its lively atmosphere|the way it was lively|being lively and crowded|an atmosphere, which was lively]], and they [[w admired]] «the sense of pride it gave the town|the way it made the town feel like a real community|what it said about the town to visitors»."),
        para("the decline and revival of {short}",
             "That changed in the {decade}s, when {decline}[[j period]]by {declined}, {short} had closed, and «its doors remained locked for years|it sat empty for more than a decade|the building began, slowly, to fall apart».",
             "[[tr counter]]«many residents refused to let it disappear|not everyone was willing to give up on it|a few longtime residents could not bear to see it go», and a small group [[v begin past p]] meeting «to discuss what could be done|in a church basement to make plans|every week to look for a solution».",
             "In {revived}, {revival}[[nrdel a detail about how the revival was paid for|a project funded almost entirely by donations]].",
             "Today, {today}, and the people who [[red planned]] the revival «can see their work paying off every week|say the effort was worth every hour|are already thinking about what comes next»."),
    ]
    V["decade"] = (V["declined"] - 10) // 10 * 10
    if not short:
        paras.insert(1, para("the role {short} played in town life",
                             "{Short} was more than a place for {activity}[[j semi]]«it was where neighbors met to share news|it was the place where the town gathered|it served as an unofficial town square».",
                             "Every summer, the town [[v hold past s]] «a festival there that drew visitors from three counties|a fair there that people planned their summers around|a celebration there that filled every street nearby»."))
    return finish(V, paras, title=fill("The Second Life of {Thing}", {**V, "Thing": V["thing"].replace("the ", "", 1)}),
                  tangents=[I["tangent"]],
                  purpose_true="trace the history of a single local landmark",
                  purpose_false=["explain why small towns across the country are losing population",
                                 "describe the architecture of buildings from the nineteenth century"],
                  summary="the history of {thing}",
                  func_pool=["a description of the building's appearance", "an explanation of why {short} closed",
                             "a detail that emphasizes how popular {short} was", "a comparison with similar places in other towns"])


# =========================================================================
# 3. Personal narrative
# =========================================================================

def narrative(rng, short: bool = False) -> dict:
    A = dict(rng.choice(worlds.NARRATIVE_ACTIVITIES))
    rel, rg = rng.choice(RELATIVES)
    R = person(rng, rg)
    he, him, his = R["he"], R["him"], R["his"]
    V = {**A, "rel": rel, "Rel": rel.capitalize(), "rhe": he, "rHe": he.capitalize(), "rhim": him, "rhis": his,
         "rHis": his.capitalize(), "rg": rg, "age": morph.number_word(rng.choice([9, 10, 11, 12])),
         "a_rel": morph.a(rel), "later_age": morph.number_word(rng.choice([16, 17, 19, 20])), "town": town(rng)}
    paras = [
        para("the narrator's routine with {a_rel}",
             "The year I was {age}, my {rel} and I spent {time} {verb_ing} at {place}, «a routine that began almost by accident and lasted for the rest of my childhood|a habit that started as a favor and became a tradition|an arrangement neither of us ever planned but both of us kept».",
             "{rHe} [[v pack past s]] the same gear each time[[colon]]{gear}.",
             "«I remember {sense} more clearly than anything we said, perhaps because we said very little at all|What stays with me is {sense}, not our conversations, which were brief|Even now I can recall {sense}, though I could not repeat a single thing we talked about»."),
        para("what the activity was like",
             "At first, I was a terrible student[[j semi]]«I wanted everything to happen immediately, and I complained whenever it did not|I was impatient, restless, and quick to give up|I expected to be good at it right away and sulked when I was not».",
             "My {rel} [[v be past s]] patient with me, though, and [[w explained]] each step as many times as I needed, never once raising {rhis} voice. >> {rHe} never once took the work out of my hands.",
             "Most of the time, we simply waited and watched {detail}, and «slowly|gradually|little by little» I [[red began]] to notice things I had overlooked."),
        para("a turning point for the narrator",
             "I still remember {key}, which happened on an ordinary morning that gave no warning of anything [[w remarkable]].",
             "My {rel} [[v say past s]] nothing[[j semi]]{rhe} just smiled and nodded toward the next task.",
             "[[tr emphasis]]«that quiet approval meant more to me than any praise could have, and I carried it with me for weeks afterward|that small gesture told me more than a speech would have|I understood from that nod that I had finally done something right»."),
        para("what the narrator learned",
             "I am {later_age} now, and I still {still_do} on {time}, though my {rel} no longer comes along.",
             "Much of {town} has changed beyond recognition, but I [[red returned]] to {place} just last spring and found it almost exactly as I remembered.",
             "[[goal conclude the essay by reflecting on what the narrator learned|Each time, I am reminded {lesson}|The gear we used is now stored in my closet|Many people in {town} enjoy {verb_ing}|I have also tried several other hobbies]]."),
    ]
    if short:
        paras = [paras[0], paras[2], paras[3]]
    return finish(V, paras, title=fill("{Title}", {"Title": rng.choice(
        ["What My {Rel} Taught Me", "{Time_title}", "Lessons at {Place_title}"]).format(
        Rel=rel.title(), Time_title=A["time"].title(), Place_title=A["place"])}),
                  tangents=[A["tangent"]],
                  purpose_true="describe how a shared activity shaped the narrator's outlook",
                  purpose_false=["explain the rules and techniques of {activity}",
                                 "argue that young people should spend less time indoors"],
                  summary="the narrator's memories of {activity} with {a_rel}",
                  func_pool=["a description of the narrator's school", "an explanation of how the gear was purchased",
                             "a detail that shows the narrator's impatience", "a comparison between the narrator and the {rel}"],
                  first_person=True)


# =========================================================================
# 4. Argument for a civic proposal
# =========================================================================

def argument(rng, short: bool = False) -> dict:
    Pp = dict(rng.choice(worlds.PROPOSALS))
    V = {**Pp, "town": town(rng)}
    V["example_city"] = fill(Pp["example_city"], V)
    V["Claim"] = morph.cap(Pp["claim"])
    V["year"] = rng.randint(2008, 2018)
    paras = [
        para("the problem the writer wants to solve",
             "Across the country, {problem}, «and the problem tends to be worst in the communities least able to address it|a trend that falls hardest on those with the fewest resources|and few communities have found an easy answer».",
             "The consequences [[v be present p]] easy to overlook in any single year[[j but]]«they add up over time, costing residents money, health, and opportunity|their combined effect over a decade is considerable|they accumulate quietly until they are impossible to ignore».",
             "[[tr cause]]it is time for local leaders to take the idea of {topic} seriously rather than treating it as a passing trend."),
        para("evidence that {topic} work",
             "A growing body of research [[v support present s]] this approach.",
             "For example, {evidence}. >> {follow}",
             "Consider {example_city}, where {example} in {year}[[j period]]afterward, {result}, a change that officials [[w observed]] with some surprise."),
        para("an objection to {topic} and the writer's response",
             "Critics argue that {objection}, and «their concerns deserve a serious answer|the point is worth taking seriously|that worry is not unreasonable».",
             "[[tr concession]]any new program requires an investment of money and time, and some of that investment will not pay off immediately.",
             "Over time, however, {rebuttal}[[j semi]]the costs, in other words, are [[w significant]] but manageable.",
             "Communities that [[red planned]] carefully «have generally found the transition smoother than they expected|have usually avoided the worst problems|report fewer difficulties than critics predicted»."),
        para("the writer's conclusion",
             "{Claim}, and the sooner they act, the sooner residents will benefit.",
             "The cities and towns that [[v act present p]] now will be the first to enjoy {benefit}.",
             "[[goal conclude the essay by restating its main claim|The rewards, measured in {benefit}, are well worth the effort|Some programs have been in place for many years|{example_city} is a mid-sized city|Researchers continue to study many questions]]."),
    ]
    if short:
        paras = [paras[0], paras[1], paras[3]]
    return finish(V, paras, title=fill("The Case for {Topic}", {"Topic": Pp["topic"].title()}),
                  tangents=[Pp["tangent"]],
                  purpose_true="persuade readers to support {topic}",
                  purpose_false=["describe the history of {topic} in other countries",
                                 "explain how researchers design studies of city life"],
                  summary="an argument in favor of {topic}",
                  func_pool=["a statistic about the cost of the program", "an explanation of how the study was conducted",
                             "an example from another city", "a quotation from a critic of the program"])


# =========================================================================
# 5. Short nature passage
# =========================================================================

def nature(rng, short: bool = True) -> dict:
    O = dict(rng.choice(worlds.ORGANISMS))
    V = {**O, "Name": morph.cap(O["name"]), "Plural": morph.cap(O["plural"]), "a_name": morph.a(O["name"])}
    paras = [
        para("where the {name} lives",
             "«|In the wild, |Across its range, »the {name}[[nr {a_group}]] {habitat}.",
             "«At first glance|To a casual observer|Seen from a few feet away», it may not seem [[red unusual]][[j but]]its {detail} gives few hints of what it can do, and «many people pass it by without a second look|most hikers would walk past it without noticing|even experienced naturalists have overlooked it»."),
        para("the {name}'s remarkable abilities",
             "«Scientists|Biologists|Researchers in several countries» have [[w studied]] the {name} for «decades|many years|more than a generation» because {fact1}.",
             "[[tr addition]]{fact2}. >> {fact3_cap}.",
             "«Researchers believe|Most experts now think|The leading explanation is» that the {name} [[v achieve present s]] this by {mechanism}, «although many details of the process remain unclear|though the details are still debated|but no one has yet worked out every step»."),
        para("why the {name} fascinates scientists",
             "«A single|An individual|One» {name} {lifespan}[[j semi]]«over that lifetime|in that time|during those years», it displays {wonder}.",
             "[[goal conclude the paragraph by emphasizing what makes the {name} remarkable|Few creatures of its size accomplish so much|The {name} is found in many field guides|Some people keep photographs of the {name}|Scientists use many kinds of equipment]]."),
    ]
    V["a_group"] = morph.a(O["group"])
    V["fact3_cap"] = morph.cap(O["fact3"])
    return finish(V, paras, title=fill("The Remarkable {Name}", V), tangents=[O["tangent"]],
                  purpose_true="explain what makes the {name} remarkable",
                  purpose_false=["compare the {name} with several related species", "describe efforts to protect endangered animals"],
                  summary="the abilities of the {name}",
                  func_pool=["a description of the {name}'s appearance", "a detail that emphasizes the {name}'s size",
                             "an explanation of the {name}'s diet", "an example of the {name}'s behavior"])


# =========================================================================
# 6. Craft profile
# =========================================================================

def craft(rng, short: bool = False) -> dict:
    C = dict(rng.choice(worlds.CRAFTS))
    P = person(rng)
    V = {**P, **C, "town": town(rng), "state": rng.choice(STATES), "Craft": morph.cap(C["craft"]),
         "years": morph.number_word(rng.choice([20, 25, 30, 35, 40])), "n_students": morph.number_word(rng.choice([12, 15, 20]))}
    paras = [
        para("{first}'s work as a {maker}",
             "In {place} in {town}, {state}, {full} [[v work present s]] at {tool}, «surrounded by shelves of {material} and unfinished projects|in a room crowded with {material}|beneath a window that lets in the morning light».",
             "{He} [[v produce present s]] {product}[[j and]]every piece is made entirely by hand, without the machines that most modern {makers} rely on.",
             "«{First_cap_craft} is slow work, but {first} [[v insist present s]] that the slowness is the point, not a problem to be solved|The work is slow, and {first} [[v insist present s]] that it should be|Nothing about {craft} can be rushed, as {first} [[v insist present s]] to every visitor»."),
        para("how {first} practices {craft}",
             "The process [[v require present s]] {process}, and each step must be completed in the proper order.",
             "A single project can take weeks[[j semi]]a mistake late in the process can mean starting over from the beginning. >> {first} keeps a box of failed pieces under {his} workbench as a reminder.",
             "{history} The work demands steady hands, sharp eyes, and [[pat endless patience|a person who has patience|being patient for a long time|patience, which is needed]]."),
        para("why {first}'s work is admired",
             "Customers [[w admired]] {quality}, a feature that machine-made products rarely match.",
             "[[pro subj s {g}]] has been practicing {craft} for {years} years[[j semi]]{he} has never lost interest in it.",
             "«Each new commission, {he} says, teaches {him} something [[red new]] about materials {he} thought {he} already understood|Every project, {he} says, shows {him} something [[red new]] about the work|{He} says that even now {he} learns something [[red new]] with every piece»."),
        para("{first}'s efforts to pass on the craft",
             "Recently, {first} began teaching small classes to {student}[[nrdel a detail that indicates how small the classes are|groups of no more than {n_students} people at a time]].",
             "[[tr cause]]a new generation of {makers} is learning the craft that {first} has spent decades mastering.",
             "[[goal conclude the essay by connecting {first}'s teaching to the future of the craft|For {first}, each new student is proof that {craft} still has a future|Classes are held on weekends|Supplies for the classes can be expensive|{first} also enjoys reading]]."),
    ]
    V["First_cap_craft"] = morph.cap(C["craft"])
    if short:
        paras = [paras[0], paras[1], paras[3]]
    return finish(V, paras, title=fill("The Patient Art of {Craft_t}", {"Craft_t": C["craft"].title()}),
                  tangents=[C["tangent"]],
                  purpose_true="profile a contemporary practitioner of a traditional craft",
                  purpose_false=["explain how machines replaced traditional crafts", "compare several traditional crafts"],
                  summary="{full}'s work as a {maker}",
                  func_pool=["a description of {first}'s workshop", "an explanation of how {first} learned the craft",
                             "a detail that emphasizes how long {first} has worked", "an example of the products {first} makes"])


# -------------------------------------------------------------------------

def finish(V, paras, title, tangents, purpose_true, purpose_false, summary, func_pool, first_person=False):
    out = []
    for p in paras:
        out.append({"focus": fill(p["focus"], V),
                    "sentences": [fill(s, V) for s in p["sentences"]]})
    return {"title": title_case(title), "paragraphs": out, "tangents": [fill(t, V) for t in tangents],
            "purpose_true": fill(purpose_true, V), "purpose_false": [fill(p, V) for p in purpose_false],
            "summary": fill(summary, V), "func_pool": [fill(f, V) for f in func_pool],
            "first_person": first_person}


GENRES = {"profile": profile, "institution": institution, "narrative": narrative,
          "argument": argument, "nature": nature, "craft": craft}
