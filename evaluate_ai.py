"""Measures both AI jobs and the checker, and writes AI_RESULTS.md.
Run: uv run evaluate_ai.py   (about 15 minutes)"""
import sys
from pathlib import Path

from health_alerts import model, second_look, writer
from health_alerts.checker import check
from health_alerts.loader import load
from health_alerts.rules import evaluate, loose
from tests.second_look_phrases import (EVIDENCE_EMERGENCY, EVIDENCE_ORDINARY, FINAL_EMERGENCY, FINAL_ORDINARY, FRESH_EMERGENCY, FRESH_ORDINARY,
                                          HARD_EMERGENCY, HARD_ORDINARY, HELD_OUT_EMERGENCY, HELD_OUT_ORDINARY,
                                          LAST_EMERGENCY, LAST_ORDINARY, MEANS_EMERGENCY, NOT_EMERGENCY)
from tests.test_checker import PLANTED


NOTE_SETS = [
    ("1. The exam: set aside first, used once at the end", HELD_OUT_EMERGENCY, HELD_OUT_ORDINARY),
    ("2. Languages, heavy typos and medical words", LAST_EMERGENCY, LAST_ORDINARY),
    ("3. Plain wording", MEANS_EMERGENCY, NOT_EMERGENCY),
    ("4. Typos, slang and near misses", HARD_EMERGENCY, HARD_ORDINARY),
    ("5. More of the same", FRESH_EMERGENCY, FRESH_ORDINARY),
    ("6. Written for an earlier version", FINAL_EMERGENCY, FINAL_ORDINARY),
    ("7. Written for another earlier version", EVIDENCE_EMERGENCY, EVIDENCE_ORDINARY),
]
PHRASES = ("chest pain", "can\u2019t breathe", "fainted")


def score_second_look(read, emergencies=MEANS_EMERGENCY, ordinary=NOT_EMERGENCY, phrases=PHRASES):
    rows = [(text, meaning, read(text, phrases)) for text, meaning in emergencies]
    rows += [(text, "none", read(text, phrases)) for text in ordinary]
    return {
        "rows": rows,
        "found": sum(m != "none" and r.status == "review" for _, m, r in rows),
        "false_flags": sum(m == "none" and r.status == "review" for _, m, r in rows),
        "by_word_list": sum(any(loose(p) in loose(t) for p in phrases) for t, _ in emergencies),
        "with_words": sum(bool(r.words) for _, _, r in rows),
        "unread": sum(r.status == "unread" for _, _, r in rows),
    }


def look_section(title, look, emergencies, ordinary):
    lines = [f"### {title}: {len(look['rows'])} notes", "",
             f"- Emergencies found by the AI: {look['found']} of {len(emergencies)}",
             f"- Emergencies found by the word list alone: {look['by_word_list']} of {len(emergencies)}",
             f"- Ordinary notes wrongly marked for review: {look['false_flags']} of {len(ordinary)}",
             f"- Flags that point to words the patient really wrote: {look['with_words']} of {look['found'] + look['false_flags']}", "",
             "| Note | Should be | AI said | |", "|---|---|---|---|"]
    for text, meaning, r in look["rows"]:
        said = r.like or "none"
        lines.append(f"| {text} | {meaning} | {said} | {'' if said == meaning else 'WRONG'} |")
    return [*lines, ""]


def section(title, results):
    total = len(results)
    first = sum(not s.tries[0]["problems"] for _, s in results)
    final = sum(s.source == "ai" for _, s in results)
    return [f"### {title}: {total} alerts", "",
            f"- Passed every check on the first try: {first} of {total}",
            f"- Passed after at most one retry: {final} of {total}",
            f"- Fell back to the plain summary: {total - final} of {total}", ""]


def main():
    given, new = load("data/check-ins.xlsx"), load("data/new-patients.xlsx")
    results = [[(r, writer.write(r)) for p in evaluate(data) for r in p.alerted]
               for data in (given, new)]
    looks = [(title, score_second_look(second_look.read, *notes), *notes) for title, *notes in NOTE_SETS]
    if any(look["unread"] for _, look, *_ in looks) or any(not s.tries for group in results for _, s in group):
        sys.exit("The model did not answer every time. Is Ollama running?")

    caught = [(name, bool(check(text, a, sym))) for name, text, a, sym in PLANTED]
    lines = [
        "# AI test results", "", f"Model: {model.MODEL}, run by Ollama on a laptop. "
        "Made by `uv run evaluate_ai.py`.", "",
        "## Job 1: write what changed", "",
        *section("Patients we were given", results[0]),
        *section("New made-up patients", results[1]),
        f"Planted mistakes caught by the checker: {sum(ok for _, ok in caught)} of {len(caught)}", "",
        "## Job 2: find emergencies in other words", "",
        "415 made-up notes. Set 1 is the fair test: 171 notes in more than 20 languages, put aside before the current "
        "instructions were chosen. The other sets were written before an earlier version was run, and some of "
        "their mistakes led to changes.", "",
        *[line for look in looks for line in look_section(*look)],
    ]
    lines += ["## Planted mistakes", "",
              *[f"- {name}: {'caught' if ok else 'MISSED'}" for name, ok in caught], "",
              "## Every summary", ""]
    for r, s in results[0] + results[1]:
        lines.append(f"- {r.checkin.patient} {r.checkin.date} ({s.source}): {s.text}")
        lines += [f"  - rejected: {t['text']} ({'; '.join(t['problems'])})"
                  for t in s.tries if t["problems"]]
    Path("AI_RESULTS.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
