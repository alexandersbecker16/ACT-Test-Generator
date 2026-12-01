"""Word banks used by the generators.  These are vocabulary resources, not
questions: every passage, item and distractor is composed from them at run
time."""
from __future__ import annotations

FIRST_NAMES_F = ["Amara", "Lucía", "Mei", "Priya", "Nadia", "Ingrid", "Talia", "Rosa", "Keiko", "Leila",
                 "Ayana", "Marisol", "Freya", "Imani", "Sofia", "Hana", "Zora", "Elena", "Noor", "Wren",
                 "Adaeze", "Catalina", "Yuki", "Odette", "Ruth", "Thandiwe", "Mirela", "June"]
FIRST_NAMES_M = ["Tomás", "Kenji", "Rafael", "Arjun", "Malik", "Henrik", "Diego", "Samuel", "Kofi", "Luca",
                 "Omar", "Felix", "Jonah", "Ravi", "Mateo", "Elias", "Darius", "Hiro", "Andrés", "Silas",
                 "Emeka", "Anton", "Rowan", "Isaac", "Wendell", "Bao", "Casimir", "Julian"]
LAST_NAMES = ["Okafor", "Lindqvist", "Ramírez", "Takahashi", "Mensah", "Castellano", "Novak", "Haddad",
              "Achebe", "Moreau", "Kowalski", "Bautista", "Delacroix", "Nakamura", "Osei", "Varga",
              "Halvorsen", "Quintero", "Abernathy", "Sato", "Ferreira", "Petrov", "Adeyemi", "Calloway",
              "Ibarra", "Whitfield", "Mbeki", "Lund", "Okonkwo", "Rinaldi", "Faraday-Cole", "Thorne"]

TOWN_PARTS_A = ["Ash", "Cedar", "Harrow", "Elm", "Wil", "Stone", "Mill", "Bright", "Fair", "Clear",
                "Hollow", "Briar", "Red", "Kings", "Maple", "Silver", "Oak", "Wester", "North", "Lark"]
TOWN_PARTS_B = ["ford", "brook", "field", "ton", "dale", "haven", "ridge", "port", "wick", "mont",
                "bury", "vale", "crest", "water", "wood"]
STATES = ["Ohio", "Oregon", "Vermont", "Montana", "Georgia", "Maine", "Minnesota", "New Mexico",
          "Kentucky", "Nebraska", "Iowa", "Michigan", "Colorado", "Wisconsin", "Arizona", "Idaho"]
RIVERS = ["Sable", "Kettle", "Harlan", "Willow", "Copper", "Blackstone", "Marrow", "Linden", "Pell"]

RELATIVES = [("grandmother", "f"), ("grandfather", "m"), ("aunt", "f"), ("uncle", "m"),
             ("older sister", "f"), ("older brother", "m"), ("neighbor", "f"), ("neighbor", "m")]

# ---- transitions ---------------------------------------------------------
TRANSITIONS = {
    "contrast": ["In contrast", "On the other hand"],
    "counter": ["However", "Even so", "Nevertheless"],
    "concession": ["Admittedly", "Granted", "Of course"],
    "cause": ["As a result", "Consequently", "Therefore", "For this reason"],
    "addition": ["In addition", "Moreover", "Furthermore", "Additionally", "Also"],
    "example": ["For example", "For instance"],
    "sequence": ["Later", "Eventually", "Afterward", "Soon after"],
    "emphasis": ["Indeed", "In fact"],
    "similarity": ["Similarly", "Likewise"],
}
TRANSITION_GROUP = {"contrast": "C", "counter": "C", "concession": "K", "cause": "R", "addition": "A",
                    "emphasis": "A", "similarity": "S", "example": "E", "sequence": "T"}

