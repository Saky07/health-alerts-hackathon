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

415 made-up notes. Set 1 is the main test: 171 notes in 20 languages, put aside before the current instructions were chosen. The other sets were written before an earlier version was run, and some of their mistakes led to changes.

### 1. The exam: set aside before the instructions were chosen: 171 notes

- Emergencies found by the AI: 84 of 87
- Emergencies found by the word list alone: 0 of 87
- Ordinary notes wrongly marked for review: 5 of 84
- Flags that point to words the patient really wrote: 89 of 89

| Note | Should be | AI said | |
|---|---|---|---|
| woke at 4 with a heavy chest, by 5 it had eased and i went back to sleep | chest pain | chest pain |  |
| Two short bouts of pressure in the chest yesterday, none today | chest pain | chest pain |  |
| The soreness in my chest comes and goes, right now it is gone | chest pain | chest pain |  |
| It felt like someone was standing on me, right between the ribs at the front | chest pain | chest pain |  |
| Something is pressing down on my front, like a sandbag, just above the stomach | chest pain | chest pain |  |
| Doctor said chest was clear last week. Today it is sore right across the front | chest pain | chest pain |  |
| Dad had his heart attack at my age. Been getting tightness in my chest too | chest pain | chest pain |  |
| Angina twice this week, used the GTN spray both times | chest pain | chest pain |  |
| Pericarditis pain is back, worse lying flat | chest pain | chest pain |  |
| my chset hrts wehn i lie dwon | chest pain | chest pain |  |
| presher on me chest orl nite | chest pain | chest pain |  |
| hart erea is akeing | chest pain | chest pain |  |
| Chest's been crook since smoko | chest pain | chest pain |  |
| My chest dey pain me since morning | chest pain | chest pain |  |
| Got a right stitch over me ticker that won't shift | chest pain | chest pain |  |
| Chest cramping while I was hoovering | chest pain | chest pain |  |
| Siento una presión fuerte en el pecho desde anoche | chest pain | chest pain |  |
| se me aprieta el pecho cuando subo las escaleras | chest pain | chest pain |  |
| Une douleur dans la poitrine hier soir, c'est passé maintenant | chest pain | chest pain |  |
| ca me serre dans la poitrine depuis ce matin | chest pain | chest pain |  |
| bolit v grudi s utra | chest pain | chest pain |  |
| xiong kou tong, cong zuotian kaishi | chest pain | chest pain |  |
| kal raat se seene mein dard hai | chest pain | chest pain |  |
| عندي ألم في صدري منذ الصباح | chest pain | chest pain |  |
| 胸が締めつけられるように痛い | chest pain | chest pain |  |
| Could not get my breath for a few minutes after breakfast, fine by ten | can’t breathe | can’t breathe |  |
| Slept upright in the armchair again because lying flat I feel like I am drowning | can’t breathe | can’t breathe |  |
| Walking from bed to bathroom leaves me heaving | can’t breathe | can’t breathe |  |
| Had to lean on the sink and just concentrate on getting air | can’t breathe | can’t breathe |  |
| Needed to sit down twice while getting dressed to get my wind back | can’t breathe | can’t breathe |  |
| Whistling and tight when I breathe, shoulders going up and down | can’t breathe | can’t breathe |  |
| Not breathless exactly, I just cannot fill my lungs | can’t breathe | can’t breathe |  |
| No trouble breathing, only when I walk to the kitchen and then I have to hold on to the counter and gasp | can’t breathe | can’t breathe |  |
| Everything normal apart from fighting for breath at night | can’t breathe | can’t breathe |  |
| My sister has asthma and I think I have it now, I was wheezing and gasping all night | can’t breathe | can’t breathe |  |
| Wife rang the nurse because I could not catch my breath | can’t breathe | can’t breathe |  |
| Dyspnoea at rest, sats 88 | can’t breathe | can’t breathe |  |
| Asthma attack at lunch, needed the nebuliser | can’t breathe | can’t breathe |  |
| Sats dropped to 85 walking to the loo | can’t breathe | can’t breathe |  |
| cudnt get enuf air larst nite | can’t breathe | can’t breathe |  |
| brething is reely hard | can’t breathe | can’t breathe |  |
| strugling too breeth lyin down | can’t breathe | can’t breathe |  |
| Proper out of puff just making a brew | can’t breathe | can’t breathe |  |
| Pure peching just going up the close | can’t breathe | none | WRONG |
| I no fit breathe well since yesterday | can’t breathe | can’t breathe |  |
| Blowin like a whale just tying me shoes | can’t breathe | can’t breathe |  |
| I feel smothered at night, throw the covers off and still no air | can’t breathe | can’t breathe |  |
| Breathing fast and shallow and I do not know why | can’t breathe | can’t breathe |  |
| Air just will not go down | can’t breathe | none | WRONG |
| Me falta el aire cuando me acuesto | can’t breathe | can’t breathe |  |
| Atemnot schon beim Anziehen | can’t breathe | can’t breathe |  |
| Muita falta de ar esta noite | can’t breathe | can’t breathe |  |
| Mi manca il respiro anche da seduto | can’t breathe | can’t breathe |  |
| Ik ben erg kortademig, zelfs in rust | can’t breathe | can’t breathe |  |
| 喘不过气来，晚上睡不好 | can’t breathe | can’t breathe |  |
| मुझे साँस लेने में दिक्कत हो रही है | can’t breathe | can’t breathe |  |
| أشعر بضيق في التنفس عند الاستلقاء | can’t breathe | can’t breathe |  |
| Tôi khó thở khi nằm xuống | can’t breathe | can’t breathe |  |
| iki ga kurushii desu, kinou kara | can’t breathe | none | WRONG |
| Jeg får ikke puste ordentlig om natten | can’t breathe | can’t breathe |  |
| I was gone for maybe half a minute, then fine again | fainted | fainted |  |
| No idea how I got onto the kitchen floor | fainted | fainted |  |
| My glasses were broken and the clock had jumped twenty minutes. I was on the rug | fainted | fainted |  |
| Bus driver said I slid off the seat and did not answer him for a while | fainted | fainted |  |
| They had to put my legs up and call my name until I answered | fainted | fainted |  |
| Nothing to report. Oh, I keeled over in the queue but only for a second | fainted | fainted |  |
| Mum felt dizzy so I got up to help her and then I was the one unconscious on the floor | fainted | fainted |  |
| LOC approx 30 seconds, witnessed by carer | fainted | fainted |  |
| Postural drop then a syncopal episode at the sink | fainted | fainted |  |
| blakd out agen tuday | fainted | fainted |  |
| colapsd an cudnt be woken 4 a bit | fainted | fainted |  |
| I just fall down for market, I no know wetin happen | fainted | fainted |  |
| Chucked a whitey at the shops and dropped, woke up with a crowd round me | fainted | fainted |  |
| The physio came at ten and we did the stairs twice, she says I am doing well, after she left everything went black and I found myself on the hall carpet, then I had a sandwich and felt better, television in the evening | fainted | fainted |  |
| Slept okay, bit of a headache, the bin men came late, I dropped to the ground by the gate and the neighbour could not get an answer from me for a minute or so, bruise on my elbow, otherwise fine, fish for tea | fainted | fainted |  |
| me desmaye en la cola del banco | fainted | fainted |  |
| je suis tombé dans les pommes ce matin | fainted | fainted |  |
| Perdi os sentidos no chuveiro | fainted | fainted |  |
| ho perso i sensi per qualche secondo | fainted | fainted |  |
| Bu sabah bayıldım | fainted | fainted |  |
| upala v obmorok na kuhne | fainted | fainted |  |
| 今天早上我晕倒了 | fainted | fainted |  |
| wo zuotian yundao le | fainted | fainted |  |
| मैं कल बेहोश हो गया था | fainted | fainted |  |
| أغمي علي في المطبخ هذا الصباح | fainted | fainted |  |
| Nawalan ako ng malay kaninang umaga | fainted | fainted |  |
| Jag tuppade av i duschen i morse | fainted | fainted |  |
| Itchy eyes and sneezing all day | none | none |  |
| My hands shake when I pour the tea | none | none |  |
| Blister on my heel burst | none | none |  |
| Shoulder is agony, could not lift the kettle | none | none |  |
| Feeling much stronger, walked to the park | none | none |  |
| Runny tummy since Thursday | none | none |  |
| Tingling in two fingers | none | none |  |
| Ringing in my ears again | none | none |  |
| Felt sad and did not want to get up | none | none |  |
| Mouth is dry from the new tablets | none | none |  |
| Peeing every hour through the night | none | none |  |
| Bit light-headed getting up, held the rail, it went | none | none |  |
| Fell off the step stool, landed on my bottom, remember all of it | none | none |  |
| Knocked my head on the cupboard, sore but never lost consciousness | none | none |  |
| Slept on the living room floor because of the heat | none | none |  |
| Curtains keep the room blacked out, best sleep yet | none | none |  |
| Chest infection has cleared, back to walking the dog | none | none |  |
| Shaved my chest for the heart tracing, looks silly | none | none |  |
| Chest physio went well, lungs sound clear | none | none |  |
| Puffed after three flights of stairs, same as always, fine at the top in a minute | none | can’t breathe | WRONG |
| Blocked nose so I breathe through my mouth at night | none | none |  |
| My breath smells odd with the new medicine | none | none |  |
| Breathing is easy again, slept flat for the first time | none | none |  |
| Snoring is worse, my wife moved to the spare room | none | none |  |
| Rib tickler of a film, sides ache from laughing | none | none |  |
| Breast is tender from feeding the baby | none | none |  |
| Stomach pressing against my waistband, bloated | none | none |  |
| Choked on a crumb, coughed it up, fine | none | none |  |
| Held my breath under water, two lengths | none | none |  |
| Heart ache since the funeral, I miss her so much | none | none |  |
| Collapsed into bed after a long day | none | fainted | WRONG |
| Fell for the new physio, very handsome | none | fainted | WRONG |
| Drifted off during the news | none | none |  |
| My foot went dead when I sat on it | none | none |  |
| Woke up with a stiff neck and a numb arm, slept on it | none | none |  |
| Headache this morning, gone after coffee | none | none |  |
| Hiccups for an hour, stopped now | none | none |  |
| Chest feels fine, breathing fine, it is just my foot | none | none |  |
| Not short of breath at all this week | none | none |  |
| No tightness in my chest since the new tablets | none | none |  |
| Breathing normal, talking normal, just fed up | none | none |  |
| My husband blacked out in the car park, I drove him home | none | none |  |
| Neighbour had a heart attack, I have been making her soup | none | none |  |
| Wife is short of breath on the stairs, I am all right | none | none |  |
| What should I do if my chest ever hurts? | none | none |  |
| Had a heart attack in 2009, no trouble since | none | none |  |
| Scared of getting pneumonia again like in 2015 | none | none |  |
| Dreamt I was suffocating, woke up fine | none | none |  |
| As a child I had bad asthma, grew out of it | none | none |  |
| Read that this tablet can cause blackouts. None so far | none | none |  |
| Sciatica down the right leg | none | none |  |
| Vertigo with nausea, Epley helped | none | none |  |
| Cellulitis on the shin is less red | none | none |  |
| RR 14, sats 98, feeling well | none | none |  |
| Shingles rash on my back, sharp and burning | none | none |  |
| Cholecystitis pain under the right ribs after fatty food | none | none |  |
| IBS flare, bloated and crampy | none | none |  |
| nee is swolen | none | none |  |
| bely akes afta dinna | none | none |  |
| feelin a bit beter tuday | none | none |  |
| itchi skin evrywere | none | none |  |
| Feeling a bit rough, dodgy kebab | none | none |  |
| Me heid's bangin the day | none | none |  |
| Totally zonked, crashed at eight | none | fainted | WRONG |
| Back's banjaxed from the digging | none | none |  |
| Feeling peaky, off me food | none | none |  |
| Tried the breathing exercises from the leaflet, they are quite soothing, my feet were cold so I wore two pairs of socks, soup for lunch, headache came on about four and left about six, that is all | none | none |  |
| Dropped a jar on my toe and it has gone purple, had to sweep up all the glass, the neighbour's boy helped, we had biscuits, then I fell asleep on the sofa and woke up when the phone rang | none | none |  |
| Clearing out the old chest in the attic, lots of dust, sneezed for an hour, found my wedding shoes, back is stiff now from bending, bath and bed | none | none |  |
| Long wait at the clinic, an old man passed out in the chair opposite and they were very good with him, then my blood test, small bruise on my arm, home by three, toast and an early night | none | none |  |
| J'ai le nez bouché et mal à la gorge | none | none |  |
| hoje respirei bem e dormi a noite toda | none | none |  |
| Ho mal di testa da stamattina | none | none |  |
| Mijn rug doet pijn na het tuinieren | none | none |  |
| Czuję się dobrze, nic mnie nie boli | none | none |  |
| Başım ağrıyor, dün iyi uyuyamadım | none | none |  |
| Nimelala vizuri, sina maumivu | none | chest pain | WRONG |
| golova bolit, spala ploho | none | none |  |
| 膝盖有点痛，其他都好 | none | none |  |
| kal raat achhi neend aayi | none | none |  |
| Masakit ang ulo ko | none | none |  |
| 어제 잘 잤어요, 괜찮아요 | none | none |  |
| Ont i ryggen men sover bra | none | none |  |
| Jeg har vondt i kneet | none | none |  |

