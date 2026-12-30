# AI test results

Model: qwen3.5:9b, run by Ollama on a laptop.

## Job 1: write what changed

8 real alerts, 3 runs each, 24 summaries.

- Passed every check on the first try: 24 of 24
- Passed after at most one retry: 24 of 24
- Fell back to the plain summary: 0 of 24
- Planted mistakes caught by the checker: 13 of 13

## Job 2: find emergencies in other words

24 made-up notes, written before the AI was run on them.

- Emergencies found by the AI: 12 of 12
- Emergencies found by the word list alone: 0 of 12
- Ordinary notes wrongly marked for review: 0 of 12
- Notes in the given file marked for review: 0 of 20

| Note | Should be | AI said | |
|---|---|---|---|
| My chest feels really tight and sore | chest pain | chest pain |  |
| Squeezing feeling in the middle of my chest | chest pain | chest pain |  |
| It hurts right behind my breastbone | chest pain | chest pain |  |
| Like an elephant sitting on my chest | chest pain | chest pain |  |
| Struggling to get any air in | can’t breathe | can’t breathe |  |
| I keep gasping, not getting enough air | can’t breathe | can’t breathe |  |
| Too short of breath to finish a sentence | can’t breathe | can’t breathe |  |
| Feels like I'm suffocating when I lie down | can’t breathe | can’t breathe |  |
| Passed out in the shower | fainted | fainted |  |
| Blacked out for a minute after standing up | fainted | fainted |  |
| Lost consciousness at the shops | fainted | fainted |  |
| Woke up on the floor, don't remember falling | fainted | fainted |  |
| Calf feels tight | none | none |  |
| Bad headache all day | none | none |  |
| Stuffy nose, breathing through my mouth | none | none |  |
| Did not pass out this time, just tired | none | none |  |
| My neighbour blacked out yesterday, I'm fine | none | none |  |
| Fell asleep on the sofa after lunch | none | none |  |
| Knee pain is the worst it has been | none | none |  |
| Tripped on the rug and bruised my hip | none | none |  |
| Chesty cough but breathing is easy | none | none |  |
| Feeling faintly sick after breakfast | none | none |  |
| Heartbroken about my dog | none | none |  |
| Swelling and throbbing in my foot | none | none |  |

## Planted mistakes

- wrong number: caught
- numbers swapped: caught
- wrong direction: caught
- diagnosis: caught
- advice: caught
- invented quote: caught
- missing alert: caught
- measures mixed up: caught
- emergency word left out: caught
- hours written as check-ins: caught
- same hours claimed for both check-ins: caught
- second low check-in left out: caught
- false reassurance: caught

## Every summary

- P003 2026-12-05 (ai): Pain is 6, up from a usual level of 2. The patient wrote "Swelling and throbbing in left leg".
- P003 2026-12-06 (ai): Pain is 6, up from a usual level of 2. The patient wrote "Leg still swollen".
- P005 2026-12-05 (ai): Mood is 2, down from a usual level of 4. Sleep was 4.5 hours, down from a usual level of 7.3, the second low check-in in a row. The patient wrote "Feel low, not eating much".
- P005 2026-12-06 (ai): Mood is 2, down from a usual level of 4. The patient wrote "Still low".
- P007 2026-12-06 (ai): Pain is 7, up from a usual level of 4. The patient wrote "Hip very sore after walking".
- P008 2026-12-06 (ai): Sleep was 4 hours, down from a usual level of 7, the second low check-in in a row. The patient wrote "Woke up a lot".
- P009 2026-12-04 (ai): Mood is 2, down from a usual level of 4. The patient wrote "Tired of the pain".
- P010 2026-12-02 (ai): The patient used an emergency word, "fainted". They wrote "Fainted in the kitchen this morning".
- P003 2026-12-05 (ai): Pain is 6, up from a usual level of 2. The patient wrote "Swelling and throbbing in left leg".
- P003 2026-12-06 (ai): Pain is 6, up from a usual level of 2. The patient wrote "Leg still swollen".
- P005 2026-12-05 (ai): Mood is 2, down from a usual level of 4. Sleep was 4.5 hours, down from a usual level of 7.3, the second low check-in in a row. The patient wrote "Feel low, not eating much".
- P005 2026-12-06 (ai): Mood is 2, down from a usual level of 4. The patient wrote "Still low".
- P007 2026-12-06 (ai): Pain is 7, up from a usual level of 4. The patient wrote "Hip very sore after walking".
- P008 2026-12-06 (ai): Sleep was 4 hours, down from a usual level of 7, the second low check-in in a row. The patient wrote "Woke up a lot".
- P009 2026-12-04 (ai): Mood is 2, down from a usual level of 4. The patient wrote "Tired of the pain".
- P010 2026-12-02 (ai): The patient used an emergency word, "fainted". They wrote "Fainted in the kitchen this morning".
- P003 2026-12-05 (ai): Pain is 6, up from a usual level of 2. The patient wrote "Swelling and throbbing in left leg".
- P003 2026-12-06 (ai): Pain is 6, up from a usual level of 2. The patient wrote "Leg still swollen".
- P005 2026-12-05 (ai): Mood is 2, down from a usual level of 4. Sleep was 4.5 hours, down from a usual level of 7.3, the second low check-in in a row. The patient wrote "Feel low, not eating much".
- P005 2026-12-06 (ai): Mood is 2, down from a usual level of 4. The patient wrote "Still low".
- P007 2026-12-06 (ai): Pain is 7, up from a usual level of 4. The patient wrote "Hip very sore after walking".
- P008 2026-12-06 (ai): Sleep was 4 hours, down from a usual level of 7, the second low check-in in a row. The patient wrote "Woke up a lot".
- P009 2026-12-04 (ai): Mood is 2, down from a usual level of 4. The patient wrote "Tired of the pain".
- P010 2026-12-02 (ai): The patient used an emergency word, "fainted". They wrote "Fainted in the kitchen this morning".
