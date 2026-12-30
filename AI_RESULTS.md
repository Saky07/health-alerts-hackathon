# AI test results

Model: qwen3.5:9b. 8 alerts, 3 runs each, 24 summaries, about 2 seconds each.

- Passed every check on the first try: 23 of 24
- Passed after at most one retry: 24 of 24
- Fell back to the plain summary: 0 of 24
- Planted mistakes caught by the checker: 13 of 13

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
  - rejected: Sleep was 4, down from a usual level of 7, the second low check-in in a row. The patient wrote "Woke up a lot". (Must give sleep as "4 hours")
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
