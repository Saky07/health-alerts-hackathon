# Health Alerts

Hackathon prototype. Not a medical device. It gives no medical advice and uses made-up data only.

Care teams can't read every daily check-in, so they can miss when someone gets worse. This tool compares each check-in with the patient's usual level and emails a nurse when a patient gets worse. Fixed rules decide who gets an alert. AI has two jobs: it writes what changed, which code then checks, and it takes a second look for emergencies said in other words, which a person then reviews.

The AI runs on this computer, so check-ins are never sent to an online service. It is free and needs no account or key.

## Run it

You need [uv](https://docs.astral.sh/uv/), [Ollama](https://ollama.com/) and [Mailpit](https://mailpit.axllent.org/). On a Mac with Homebrew: `brew install uv ollama mailpit`

1. Run `ollama serve` in one terminal, and `ollama pull qwen3.5:9b` once (7.6 GB; tested on a Mac with 16 GB of memory).
2. Run `mailpit` in a second terminal. The test inbox is at http://127.0.0.1:8025
3. Run `uv run app.py` in a third, then open http://127.0.0.1:5005
4. Load `data/check-ins.xlsx`, press "Read symptom notes" for the AI second look, then "Write and send".

If Ollama is off, it still sends every alert, with a plain summary that says no AI was used.
Tests: `uv run pytest`. AI test: `uv run evaluate_ai.py 3`.

## How it works

| File | Job |
|---|---|
| `health_alerts/loader.py` | Reads the check-ins and the alert rules from the Excel file |
| `health_alerts/rules.py` | Works out usual levels and who gets an alert. No AI |
| `health_alerts/writer.py` | Asks the AI what changed, retries once, then uses plain facts |
| `health_alerts/checker.py` | Compares the AI's summary with the check-in. No AI |
| `health_alerts/second_look.py` | Asks the AI if a symptom note means an emergency in other words. Never sends email |
| `health_alerts/model.py` | Talks to the AI model on this computer |
| `health_alerts/mailer.py` | Sends the email to the test inbox on this computer only |

## How well the AI does

**Writing what changed.** Every number, direction and quote is compared with the check-in. Causes, advice, guesses and false reassurance are rejected.

- 24 summaries (the 8 real alerts, 3 times each): all 24 passed every check on the first try. An earlier run had 23, and the last one passed after a retry.
- 13 of 13 planted mistakes were caught. Three of them come from our first live tests, when the checker missed them. One was "Sleep was 4 check-ins in a row", where 4 was the hours of sleep.
- We improved the prompt and the checker using these same 8 alerts, so expect lower scores on new data.

**Second look.** The AI can only answer with an emergency from the list, or "none". The page shows the patient's own words, and a person decides.

- It found 12 of 12 emergencies in other words, such as "Passed out in the shower". The word list alone finds 0 of 12.
- It wrongly marked 0 of 12 ordinary notes, and 0 of 20 notes in the given file.
- These notes were made up with Claude Code, before running the AI on them. 24 is a small test, so real patients would turn up misses.

Every result is in [AI_RESULTS.md](AI_RESULTS.md).

## Choices we made where the rules are silent

- A blank sleep answer can't be half of "two check-ins in a row".
- Both check-ins in a sleep alert come after the first three.
- "No chest pain" still sends an alert, because the rule looks for the phrase. A false alarm is safer than a miss.
- The "slow change" list and the AI second look are our own ideas, not given rules. Neither sends an email.

## What doesn't work yet

- It runs when someone presses a button, not on a schedule.
- A restart clears added check-ins and the list of sent alerts.
- An emergency in other words is marked for review on the page, but nobody is emailed about it, because the given rules decide who gets an alert.
- The checker can't judge tone, or catch every wrong claim made without a number.

## Made up or mocked

All patients and check-ins are made up. Email goes only to a test inbox, never to a real address.

## Tools used

Qwen 3.5 9B run by Ollama, Flask, openpyxl, Mailpit, pytest and uv. The code was written with Claude Code, using planning skills from github.com/asadullah48/hackathon-skills-marketplace.
