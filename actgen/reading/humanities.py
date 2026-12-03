"""Informational (humanities / social science) passages.

Each topic is written as its own sequence of paragraphs about well-documented
history, with ``[a|b]`` alternatives inside sentences and optional
paragraphs, plus question hooks tied to paragraph *roles*.  The engine
chooses an opening, decides which optional paragraphs appear, and places the
author's personal reflection, so the same topic does not always produce the
same passage, and different topics produce entirely different passages.

Roles used by hooks: any key in ``paras``; ``reflect`` is the author's
personal reflection (asked about with a "differs from the rest" question).
"""
from __future__ import annotations

TOPICS = [
    dict(
        key="time", title="The Day of Two Noons", subject="standard time",
        note="Before the 1880s, most American towns kept their own local time, based on the position of the sun.",
        openers=["Few inventions are as thoroughly invisible as the time zone.",
                 "Ask people where the hour on their clocks comes from, and most will look at you as if the question made no sense."],
        paras=[
            ("hook", "Before the 1880s, every town in the United States [kept|set] its own time. Noon arrived when the sun stood "
                     "highest over the local courthouse or church steeple, and because the sun appears to travel across the sky "
                     "from east to west, noon in one town came a few minutes earlier or later than noon in the next. By this "
                     "reckoning, noon in Boston arrived roughly twelve minutes before noon in New York, [a discrepancy that "
                     "troubled almost no one|and almost no one thought the difference worth mentioning]."),
            ("background", "For most of the nation's history, the arrangement caused [remarkably|surprisingly] little trouble. A "
                           "traveler on horseback or in a stagecoach moved so slowly that the clocks of neighboring towns never had a "
                           "chance to disagree in any way that mattered, since the few minutes' difference was swallowed by the hours "
                           "spent on the road. Local time was not merely convenient but, in a sense, accurate: it described the "
                           "position of the sun over a particular place, which was what most people meant by time."),
            ("problem", "The railroads changed that. A train could cover in an hour a distance that had once taken a day, and the "
                        "small discrepancies between towns accumulated into genuine confusion. Each railroad kept its own time, "
                        "usually that of its headquarters or of an important city on its line, and a large station might display "
                        "several clocks showing different hours, one for each company that used it. Timetables became puzzles, and "
                        "passengers who misread them missed their connections. Worse, when two trains sharing a single track kept "
                        "different times, the confusion could be deadly."),
            ("early", "Proposals for reform circulated for years. In 1870, Charles Dowd, the principal of a school for young women in "
                      "Saratoga Springs, New York, proposed dividing the country into zones one hour apart, an idea that attracted "
                      "[attention|interest] but no action. Reformers understood the problem well enough; what they lacked was anyone "
                      "with the authority to impose a solution on dozens of independent railroad companies, each of them jealous of "
                      "its own schedules."),
            ("adoption", "That authority came, in the end, from the railroads themselves. William F. Allen, an official of the "
                         "railroads' General Time Convention, drafted a plan that bent the zone boundaries to fit existing rail lines, "
                         "and in 1883 the companies adopted it. On November 18 of that year, a date newspapers called \"the day of two "
                         "noons,\" clocks across the country were reset; in many eastern cities, where clocks were turned back by "
                         "several minutes, the noon hour seemed to arrive twice."),
            ("resistance", "Not everyone welcomed the change. Some citizens objected that private corporations had no right to alter "
                           "the time, and a few towns [stubbornly|defiantly] kept local time for years. Most people, however, adopted "
                           "the new system within months, if only because so much of daily life had come to depend on the trains, and "
                           "[a schedule that ignored the railroads|a clock that disagreed with the station] was of little use to anyone."),
            ("official", "Official recognition lagged well behind everyday practice. Not until 1918 did Congress pass the Standard "
                         "Time Act, giving the zones the force of law, thirty-five years after the railroads had put them into use."),
        ],
        optional=["official"],
        reflect="I find it remarkable how completely railroad time has disappeared into ordinary life. When I glance at a clock, I "
                "never think of Allen or Dowd or a station wall crowded with disagreeing clocks; the hour simply seems to be a fact, "
                "like the temperature. Yet the hour on my clock is a negotiated agreement, drawn along lines that once followed "
                "railroad tracks, and it could easily have been drawn some other way.",
        q=dict(
            main=("explain how the problems created by local time led to the adoption of standard time zones.",
                  ["compare the American time zone system with those used in other countries.",
                   "describe the career of William F. Allen in detail.",
                   "argue that local time was more accurate than standard time and should be restored."]),
            pmain=("problem", "railroads turned a minor inconvenience into a serious and even dangerous problem.",
                   ["railroads were the first organizations to propose time zones.",
                    "most passengers preferred local time to railroad time.",
                    "station clocks were usually accurate within a few seconds."]),
            infer=("It can reasonably be inferred from the passage that Dowd's 1870 proposal was not put into effect at the time mainly because:",
                   "no one had the authority to impose it on the many independent railroad companies.",
                   ["it divided the country into too many zones.", "most people preferred to set their clocks by the sun.",
                    "Congress had already rejected a similar plan."]),
            detail=("According to the passage, Congress passed the Standard Time Act in:", "1918.", ["1870.", "1883.", "1901."], True),
            compare=("In the last paragraph, the author compares the way the hour seems to people today to:", "the temperature.",
                     ["a railroad timetable.", "a church steeple.", "a stagecoach journey."]),
            func1=("background", "explain why differences in local time caused few problems before faster travel.",
                   ["describe the methods used to make clocks more accurate.", "introduce the main argument against standard time.",
                    "explain why railroads opposed time zones."]),
            func2=("The author most likely mentions that a large station might display several clocks showing different hours in order to:",
                   "illustrate the confusion created by each railroad keeping its own time.",
                   ["suggest that stations were wealthier than towns.", "show that railroads had already adopted time zones.",
                    "emphasize the skill of clockmakers in the period."]),
            vocab=("jealous", "protective.", ["envious.", "suspicious.", "resentful."]),
            reflect_topic="standard time",
        )),
    dict(
        key="braille", title="Six Dots", subject="braille",
        note="In the early nineteenth century, only a handful of books existed for blind readers.",
        openers=["The most important reading system of the last two centuries was invented by a teenager.",
                 "It is easy to forget that, for most of history, reading was not something blind people were expected to do."],
        paras=[
            ("hook", "In the early 1800s, the few books available to blind readers were printed in enormous raised versions of ordinary "
                     "letters. A reader traced each letter with a fingertip, and because the letters had to be large enough to feel, a "
                     "single book could fill several heavy volumes. The Royal Institute for Blind Youth in Paris, the first school of "
                     "its kind, owned only a [handful|few dozen] of these books, and its students read them [slowly|laboriously], "
                     "often forgetting the beginning of a sentence before they reached its end."),
            ("problem", "The deeper problem was that raised letters were designed for the eye, not the hand. The curves and serifs that "
                        "make a printed letter easy to recognize at a glance are difficult to distinguish by touch, and no amount of "
                        "practice made reading them fast. Writing was harder still; a blind student had no practical way to produce "
                        "raised letters at all, which meant that reading, for those who managed it, remained a one-way street."),
            ("early", "An unlikely solution came from the military. Charles Barbier, a former French army captain, had devised a system "
                      "of raised dots and dashes that soldiers could read in the dark without lighting a lamp and revealing their "
                      "position. The army found it too complicated, but in 1821 Barbier presented his \"night writing\" to the "
                      "students in Paris. His code represented sounds rather than letters, used cells of up to twelve dots, and had no "
                      "way to show punctuation or spelling, yet the students saw at once that dots were far easier to feel than lines."),
            ("adoption", "Among those students was Louis Braille, who had lost his sight after an accident in his father's workshop at "
                         "the age of three. Braille, then twelve, set about simplifying Barbier's code. By 1824 he had worked out the "
                         "essentials of a system based on a cell of only six dots, arranged in two columns of three, small enough to be "
                         "felt in its entirety by a single fingertip. He published a full description in 1829, including signs for "
                         "punctuation and, later, for mathematics and music."),
            ("resistance", "Acceptance was slow. Some teachers preferred raised letters precisely because sighted people could read "
                           "them too, and for a time the system was actually discouraged at the school where it had been invented. "
                           "Students continued to use it [anyway|among themselves], passing it from older pupils to younger ones."),
            ("official", "The school officially adopted Braille's system in 1854, two years after his death, and from there it spread "
                         "across Europe and eventually the world, though English-speaking countries argued for decades over competing "
                         "versions before settling on a common code."),
        ],
        optional=["official"],
        reflect="I first learned braille as an adult, haltingly, and what struck me most was not its cleverness but its modesty. "
                "Each cell is tiny; it asks the hand to do only what a hand can do well. There is something moving about an "
                "invention that succeeds not by impressing its users but by fitting them, and I suspect that is why a system "
                "devised by a twelve-year-old has outlasted nearly every attempt to replace it.",
        q=dict(
            main=("explain how a reading system based on raised dots was developed and eventually accepted.",
                  ["argue that raised letters were a better system than braille.",
                   "describe daily life at a nineteenth-century school for the blind.",
                   "compare the military codes used by several European armies."]),
            pmain=("problem", "raised letters were difficult to read by touch and offered no practical way to write.",
                   ["raised letters were too expensive for most schools to buy.", "sighted teachers refused to learn raised letters.",
                    "blind readers preferred listening to books read aloud."]),
            infer=("It can reasonably be inferred from the passage that students continued to use Braille's system before 1854 mainly because:",
                   "they found it far more practical than the alternatives.",
                   ["their teachers required it.", "it was the only system sighted people could read.",
                    "the army had adopted it."]),
            detail=("According to the passage, Barbier's original code differed from Braille's system in that Barbier's code:",
                    "used cells of up to twelve dots.", ["was printed in large raised letters.", "included signs for music.",
                                                         "was officially adopted in 1854."], False),
            compare=("In the passage, the author compares reading with raised letters, for those who managed it, to:",
                     "a one-way street.", ["a military code.", "a heavy volume.", "a lamp in the dark."]),
            func1=("early", "explain where the idea of reading by raised dots came from.",
                   ["describe the main objection to Braille's system.", "explain why the army adopted night writing.",
                    "provide evidence that raised letters were faster to read."]),
            func2=("The author most likely mentions that soldiers could read night writing without lighting a lamp in order to:",
                   "explain the original purpose of Barbier's system.",
                   ["show that the army preferred braille to raised letters.", "suggest that Barbier was himself blind.",
                    "emphasize how dangerous the school was at night."]),
            vocab=("modesty", "simplicity.", ["shyness.", "decency.", "humility."]),
            reflect_topic="braille",
        )),
    dict(
        key="ice", title="The Frozen Water Trade", subject="the ice trade",
        note="In the early nineteenth century, ice was a luxury that few people in warm climates had ever seen.",
        openers=["It is hard to imagine a less promising product than a block of frozen pond water shipped to the tropics.",
                 "Some fortunes are built on rare things; one of the strangest was built on something New England had in abundance."],
        paras=[
            ("hook", "In 1806, a young Boston merchant named Frederic Tudor loaded a ship with ice cut from a pond near his family's "
                     "estate and sent it to the Caribbean island of Martinique. Friends considered the plan [a joke|absurd], and "
                     "the voyage seemed to prove them right: much of the cargo melted, the islanders had no idea what to do with "
                     "what remained, and Tudor lost a great deal of money. Within a few years, his debts had landed him briefly in "
                     "debtors' prison."),
            ("problem", "The obstacles were [formidable|considerable]. Ice melts, of course, and it melts faster in a ship's hold in "
                        "the tropics than almost anywhere else. Even when it arrived intact, it had to be stored somewhere cool on "
                        "shore, and customers had to be persuaded that they wanted something they had never had. A cold drink in "
                        "July was not yet a habit; it was barely a concept."),
            ("solution", "Tudor attacked each problem in turn. He experimented with insulation and found that sawdust, which lumber "
                         "mills in Maine produced in great quantities and considered waste, kept ice frozen remarkably well. He built "
                         "insulated icehouses in the ports he served. He gave away ice to bartenders so that customers would grow "
                         "accustomed to chilled drinks and then pay for them. In 1825, his supplier Nathaniel Wyeth introduced a "
                         "horse-drawn ice cutter that scored a frozen pond into a grid, producing uniform blocks that could be packed "
                         "tightly and lost less to melting."),
            ("growth", "By the 1830s, the trade had become [enormously|remarkably] profitable. In 1833, Tudor sent a cargo of ice on a "
                       "four-month voyage to Calcutta, India, where a substantial portion of it arrived frozen. Ice from "
                       "Massachusetts ponds eventually reached ports in South America, the Caribbean, and Asia, and at home it "
                       "transformed daily life, making it possible to keep milk, meat, and fish fresh far longer than before."),
            ("decline", "The trade did not survive the century that created it. Mechanical refrigeration, which made ice without the "
                        "need for a winter, gradually replaced natural ice in the late 1800s and early 1900s, and the great "
                        "icehouses fell into disuse. By the time electric refrigerators became common in American kitchens, few "
                        "people remembered that their grandparents' ice had come from a pond."),
        ],
        optional=[],
        reflect="I think about Tudor whenever I drop an ice cube into a glass without a second thought. The ease of the gesture is the "
                "measure of how completely his strange idea succeeded. What was once a cargo of doubtful value, packed "
                "in sawdust and sent across oceans, has become so ordinary that we notice it only when it is missing.",
        q=dict(
            main=("describe how a seemingly impractical business became a successful international trade.",
                  ["explain how mechanical refrigeration was invented.", "argue that the ice trade harmed the ponds of New England.",
                   "compare Tudor's business methods with those of other Boston merchants."]),
            pmain=("solution", "Tudor overcame the trade's obstacles through a series of practical innovations.",
                   ["Tudor abandoned the ice trade after his first failure.", "Wyeth replaced Tudor as the leader of the ice trade.",
                    "customers in the Caribbean refused to buy ice."]),
            infer=("It can reasonably be inferred from the passage that Tudor gave away ice to bartenders because he believed that:",
                   "customers who became used to cold drinks would later pay for them.",
                   ["bartenders would build icehouses for him.", "ice would melt before it could be sold.",
                    "the law prohibited selling ice to taverns."]),
            detail=("According to the passage, Wyeth's ice cutter was valuable because it:",
                    "produced uniform blocks that could be packed tightly.",
                    ["allowed ice to be made without a winter.", "replaced the need for sawdust.",
                     "carried ice from the pond to the ship."], False),
            compare=("In the passage, the author compares the ease of dropping an ice cube into a glass to:",
                     "a measure of how fully Tudor's idea succeeded.",
                     ["a cargo packed in sawdust.", "a four-month voyage.", "a frozen pond in winter."]),
            func1=("problem", "outline the difficulties that the ice trade had to overcome.",
                   ["explain why Tudor was sent to debtors' prison.", "describe the climate of Martinique.",
                    "argue that ice was not worth shipping."]),
            func2=("The author most likely mentions that lumber mills considered sawdust to be waste in order to:",
                   "emphasize that Tudor found a valuable use for a cheap material.",
                   ["criticize the wastefulness of Maine's mills.", "explain why icehouses were built near forests.",
                    "suggest that Tudor also sold lumber."]),
            vocab=("doubtful", "uncertain.", ["suspicious.", "unlikely.", "hesitant."]),
            reflect_topic="the ice trade",
        )),
    dict(
        key="pineapple", title="The Crown of Fruits", subject="the pineapple in Europe",
        note="Pineapples, native to South America, were unknown in Europe before the late fifteenth century.",
        openers=["Few objects have fallen as far in social standing as the pineapple.",
                 "Today the pineapple is one of the cheapest fruits in the supermarket, but it was not always so."],
        paras=[
            ("hook", "When Christopher Columbus and his crew encountered the pineapple on the Caribbean island of Guadeloupe in 1493, "
                     "they were [astonished|delighted] by its sweetness, and the fruit quickly became a sensation in Europe. There "
                     "was only one difficulty: almost none survived the voyage. A pineapple picked ripe rotted long before it "
                     "reached a European port, and one picked green never ripened at all, so for more than a century most Europeans "
                     "knew the fruit only by reputation."),
            ("problem", "Growing pineapples in Europe was harder still. The plant needs tropical warmth for as long as two years "
                        "before it produces a single fruit, and northern European winters killed it outright. Gardeners in the "
                        "Netherlands and England experimented for decades before they succeeded, and the solution they found was "
                        "[extravagant|enormously expensive]: heated glasshouses called pineries, warmed by stoves and by beds of "
                        "fermenting tanner's bark that gave off a steady heat as it decayed."),
            ("status", "Because a single fruit could represent years of labor and fuel, a pineapple became the ultimate symbol of "
                       "wealth and hospitality in eighteenth-century Britain. Hosts displayed them at the center of the table, often "
                       "uneaten, and the fruit was sometimes passed from party to party until it began to spoil. Those who could not "
                       "afford to buy one could, reportedly, rent one for an evening. The fruit's image appeared on gateposts, "
                       "teapots, and wallpaper, and in 1761 the Earl of Dunmore built a garden house in Scotland topped by an "
                       "enormous stone pineapple."),
            ("decline", "The pineapple's glamour did not survive the nineteenth century. Faster steamships made it possible to "
                        "import ripe fruit from the Caribbean and the Azores, and prices fell [steadily|sharply]. In the early 1900s, "
                        "large plantations in Hawaii, together with new canning methods, put pineapple within reach of ordinary "
                        "households, and a fruit that had once been rented for an evening became something sold by the can."),
        ],
        optional=[],
        reflect="I confess I find the story [faintly|oddly] comic, but I also find it instructive. A pineapple tastes the same "
                "whether it costs a fortune or a few coins; what changed was not the fruit but its scarcity. It makes me wonder "
                "which of the things we prize today will one day seem as quaint as a pineapple rented for a party.",
        q=dict(
            main=("trace how the pineapple's value in Europe changed as it became easier to obtain.",
                  ["explain the methods used to can pineapples in Hawaii.", "argue that pineapples should be grown in Europe today.",
                   "compare the pineapple with other fruits introduced by Columbus."]),
            pmain=("status", "the pineapple's rarity made it a powerful symbol of wealth and hospitality.",
                   ["pineapples were usually eaten at the start of a meal.", "the Earl of Dunmore introduced the pineapple to Britain.",
                    "pineapples were too expensive to appear in art or decoration."]),
            infer=("It can reasonably be inferred from the passage that eighteenth-century hosts often left pineapples uneaten because:",
                   "the fruit was more valuable as a display than as food.",
                   ["the fruit was usually unripe.", "most guests disliked the taste.", "eating it was considered impolite."]),
            detail=("According to the passage, pineries were heated in part by:", "beds of fermenting tanner's bark.",
                    ["steam piped from nearby factories.", "sunlight reflected from mirrors.", "hot springs beneath the glasshouses."], False),
            compare=("In the passage, the author compares the things people prize today to:",
                     "a pineapple rented for a party.", ["a stone garden building.", "a canned fruit.", "a glasshouse in winter."]),
            func1=("problem", "explain why growing pineapples in Europe was so difficult and costly.",
                   ["describe how pineapples were shipped from the Caribbean.", "argue that pineries were a wasteful luxury.",
                    "explain why pineapples became cheap in the 1900s."]),
            func2=("The author most likely mentions that pineapples could reportedly be rented for an evening in order to:",
                   "illustrate how highly the fruit was valued as a symbol.",
                   ["show that pineapples spoiled quickly.", "suggest that most hosts were dishonest.",
                    "explain how pineapple plantations made money."]),
            vocab=("instructive", "informative.", ["commanding.", "educational.", "directive."]),
            reflect_topic="the pineapple",
        )),
    dict(
        key="mauve", title="An Accidental Color", subject="synthetic dye",
        note="Before the 1850s, all dyes for cloth came from plants, animals, or minerals.",
        openers=["The modern chemical industry began with a failed experiment and a ruined flask.",
                 "For most of history, the colors people wore were limited by what could be boiled out of plants and insects."],
        paras=[
            ("hook", "For thousands of years, purple was the rarest of colors. The most famous purple dye, made in the ancient "
                     "Mediterranean from the glands of sea snails, required thousands of snails to color a single garment, and "
                     "purple cloth was so expensive that in some periods only emperors and the highest officials were permitted to "
                     "wear it. Even in the nineteenth century, a vivid, lasting purple remained [beyond the reach|out of reach] of "
                     "nearly everyone."),
            ("discovery", "That changed in 1856, in a makeshift laboratory in a London home, where William Henry Perkin, an "
                          "eighteen-year-old chemistry student, was trying to make quinine, the only effective treatment for malaria, "
                          "from chemicals found in coal tar. The experiment failed. Instead of quinine, Perkin was left with a dark, "
                          "sticky sludge, but when he cleaned his flask with alcohol, the solution turned a striking purple, and he "
                          "noticed that it stained silk without fading in sunlight or washing."),
            ("business", "Perkin understood what he had found. He patented the dye, persuaded his father to invest the family's "
                         "savings, and built a factory to produce it, solving one manufacturing problem after another along the way. "
                         "The color, which came to be called mauve after the French word for the mallow flower, was an immediate "
                         "success. By the end of the decade it had become so fashionable that the humor magazine Punch joked about "
                         "an epidemic of \"mauve measles.\""),
            ("legacy", "More important than the color itself was the example it set. Chemists across Europe began searching coal tar "
                       "for other dyes, and within a few decades synthetic reds, blues, and greens had largely replaced natural dyes. "
                       "The industry that grew up around them developed laboratory methods that were later applied to medicines, "
                       "photography, and plastics, so that a failed attempt to make a drug eventually helped create an entire "
                       "chemical industry."),
        ],
        optional=[],
        reflect="I find it [hard|difficult] not to admire Perkin's attention in that moment. Most people, cleaning a flask after a "
                "failed experiment, would have poured the purple liquid down the drain. He looked at it instead, and wondered. "
                "The history of science is full of such moments, and they suggest that discovery depends as much on noticing as "
                "on knowing.",
        q=dict(
            main=("explain how an accidental discovery made a once-rare color widely available and launched a new industry.",
                  ["describe the ancient methods used to make dye from sea snails.", "argue that natural dyes are superior to synthetic ones.",
                   "explain how quinine was first synthesized."]),
            pmain=("discovery", "Perkin discovered a lasting purple dye while attempting to make a medicine.",
                   ["Perkin successfully made quinine from coal tar.", "Perkin's father taught him how to make dyes.",
                    "the dye faded quickly in sunlight and was of little use."]),
            infer=("It can reasonably be inferred from the passage that before 1856 purple cloth was worn mainly by:",
                   "people with great wealth or high rank.", ["students of chemistry.", "people suffering from malaria.",
                                                              "workers in dye factories."]),
            detail=("According to the passage, Perkin noticed that the purple solution:",
                    "stained silk without fading in sunlight or washing.",
                    ["cured the symptoms of malaria.", "turned green when mixed with alcohol.", "was cheaper than water."], False),
            compare=("In the passage, the popularity of mauve is humorously compared to:", "an epidemic.",
                     ["a mallow flower.", "a failed experiment.", "an emperor's robe."]),
            func1=("legacy", "explain why Perkin's discovery mattered beyond the single color he produced.",
                   ["describe how Perkin's factory was built.", "argue that synthetic dyes are dangerous.",
                    "explain why mauve went out of fashion."]),
            func2=("The author most likely mentions that thousands of snails were needed to color a single garment in order to:",
                   "emphasize how rare and costly purple dye had been.",
                   ["explain why sea snails are now endangered.", "show that ancient dyers were wasteful.",
                    "describe the ingredients Perkin used."]),
            vocab=("striking", "vivid.", ["hitting.", "attacking.", "refusing to work."]),
            reflect_topic="Perkin's discovery",
        )),
    dict(
        key="post", title="The Penny Post", subject="the prepaid postage stamp",
        note="Before 1840, British letters were usually paid for by the person who received them.",
        openers=["The postage stamp is so ordinary that it is easy to forget it was once a radical idea.",
                 "Some reforms change the law; others change a habit so completely that no one remembers the old one."],
        paras=[
            ("hook", "In the early nineteenth century, sending a letter in Britain was [complicated|surprisingly complicated] and "
                     "expensive. Postage was usually paid not by the sender but by the person who received the letter, and the "
                     "price depended on both the distance the letter traveled and the number of sheets of paper it contained. A "
                     "letter from London to Edinburgh could cost more than a shilling, a substantial sum for a working family, "
                     "and clerks had to calculate the charge for every item individually, like shopkeepers pricing goods by weight."),
            ("problem", "The system invited evasion. Because the recipient paid, senders sometimes devised codes of marks on the "
                        "outside of a letter so that the person who received it could learn the essential news at a glance and "
                        "then refuse to accept it, paying nothing. Members of Parliament could send mail for free, and many lent "
                        "their signatures to friends. Postal revenue stagnated even as the population and the economy grew."),
            ("proposal", "In 1837, Rowland Hill, a former schoolteacher with a passion for reform, published a pamphlet arguing that "
                         "the real cost of carrying a letter lay not in the distance it traveled but in the handling it required. "
                         "He proposed a single low rate of one penny for any letter under a certain weight, anywhere in the country, "
                         "paid in advance by the sender. To show that postage had been paid, he suggested a small printed label "
                         "with an adhesive back."),
            ("adoption", "Officials of the Post Office [ridiculed|resisted] the plan, predicting that it would bankrupt the service, but "
                         "merchants and reformers campaigned for it, and Parliament approved it. In May 1840, the first adhesive stamp, "
                         "known as the Penny Black, went into use. The number of letters mailed in Britain more than doubled within a "
                         "year, and within a few decades most of the world had adopted prepaid stamps of its own."),
        ],
        optional=[],
        reflect="When I think about the penny post, what strikes me is how much of its success depended on making the system "
                "[simple|easy to understand]. A single price, paid in advance, asked nothing of the sender except a coin. Reforms "
                "are often judged by their ambition, but I suspect the lasting ones are more often those that make an ordinary act "
                "a little easier for millions of people.",
        q=dict(
            main=("explain how a proposal for cheap, prepaid postage transformed the way letters were sent.",
                  ["describe the career of Rowland Hill as a schoolteacher.", "argue that the Post Office should have rejected Hill's plan.",
                   "compare the postal systems of Britain and other countries in the 1700s."]),
            pmain=("problem", "the old system encouraged people to avoid paying postage.",
                   ["the old system was popular with nearly everyone who used it.",
                    "Members of Parliament paid higher postage than other citizens.",
                    "postal revenue grew rapidly under the old system."]),
            infer=("It can reasonably be inferred from the passage that the codes of marks on the outside of letters were effective because:",
                   "recipients did not have to pay unless they accepted a letter.",
                   ["clerks were unable to read them.", "the Post Office encouraged them.", "letters with marks traveled faster."]),
            detail=("According to the passage, Hill argued that the real cost of carrying a letter lay mainly in:",
                    "the handling it required.", ["the distance it traveled.", "the number of sheets it contained.",
                                                  "the stamp printed on it."], False),
            compare=("In the passage, the work of postal clerks under the old system is compared to the work of:",
                     "shopkeepers pricing goods by weight.", ["schoolteachers grading lessons.", "printers producing labels.",
                                                              "merchants campaigning for reform."]),
            func1=("proposal", "describe the main features of Hill's reform.",
                   ["explain why Parliament rejected Hill's plan.", "describe how stamps were printed.",
                    "argue that the Penny Black was poorly designed."]),
            func2=("The author most likely mentions that Members of Parliament lent their signatures to friends in order to:",
                   "provide another example of how the old system was abused.",
                   ["show that Parliament supported Hill's reform.", "explain how stamps were first designed.",
                    "suggest that letters were usually sent by politicians."]),
            vocab=("stagnated", "failed to grow.", ["became stale.", "grew dirty.", "became motionless."]),
            reflect_topic="the penny post",
        )),
]
