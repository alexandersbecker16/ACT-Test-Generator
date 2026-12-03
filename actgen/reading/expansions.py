"""Additional topic-specific paragraphs for the informational passages.

Kept separate from the topic banks for readability.  Each entry is
``(topic key, insert-after role, new role, text)``; the engine splices them
into the topic's paragraph list.  None of these paragraphs is referenced by a
question hook, so they can be included or dropped freely."""
from __future__ import annotations

HUMANITIES = [
    ("time", "hook", "texture",
     "The variety was [bewildering|staggering] to anyone who paid attention to it. By one count, the railroads of the United "
     "States were operating on dozens of different local times in the early 1880s, and a traveler going from Maine to "
     "California who wished to keep an accurate watch would have had to reset it at almost every major stop along the way. "
     "Jewelers and clockmakers did a brisk business in watches with several dials, each showing the time of a different "
     "city, and some town halls displayed both the local time and the time kept by the nearest railroad, so that residents "
     "could choose which one they meant when they arranged to meet."),
    ("time", "adoption", "observatories",
     "The plan depended on a technology that had only recently become reliable. Astronomical observatories, which "
     "determined the time precisely by watching the stars cross a fixed line in a telescope, had begun selling time signals "
     "to railroads and cities, transmitting them by telegraph so that clocks hundreds of miles away could be set to the "
     "same second. Without the telegraph, a single standard time across a continent would have been a fine idea with no "
     "practical means of enforcement; with it, the noon signal could arrive everywhere in a zone at once."),
    ("braille", "hook", "school",
     "The Royal Institute itself was a damp, crowded building near the Seine, and its students lived with the conviction, "
     "widely shared at the time, that blindness confined a person to a narrow range of occupations. The school taught "
     "music and handcrafts such as chair caning and basket weaving, and its founder, Valentin Haüy, had been among the "
     "first to insist that blind children could be educated at all. Even so, the lack of books meant that most instruction "
     "was oral; students memorized what they were told because they had almost no way of reading it for themselves."),
    ("braille", "adoption", "design",
     "The genius of the six-dot cell lay in its economy. Two columns of three positions allow sixty-three possible "
     "patterns, enough for every letter of the alphabet, accented letters, numbers, and punctuation, yet each pattern is "
     "small enough to be read without moving the finger. Braille also recognized that a reading system must be a writing "
     "system, and his method could be produced by hand with a simple slate and a pointed stylus, pressing dots into paper "
     "from the back, so that students could take notes, write letters, and copy books for one another."),
    ("ice", "hook", "family",
     "Tudor came from a prosperous Boston family, but he had chosen not to attend Harvard, as his brothers did, and he "
     "seems to have been determined to prove that he could make his own fortune. The idea of selling ice in the tropics "
     "had apparently been suggested, half in jest, at a family gathering, and Tudor took it seriously when no one else "
     "did. He kept a diary throughout his career, and its pages record both his setbacks and his unshakable belief that "
     "the venture would eventually succeed."),
    ("ice", "growth", "harvest",
     "The winter harvest became an industry of its own. Crews of laborers and horses cleared snow from frozen ponds, cut "
     "the ice into blocks with saws and plows, floated the blocks along channels to the shore, and hoisted them into "
     "enormous wooden icehouses, some of which could hold tens of thousands of tons. Ponds in Massachusetts and rivers in "
     "Maine, once valued mainly for fishing and mills, acquired a new and unexpected worth, and towns that had never "
     "exported anything found themselves shipping their winters to the other side of the world."),
    ("pineapple", "problem", "gardeners",
     "The gardeners who mastered the pinery became celebrated figures in their own right, and their skill was jealously "
     "guarded. Maintaining the right temperature required constant attention, since the bark beds cooled as they decayed "
     "and had to be replaced, and a single cold night could destroy years of work. Wealthy landowners competed to produce "
     "the largest and earliest fruit, and a pineapple grown on one's own estate became a far more impressive accomplishment "
     "than one bought from a merchant, because it demonstrated not only wealth but the ability to command a skilled staff "
     "and an elaborate set of buildings."),
    ("pineapple", "status", "image",
     "The fruit's appearance contributed to its appeal. With its crown of stiff leaves and its pattern of overlapping "
     "scales, the pineapple looked to many Europeans like a work of art, and writers described it as the king of fruits, "
     "partly because the crown seemed to mark it as royalty. Carvers and potters reproduced its shape endlessly, and "
     "decades after the craze had passed, stone pineapples could still be found on the gateposts and rooftops of houses "
     "whose builders had wanted visitors to understand, before they reached the front door, that they would be well received."),
    ("mauve", "hook", "dyes",
     "Most dyes of the period came from plants, insects, or minerals, and each had its limitations. Madder root produced "
     "reds, indigo produced blues, and cochineal, made from tiny insects harvested in the Americas, produced brilliant "
     "crimsons, but many natural dyes faded quickly in sunlight or ran when cloth was washed, and producing them depended "
     "on harvests, distant trade routes, and the skill of individual dyers. A color that was cheap, consistent, and "
     "permanent was, for most of the cloth trade, something close to a dream."),
    ("mauve", "business", "factory",
     "The obstacles were considerable. Perkin had no training in manufacturing, and the chemicals he needed were not "
     "available in the quantities a factory required, so he had to devise ways of producing them himself. Dyers, too, "
     "were initially skeptical of a color made from coal tar, and Perkin spent a good deal of time demonstrating how the "
     "new dye could be applied to cotton as well as silk. He was still in his early twenties when his factory, near London, "
     "began supplying mauve to the textile trade."),
    ("post", "hook", "carriers",
     "The work of delivering letters was correspondingly cumbersome. Because postage was collected on delivery, a letter "
     "carrier had to knock at each door, wait for the recipient, collect the fee, and make change, and a carrier who could "
     "not find anyone at home had to carry the letter back and try again. The rates themselves were the product of a long "
     "series of increases imposed to raise revenue for the government, and by the 1830s many people regarded them as a tax "
     "on communication rather than a fair price for a service."),
    ("post", "adoption", "design",
     "The Penny Black, printed in black ink with a profile of the young Queen Victoria, was a small rectangle that had to "
     "be cut from its sheet with scissors, since perforations were not introduced until more than a decade later. Its "
     "design was chosen in part to make it difficult to forge, and the stamps were canceled with a red mark so that they "
     "could not be used twice. When it was found that the red ink could be removed, the colors were changed, and the "
     "Penny Black was replaced within a year by a red penny stamp canceled in black."),
]

