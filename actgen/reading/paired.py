"""Paired passages: an informational Passage A and a personal Passage B.

Passage A is written per topic (with alternatives and an optional
paragraph).  Passage B is a first-person memoir generated from one of two
structures ("first encounter" or "taking part") filled with topic-specific
details, so the personal essay changes even when the topic repeats.  The
comparison questions are built from what each passage does and does not
contain."""
from __future__ import annotations

from ..lang.realize import R, cap

TOPICS = [
    dict(
        key="gardens", topic="community gardens", thing="a community garden", place_word="garden",
        a_title="Common Ground",
        A=[
            "Community gardens are hardly a new feature of American cities, although they are often described as if they were. "
            "During both world wars, Americans were urged to plant \"war gardens\" and later \"victory gardens\" in backyards, "
            "schoolyards, and vacant lots, and by the final years of the Second World War such gardens were producing a "
            "substantial share of the vegetables eaten in the United States. Seen in this light, the current enthusiasm is less "
            "an invention than a revival of an old and recurring idea.",
            "After the wars, many of these gardens disappeared, displaced by changing tastes and by the growth of the suburbs. "
            "The modern movement took root in the 1970s, when groups in New York City, among them a band of volunteers who called "
            "themselves the Green Guerillas, began reclaiming neglected lots by tossing balloons filled with seeds over their "
            "fences. What began as a modest way to make use of abandoned spaces soon became something larger: a means by which "
            "residents could reshape their surroundings without waiting for permission or funding from distant authorities.",
            "Researchers in fields ranging from public health to urban planning have since documented benefits that extend well "
            "beyond fresh produce. Because a garden brings people of different ages, occupations, and backgrounds into regular "
            "contact, it can function as an informal community center, a place where neighbors who might otherwise never meet "
            "discover shared concerns and, in time, act on them together.",
            "Yet community gardens are vulnerable in ways their supporters are often reluctant to acknowledge. Many occupy land "
            "that gardeners do not own, and when property values rise, the very neighborhoods that gardens have helped to revive "
            "can become too valuable for gardens to remain. The gardens' success, in other words, can contribute to their "
            "undoing, a tension that any honest account of the movement must confront.",
            'Advocates also point to effects that are harder to measure. Gardeners often describe a sense of calm or purpose that comes from tending plants through a season, and several studies have reported that vacant lots converted to green space are associated with reductions in certain kinds of crime in the surrounding blocks, although researchers caution that such associations do not by themselves prove that the gardens are responsible.',
        ],
        a_optional="None of this suggests that the movement is doomed. The most durable gardens have tended to be those whose "
                   "organizers planned for these vulnerabilities from the start, securing agreements with landowners and recruiting "
                   "younger members who could carry the work forward.",
        a_detail=("According to Passage A, one reason community gardens can be vulnerable is that:",
                  "gardeners often do not own the land on which the gardens sit.",
                  ["they rarely attract volunteers after the first year.", "most researchers oppose them.",
                   "they cannot grow enough food to be useful."]),
        a_vocab=("informal", "unofficial.", ["impolite.", "temporary.", "careless."]),
        a_summary=("Based on Passage A, which statement best captures the relationship between a garden's success and its survival?",
                   "A garden's success can raise property values in ways that threaten the garden.",
                   ["A garden's success guarantees that it will survive.", "A garden survives only if the city pays for it.",
                    "A garden's success has no effect on the surrounding neighborhood."]),
        a_focus=["the history of gardens in American cities.", "research on the benefits of gardens.",
                 "conflicts over who owns the land gardens use."],
        agree=("can strengthen connections among neighbors.",
               ["are valuable mainly for the food they produce.", "should be run by city governments.",
                "were more popular in the past than they are today."]),
        b=dict(call='a sign-up sheet taped to every door on the block, asking for one Saturday of work from every household', unit='Saturday', where="the vacant lot at the end of our block", before="a tangle of weeds, broken glass, and a mattress nobody claimed",
               leader="Mrs. Alvarez from the third floor", task="hauled out trash, built raised beds from salvaged lumber, and spread "
               "truckloads of soil", expert="a retired bus driver who turned out to know everything about tomatoes",
               surprise="people who had nodded at one another for years without speaking were suddenly trading seeds and arguing "
                        "about fertilizer", surprise_q="The way the project got neighbors talking to one another",
               first="I was eight the first time I walked into a community garden, holding my grandfather's hand. It was a hot "
                     "afternoon in a part of the city I did not know, and I expected nothing more interesting than a park",
               standout="a whole row of sunflowers taller than any adult, with a hand-lettered sign that said PLEASE TAKE ONE",
               standout_q="The sign inviting visitors to take a sunflower", now="studying urban planning",
               object="the finished garden", b_only="A story about the creation of one particular garden"),
        shared=["A mention of neighbors meeting one another", "A reference to work on vacant land"],
    ),
    dict(
        key="murals", topic="community murals", thing="a community mural", place_word="mural", a_title="Walls That Speak",
        A=[
            "Public murals have a longer and more political history than their cheerful presence on many city walls might suggest. "
            "In the 1920s, Mexican painters such as Diego Rivera, José Clemente Orozco, and David Alfaro Siqueiros covered the "
            "walls of public buildings with enormous scenes of history and labor, intending their work to be seen by people who "
            "would never set foot in a museum. Their example influenced artists throughout the Americas.",
            "In the United States, New Deal programs of the 1930s paid artists to paint murals in post offices, schools, and "
            "courthouses, and a generation later, in 1967, artists in Chicago painted the Wall of Respect, a celebration of Black "
            "heroes that helped launch a wave of community murals in cities across the country. Unlike the commissioned murals "
            "of earlier decades, these were often planned with, and sometimes painted by, the residents of the neighborhoods "
            "where they appeared.",
            "That collaborative approach remains the defining feature of the community mural. Organizers typically hold meetings "
            "at which residents propose images and stories, and the finished design reflects a negotiation among many voices "
            "rather than the vision of a single artist. Supporters argue that the process is as important as the product, since "
            "it gives residents a stake in a shared space.",
            "The approach has its critics. Some artists complain that design by committee produces cautious, predictable images, "
            "and murals, exposed to weather and to new construction, are among the most perishable forms of public art. A wall "
            "that took a summer to paint can be lost in an afternoon when a building changes hands.",
            'Community murals also occupy an unusual position between public and private property. The wall belongs to a building owner, but the image belongs, in a sense, to everyone who passes it, and disputes over whether an owner may paint over a beloved mural have reached city councils and, occasionally, the courts.',
        ],
        a_optional="Cities have responded in different ways, some by funding restoration and others by documenting murals in "
                   "photographs before they disappear, an acknowledgment that permanence may never be the point.",
        a_detail=("According to Passage A, the Mexican muralists of the 1920s intended their work to be seen by:",
                  "people who would never visit a museum.", ["wealthy collectors.", "other professional artists.",
                                                           "officials of the national government."]),
        a_vocab=("perishable", "short-lived.", ["spoiled.", "edible.", "dangerous."]),
        a_summary=("Based on Passage A, which statement best captures the relationship between the community mural process and its result?",
                   "Supporters believe the process of making the mural matters as much as the finished image.",
                   ["The process is irrelevant as long as the image is beautiful.", "The process always produces bold, surprising images.",
                    "The finished image always reflects the vision of a single artist."]),
        a_focus=["the history of public murals.", "debates about how murals should be designed.",
                 "the work of famous Mexican painters."],
        agree=("can give residents a sense of ownership of a shared space.",
               ["are best designed by a single artist.", "last longer than other forms of public art.",
                "should be painted only on public buildings."]),
        b=dict(call='a sign-up sheet taped to every door on the block, asking for one Saturday of work from every household', unit='Saturday', where="the long brick wall behind the laundromat", before="a gray expanse covered in faded posters and layers of "
               "spray paint", leader="an art teacher from the high school named Mr. Ibarra", task="scraped and primed the bricks, "
               "squared off the design in chalk, and painted from scaffolding until our arms ached",
               expert="a quiet woman from the next street who had once painted signs for a living",
               surprise="strangers stopped on the sidewalk to tell us which figure on the wall was their grandmother or uncle",
               surprise_q="The way passersby recognized their own families in the mural",
               first="I was nine when I first saw the mural on the side of the old feed store, from the back seat of the bus. I had "
                     "passed that corner a hundred times and never looked up",
               standout="a painted woman holding a book open toward the street, as though she were about to read it aloud",
               standout_q="The figure of a woman holding an open book", now="training as an architect",
               object="the finished wall", b_only="A story about the painting of one particular wall"),
        shared=["A mention of residents helping to create murals", "A reference to murals on city walls"],
    ),
    dict(
        key="libraries", topic="public libraries", thing="a public library", place_word="library", a_title="Free to All",
        A=[
            "The idea that a town should lend books to anyone, free of charge, is younger than most people assume. In 1731, "
            "Benjamin Franklin and a group of friends in Philadelphia founded the Library Company, but its members paid to join, "
            "and for more than a century most American libraries operated the same way, as private associations whose "
            "collections were open only to subscribers.",
            "The free public library, supported by taxes and open to every resident, emerged in the middle of the nineteenth "
            "century. The Boston Public Library, which opened its doors in 1854, was among the first large institutions of its "
            "kind, and its founders described it as a means of educating citizens in a democracy. Between the 1880s and the "
            "1920s, the steel magnate Andrew Carnegie paid for more than 1,600 library buildings in the United States, on the "
            "condition that each town provide a site and pay for the library's operation.",
            "Libraries have repeatedly reinvented themselves since. They have added children's rooms, film collections, and "
            "computers, and today many offer classes, internet access, and help with job applications. Some critics have argued "
            "that this expansion dilutes the library's central purpose, but defenders reply that the purpose was never books "
            "themselves; it was access to information for people who could not otherwise obtain it.",
            "That argument has particular force in an age when so much information is available online, but not to everyone "
            "equally. For residents without a computer or a reliable connection at home, the library may be the only place "
            "where such access is free, and the line of people waiting for the doors to open is often the clearest evidence of "
            "its continuing value.",
            'The design of library buildings has changed along with their purpose. The grand reading rooms of the early twentieth century, with their high ceilings and long tables, were meant to inspire quiet study; many newer branches are built instead around flexible spaces that can serve as classrooms, meeting halls, or study areas as the needs of a neighborhood change.',
        ],
        a_optional="The library's role as one of the few indoor public spaces where no purchase is required has also made it, "
                   "in many towns, a gathering place for people who have nowhere else to go.",
        a_detail=("According to Passage A, Andrew Carnegie paid for library buildings on the condition that each town:",
                  "provide a site and pay for the library's operation.", ["name the library after him.",
                                                                          "charge readers a small fee.", "buy books from his company."]),
        a_vocab=("dilutes", "weakens.", ["thins with water.", "dissolves.", "clarifies."]),
        a_summary=("Based on Passage A, which statement best captures the relationship between early American libraries and the free public library?",
                   "Early libraries were mostly private associations, while the public library was open to every resident.",
                   ["Early libraries were larger than the public libraries that replaced them.",
                    "The public library was founded by the same subscribers who ran early libraries.",
                    "Early libraries and public libraries were both supported by taxes."]),
        a_focus=["the history of libraries in the United States.", "debates about the purpose of libraries.",
                 "the role of wealthy donors in building libraries."],
        agree=("give people access to resources they might not otherwise have.",
               ["should focus only on lending books.", "were more important in the past than they are today.",
                "should be funded by private donors rather than taxes."]),
        b=dict(call='a notice at the front desk asking for teenage volunteers to help run a summer reading program', unit='afternoon', where="the branch library two bus stops from our apartment", before="a squat brick building I had walked past for "
               "years without wondering what was inside", leader="the children's librarian, Ms. Pruitt",
               task="shelved returns, helped younger kids find picture books, and set up folding chairs for the Saturday story hour",
               expert="an elderly volunteer who had read, as far as I could tell, every mystery novel ever written",
               surprise="the same people came back week after week, not always for books, but to talk to one another",
               surprise_q="The way regular visitors came to see one another as much as to borrow books",
               first="I was seven the first time my mother took me to the library and told me I could choose any book I wanted. "
                     "I did not believe her",
               standout="a librarian who handed me my own card, with my name typed on it, as though I were an adult",
               standout_q="Receiving a library card with the author's own name on it", now="working toward a degree in education",
               object='the reading program', b_only="A story about the author's own work as a library volunteer"),
        shared=["A reference to the library as a gathering place", "A mention of programs or books for children"],
    ),
    dict(
        key="slam", topic="poetry slams", thing="a poetry slam", place_word="slam", a_title="Scoring the Poem",
        A=[
            "The poetry slam was invented in Chicago in the mid-1980s by Marc Smith, a construction worker and poet who had grown "
            "frustrated with readings at which poets mumbled into their manuscripts while audiences waited politely for the end. "
            "Smith's solution was to turn the reading into a competition. Poets performed their work, and judges chosen at random "
            "from the audience held up scores from zero to ten, often to loud approval or protest from everyone else in the room.",
            "The format spread quickly. Within a few years, slams were being held in cities across the United States, and in 1990 "
            "the first National Poetry Slam brought teams from several cities together. Today slams take place on every "
            "continent, and youth slam programs have introduced thousands of students to poetry as something to be spoken and "
            "heard rather than merely studied on the page.",
            "Supporters argue that the slam has restored a connection between poetry and its audience that had weakened over the "
            "twentieth century, when much poetry came to be written primarily for other poets. A slam poem must reach listeners "
            "in a single hearing, and the immediate response of the crowd rewards clarity, rhythm, and emotional honesty.",
            "Critics, including some poets, respond that the scoring rewards performance over substance, encouraging work that "
            "is loud and dramatic at the expense of subtlety. Smith himself has often said that the points are not the point, a "
            "phrase repeated at many slams as a reminder that the competition exists to draw people in, not to settle which "
            "poem is best.",
            "The rules of a slam are deliberately simple. Poems must usually be the performer's own work and must stay within a time limit, often three minutes; props, costumes, and musical accompaniment are generally forbidden, so that the words and the voice that delivers them must carry the performance on their own.",
        ],
        a_optional="Whatever its critics say, the slam has done something few literary movements manage: it has persuaded "
                   "people who never read poetry to spend an evening listening to it.",
        a_detail=("According to Passage A, Marc Smith created the poetry slam in part because he was frustrated with:",
                  "readings at which poets mumbled and audiences waited for the end.", ["the cost of publishing poetry.",
                                                                                       "the lack of poetry taught in schools.",
                                                                                       "judges who favored famous poets."]),
        a_vocab=("immediate", "instant.", ["nearest.", "urgent.", "closely related."]),
        a_summary=("Based on Passage A, which statement best captures the relationship between scoring and the purpose of a slam?",
                   "The scores are meant mainly to draw people in rather than to decide which poem is best.",
                   ["The scores are the most important result of every slam.", "The scores are chosen by professional poets.",
                    "The scores are meant to discourage dramatic performance."]),
        a_focus=["the origins of the poetry slam.", "debates about how poems are scored.",
                 "the spread of slams to other countries."],
        agree=("can make poetry more appealing to people who might otherwise ignore it.",
               ["reward subtle poems over dramatic ones.", "should be judged by professional poets.",
                "were more popular in the 1980s than they are today."]),
        b=dict(call='a flyer in every hallway announcing a poetry club that would meet after school and perform at the end of the year', unit='afternoon', where="the back room of a coffee shop on Grand Avenue", before="a space usually reserved for chess players and "
               "people studying for exams", leader="our English teacher, Mr. Osei",
               task="wrote, rewrote, and rehearsed in front of one another until we could say our poems without looking at the page",
               expert="a senior who had competed in the city finals and gave notes so blunt that they were almost funny",
               surprise="the audience snapped and shouted for poems by kids who barely spoke in class",
               surprise_q="The enthusiastic response of the audience to quiet classmates",
               first="I was fifteen the first time I went to a slam, dragged by a friend who promised it would be over by nine. "
                     "I sat near the door so that I could leave",
               standout="a poet who forgot her lines halfway through, stood silent for a long moment, and was cheered louder than "
                        "anyone else when she found her place",
               standout_q="The audience cheering for a poet who had forgotten her lines", now="studying literature",
               object='the final slam of the year', b_only="A story about the author's own experience in a poetry club"),
        shared=["A mention of audiences responding to poets", "A reference to young people performing poetry"],
    ),
    dict(
        key="choirs", topic="community choirs", thing="a community choir", place_word="choir", a_title="Many Voices",
        A=[
            "Group singing has deep roots in American community life. In the eighteenth century, traveling singing masters held "
            "\"singing schools\" in New England towns, teaching residents to read music over a few weeks of evening lessons, and "
            "in the nineteenth century, a system of \"shape notes,\" in which each pitch was printed as a different shape, made "
            "it possible for people with no formal training to sing complicated harmonies together.",
            "For much of the twentieth century, recorded music and later television drew people away from making music "
            "together, and singing came increasingly to be treated as a specialized talent rather than a common activity. In "
            "recent decades, however, community choirs that accept anyone willing to come to rehearsal have multiplied, and "
            "many welcome singers who cannot read music at all.",
            "Researchers have begun to study why such groups attract so many people. Several studies have reported that "
            "singing in a group is associated with improved mood and a stronger sense of social connection, and some "
            "investigators have suggested that the coordinated breathing that singing requires may help explain the feeling of "
            "closeness that many choir members describe.",
            "Not every claim made on behalf of group singing has held up, and researchers caution that people who join choirs "
            "may already differ in important ways from those who do not. But the popularity of the groups themselves suggests "
            "that many people find in them something that recorded music, however excellent, cannot supply.",
            'Community choirs vary enormously in what they sing. Some perform classical works for chorus and orchestra, others specialize in folk songs, gospel, or popular music arranged for many voices, and some exist mainly for the pleasure of their members, rehearsing every week but performing only once or twice a year.',
        ],
        a_optional="Perhaps that something is simply participation: the experience of being one voice among many, necessary to "
                   "the whole but not responsible for it.",
        a_detail=("According to Passage A, shape notes made it possible for people to:",
                  "sing complicated harmonies without formal training.", ["record music at home.", "compose new hymns quickly.",
                                                                        "join choirs without attending rehearsals."]),
        a_vocab=("common", "shared.", ["vulgar.", "frequent.", "ordinary."]),
        a_summary=("Based on Passage A, which statement best captures the relationship between recorded music and group singing in the twentieth century?",
                   "Recorded music drew people away from singing together.",
                   ["Recorded music encouraged more people to join choirs.", "Recorded music was used to teach shape notes.",
                    "Recorded music and group singing grew in popularity together."]),
        a_focus=["the history of group singing in America.", "research on the effects of singing.",
                 "the limits of the evidence about choirs."],
        agree=("can give people a sense of connection to others.",
               ["should be limited to trained singers.", "are less rewarding than listening to recorded music.",
                "require members to read music."]),
        b=dict(call='a flyer on every bulletin board in the neighborhood inviting anyone who could carry a tune, or wanted to learn, to a Tuesday evening rehearsal', unit='evening', where="the fellowship hall of a church on Maple Street", before="a room I knew only from bake sales and voting days",
               leader="a retired music teacher named Mrs. Haskins", task="learned our parts by ear, phrase by phrase, and sang the "
               "same eight bars until they stopped sounding like separate notes", expert="a man in his eighties who sang bass and "
               "kept time by tapping his cane", surprise="the sound we made together was better than any of us could make alone",
               surprise_q="The way the group's combined voices sounded better than any single singer",
               first="I was twelve the first time I heard a community choir, at a holiday concert my mother insisted we attend. I "
                     "brought a book",
               standout="the moment when forty ordinary people, none of whom looked like singers, opened their mouths at once and "
                        "filled the room",
               standout_q="The sudden sound of many untrained singers singing together", now="teaching music to middle schoolers",
               object='the concert we eventually gave', b_only="A story about the author's own first rehearsal or concert"),
        shared=["A reference to singers without formal training", "A mention of the feeling of singing with others"],
    ),
]