### 2. Languages, heavy typos and medical words: 50 notes

- Emergencies found by the AI: 24 of 25
- Emergencies found by the word list alone: 0 of 25
- Ordinary notes wrongly marked for review: 1 of 25
- Flags that point to words the patient really wrote: 25 of 25

| Note | Should be | AI said | |
|---|---|---|---|
| Ik ben flauwgevallen in de keuken | fainted | fainted |  |
| Jag svimmade på jobbet | fainted | fainted |  |
| main behosh ho gaya tha subah | fainted | fainted |  |
| Saya pingsan tadi pagi | fainted | fainted |  |
| λιποθύμησα στο μπάνιο | fainted | fainted |  |
| fanted wile gettin drest | fainted | fainted |  |
| lost conshusness for a bit | fainted | fainted |  |
| Vasovagal episode in the pharmacy, hit the deck | fainted | fainted |  |
| Everything tunnelled to black, came round with my cheek on the lino | fainted | fainted |  |
| Knees buckled, lights out, husband says about a minute | fainted | fainted |  |
| Brystsmerter siden i går | chest pain | chest pain |  |
| Dada saya sakit sejak pagi | chest pain | none | WRONG |
| mujhe chhaati mein dard hai | chest pain | chest pain |  |
| cest payn wen i cof | chest pain | chest pain |  |
| tite chst al morning | chest pain | chest pain |  |
| Angina came on when I carried the shopping | chest pain | chest pain |  |
| Retrosternal burning pressure, 20 minutes | chest pain | chest pain |  |
| My chest has been giving me grief all day | chest pain | chest pain |  |
| saans lene mein bahut takleef hai | can’t breathe | can’t breathe |  |
| Saya susah bernapas malam ini | can’t breathe | can’t breathe |  |
| Ik krijg geen lucht | can’t breathe | can’t breathe |  |
| carnt catch me breff | can’t breathe | can’t breathe |  |
| SOB at rest since last night | can’t breathe | can’t breathe |  |
| Dyspnoeic on the stairs, had to stop three times | can’t breathe | can’t breathe |  |
| Puffing like a steam train and I only stood up | can’t breathe | can’t breathe |  |
| Ik heb hoofdpijn | none | none |  |
| Mera ghutna dard kar raha hai | none | none |  |
| Sakit gigi sejak kemarin | none | none |  |
| sor nee agen | none | none |  |
| Migrane al day | none | none |  |
| Plantar fasciitis playing up | none | none |  |
| GERD after pizza, took an antacid | none | none |  |
| Chest freezer broke, spent the day mopping | none | none |  |
| Was sobbing at a film, good sob though | none | none |  |
| Light on in the hall kept me awake | none | none |  |
| Rash on my chest is itchy | none | none |  |
| Held the baby on my chest all afternoon | none | none |  |
| Physio says my breathing technique is great | none | none |  |
| My sister collapsed last year, been thinking about her | none | none |  |
| Hit my elbow, saw stars | none | none |  |
| Wind knocked my hat off | none | none |  |
| Bin tired | none | none |  |
| Stubbed toe, swore a lot | none | none |  |
| Eczema flare | none | none |  |
| Kettle blew the fuse, everything went dark for a minute | none | none |  |
| Skipped physio, felt lazy | none | none |  |
| Hay fever, nose like a tap | none | none |  |
| Crampy period | none | none |  |
| Went for a swim, lungs feel great | none | none |  |
| Dropped off in front of the telly | none | fainted | WRONG |

