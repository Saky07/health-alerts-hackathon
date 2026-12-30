"""Puts the rules' reasons into words: why an alert was sent, and what data to be careful with.
Plain arithmetic and text: no AI in this file."""
from datetime import date

from .checker import show
from .rules import BASELINE, MEASURES, loose

LONG_GAP = 7  # days between check-ins that make a date worth checking
ODD_SLEEP = (1, 16)  # at or below, at or above


def day(text):
    """2026-12-05 -> Dec 5"""
    d = date.fromisoformat(text)
    return f"{d:%b} {d.day}"


def unanswered(checkin):
    return [m for m in MEASURES if getattr(checkin, m) is None]


def usual_sum(report, measure):
    """The usual level as a sum anyone can check: (4 + 4 + 4) / 3 = 4"""
    first = [getattr(r.checkin, measure) for r in report.results[:BASELINE]]
    known = [v for v in first if v is not None]
    blanks = len(first) - len(known)
    note = f" ({blanks} blank left out)" if blanks else ""
    return f"({' + '.join(map(show, known))}) \u00f7 {len(known)} = {show(report.usual[measure])}{note}"


def written(phrase, note):
    """The emergency word the way the patient wrote it."""
    words = note.split()
    for size in range(1, len(words) + 1):
        for i in range(len(words) - size + 1):
            part = " ".join(words[i:i + size])
            if loose(phrase) in loose(part):
                return part.strip(" .,!?;:")
    return phrase


def in_words(result):
    """Each reason for an alert as a few plain words."""
    found = []
    for a in result.alerts:
        if a.kind == "emergency":
            found.append(f'Wrote "{written(a.phrase, result.checkin.symptoms)}"')
        elif a.kind == "sleep":
            times = {2: "twice", 3: "three times"}.get(a.low_in_a_row, f"{a.low_in_a_row} times")
            found.append(f"Slept {show(a.now)} hours, usually {show(a.usual)}, {times} in a row")
        else:
            found.append(f"{a.kind.capitalize()} {show(a.now)}, usually {show(a.usual)}")
    return found


def evidence(report, result, rules):
    """One entry per alert: the check-in, the usual level, the gap and the rule that was met."""
    c, found = result.checkin, []
    for a in result.alerts:
        if a.kind == "emergency":
            found.append({"title": "Emergency word", "checkin": f'{day(c.date)}: the note says "{written(a.phrase, c.symptoms)}"',
                          "usual": "Not needed", "gap": "Not needed",
                          "rule": f'"{a.phrase}" in the symptoms, on any day'})
            continue
        unit = " hours" if a.kind == "sleep" else ""
        side = "above" if a.kind == "pain" else "below"
        seen = f"{day(c.date)}: {a.kind} {show(a.now)}{unit}"
        gap = f"{show(a.change)}{unit} {side} usual"
        rule = f"{a.kind.capitalize()} is {show(getattr(rules, a.kind))} or more{unit} {side} usual"
        if a.kind == "sleep":
            before = report.results[report.results.index(result) - 1].checkin
            seen = f"{day(before.date)}: sleep {show(a.previous)} hours. {seen}"
            gap = f"{show(abs(a.previous - a.usual))} hours, then {gap}"
            rule += ", two check-ins in a row"
        found.append({"title": a.kind.capitalize(), "checkin": seen, "usual": usual_sum(report, a.kind),
                      "gap": gap, "rule": rule})
    return found


def cautions(report):
    """Missing or odd data a person should know about before trusting "No alert"."""
    found = []
    if len(report.results) > BASELINE:
        for m in MEASURES:
            known = sum(getattr(r.checkin, m) is not None for r in report.results[:BASELINE])
            if 0 < known < BASELINE:
                found.append(f"Usual {m} comes from {known} answer{'s' if known > 1 else ''}, not {BASELINE}")
    previous = None
    for r in report.results:
        c = r.checkin
        if not r.in_baseline and (blank := unanswered(c)):
            found.append(f"{day(c.date)}: {', '.join(blank[:-1]) + ' and ' if len(blank) > 1 else ''}{blank[-1]} not answered")
        if c.sleep is not None and not ODD_SLEEP[0] < c.sleep < ODD_SLEEP[1]:
            found.append(f"{day(c.date)}: {show(c.sleep)} hours of sleep. Check this answer")
        if previous:
            gap = (date.fromisoformat(c.date) - date.fromisoformat(previous.date)).days
            if gap > LONG_GAP:
                found.append(f"{day(c.date)}: {gap} days after the check-in before. Check the date")
        previous = c
    return found
