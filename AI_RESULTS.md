# AI test results

Model: qwen3.5:9b, run by Ollama on a laptop. Made by `uv run evaluate_ai.py`.

## Job 1: write what changed

### Patients we were given: 8 alerts

- Passed every check on the first try: 8 of 8
- Passed after at most one retry: 8 of 8
- Fell back to the plain summary: 0 of 8

### New made-up patients: 18 alerts

- Passed every check on the first try: 17 of 18
- Passed after at most one retry: 18 of 18
- Fell back to the plain summary: 0 of 18

Planted mistakes caught by the checker: 14 of 14

## Job 2: find emergencies in other words

24 made-up notes, written before the AI was run on them.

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
- S09 2026-12-05 (ai): The patient used an emergency word, "fainted". Pain is 8, up from a usual level of 2. Mood was 1, down from a usual level of 4. Sleep was 4.5 hours, down from a usual level of 8, the second low check-in in a row. The patient wrote "Fainted twice, whole body hurts".
- S12 2026-12-04 (ai): Pain is 7, up from a usual level of 3. The patient wrote "Took 2 tablets at 3am, partner said 'you look awful'".
- S13 2026-12-04 (ai): Pain is 6, up from a usual level of 2. The patient wrote "Felt more like a 2 out of 10 by the evening".
- S14 2026-12-04 (ai): Pain is 7, up from a usual level of 3. Mood is 2, down from a usual level of 4. The patient wrote "Started in my hip after breakfast, then went down the leg to the knee and by lunch I could not get comfortable in any chair".
  - rejected: Pain is 7, up from a usual level of 3. Mood is 2, down from a usual level of 4. The patient wrote "Started in my hip after breakfast, then went down the leg to the knee and by lunch I could not get comfortable in any chair, tried lying down, tried a warm bath, tried walking to the gate and back, nothing helped, and I missed my granddaughter's school play, which upset me more than the pain did, and now it is evening and it is still just as bad as it was". (Longer than 60 words: quote only the most important part)
- R06 2026-12-06 (ai): Pain is 6, up from a usual level of 1. The patient wrote "Burning feeling down my arm".
- R06 2026-12-07 (ai): Pain is 6, up from a usual level of 1. The patient wrote "Sharp pain when I bend".
- R10 2026-12-07 (ai): Pain is 8, up from a usual level of 3. The patient wrote "Burning feeling down my arm".
- R11 2026-12-06 (ai): Pain is 7, up from a usual level of 3.7. The patient gave no symptoms.
- R11 2026-12-07 (ai): Pain is 7, up from a usual level of 3.7. The patient wrote "Could not manage the stairs".
- R13 2026-12-06 (ai): Pain is 7, up from a usual level of 4. The patient wrote "Could not manage the stairs".
- R13 2026-12-07 (ai): Pain is 7, up from a usual level of 4. The patient wrote "Burning feeling down my arm".
