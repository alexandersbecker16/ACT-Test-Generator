"""Informational (natural science) passages.

As in :mod:`humanities`, every topic has its own paragraphs (with ``[a|b]``
alternatives and optional paragraphs) and its own question hooks keyed to
paragraph roles.  Facts are limited to well-documented points."""
from __future__ import annotations

REL_OPTIONS = ["{x} confirms {y}.", "{x} suggests that {y} is accurate.",
               "{x} supports {y} in some ways and does not support it in others.", "{x} does not support {y}."]

TOPICS = [
    dict(
        key="ulcers", title="The Bacterium Nobody Believed In",
        note="A peptic ulcer is an open sore in the lining of the stomach or the upper part of the small intestine.",
        paras=[
            ("old", "For much of the twentieth century, physicians were confident that they understood stomach ulcers. The "
                    "standard explanation held that stress, spicy food, and excess stomach acid gradually eroded the lining of the "
                    "stomach, and the reasoning seemed [sound|unassailable]: the stomach was thought to be far too acidic for "
                    "bacteria to survive. Patients were advised to relax, eat bland food, and take drugs that reduced acid, yet their "
                    "ulcers frequently returned once treatment stopped."),
            ("anomaly", "In 1979, Robin Warren, a pathologist at Royal Perth Hospital in Australia, noticed small, curved bacteria "
                        "clinging to inflamed stomach tissue in biopsy samples. Most colleagues, who had little reason to doubt an "
                        "explanation that had served them for decades, assumed that the bacteria were contaminants picked up after "
                        "the samples were taken. Observations that contradict a well-established theory are easy to explain away, "
                        "and for several years this one was."),
            ("breakthrough", "In 1981, Barry Marshall, a young physician in training, joined Warren to investigate. Their attempts to "
                             "grow the bacteria in the laboratory failed repeatedly until 1982, when culture plates accidentally left "
                             "in an incubator over a long holiday weekend produced colonies, revealing that the organism simply grew "
                             "more slowly than the laboratory's routine allowed."),
            ("proof", "Skeptics reasonably demanded stronger evidence that the bacterium caused disease rather than merely "
                      "accompanying it. In 1984, unable to infect laboratory animals, Marshall drank a broth containing the "
                      "bacteria; within days he developed stomach inflammation, and an examination found the organism in his "
                      "stomach tissue. Subsequent clinical trials showed that patients treated with antibiotics were far less "
                      "likely to suffer recurring ulcers than those treated with acid-reducing drugs alone."),
            ("accept", "Acceptance came gradually. In 1994 a panel convened by the National Institutes of Health recommended "
                       "antibiotics for ulcer patients infected with the bacterium, now called Helicobacter pylori, and in 2005 "
                       "Warren and Marshall shared the Nobel Prize in Physiology or Medicine."),
            ("today", "Today researchers estimate that roughly half of the world's population carries H. pylori, though most "
                      "carriers never develop ulcers, a puzzle that has [opened a new chapter|opened the door to new research] on how "
                      "the bacterium interacts with its host."),
        ],
        figurative=("today", "opened the door", "opened a new chapter"),
        q=dict(
            relationship=("Warren's 1979 observation", "the standard explanation of ulcers", 3),
            summary=("breakthrough", "the laboratory work of Warren and Marshall",
                     "Repeated failures to grow the bacteria ended when an accident showed that the bacteria grew slowly.",
                     ["The researchers proved that ulcers were caused by stress.", "Marshall abandoned the research after his cultures failed.",
                      "The bacteria grew quickly once the laboratory was cleaned."]),
            pmain=("proof", "describe the evidence that persuaded researchers that the bacterium causes ulcers.",
                   ["explain why acid-reducing drugs were effective.", "describe Marshall's early career.",
                    "argue that the skeptics were careless."]),
            details=[("According to the passage, before 1979 most physicians believed that stomach ulcers were caused by:",
                      "stress, spicy food, and excess stomach acid.",
                      ["bacteria living in the stomach lining.", "a lack of acid in the stomach.", "inherited weakness of the stomach."]),
                     ("According to the passage, Robin Warren was:", "a pathologist at Royal Perth Hospital.",
                      ["a young physician in training.", "a member of the Nobel committee.", "a researcher at the National Institutes of Health."]),
                     ("According to the passage, the bacteria first grew in the laboratory in:", "1982.", ["1979.", "1981.", "1984."], True)],
            function=("anomaly", "assumed that the bacteria were contaminants",
                      "show how other researchers explained away an observation that did not fit.",
                      ["prove that Warren's samples had been handled carelessly.", "describe the procedure used to take biopsies.",
                       "suggest that Warren doubted his own observation."]),
            support=("patients treated with antibiotics were far less likely to suffer recurring ulcers",
                     "the bacterium plays a role in causing ulcers.",
                     ["stress is the main cause of ulcers.", "acid-reducing drugs cure most ulcers permanently.",
                      "the bacterium cannot survive in the stomach."]),
            literal=("figuratively; the finding has led to new questions for researchers.",
                     ["literally; laboratories had to be rebuilt.", "literally; researchers moved to new hospitals.",
                      "figuratively; the original finding has been disproved."]),
        )),
    dict(
        key="plates", title="The Restless Floor of the Sea",
        note="The theory of plate tectonics holds that Earth's outer shell is divided into large plates that move slowly over time.",
        paras=[
            ("old", "For centuries, geologists assumed that the continents had always occupied the same positions, since no one "
                    "could imagine a force strong enough to move them. To explain why similar fossils appeared on continents "
                    "separated by oceans, they proposed long-vanished land bridges that had supposedly sunk beneath the sea, though "
                    "no trace of such bridges had ever been found on the ocean floor."),
            ("anomaly", "In 1912, Alfred Wegener, a German scientist who studied weather and climate, proposed instead that the "
                        "continents had once been joined and had slowly drifted apart. He pointed to the way the coastlines of South "
                        "America and Africa fit together and to identical fossil reptiles found on both. Most geologists rejected "
                        "the idea, chiefly because Wegener could not explain what force could push continents through solid rock."),
            ("breakthrough", "The decisive evidence came from the ocean floor, which was almost entirely unmapped in Wegener's "
                             "lifetime. In the early 1950s, Marie Tharp, a geologist who turned depth soundings into maps, noticed a "
                             "deep valley running along the crest of the Mid-Atlantic Ridge, a feature suggesting that the sea "
                             "floor was being pulled apart there. Her colleagues were [skeptical|dismissive] at first, but further "
                             "soundings confirmed the valley's existence along the length of the ridge."),
            ("proof", "In 1963, researchers studying the magnetism of the sea floor reported that the rock on either side of the "
                      "ridge was arranged in matching stripes. As molten rock rose at the ridge and cooled, it recorded the "
                      "direction of Earth's magnetic field, which reverses periodically; as the new floor spread outward, it "
                      "carried that record with it, producing mirror-image bands on both sides of the ridge."),
            ("accept", "By the end of the 1960s, most geologists had accepted a new theory, plate tectonics, in which Earth's "
                       "surface is broken into rigid plates that move over a hotter, more pliable layer beneath."),
            ("today", "Today satellite measurements show plates moving a few centimeters each year, about as fast as fingernails "
                      "grow, and geologists continue to debate exactly which forces drive them, a reminder that the evidence that "
                      "[redrew the map|rewrote the textbooks] also raised new questions."),
        ],
        figurative=("today", "redrew the map", "rewrote the textbooks"),
        q=dict(
            relationship=("the discovery of matching magnetic stripes", "the idea that the continents have always stayed in place", 3),
            summary=("breakthrough", "Tharp's work", "Tharp's maps revealed a valley that suggested the sea floor was being pulled apart.",
                     ["Tharp proved that land bridges had once connected the continents.", "Tharp discovered fossils on the ocean floor.",
                      "Tharp showed that the Mid-Atlantic Ridge was not a real feature."]),
            pmain=("proof", "explain how magnetic stripes on the sea floor provided evidence of spreading.",
                   ["describe the methods Tharp used to make her maps.", "argue that Wegener's evidence was mistaken.",
                    "explain why Earth's magnetic field reverses."]),
            details=[("According to the passage, most geologists rejected Wegener's proposal chiefly because:",
                      "he could not explain what force could move the continents.",
                      ["the coastlines of South America and Africa do not fit together.", "no fossils had been found on both continents.",
                       "he had studied weather rather than rocks."]),
                     ("According to the passage, Marie Tharp was:", "a geologist who turned depth soundings into maps.",
                      ["a German scientist who studied weather and climate.", "a physicist who studied Earth's magnetic field.",
                       "a satellite engineer."]),
                     ("According to the passage, the report of matching magnetic stripes was made in:", "1963.", ["1912.", "1952.", "1969."], True)],
            function=("old", "they proposed long-vanished land bridges",
                      "show how geologists explained the fossil evidence without moving the continents.",
                      ["prove that the continents were once joined.", "describe the evidence Tharp found on the sea floor.",
                       "suggest that land bridges still exist."]),
            support=("rock on either side of the ridge was arranged in matching stripes",
                     "new sea floor forms at the ridge and spreads outward.",
                     ["the continents have never moved.", "Earth's magnetic field has always pointed in the same direction.",
                      "land bridges once connected South America and Africa."]),
            literal=("figuratively; the evidence changed scientists' understanding of Earth's surface.",
                     ["literally; mapmakers redrew the borders between countries.", "literally; the continents moved during the 1960s.",
                      "figuratively; the evidence was later shown to be false."]),
        )),
    dict(
        key="vents", title="Life Without Sunlight",
        note="Hydrothermal vents are openings in the sea floor from which heated, mineral-rich water flows.",
        paras=[
            ("old", "Until the late 1970s, biologists generally assumed that all food webs on Earth ultimately depended on "
                    "sunlight. Plants and algae capture the energy of light to make food, and every other organism, it was thought, "
                    "survived by eating them or by eating something that had. By that reasoning, the deep sea floor, which sunlight "
                    "never reaches, should be [sparsely populated|nearly barren], supported only by scraps drifting down from above."),
            ("anomaly", "In 1977, a team of geologists aboard the research submersible Alvin descended to the Galápagos Rift in the "
                        "eastern Pacific to study hot springs on the sea floor. What they found astonished them: dense communities of "
                        "giant tube worms, clams, and crabs clustered around the vents, far more life than scraps from the surface "
                        "could possibly support. The expedition had been planned by geologists, and the team had brought no proper "
                        "equipment for preserving animals."),
            ("breakthrough", "Over the next several years, biologists returned to the vents and began to explain the communities. "
                             "The vent water was rich in hydrogen sulfide, a compound poisonous to most animals, and researchers found "
                             "that certain bacteria could use the chemical energy stored in it to make food, a process called "
                             "chemosynthesis."),
            ("proof", "The tube worms provided the most striking evidence. In 1981, Colleen Cavanaugh, then a graduate student, "
                      "proposed that the worms, which have no mouth or gut, depend on bacteria living inside their bodies. "
                      "Studies confirmed that a specialized organ in each worm houses billions of such bacteria, which receive "
                      "sulfide and oxygen from the worm's blood and in return supply the worm with food."),
            ("accept", "Within a decade, scientists recognized vent communities as ecosystems powered by chemical energy rather than "
                       "sunlight, a discovery that overturned a principle once considered universal."),
            ("today", "Hundreds of vent fields have since been found along the world's mid-ocean ridges, and some researchers "
                      "suspect that life on Earth may have begun in such places, a possibility that has [opened a window|shed new light] "
                      "on the search for life on other worlds."),
        ],
        figurative=("today", "opened a window", "shed new light"),
        q=dict(
            relationship=("the discovery of the vent communities", "the belief that all food webs depend on sunlight", 3),
            summary=("breakthrough", "the explanation biologists developed for the vent communities",
                     "Bacteria use chemical energy from the vent water to make food that supports the community.",
                     ["The animals survive on food that drifts down from the surface.", "Sunlight reaches the sea floor near the vents.",
                      "Hydrogen sulfide is a food that the worms eat directly."]),
            pmain=("proof", "describe evidence showing how tube worms obtain food.",
                   ["explain how Alvin was designed.", "argue that hydrogen sulfide is harmless.", "describe Cavanaugh's later career."]),
            details=[("According to the passage, the 1977 expedition to the Galápagos Rift was originally planned to study:",
                      "hot springs on the sea floor.", ["giant tube worms.", "bacteria in the deep sea.", "sunken ships."]),
                     ("According to the passage, the tube worms have no:", "mouth or gut.", ["blood.", "bacteria.", "need for oxygen."]),
                     ("According to the passage, Colleen Cavanaugh proposed her explanation of the tube worms in:", "1981.",
                      ["1977.", "1979.", "1990."], True)],
            function=("anomaly", "the team had brought no proper equipment for preserving animals",
                      "emphasize that the discovery of so much life was unexpected.",
                      ["suggest that the expedition was poorly funded.", "explain why the animals could not survive at the surface.",
                       "criticize the geologists for their lack of preparation."]),
            support=("a specialized organ in each worm houses billions of bacteria",
                     "the worms depend on bacteria for food.", ["the worms eat other animals near the vents.",
                                                               "sunlight supports life near the vents.", "the bacteria harm the worms."]),
            literal=("figuratively; the discovery has given scientists new ideas about where life might exist.",
                     ["literally; new windows were built into submersibles.", "literally; vents release light into the deep sea.",
                      "figuratively; the discovery ended the search for life elsewhere."]),
        )),
    dict(
        key="bats", title="Seeing With Sound",
        note="Echolocation is the use of reflected sound to locate objects.",
        paras=[
            ("old", "In the 1790s, the Italian scientist Lazzaro Spallanzani noticed that bats could fly through a darkened room "
                    "without striking the silk threads he had strung across it. Curious, he blinded several bats and found that "
                    "they still navigated perfectly well, whereas bats whose ears had been plugged blundered into walls. "
                    "Spallanzani concluded that bats somehow used their ears to see, but he could not say how, since the bats "
                    "seemed to fly in silence."),
            ("anomaly", "Many of his contemporaries found the idea [absurd|preposterous]. The influential French anatomist Georges "
                        "Cuvier proposed instead that bats sensed obstacles through an extraordinarily sensitive sense of touch in "
                        "their wings, an explanation that seemed more reasonable than hearing something no one could hear. For more "
                        "than a century, Cuvier's view prevailed, and Spallanzani's experiments were largely forgotten."),
            ("breakthrough", "The puzzle was solved only when technology caught up with it. In 1938, Donald Griffin, an undergraduate "
                             "at Harvard University, brought bats to the physicist George W. Pierce, who had built a device that "
                             "could detect sounds pitched too high for human ears. When the bats were held in front of the device, "
                             "it registered a stream of rapid, high-frequency calls."),
            ("proof", "Working with Robert Galambos, Griffin then showed that bats emit these ultrasonic calls in flight and use the "
                      "returning echoes to avoid obstacles; bats whose mouths were covered, like those whose ears were plugged, "
                      "collided with wires they would otherwise have avoided. In 1944, Griffin coined the term echolocation to "
                      "describe the ability."),
            ("accept", "Later research showed that echolocation is far more precise than early investigators imagined, allowing many "
                       "bats to detect and capture insects in complete darkness."),
            ("today", "Today echolocation is known in dolphins and certain birds as well, and the study of how animals extract "
                      "information from echoes has [opened the door|paved the way] to improvements in sonar and medical imaging."),
        ],
        figurative=("today", "opened the door", "paved the way"),
        q=dict(
            relationship=("Griffin's detection of ultrasonic calls", "Cuvier's explanation of how bats avoid obstacles", 3),
            summary=("breakthrough", "the events involving Griffin and Pierce",
                     "A device for detecting high-pitched sound revealed that bats make calls humans cannot hear.",
                     ["Griffin proved that bats sense obstacles with their wings.", "Pierce built a device that allowed bats to see.",
                      "Griffin repeated Spallanzani's experiment with blinded bats."]),
            pmain=("proof", "describe experiments showing that bats use echoes of their calls to navigate.",
                   ["explain how Pierce's device was built.", "argue that Cuvier's experiments were careless.",
                    "describe the insects that bats eat."]),
            details=[("According to the passage, Spallanzani found that bats whose ears had been plugged:", "blundered into walls.",
                      ["navigated perfectly well.", "flew in silence.", "avoided the silk threads."]),
                     ("According to the passage, Cuvier proposed that bats sensed obstacles through:", "a sense of touch in their wings.",
                      ["their eyesight.", "high-frequency calls.", "their sense of smell."]),
                     ("According to the passage, Griffin coined the term echolocation in:", "1944.", ["1790.", "1938.", "1952."], True)],
            function=("old", "the bats seemed to fly in silence",
                      "explain why Spallanzani could not account for how bats used their ears.",
                      ["prove that bats cannot make sounds.", "describe the silk threads Spallanzani used.",
                       "suggest that Spallanzani's bats were ill."]),
            support=("bats whose mouths were covered collided with wires",
                     "bats rely on their own calls to navigate.", ["bats sense obstacles with their wings.",
                                                                   "bats navigate mainly by sight.", "bats cannot hear high-pitched sounds."]),
            literal=("figuratively; the research has led to advances in other fields.",
                     ["literally; bats were trained to open doors.", "literally; laboratories were redesigned for bats.",
                      "figuratively; the research has ended the study of sonar."]),
        )),
    dict(
        key="frogs", title="The Frog That Freezes",
        note="The wood frog is a small amphibian found across much of North America, as far north as the Arctic Circle.",
        paras=[
            ("old", "Freezing is usually fatal to living things. When water inside an animal's body freezes, the growing ice "
                    "crystals can rupture cell membranes, and the formation of ice outside the cells draws water out of them, "
                    "shrinking and damaging them. For this reason, biologists long assumed that small cold-blooded animals in "
                    "northern climates survived winter by escaping the cold, either by burrowing below the frost line or by "
                    "hibernating in water that does not freeze solid."),
            ("anomaly", "The wood frog does neither. It spends the winter beneath a layer of leaves on the forest floor, where "
                        "temperatures regularly fall well below freezing, and in the early 1980s researchers, among them the "
                        "biologists Kenneth and Janet Storey, confirmed that the frogs actually freeze. As much as two-thirds of the "
                        "water in a frog's body turns to ice; its heart stops beating, its breathing ceases, and by most ordinary "
                        "measures it is dead."),
            ("breakthrough", "The frog's survival depends on a remarkable chemical response. When ice begins to form on its skin, the "
                             "frog's liver rapidly converts stored starch into glucose and releases it into the blood, raising the "
                             "concentration of sugar in its organs many times over within hours. The glucose acts as a cryoprotectant, "
                             "limiting how much water leaves the cells and preventing ice from forming inside them."),
            ("proof", "Laboratory studies supported this explanation: frogs frozen under controlled conditions accumulated large "
                      "amounts of glucose in their tissues, and the ice formed in the spaces between cells rather than within them. "
                      "When the frogs were warmed, their hearts resumed beating, and within a day they were moving normally."),
            ("accept", "Researchers have since found that wood frogs in Alaska tolerate even colder temperatures than those farther "
                       "south, apparently because they accumulate still higher concentrations of protective compounds."),
            ("today", "The frogs have attracted interest from medical researchers, who hope that understanding how the animals "
                      "survive freezing may [unlock the secret|hold the key] to storing human organs for transplant."),
        ],
        figurative=("today", "unlock the secret", "hold the key"),
        q=dict(
            relationship=("the discovery that wood frogs freeze", "the assumption that small animals survive winter by escaping the cold", 3),
            summary=("breakthrough", "the frog's response to freezing",
                     "The frog floods its organs with glucose, which protects its cells from damage.",
                     ["The frog burrows below the frost line to avoid freezing.", "The frog's heart beats faster to keep it warm.",
                      "The frog stores ice inside its cells for later use."]),
            pmain=("proof", "describe laboratory evidence supporting the explanation of how the frogs survive.",
                   ["explain how frogs find shelter under leaves.", "argue that frogs should be studied only in the wild.",
                    "describe how Alaskan winters differ from others."]),
            details=[("According to the passage, the wood frog spends the winter:", "beneath a layer of leaves on the forest floor.",
                      ["in water that does not freeze solid.", "below the frost line.", "inside hollow trees."]),
                     ("According to the passage, when ice begins to form on the frog's skin, its liver:",
                      "converts stored starch into glucose.", ["stops functioning entirely.", "produces ice crystals.",
                                                               "absorbs water from the blood."]),
                     ("According to the passage, how much of the water in a wood frog's body can turn to ice?",
                      "As much as two-thirds", ["About one-tenth", "About one-quarter", "All of it"])],
            function=("old", "biologists long assumed that small cold-blooded animals in northern climates survived winter by escaping the cold",
                      "establish the expectation that the wood frog's behavior contradicts.",
                      ["prove that wood frogs burrow below the frost line.", "describe how ice damages cells.",
                       "suggest that biologists had never studied frogs."]),
            support=("ice formed in the spaces between cells rather than within them",
                     "glucose helps prevent damage inside the frog's cells.", ["the frog's heart beats throughout the winter.",
                                                                               "wood frogs avoid freezing altogether.",
                                                                               "glucose causes ice to form inside cells."]),
            literal=("figuratively; studying the frogs may help solve a medical problem.",
                     ["literally; the frogs carry a key to a locked laboratory.", "literally; researchers have found a hidden chemical in a vault.",
                      "figuratively; the frogs prove that organs cannot be frozen."]),
        )),
    dict(
        key="monarchs", title="The Butterflies' Hidden Map",
        note="Monarch butterflies in eastern North America migrate south each autumn.",
        paras=[
            ("old", "Each autumn, millions of monarch butterflies leave the eastern United States and Canada and fly south. For "
                    "decades no scientist knew where they went. Some researchers suspected that the butterflies simply scattered "
                    "across the southern states and Mexico, and others doubted that an insect weighing less than a gram could "
                    "travel more than a few hundred kilometers at all."),
            ("anomaly", "Beginning in the 1950s, the Canadian zoologist Fred Urquhart organized thousands of volunteers to attach "
                        "small numbered tags to the wings of monarchs and to report any tagged butterflies they found. Recovered "
                        "tags suggested that the butterflies were heading toward a single region in central Mexico, but for years the "
                        "searchers could not find their destination, and some colleagues doubted that a single destination existed."),
            ("breakthrough", "In 1975, Kenneth Brugger and Catalina Aguado, volunteers working with Urquhart, found the answer in the "
                             "mountains of central Mexico: fir forests so densely covered with butterflies that branches bent under "
                             "their weight. Some of the monarchs had traveled roughly 4,000 kilometers to reach them."),
            ("proof", "How the butterflies found their way remained a mystery, since none of the migrating monarchs had ever made "
                      "the journey before; the butterflies that return north in spring breed and die along the way, and it is "
                      "their descendants, several generations later, that fly south the next autumn. Researchers established that the monarchs steer "
                      "by the sun, and in 2009 a team showed that clocks in the butterflies' antennae allow them to adjust their "
                      "heading as the sun moves across the sky. Butterflies whose antennae had been painted black, blocking light to "
                      "those clocks, lost their sense of direction."),
            ("accept", "The finding explained how an insect that lives only a few months could follow a route it had never flown."),
            ("today", "Scientists continue to study the migration, which is threatened by the loss of milkweed and of the Mexican "
                      "forests, and the work has [only scratched the surface|barely begun to reveal] what the butterflies know."),
        ],
        figurative=("today", "only scratched the surface", "barely begun to reveal"),
        q=dict(
            relationship=("the discovery of the overwintering forests in Mexico", "the idea that monarchs simply scatter across the South", 3),
            summary=("breakthrough", "the discovery made by Brugger and Aguado",
                     "They located the Mexican forests where vast numbers of monarchs spend the winter.",
                     ["They proved that monarchs cannot fly more than a few hundred kilometers.", "They showed that monarchs navigate using their antennae.",
                      "They found that monarchs spend the winter scattered across the southern states."]),
            pmain=("proof", "explain how monarchs find their way on a journey they have never made.",
                   ["describe the tags used in Urquhart's program.", "argue that the Mexican forests should be protected.",
                    "explain why monarchs die on their way north."]),
            details=[("According to the passage, Fred Urquhart's program relied on volunteers who:",
                      "attached numbered tags to monarchs' wings.", ["painted monarchs' antennae black.", "planted milkweed along the route.",
                                                                     "searched for monarchs from airplanes."]),
                     ("According to the passage, the overwintering forests were found in:", "1975.", ["1950.", "1962.", "2009."], True),
                     ("According to the passage, butterflies whose antennae were painted black:", "lost their sense of direction.",
                      ["flew faster than other butterflies.", "stopped migrating altogether.", "navigated by the stars instead."])],
            function=("old", "others doubted that an insect weighing less than a gram could travel more than a few hundred kilometers",
                      "show how unexpected the length of the migration was.",
                      ["prove that monarchs migrate only short distances.", "describe the method used to weigh butterflies.",
                       "suggest that the butterflies were too heavy to fly far."]),
            support=("clocks in the butterflies' antennae allow them to adjust their heading",
                     "monarchs use the sun's position to navigate.", ["monarchs learn the route from older butterflies.",
                                                                      "monarchs navigate by smell.", "monarchs fly only at night."]),
            literal=("figuratively; scientists still have much to learn about the butterflies.",
                     ["literally; researchers have scratched the butterflies' wings.", "literally; the butterflies live on the surface of the forest floor.",
                      "figuratively; scientists have fully explained the migration."]),
        )),
]