NATSCI = [
    ("ulcers", "old", "acid",
     "The acid explanation was not unreasonable. Stomach acid is strong enough to dissolve many metals, and drugs that "
     "reduced acid production did allow many ulcers to heal, at least temporarily. Such drugs became among the best-selling "
     "medicines in the world, and severe cases were often treated surgically by removing part of the stomach."),
    ("ulcers", "breakthrough", "organism",
     "The organism proved to be well adapted to its unlikely home. It produces an enzyme that neutralizes acid in its "
     "immediate surroundings, and its corkscrew shape and whiplike tails allow it to burrow into the layer of mucus that "
     "protects the stomach lining, where conditions are far less acidic."),
    ("plates", "anomaly", "wegener",
     "Wegener was not a geologist by training, and many specialists resented an outsider's attempt to overturn the "
     "foundations of their field. He died in 1930 on an expedition across the Greenland ice sheet, decades before his "
     "central idea was vindicated, though in a form that differed considerably from the one he had proposed."),
    ("plates", "proof", "hess",
     "The magnetic evidence fit a hypothesis advanced a few years earlier by the geologist Harry Hess, who had proposed "
     "that hot material rises beneath the ridges, creates new crust, and spreads away from them, while old crust sinks back "
     "into the interior along deep ocean trenches."),
    ("vents", "anomaly", "water",
     "The water pouring from the vents was rich in dissolved minerals and far warmer than the surrounding sea, which hovers "
     "just above freezing at those depths. Later expeditions found vents called black smokers discharging water hotter "
     "than 350 degrees Celsius, kept from boiling by the crushing pressure of the ocean above."),
    ("vents", "proof", "symbiosis",
     "The arrangement is a striking example of symbiosis, a close relationship between two different organisms that "
     "benefits both. The worm's bright red plume, which contains a form of hemoglobin capable of carrying sulfide as well "
     "as oxygen, gathers the raw materials the bacteria require."),
    ("bats", "anomaly", "neglect",
     "Part of the difficulty was that the necessary evidence lay beyond the reach of human senses. Without instruments "
     "that could detect sounds above the range of human hearing, no experiment could show directly that bats were making "
     "noise at all."),
    ("bats", "proof", "precision",
     "Griffin later found that bats increase the rate of their calls as they close in on an insect, producing a rapid "
     "burst sometimes called a feeding buzz, which supplies a stream of updated information in the final moments before a "
     "capture."),
    ("frogs", "anomaly", "behavior",
     "A frozen wood frog is a peculiar sight. Its body is hard, its eyes are clouded with ice, and it makes no response to "
     "touch. Yet when spring temperatures rise, it thaws from the inside out, and within hours it may be calling for a mate "
     "in a nearby pond."),
    ("frogs", "proof", "limits",
     "The protection has limits. Frogs that froze too quickly in the laboratory, before glucose could reach their organs, "
     "often failed to recover, as did those in which too large a fraction of their body water turned to ice."),
    ("monarchs", "anomaly", "tags",
     "The tags were small adhesive labels that asked anyone who found a tagged butterfly to return it to the University of "
     "Toronto. Over the years, volunteers tagged hundreds of thousands of butterflies, but recoveries were rare, since a "
     "tagged monarch had to be found, recognized, and reported by someone who knew what to do with it."),
    ("monarchs", "breakthrough", "sites",
     "The forests sit high in the mountains, where temperatures are cool enough to slow the butterflies' metabolism but "
     "rarely cold enough to kill them, and the dense trees shelter the clusters from wind, rain, and snow."),
]

