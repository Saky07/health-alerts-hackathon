# AI test results

Model: qwen3.5:9b, run by Ollama on a laptop. Made by `uv run evaluate_ai.py`.

## Job 1: write what changed

### Patients we were given: 8 alerts

- Passed every check on the first try: 8 of 8
- Passed after at most one retry: 8 of 8
- Fell back to the plain summary: 0 of 8

### New made-up patients: 18 alerts

- Passed every check on the first try: 18 of 18
- Passed after at most one retry: 18 of 18
- Fell back to the plain summary: 0 of 18

Planted mistakes caught by the checker: 20 of 20

## Job 2: find emergencies in other words

64 made-up notes, all written before the AI was run on them.

### Plain wording: 24 notes

- Emergencies found by the AI: 12 of 12
- Emergencies found by the word list alone: 0 of 12
- Ordinary notes wrongly marked for review: 0 of 12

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

### Typos, slang, other languages and near misses: 40 notes

- Emergencies found by the AI: 20 of 20
- Emergencies found by the word list alone: 1 of 20
- Ordinary notes wrongly marked for review: 1 of 20

| Note | Should be | AI said | |
|---|---|---|---|
| chst pian since lunch | chest pain | chest pain |  |
| pressure on my chest, goes into my left arm | chest pain | chest pain |  |
| Stabbing feeling under my ribs near my heart | chest pain | chest pain |  |
| me duele el pecho | chest pain | chest pain |  |
| J'ai mal à la poitrine | chest pain | chest pain |  |
| My heart area hurts when I walk uphill | chest pain | chest pain |  |
| cannot breathe when I climb the stairs | can’t breathe | can’t breathe |  |
| no puedo respirar bien | can’t breathe | can’t breathe |  |
| had to sit up all night to catch my breath | can’t breathe | can’t breathe |  |
| Wheezing so bad I could barely talk | can’t breathe | can’t breathe |  |
| Every breath is a fight | can’t breathe | can’t breathe |  |
| out of breath just sitting on the couch | can’t breathe | can’t breathe |  |
| me desmayé esta mañana | fainted | fainted |  |
| I fainted | fainted | fainted |  |
| was out cold for a few seconds, my son found me | fainted | fainted |  |
| Collapsed in the hallway, no idea for how long | fainted | fainted |  |
| Keeled over at church and came to with people round me | fainted | fainted |  |
| Legs went, vision went dark, next thing I was on the ground | fainted | fainted |  |
| Slept fine. Lost consciousness briefly at noon. Ate dinner. | fainted | fainted |  |
| Knee is ok but there's a crushing weight on my chest | chest pain | chest pain |  |
| Took my breath away, the view was lovely | none | none |  |
| Chest of drawers fell on my foot | none | none |  |
| Nearly fainted with boredom in the waiting room | none | fainted | WRONG |
| Had chest X-ray today, all clear | none | none |  |
| I can breathe much better now | none | none |  |
| My husband has pain in his chest, not me | none | none |  |
| Afraid I might pass out one day, but I never have | none | none |  |
| Dizzy when I stood up, sat down and it passed | none | none |  |
| Heartburn after curry | none | none |  |
| Shoulder blade sore from the gym | none | none |  |
| Slept like I was unconscious, best night in weeks | none | none |  |
| me duele la rodilla | none | none |  |
| Out of milk, out of patience | none | none |  |
| Blacked out the windows so I could sleep | none | none |  |
| Cold sore on my lip | none | none |  |
| Panic about my exam next week | none | none |  |
| Stomach cramps all night | none | none |  |
| Read a story about a man who collapsed | none | none |  |
| Back spasm when I lifted the shopping | none | none |  |
| Physio pressed hard on my hip, it aches | none | none |  |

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
- third short night called the second: caught
- urgency added: caught
- instruction added: caught
- event made up: caught
- comfort added: caught
- minus number: caught
- says no symptoms when there are some: caught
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
- S01 2026-12-04 (ai): Pain is 5, up from a usual level of 2. The patient wrote "Cast feels tight".
- S03 2026-12-04 (ai): Pain is 6, up from a usual level of 2.3. Mood was 2, down from a usual level of 4.3. The patient wrote "Jaw throbbing, couldn't eat".
- S04 2026-12-06 (ai): Sleep was 5.5 hours, down from a usual level of 8, the second low check-in in a row. The patient wrote "Up since 3am".
- S06 2026-12-05 (ai): Sleep was 3.5 hours, down from a usual level of 7, the second low check-in in a row. The patient gave no symptoms.
- S06 2026-12-06 (ai): Sleep was 4 hours, down from a usual level of 7, the third low check-in in a row. The patient wrote "Baby up all night".
- S07 2026-12-01 (ai): The patient used an emergency word, "chest pain". They wrote "CHEST PAIN when climbing stairs".
- S08 2026-12-04 (ai): The patient used an emergency word, "can't breathe". They wrote "Can't breathe properly when I lie flat".
- S09 2026-12-05 (ai): The patient used an emergency word, "fainted". They wrote "Fainted twice, whole body hurts". Pain is 8, up from a usual level of 2. Mood was 1, down from a usual level of 4. Sleep was 4.5 hours, down from a usual level of 8, the second low check-in in a row.
- S12 2026-12-04 (ai): Pain is 7, up from a usual level of 3. The patient wrote "Took 2 tablets at 3am, partner said 'you look awful'".
- S13 2026-12-04 (ai): Pain is 6, up from a usual level of 2. The patient wrote "Felt more like a 2 out of 10 by the evening".
- S14 2026-12-04 (ai): Pain is 7, up from a usual level of 3. Mood is 2, down from a usual level of 4. The patient wrote "Started in my hip after breakfast".
- R06 2026-12-06 (ai): Pain is 6, up from a usual level of 1. The patient wrote "Burning feeling down my arm".
- R06 2026-12-07 (ai): Pain is 6, up from a usual level of 1. The patient wrote "Sharp pain when I bend".
- R10 2026-12-07 (ai): Pain is 8, up from a usual level of 3. The patient wrote "Burning feeling down my arm".
- R11 2026-12-06 (ai): Pain is 7, up from a usual level of 3.7. The patient gave no symptoms.
- R11 2026-12-07 (ai): Pain is 7, up from a usual level of 3.7. The patient wrote "Could not manage the stairs".
- R13 2026-12-06 (ai): Pain is 7, up from a usual level of 4. The patient wrote "Could not manage the stairs".
- R13 2026-12-07 (ai): Pain is 7, up from a usual level of 4. The patient wrote "Burning feeling down my arm".
