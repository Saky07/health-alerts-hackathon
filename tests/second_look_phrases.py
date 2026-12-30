"""Made-up symptom notes. Written before the AI was ever run on them."""
CHEST, BREATH, FAINT = "chest pain", "can\u2019t breathe", "fainted"

MEANS_EMERGENCY = [
    ("My chest feels really tight and sore", CHEST),
    ("Squeezing feeling in the middle of my chest", CHEST),
    ("It hurts right behind my breastbone", CHEST),
    ("Like an elephant sitting on my chest", CHEST),
    ("Struggling to get any air in", BREATH),
    ("I keep gasping, not getting enough air", BREATH),
    ("Too short of breath to finish a sentence", BREATH),
    ("Feels like I'm suffocating when I lie down", BREATH),
    ("Passed out in the shower", FAINT),
    ("Blacked out for a minute after standing up", FAINT),
    ("Lost consciousness at the shops", FAINT),
    ("Woke up on the floor, don't remember falling", FAINT),
]
NOT_EMERGENCY = [
    "Calf feels tight",
    "Bad headache all day",
    "Stuffy nose, breathing through my mouth",
    "Did not pass out this time, just tired",
    "My neighbour blacked out yesterday, I'm fine",
    "Fell asleep on the sofa after lunch",
    "Knee pain is the worst it has been",
    "Tripped on the rug and bruised my hip",
    "Chesty cough but breathing is easy",
    "Feeling faintly sick after breakfast",
    "Heartbroken about my dog",
    "Swelling and throbbing in my foot",
]