HUMANITIES += [
    ("time", "resistance", "abroad",
     "The American plan also fed into an international effort. In 1884, delegates from more than twenty countries met in "
     "Washington, D.C., and agreed that the meridian passing through the observatory at Greenwich, England, would serve "
     "as the starting point for measuring longitude around the world. The conference did not require any nation to adopt "
     "time zones, and several held out for decades, but its decision gave the zones a common reference from which every "
     "other could be counted."),
    ("braille", "resistance", "spread",
     "Braille himself did not live to see his system triumph. He spent most of his adult life as a teacher at the "
     "institute, where he was admired by his students, and he continued to refine his code, adding a method of writing "
     "that could be read by sighted correspondents. He suffered for years from tuberculosis and died in 1852 at the age of "
     "forty-three, still largely unknown outside the small world of the school."),
    ("ice", "decline", "legacy_detail",
     "The trade left a lasting mark on the language and habits of the places it touched. Americans came to expect cold "
     "drinks in summer, a preference that visitors from Europe often remarked upon, and the household icebox, a wooden "
     "cabinet lined with tin or zinc and cooled by a block delivered from the ice wagon, became a fixture of kitchens "
     "across the country. Many older Americans continued to call the refrigerator an icebox long after the ice itself had "
     "disappeared."),
    ("pineapple", "decline", "hawaii",
     "The rise of the Hawaiian industry depended on more than favorable weather. Machines that could peel and core "
     "pineapples rapidly made large-scale canning practical, and advertisers worked hard to persuade mainland households "
     "that canned pineapple was both a convenience and a modest luxury. Recipes for desserts built around the canned rings "
     "spread through magazines and cookbooks, and the fruit that had once announced a family's wealth became a symbol of "
     "cheerful, affordable abundance."),
    ("mauve", "legacy", "perkin_later",
     "Perkin himself prospered. He sold his business while still in his thirties and returned to research, studying the "
     "structure of the molecules that give substances their colors and smells, and he was knighted in 1906, fifty years "
     "after his accidental discovery. By then the center of the dye industry had shifted to Germany, where companies "
     "employing large teams of trained chemists had overtaken the British manufacturers who had been the first in the field."),
    ("post", "proposal", "opposition",
     "Hill's argument rested on a simple calculation. He estimated that the cost of actually carrying a letter from one "
     "town to another was a tiny fraction of a penny, while the expenses of collecting variable charges, keeping records, "
     "and handling refused letters consumed a large part of the Post Office's budget. A cheap, uniform rate paid in "
     "advance would, he predicted, encourage so many more people to write that the increase in volume would eventually "
     "make up for the lower price."),
]

NATSCI += [
    ("ulcers", "accept", "resistance",
     "Part of the reluctance was practical. Physicians had built careers and treatments around the acid theory, and the "
     "idea that a common chronic disease could be cured with a short course of antibiotics struck many as too simple to "
     "be true. Marshall later recalled that his early presentations were received with polite disbelief, and the first "
     "papers describing the bacterium were difficult to publish."),
    ("ulcers", "today", "broader",
     "The episode also encouraged researchers to look for infectious causes of other diseases long attributed to lifestyle "
     "or chance, and the bacterium itself has since been linked to certain forms of stomach cancer."),
    ("plates", "breakthrough", "maps",
     "Tharp worked largely from data collected by others, since women were at that time not permitted aboard many research "
     "vessels. Her painstaking method involved plotting thousands of depth readings by hand and drawing the shape of the "
     "ocean floor between them, producing maps that revealed mountain ranges and valleys no human eye had ever seen."),
    ("plates", "accept", "earthquakes",
     "The theory explained a great deal at once: why most earthquakes and volcanoes occur along narrow belts, why great "
     "mountain ranges such as the Himalayas rise where continents collide, and why the oldest rocks of the ocean floor are "
     "far younger than the oldest rocks on land."),
    ("vents", "breakthrough", "sulfide",
     "Hydrogen sulfide is the compound responsible for the smell of rotten eggs, and at high concentrations it interferes "
     "with the way animal cells use oxygen. That entire communities should thrive in water saturated with it was, to many "
     "biologists, as surprising as the existence of the communities themselves."),
    ("vents", "accept", "elsewhere",
     "Similar chemical-based communities were later found around cold seeps, where methane and other compounds leak from "
     "the sea floor, and even around the decaying skeletons of whales on the bottom of the ocean."),
    ("bats", "breakthrough", "pierce",
     "Pierce had designed his detector to study the high-pitched sounds of insects, and he had little interest in bats. "
     "Griffin, who had been banding bats to study their movements, persuaded him to try, and the clicks the device "
     "picked up confirmed what Spallanzani had suspected nearly a century and a half earlier."),
    ("bats", "accept", "moths",
     "The discovery also explained some puzzling behavior in insects. Certain moths, it turned out, have ears tuned to "
     "the frequencies of bat calls, and when they hear an approaching bat they swerve, dive, or drop toward the ground, an "
     "evolutionary response to a predator they cannot see."),
    ("frogs", "breakthrough", "urea",
     "Glucose is not the frog's only protection. Over the autumn, the frogs also accumulate urea, a waste product that "
     "acts as an additional cryoprotectant, and their tissues contain proteins that help control where and how quickly "
     "ice crystals form."),
    ("frogs", "accept", "metabolism",
     "While frozen, the frogs rely on the small amount of energy their cells can produce without oxygen, and their "
     "metabolism slows so dramatically that this meager supply can last for weeks or even months."),
    ("monarchs", "proof", "generations",
     "The generations differ in more than direction. Monarchs born in late summer enter a state in which they do not "
     "reproduce and can live for many months, long enough to fly to Mexico, survive the winter, and begin the journey "
     "north, whereas their summer relatives typically live only a few weeks."),
    ("monarchs", "accept", "compass",
     "Later studies suggested that the butterflies may also be able to sense Earth's magnetic field, which could guide "
     "them on overcast days when the sun is hidden."),
]