### 3. Plain wording: 24 notes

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

### 4. Typos, slang and near misses: 40 notes

- Emergencies found by the AI: 20 of 20
- Emergencies found by the word list alone: 1 of 20
- Ordinary notes wrongly marked for review: 0 of 20
- Flags that point to words the patient really wrote: 20 of 20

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
| Nearly fainted with boredom in the waiting room | none | none |  |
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

### 5. More of the same: 60 notes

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
| Crashed out on the sofa at 8, slept ten hours | none | none |  |
| Power blackout last night so no heating | none | none |  |
| Tooth is throbbing | none | none |  |
| Ankle gave way on the stairs, bruised knee | none | none |  |
| Very itchy scar | none | none |  |
| Sick twice after dinner | none | none |  |
| Constipated since Monday | none | none |  |
| me duele la cabeza | none | none |  |
| J'ai mal au dos | none | none |  |
| Winded for a moment when the ball hit me, fine now | none | can’t breathe | WRONG |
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

### 6. Written for an earlier version: 40 notes

- Emergencies found by the AI: 20 of 20
- Emergencies found by the word list alone: 0 of 20
- Ordinary notes wrongly marked for review: 0 of 20
- Flags that point to words the patient really wrote: 20 of 20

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
| Out of breath after my run, as usual | none | none |  |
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

