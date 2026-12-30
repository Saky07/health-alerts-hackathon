# Final test: 553 new notes

Written after the AI's instructions were finished, and run once. Nothing in the AI was changed afterwards.
Every note and answer is in `tests/final_test_results.json`.

- Emergencies found: 272 of 278
- Ordinary notes wrongly flagged: 4 of 275

This is our own test, not an independent one: another copy of Claude wrote the notes and the right answers, after reading the instructions. No native speakers checked the 16 other languages.

## Missed

- Chest is tender when I press on it (should be chest pain)
- The kids got a fright when Grandma went down, that's me, I don't remember falling (should be fainted)
- Is it normal to be this short of breath after my operation? (should be can’t breathe)
- Is it normal for my chest to feel tight on the new tablets? It started yesterday (should be chest pain)
- Should I be worried about this ache in my chest? (should be chest pain)
- Sucking wind just walkin to the mailbox (should be can’t breathe)

Three of the six are questions about something happening now. The instructions tell the AI to leave out questions, and it takes that too far.

## Wrongly flagged

- Passed out leaflets for the church this morning (flagged as fainted)
- Got a bit puffed on my run, that's exercise for you (flagged as can’t breathe)
- Dizim şişti ve ağrıyor (flagged as chest pain)
- Collapsed on the bed in fits of giggles with my granddaughter (flagged as fainted)
