# Health Alerts

Hackathon prototype. Not a medical device. It gives no medical advice and uses made-up data only.

Care teams can't read every daily check-in, so they can miss when someone gets worse. This tool compares each check-in with the patient's usual level and emails a nurse when a patient gets worse. Fixed rules decide who gets an alert. AI has two jobs: it writes what changed, which code then checks, and it takes a second look for emergencies said in other words, which a person then reviews.

The AI runs on this computer. The app sends check-ins only to Ollama here, not to an online service. It is free and needs no account or key.

## Run it

You need [uv](https://docs.astral.sh/uv/), [Ollama](https://ollama.com/) and [Mailpit](https://mailpit.axllent.org/). On a Mac with Homebrew: `brew install uv ollama mailpit`

1. Run `ollama serve` in one terminal, and `ollama pull qwen3.5:9b` once (7.6 GB; tested on a Mac with 16 GB of memory).
2. Run `mailpit` in a second terminal. The test inbox is at http://127.0.0.1:8025
3. Run `uv run app.py` in a third, then open http://127.0.0.1:5005
4. Press "Show me around" for a four-step tour, or "Use the sample file" to go straight in.

If Ollama is off, it still sends every alert, with a plain summary that says no AI was used.
Tests: `uv run pytest`. AI test: `uv run evaluate_ai.py` (about 15 minutes).

## How it works

| File | Job |
|---|---|
| `health_alerts/loader.py` | Reads the check-ins and the alert rules from the Excel file |
| `health_alerts/rules.py` | Works out usual levels and who gets an alert. No AI |
| `health_alerts/explain.py` | Shows why each alert was set off, and which data to be careful with. No AI |
| `health_alerts/chart.py` | Draws each patient's week, with a red area where a reading is bad enough to send an email. No AI |
| `health_alerts/writer.py` | Asks the AI what changed, retries once, then uses plain facts |
| `health_alerts/checker.py` | Compares the AI's summary with the check-in. No AI |
| `health_alerts/second_look.py` | Asks the AI if a symptom note means an emergency in other words. A person decides what to do |
| `health_alerts/model.py` | Talks to the AI model on this computer |
| `health_alerts/mailer.py` | Sends the email to the test inbox on this computer only |

## What a nurse can do

- See why each alert was set off: the check-in, the sum behind the usual level, the gap and the rule that was met.
- Work through the alerts, most urgent first. Filter them, then mark each one reviewed or escalated. The tool records who did it and when.
- Read the patient's own note beside the summary, which says if AI wrote it.
- See missing or odd data, such as a usual level based on two answers. A blank answer never shows as a green "No alert".
- Look back at the session history: files loaded, levels changed, emails sent and decisions made.

## How well the AI does

**Writing what changed.** Every sentence must match one of a few exact forms, built from that alert's own numbers. A note must be quoted word for word. Anything else is rejected, so advice, causes, guesses and comforting remarks can't get through.

- The 8 real alerts and 18 alerts from new made-up patients: all 26 summaries passed on the first try. On the first ever run, 16 of those 18 passed. We fixed the causes, so this is no longer a fresh test.
- 21 of 21 planted mistakes were caught, and so were all 77 false summaries written on purpose to get past an earlier checker. 56 of those 77 got through before we rebuilt it.
- The most useful mistake we found: a patient wrote "I have no chest pain" in a long note, and the summary left out the "no". Now, if a long note has an emergency word, code copies that sentence itself.

**Second look.** The AI can only answer with an emergency from the list, "unclear" or "none". It must also copy the words it relied on, and code checks that the patient wrote them. A person then decides.

- Our main test: 171 notes in 20 languages. They were labelled and put aside before we chose the current instructions and examples, and none of the examples is a test note. It found 84 of 87 emergencies. The word list alone found 0. It wrongly marked 5 of 84 ordinary notes.
- A last test of 553 new notes, written after the AI was finished: it found 272 of 278 emergencies and wrongly marked 4 of 275 ordinary notes. The misses are in [FINAL_TEST.md](FINAL_TEST.md). Half of them are questions, such as "Should I be worried about this ache in my chest?"
- In the main test it missed "Air just will not go down", and wrongly marked "Collapsed into bed after a long day".
- Clearer instructions and ten worked examples raised the main test score from 75 of 87.
- Across all 415 test notes it found 205 of 209 and wrongly marked 7 of 206. Some of those notes helped us improve it, so trust the main test more.
- This is our own test, not an independent one. Claude Code wrote the notes, the right answers, the examples and the instructions, and no native speakers checked the other languages. Real patients would turn up more misses.

Every result is in [AI_RESULTS.md](AI_RESULTS.md).

## How well the rules do

- The given file: 8 alerts for 6 of the 10 patients. Separate code gives the same answer.
- `data/new-patients.xlsx`: 30 more made-up patients. 16 are awkward cases, such as blank answers, missed days and a rise of exactly the alert level, with the right answers decided by hand first. 14 are random and checked by separate code. All 30 match.
- We also compared 20,000 random patients with separate code, and every alert matched.
- While building it, we put 1,945 test cases through the running website (the script is not included): patients, broken files, wrong answers, reviews and filters. 1,944 passed. The other is an alert level typed as "1e0", which the page refuses.
- A file with a missing tab, an unknown patient, a repeated day or an impossible answer is refused, with the row to fix.
- If a patient has no usual level yet, the page says "Can't check", so "No alert" isn't read as "fine".

## Choices we made where the rules are silent

- A blank sleep answer can't be half of "two check-ins in a row".
- Both check-ins in a sleep alert come after the first three.
- "No chest pain" still sends an alert, because the rule looks for the phrase. A false alarm is safer than a miss.
- If you change an alert level after sending, a check-in that now sets off an extra alert is emailed again.
- The "slow change" list and the AI second look are our own ideas, not given rules. Neither sends an email by itself.

## What doesn't work yet

- It runs when someone presses a button, not on a schedule.
- A restart clears everything: added check-ins, reviews and the history.
- There is no sign-in. "Nurse A" and the other names are made up, and anyone can pick any of them.
- "Escalated" is only a label. It doesn't contact anyone.
- An emergency in other words is emailed only after a person approves it on the page, because the given rules decide who gets an alert.
- In a note over 40 words, the summary quotes only part of it, and may leave out something important. The full note is always in the email.
- The second look only covers the three emergencies on the list. It doesn't flag others, such as signs of a stroke.
- If a patient is already unwell in their first three check-ins, that becomes their usual level, and the rules can miss it.

## Made up or mocked

All patients and check-ins are made up. `make_test_data.py` made the 30 extra patients. Email goes only to a test inbox, never to a real address.

## Tools used

Qwen 3.5 9B run by Ollama, Flask, openpyxl, Mailpit, pytest and uv. The code was written with Claude Code, using planning skills from github.com/asadullah48/hackathon-skills-marketplace.
