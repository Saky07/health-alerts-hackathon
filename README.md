# Health Alerts

Hackathon prototype. Not a medical device. It gives no medical advice and uses made-up data only.

Care teams can't read every daily check-in, so they can miss when someone gets worse. This tool compares each check-in with the patient's usual level and emails a nurse when a patient gets worse. Fixed rules decide who gets an alert. AI has two jobs: it writes what changed, which code then checks, and it takes a second look for emergencies said in other words, which a person then reviews.

The AI runs on this computer, so check-ins are never sent to an online service. It is free and needs no account or key.

## Run it

You need [uv](https://docs.astral.sh/uv/), [Ollama](https://ollama.com/) and [Mailpit](https://mailpit.axllent.org/). On a Mac with Homebrew: `brew install uv ollama mailpit`

1. Run `ollama serve` in one terminal, and `ollama pull qwen3.5:9b` once (7.6 GB; tested on a Mac with 16 GB of memory).
2. Run `mailpit` in a second terminal. The test inbox is at http://127.0.0.1:8025
3. Run `uv run app.py` in a third, then open http://127.0.0.1:5005
4. Press "Show me a guided example" for a four-step tour, or "Use the sample file" to go straight in.

If Ollama is off, it still sends every alert, with a plain summary that says no AI was used.
Tests: `uv run pytest`. AI test: `uv run evaluate_ai.py` (about five minutes).

## How it works

| File | Job |
|---|---|
| `health_alerts/loader.py` | Reads the check-ins and the alert rules from the Excel file |
| `health_alerts/rules.py` | Works out usual levels and who gets an alert. No AI |
| `health_alerts/explain.py` | Shows why each alert was set off, and which data to be careful with. No AI |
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

**Writing what changed.** Every number, direction and quote is compared with the check-in. Outside the patient's own words, the AI may only use a short list of allowed words, so advice, causes and comforting remarks are rejected.

- The 8 real alerts: all 8 summaries passed on the first try. We built the prompt and the checker using these.
- 18 alerts from 30 new made-up patients: on the first run, 16 passed and 2 went out as plain summaries. We fixed the causes, so later runs on them are no longer a fresh test. The latest run is in AI_RESULTS.md.
- For a long, rambling note, the AI picks the part to quote. The full note is always in the email too.
- 21 of 21 planted mistakes were caught. The checker had missed 12 of them at first. We found those by reading live results and by attacking it on purpose. One was "Sleep was 4 check-ins in a row", where 4 was the hours of sleep.

**Second look.** The AI can only answer with an emergency from the list, or "none". It must also copy the words it relied on, and code checks that the patient wrote them. A person then decides.

- On the last set of 30 notes, written before this version was run, it found 14 of 15 emergencies and the word list alone found 0. It missed "Ankle fine. Passed clean out after my shower. Ankle still fine." It wrongly marked 1 of 15 ordinary notes: "My son passed out from laughing, he is fine".
- Across all 194 notes, including typos, slang and other languages, it found 96 of 97 and wrongly marked 4 of 97. Earlier sets helped us improve it, so trust the last set more.
- All 100 of its flags pointed to words the patient really wrote.
- After it missed 2 of 30 in an earlier set, we told it to flag a note when unsure. A person checks every flag, so an extra one costs less than a miss.
- These notes were made up with Claude Code, before running the AI on them. Real patients would turn up more misses.
Every result is in [AI_RESULTS.md](AI_RESULTS.md).

## How well the rules do

- The given file: 8 alerts for 6 of the 10 patients. Separate code gives the same answer.
- `data/new-patients.xlsx`: 30 more made-up patients. 16 are awkward cases, such as blank answers, missed days and a rise of exactly the alert level, with the right answers decided by hand first. 14 are random and checked by separate code. All 30 match.
- We also compared 20,000 random patients with separate code, and every alert matched.
- A file with a missing tab, an unknown patient, a repeated day or an impossible answer is refused, with the row to fix.
- If a patient has no usual level yet, the page says "Can't check", so "No alert" isn't read as "fine".

## Choices we made where the rules are silent

- A blank sleep answer can't be half of "two check-ins in a row".
- Both check-ins in a sleep alert come after the first three.
- "No chest pain" still sends an alert, because the rule looks for the phrase. A false alarm is safer than a miss.
- The "slow change" list and the AI second look are our own ideas, not given rules. Neither sends an email by itself.

## What doesn't work yet

- It runs when someone presses a button, not on a schedule.
- A restart clears everything: added check-ins, reviews and the history.
- There is no sign-in. "Nurse A" and the other names are made up, and anyone can pick any of them.
- "Escalated" is only a label. It doesn't contact anyone.
- An emergency in other words is emailed only after a person approves it on the page, because the given rules decide who gets an alert.
- The checker can't tell if the AI quoted the most important part of a long note.

## Made up or mocked

All patients and check-ins are made up. `make_test_data.py` made the 30 extra patients. Email goes only to a test inbox, never to a real address.

## Tools used

Qwen 3.5 9B run by Ollama, Flask, openpyxl, Mailpit, pytest and uv. The code was written with Claude Code, using planning skills from github.com/asadullah48/hackathon-skills-marketplace.
