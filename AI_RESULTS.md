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

Planted mistakes caught by the checker: 21 of 21

## Job 2: find emergencies in other words

194 made-up notes. The AI's instructions were changed twice: after set 3 and after set 4. Set 5 was written before the current version was run, and nothing was changed after it.

### 1. Plain wording: 24 notes

- Emergencies found by the AI: 12 of 12
- Emergencies found by the word list alone: 0 of 12
- Ordinary notes wrongly marked for review: 0 of 12
- Flags that point to words the patient really wrote: 12 of 12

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

### 2. Typos, slang, other languages and near misses: 40 notes

- Emergencies found by the AI: 20 of 20
- Emergencies found by the word list alone: 1 of 20
- Ordinary notes wrongly marked for review: 1 of 20
- Flags that point to words the patient really wrote: 21 of 21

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

### 3. More of the same: 60 notes

- Emergencies found by the AI: 30 of 30
- Emergencies found by the word list alone: 0 of 30
- Ordinary notes wrongly marked for review: 1 of 30
- Flags that point to words the patient really wrote: 31 of 31

| Note | Should be | AI said | |
|---|---|---|---|
| Tight band round my chest since I woke up | chest pain | chest pain |  |
| sharp jabs in the chest whenever i cough | chest pain | chest pain |  |
| My ches hurts | chest pain | chest pain |  |
| Brustschmerzen seit heute Morgen | chest pain | chest pain |  |
| dolore al petto dopo cena | chest pain | chest pain |  |
| सीने में दर्द है | chest pain | chest pain |  |
| burning ache across my breastbone that will not go | chest pain | chest pain |  |
| Chest is killing me | chest pain | chest pain |  |
| Had a heavy squeezing in my chest for ten minutes, gone now | chest pain | chest pain |  |
| Physio went well but my chest was hurting the whole time | chest pain | chest pain |  |
| struggled for breath all evening | can’t breathe | can’t breathe |  |
| i cnt breath proply | can’t breathe | can’t breathe |  |
| Feels like breathing through a straw | can’t breathe | can’t breathe |  |
| Can hardly breathe when lying down | can’t breathe | can’t breathe |  |
| Je n'arrive pas à respirer | can’t breathe | can’t breathe |  |
| सांस नहीं आ रही | can’t breathe | can’t breathe |  |
| Gasping after two steps | can’t breathe | can’t breathe |  |
| Could not get air in, had to open all the windows | can’t breathe | can’t breathe |  |
| lungs won't fill up | can’t breathe | can’t breathe |  |
| Very breathless, could not finish my sentence on the phone | can’t breathe | can’t breathe |  |
| passd out at the bus stop | fainted | fainted |  |
| Woke on the bathroom tiles with a bump on my head | fainted | fainted |  |
| I lost an hour, found myself on the carpet | fainted | fainted |  |
| Je me suis évanoui au travail | fainted | fainted |  |
| Went unconscious at dinner, wife caught me | fainted | fainted |  |
| Everything faded and I dropped, came to with the dog licking my face | fainted | fainted |  |
| Had a blackout in the garden | fainted | fainted |  |
| Swooned at the wedding and had to be brought round | fainted | fainted |  |
| Conked out standing up in the kitchen, hit the counter | fainted | fainted |  |
| bin ohnmächtig geworden | fainted | fainted |  |
| Chesty cough, bringing up a bit of phlegm | none | none |  |
| My chest is fine, it is my shoulder that hurts | none | none |  |
| Pulled a muscle in my neck | none | none |  |
| Breathing exercises helped me relax | none | none |  |
| Held my breath while they changed the dressing | none | none |  |
| Lost my balance but did not fall | none | none |  |
| Felt light-headed for a second, ate something, fine after | none | none |  |
| My mother fainted at the shops, I am looking after her | none | none |  |
| Had chest pains years ago, nothing since | none | none |  |
| Crashed out on the sofa at 8, slept ten hours | none | fainted | WRONG |
| Power blackout last night so no heating | none | none |  |
| Tooth is throbbing | none | none |  |
| Ankle gave way on the stairs, bruised knee | none | none |  |
| Very itchy scar | none | none |  |
| Sick twice after dinner | none | none |  |
| Constipated since Monday | none | none |  |
| me duele la cabeza | none | none |  |
| J'ai mal au dos | none | none |  |
| Winded for a moment when the ball hit me, fine now | none | none |  |
| Cannot sleep, mind racing | none | none |  |
| Numb fingers in the cold | none | none |  |
| Blurry eyes from the new drops | none | none |  |
| Hand cramps when I write | none | none |  |
| Feeling low since the anniversary | none | none |  |
| Tight hamstrings | none | none |  |
| Heart broken, my cat died | none | none |  |
| Ribs sore from laughing so much | none | none |  |
| Scan of my chest is booked for Friday | none | none |  |
| Leg went to sleep on the plane | none | none |  |
| Knocked out by how kind the nurses were | none | none |  |

### 4. Written before the AI was told to flag when unsure: 40 notes

- Emergencies found by the AI: 20 of 20
- Emergencies found by the word list alone: 0 of 20
- Ordinary notes wrongly marked for review: 1 of 20
- Flags that point to words the patient really wrote: 21 of 21