def build_b(rng, T):
    """Return (paragraphs, hooks) for the personal Passage B."""
    b = T["b"]
    frame = rng.choice(["encounter", "participation"])
    age = rng.choice(["fifteen", "sixteen", "seventeen"])
    r = lambda t, **kw: R(rng, t, **b, age=age, thing=T["thing"], topic=T["topic"], pw=T["place_word"], **kw)
    paras = []
    hooks = {"frame": frame}
    if frame == "participation":
        paras.append(r("For as long as I could remember, {where} had been [nothing but|little more than] {before}. Nobody stayed long "
                       "there, and nobody seemed to expect that it would ever be anything else; it was simply part of the "
                       "background of the neighborhood, like the [bus stop|traffic] or the weather."))
        paras.append(r("The [summer|year] I turned {age}, {leader} decided that something should change. There were phone calls and "
                       "letters and meetings I was not invited to, and then one morning there was {call}."))
        n_main = len(paras) + 1
        paras.append(r("I gave one {unit} because my mother made me. I gave the next because I wanted to see what would happen. We "
                       "{task}. {expert_cap} would not stop talking about it, and by the end I had learned more from that "
                       "conversation than from a [semester|year] of school.", expert_cap=cap(b["expert"])))
        hooks["pmain"] = (n_main, "moved from reluctance to curiosity as the work went on.",
                          ["regretted agreeing to take part in the project.", "was more interested in the work's difficulty than its results.",
                           "had trouble persuading neighbors to help."])
        paras.append(r("What surprised me most was not {object}, though it was better than I had imagined. It was what happened "
                       "around it: {surprise}. People who had lived side by side for years were [finally|at last] talking to one another."))
        hooks["bdetail"] = ("Which of the following details does the author of Passage B highlight as the most surprising result of the project?",
                            b["surprise_q"], [f"How {b['object']} turned out", "The number of people who signed up",
                                              f"The cost of the project"])
        paras.append(r("Not everything went smoothly. There were arguments about schedules and money, and one neighbor complained so "
                       "often that we began to joke about it. But even the arguments felt different from before. People were "
                       "disagreeing about something they shared, which, I eventually realized, is not the same thing as having "
                       "nothing to say to one another at all."))
        paras.append(r("I am grown now, {now}, and I have read the research about what projects like ours do for a "
                       "neighborhood. It all rings true, and I can cite the studies if anyone asks. But no study captures what it felt "
                       "like the first time I walked past {where} and saw it full of people I knew."))
        hooks["infer"] = ("Based on Passage B, it can reasonably be inferred that the author views the project as:",
                          "an experience that shaped the author's later interests.",
                          ["a chore that the author still regrets.", "less meaningful than the research the author has read.",
                           "important mainly for its practical results."])
    else:
        paras.append(r("{first}. [What I found instead changed my mind about a great many things.|I was wrong about that, as I was "
                       "wrong about most things at that age.]"))
        paras.append(r("Like most kids, I had [assumed|taken for granted] that {topic} were for other people, older people or people "
                       "with some special talent or reason to care. Nobody in my family had ever [said otherwise|suggested otherwise], "
                       "and nothing in my experience had given me any reason to [wonder|doubt it]."))
        n_main = len(paras) + 1
        paras.append(r("Then I noticed {standout}. I could not have explained why it affected me so much, and I am not sure I can "
                       "explain it now. I only remember that I stopped [moving|talking] and stood there for a long time, and that "
                       "when I was finally pulled away, I [kept looking back|asked when we could come back]."))
        hooks["pmain"] = (n_main, "was unexpectedly moved by a single sight.",
                          ["was bored and eager to leave.", "was embarrassed by what other people were doing.",
                           "was more interested in the building than in the people."])
        hooks["bdetail"] = ("Which of the following details does the author of Passage B highlight as the moment that changed the author's attitude?",
                            b["standout_q"], [f"The size of {b['object']}", "A conversation with a stranger", "The cost of admission"])
        paras.append(r("I went back [many times|again and again] after that, first with my family and then on my own. By the time I "
                       "was {age}, I was helping out at {where}, which until then had been, for me, {before}. We {task}, and {expert} made it a personal mission to teach me "
                       "everything I did not know, which was nearly everything."))
        paras.append(r("What I came to love was less the thing itself than what happened around it: {surprise}. I did not have a name "
                       "for that feeling then. I am not sure I have one now."))
        paras.append(r("I am {now} these days, and I sometimes try to explain to people why {thing} matters. I usually fail. The "
                       "honest answer is that I was a kid who expected nothing, and I was given something, and I have spent a good "
                       "part of my life since trying to pass it on."))
        hooks["infer"] = ("Based on Passage B, it can reasonably be inferred that the author views that first experience as:",
                          "a transformative experience.", ["memorable but ultimately unimportant.",
                                                           "a disappointing experience.", "significant in childhood but not in adulthood."])
    return paras, hooks