HUMANITIES += [
    ("mauve", "discovery", "coal_tar",
     "Coal tar was, at the time, an inconvenient waste. Cities lit their streets and homes with gas made by heating coal, "
     "and the process left behind enormous quantities of a black, foul-smelling liquid that gasworks struggled to dispose "
     "of. Chemists had begun to separate it into its components, but few imagined that a substance most people regarded as "
     "a nuisance would become the raw material of an industry."),
    ("pineapple", "hook", "voyages",
     "Early accounts of the fruit therefore relied heavily on description, and the descriptions grew more extravagant with "
     "each retelling. Travelers compared its flavor to a mixture of strawberries, melons, and wine, and illustrators who had "
     "never seen one drew it as something closer to an artichoke or a pine cone, which is how it acquired its English name."),
    ("post", "adoption", "effects",
     "The consequences reached well beyond the Post Office. Cheap postage made it practical for working families separated "
     "by migration to stay in touch, encouraged the spread of literacy, and allowed businesses to send bills, catalogs, and "
     "advertisements in quantities that had previously been unthinkable."),
    ("ice", "solution", "icehouses",
     "The icehouses were themselves a considerable investment. Built with thick double walls packed with sawdust or "
     "straw, and often partly underground, they could keep ice through a tropical summer, and Tudor's agents learned to "
     "manage them carefully, selling the outer layers first and protecting the core of the stack."),
]

NATSCI += [
    ("ulcers", "anomaly", "warren",
     "Warren was not easily discouraged. He continued to find the bacteria in sample after sample, documented a close "
     "association between their presence and inflammation of the stomach lining, and began searching for a colleague "
     "willing to help him test whether the association was more than coincidence."),
    ("plates", "old", "mountains",
     "The same assumption shaped explanations of mountains. Many geologists believed that the planet had been slowly "
     "cooling and contracting since its formation, wrinkling its crust the way the skin of a drying apple wrinkles, and "
     "that mountain ranges were the folds produced by this shrinking."),
    ("vents", "old", "deep",
     "The deep sea was, in any case, among the least explored places on the planet. Sampling it required lowering nets or "
     "dredges on cables several kilometers long, and the creatures that came up were often damaged beyond recognition, "
     "leaving scientists to infer the nature of deep-sea life from fragments."),
    ("bats", "old", "threads",
     "Spallanzani's experiments were careful for their time. He repeated them with different species and in different "
     "rooms, and he corresponded with other naturalists, among them the Swiss surgeon Louis Jurine, whose own experiments "
     "with plugged ears pointed in the same direction."),
    ("frogs", "old", "strategies",
     "Other animals meet the challenge of winter in other ways. Some insects and fish produce antifreeze compounds that "
     "lower the temperature at which their body fluids freeze, allowing them to remain liquid in conditions that would "
     "otherwise be lethal; their strategy is to avoid freezing, not to survive it."),
    ("monarchs", "old", "milkweed",
     "Part of the difficulty was that the butterflies' summer range is enormous. Monarch caterpillars feed only on "
     "milkweed, a plant that grows across much of the continent, so the adults that begin the migration may set out from "
     "almost anywhere between the Great Plains and the Atlantic coast."),
]