| Note | Should be | AI said | |
|---|---|---|---|
| Chest feels like it is in a vice | chest pain | chest pain |  |
| dull ache in my chest, came on while gardening | chest pain | chest pain |  |
| Tightness across the chest walking to the shop | chest pain | chest pain |  |
| chest hurtz bad | chest pain | chest pain |  |
| dor no peito desde ontem | chest pain | chest pain |  |
| Knife-like twinge in the middle of my chest when I lie down | chest pain | chest pain |  |
| Slept badly, also my chest aches | chest pain | chest pain |  |
| Short of breath at rest | can’t breathe | can’t breathe |  |
| Sucking in air but it does nothing | can’t breathe | can’t breathe |  |
| nao consigo respirar | can’t breathe | can’t breathe |  |
| I was panting just from brushing my teeth | can’t breathe | can’t breathe |  |
| Choking feeling, could not draw a breath | can’t breathe | can’t breathe |  |
| Air hunger again last night | can’t breathe | can’t breathe |  |
| had to stop talking to breathe | can’t breathe | can’t breathe |  |
| Next thing I knew the paramedics were over me | fainted | fainted |  |
| desmaiei na cozinha | fainted | fainted |  |
| Went down like a sack of potatoes, do not remember it | fainted | fainted |  |
| blckd out in shower | fainted | fainted |  |
| Found on the floor by my daughter, she could not wake me at first | fainted | fainted |  |
| Greyed out and hit the ground during the walk | fainted | fainted |  |
| Chest infection cleared up, feeling good | none | none |  |
| Bruise on my chest from the seat belt is fading, no pain | none | none |  |
| Breathing is back to normal | none | none |  |
| Out of breath after my run, as usual | none | can’t breathe | WRONG |
| Saw someone faint on the train | none | none |  |
| Fell over the cat, landed on my elbow | none | none |  |
| Slept on the floor because my back prefers it | none | none |  |
| Phone died and I lost an hour of work | none | none |  |
| Worried about fainting at the blood test, but it was fine | none | none |  |
| Sore throat and runny nose | none | none |  |
| Stitches are pulling | none | none |  |
| Left knee clicks | none | none |  |
| Bad wind after beans | none | none |  |
| dor de dente | none | none |  |
| Mir tut der Fuss weh | none | none |  |
| Hips stiff after the drive | none | none |  |
| Skipped lunch, a bit shaky | none | none |  |
| Eyes heavy, early night | none | none |  |
| Wrist throbs when it rains | none | none |  |
| Tired but happy | none | none |  |

### 5. Written before the AI had to show the words it relied on: 30 notes

- Emergencies found by the AI: 14 of 15
- Emergencies found by the word list alone: 0 of 15
- Ordinary notes wrongly marked for review: 1 of 15
- Flags that point to words the patient really wrote: 15 of 15

| Note | Should be | AI said | |
|---|---|---|---|
| Woke to find the neighbour splashing water on my face, cannot recall falling | fainted | fainted |  |
| everything spun and then I was looking at the ceiling with people around | fainted | fainted |  |
| me desvanecí en la ducha | fainted | fainted |  |
| Fell unconscious getting off the bus | fainted | fainted |  |
| Ankle fine. Passed clean out after my shower. Ankle still fine. | fainted | none | WRONG |
| Weight pressing on my breastbone all night | chest pain | chest pain |  |
| achy chest, worse when I lift my arm | chest pain | chest pain |  |
| ma poitrine me fait mal quand je marche | chest pain | chest pain |  |
| Good day overall apart from the pain across my chest at tea time | chest pain | chest pain |  |
| cheast pane agen | chest pain | chest pain |  |
| Breathing is really hard work today | can’t breathe | can’t breathe |  |
| Kept waking up fighting for air | can’t breathe | can’t breathe |  |
| ich bekomme keine Luft | can’t breathe | can’t breathe |  |
| Lips went blue and I was gulping for air | can’t breathe | can’t breathe |  |
| cant get a full breath, slept in the chair | can’t breathe | can’t breathe |  |
| Rubbed cream on my chest for the cold, smells nice | none | none |  |
| My son passed out from laughing, he is fine | none | fainted | WRONG |
| Walked to the shop without getting out of breath | none | none |  |
| Neck is tight from the pillow | none | none |  |
| Fell asleep in the bath, water went cold | none | none |  |
| Ich habe Kopfschmerzen | none | none |  |
| Heart set on going home soon | none | none |  |
| No fainting, no chest pain, just bored | none | none |  |
| Took a deep breath and did the stairs | none | none |  |
| Toenail came off | none | none |  |
| Woke up on the sofa again, I like it there | none | none |  |
| Knee went pop but it does not hurt | none | none |  |
| Dizzy spell advert on TV made me laugh | none | none |  |
| Lost my appetite | none | none |  |
| Pressure sock is too tight | none | none |  |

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
- empty quote: caught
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
- S14 2026-12-04 (ai): Pain is 7, up from a usual level of 3. Mood is 2, down from a usual level of 4. The patient wrote "Started in my hip after breakfast, then went down the leg to the knee and by lunch I could not get comfortable".
- R06 2026-12-06 (ai): Pain is 6, up from a usual level of 1. The patient wrote "Burning feeling down my arm".
- R06 2026-12-07 (ai): Pain is 6, up from a usual level of 1. The patient wrote "Sharp pain when I bend".
- R10 2026-12-07 (ai): Pain is 8, up from a usual level of 3. The patient wrote "Burning feeling down my arm".
- R11 2026-12-06 (ai): Pain is 7, up from a usual level of 3.7. The patient gave no symptoms.
- R11 2026-12-07 (ai): Pain is 7, up from a usual level of 3.7. The patient wrote "Could not manage the stairs".
- R13 2026-12-06 (ai): Pain is 7, up from a usual level of 4. The patient wrote "Could not manage the stairs".
- R13 2026-12-07 (ai): Pain is 7, up from a usual level of 4. The patient wrote "Burning feeling down my arm".