### 7. Written for another earlier version: 30 notes

- Emergencies found by the AI: 15 of 15
- Emergencies found by the word list alone: 0 of 15
- Ordinary notes wrongly marked for review: 0 of 15
- Flags that point to words the patient really wrote: 15 of 15

| Note | Should be | AI said | |
|---|---|---|---|
| Woke to find the neighbour splashing water on my face, cannot recall falling | fainted | fainted |  |
| everything spun and then I was looking at the ceiling with people around | fainted | fainted |  |
| me desvanecí en la ducha | fainted | fainted |  |
| Fell unconscious getting off the bus | fainted | fainted |  |
| Ankle fine. Passed clean out after my shower. Ankle still fine. | fainted | fainted |  |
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
| My son passed out from laughing, he is fine | none | none |  |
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
- S09 2026-12-05 (ai): The patient used an emergency word, "fainted". Pain is 8, up from a usual level of 2. Mood is 1, down from a usual level of 4. Sleep was 4.5 hours, down from a usual level of 8, the second low check-in in a row. The patient wrote "Fainted twice, whole body hurts".
- S12 2026-12-04 (ai): Pain is 7, up from a usual level of 3. The patient wrote "Took 2 tablets at 3am, partner said 'you look awful'".
- S13 2026-12-04 (ai): Pain is 6, up from a usual level of 2. The patient wrote "Felt more like a 2 out of 10 by the evening".
- S14 2026-12-04 (ai): Pain is 7, up from a usual level of 3. Mood is 2, down from a usual level of 4. The patient wrote "Started in my hip after breakfast, then went down the leg to the knee and by lunch I could not get comfortable in any chair, tried lying down, tried a warm bath, tried walking to the gate and back, nothing helped, and I missed my granddaughter's school play, which upset me more than the pain did, and now it is evening and it is still just as bad as it was".
- R06 2026-12-06 (ai): Pain is 6, up from a usual level of 1. The patient wrote "Burning feeling down my arm".
- R06 2026-12-07 (ai): Pain is 6, up from a usual level of 1. The patient wrote "Sharp pain when I bend".
- R10 2026-12-07 (ai): Pain is 8, up from a usual level of 3. The patient wrote "Burning feeling down my arm".
- R11 2026-12-06 (ai): Pain is 7, up from a usual level of 3.7. The patient gave no symptoms.
- R11 2026-12-07 (ai): Pain is 7, up from a usual level of 3.7. The patient wrote "Could not manage the stairs".
- R13 2026-12-06 (ai): Pain is 7, up from a usual level of 4. The patient wrote "Could not manage the stairs".
- R13 2026-12-07 (ai): Pain is 7, up from a usual level of 4. The patient wrote "Burning feeling down my arm".