# ---- word choice (KLA) ---------------------------------------------------
# Each entry: the right word (fits formal, precise register) plus informal
# alternatives (for tone items) and near-miss alternatives (for precision items).
# All forms in an entry are grammatically interchangeable in the same slot.
WORD_CHOICE = {
    "developed": ("developed", ["cranked out", "whipped up", "threw together"], ["dislocated", "unraveled", "dispensed"]),
    "studied": ("studied", ["checked out", "messed around with", "poked at"], ["deciphered", "assumed", "dismissed"]),
    "admired": ("admired", ["totally dug", "was super into", "went nuts over"], ["envied", "tolerated", "pitied"]),
    "improved": ("improved", ["souped up", "jazzed up", "beefed up"], ["inflated", "distorted", "expanded"]),
    "difficult": ("difficult", ["super tough", "a real pain", "crazy hard"], ["hostile", "complex", "rigid"]),
    "impressive": ("impressive", ["awesome", "mind-blowing", "totally sick"], ["impressionable", "imposing", "intrusive"]),
    "encouraged": ("encouraged", ["egged on", "hyped up", "cheered on like crazy"], ["encountered", "enforced", "endured"]),
    "persuaded": ("persuaded", ["talked up", "buttered up", "sweet-talked"], ["coerced", "pursued", "dissuaded"]),
    "examined": ("examined", ["eyeballed", "scoped out", "gave a once-over to"], ["exhumed", "excised", "exaggerated"]),
    "created": ("created", ["knocked out", "spit out", "slapped together"], ["caused", "invented", "generated"]),
    "increased": ("increased", ["shot way up", "went through the roof", "skyrocketed like crazy"], ["inflated", "intensified", "multiplied"]),
    "excited": ("excited", ["pumped", "stoked", "psyched"], ["agitated", "provoked", "aroused"]),
    "worried": ("worried", ["freaked out", "stressed big time", "all bent out of shape"], ["bothered", "haunted", "harassed"]),
    "careful": ("careful", ["super picky", "fussy to the max", "nitpicky"], ["cautious", "timid", "stingy"]),
    "abandoned": ("abandoned", ["ditched", "bailed on", "blew off"], ["neglected", "surrendered", "evacuated"]),
    "praised": ("praised", ["raved about", "gushed over", "hyped up"], ["prized", "appraised", "flattered"]),
    "restored": ("restored", ["fixed up real nice", "patched together", "got going again"], ["restrained", "reserved", "restated"]),
    "produce": ("produce", ["churn out", "pump out", "crank out"], ["procure", "propel", "provoke"]),
    "explained": ("explained", None, ["exclaimed", "exploited", "explored"]),
    "transformed": ("transformed", ["flipped", "totally made over", "jazzed up"], ["transported", "transferred", "translated"]),
    "significant": ("significant", ["huge", "major league", "a big deal"], ["signified", "sizable", "suggestive"]),
    "declined": ("declined", ["tanked", "went belly-up", "fizzled out"], ["descended", "deflected", "deferred"]),
    "observed": ("observed", ["spotted", "caught a glimpse of", "clocked"], ["observed over", "obeyed", "preserved"]),
    "remarkable": ("remarkable", ["wild", "crazy good", "out of this world"], ["remarked", "noticeable", "notorious"]),
    "eager": ("eager", ["itching", "dying", "raring"], ["anxious", "avid", "greedy"]),
    "demonstrated": ("demonstrated", ["showed off", "flaunted", "strutted"], ["demolished", "denoted", "deferred"]),
    "inspired": ("inspired", None, ["inspected", "aspired", "conspired"]),
    "succeeds": ("succeeds", ["totally rocks", "nails it", "crushes it"], ["succumbs", "secedes", "suffices"]),
}

# ---- redundancy / concision (KLA) ---------------------------------------
REDUNDANCY = {
    "returned": ["returned back", "returned again back", "came back and returned"],
    "began": ["first began", "began to start", "initially began at first"],
    "surrounded": ["surrounded on all sides", "surrounded all around", "circled around and surrounded"],
    "repeated the experiment": ["repeated the experiment again", "repeated the experiment a second time over",
                                "did the experiment over and repeated it"],
    "combined": ["combined together", "joined and combined", "combined into one together"],
    "every year": ["every year annually", "each and every year", "annually every year"],
    "together": ["together as a group", "jointly together", "together at the same time with each other"],
    "at night": ["at night when it was dark", "during the nighttime at night", "at night after the sun had set and it was dark"],
    "fell silent": ["fell silent and quiet", "became silent and quiet", "went silently quiet"],
    "new": ["brand-new and novel", "new and never seen before", "newly new"],
    "because": ["due to the fact that", "because of the reason that", "for the reason being that"],
    "now": ["now at this point in time", "currently now", "now in the present day today"],
    "finally": ["finally at last", "at last in the end finally", "finally after all was said and done at last"],
    "knowledge of local plants": ["knowledge of local plants in the area", "local knowledge about plants that are local",
                                  "knowledge that people know about local plants"],
    "planned": ["planned ahead", "planned in advance beforehand", "planned ahead of time in advance"],
    "unusual": ["unusual and uncommon", "unusual and out of the ordinary", "rare and unusual"],
}

# ---- reading vocabulary-in-context ---------------------------------------
# word -> list of (sense gloss, sentence frame using the word in that sense)
POLYSEMES = {
    "sound": [("reliable", "a sound argument"), ("noise", "a faint sound"), ("healthy", "safe and sound"),
              ("body of water", "a narrow sound between islands")],
    "grave": [("serious", "a grave mistake"), ("burial place", "a grave in the churchyard"),
              ("deep-voiced", "a grave tone"), ("engraved", "graven in stone")],
    "striking": [("attention-grabbing", "a striking pattern"), ("hitting", "striking the drum"),
                 ("refusing to work", "workers striking for wages"), ("lighting", "striking a match")],
    "bear": [("tolerate", "could not bear the noise"), ("carry", "bear the weight"),
             ("produce", "bear fruit"), ("turn", "bear left at the fork")],
    "plain": [("obvious", "it was plain to see"), ("undecorated", "a plain wall"),
              ("flat land", "the open plain"), ("ordinary", "plain folks")],
    "pressed": [("urged", "pressed for an answer"), ("flattened", "pressed flowers"),
                ("short of", "pressed for time"), ("ironed", "a pressed shirt")],
    "faint": [("weak", "a faint glow"), ("dizzy", "felt faint"), ("slight", "a faint hope"),
              ("timid", "faint of heart")],
    "settled": [("resolved", "the question was settled"), ("colonized", "settled the valley"),
                ("calm", "a settled mood"), ("paid", "settled the bill")],
    "check": [("restrain", "kept the fire in check"), ("verify", "check the figures"),
              ("pattern of squares", "a red check"), ("bill", "asked for the check")],
    "drew": [("attracted", "drew a crowd"), ("sketched", "drew a map"), ("pulled", "drew the curtains"),
             ("inhaled", "drew a breath")],
    "fair": [("just", "a fair decision"), ("light-colored", "fair hair"), ("festival", "the county fair"),
             ("moderate", "a fair amount")],
    "spare": [("extra", "a spare key"), ("lean", "a spare frame"), ("save from", "spare them the trouble"),
              ("simple", "spare, elegant prose")],
    "keen": [("sharp", "a keen eye"), ("eager", "keen to begin"), ("intense", "keen interest"),
             ("wail", "to keen in grief")],
    "yield": [("produce", "yield a harvest"), ("give way", "yield to traffic"),
              ("surrender", "refused to yield"), ("return", "yield on an investment")],
    "measured": [("deliberate", "a measured response"), ("sized", "measured the board"),
                 ("rhythmic", "measured footsteps"), ("limited", "measured praise")],
    "composed": [("calm", "remained composed"), ("made up of", "composed of three parts"),
                 ("written", "composed a song"), ("arranged", "a composed photograph")],
    "harbor": [("hold onto", "harbor doubts"), ("port", "a quiet harbor"), ("shelter", "harbor refugees"),
               ("conceal", "harbor a secret")],
    "reflect": [("show", "reflect a change"), ("mirror", "reflect light"), ("think", "reflect on the past"),
                ("discredit", "reflect badly on")],
}
