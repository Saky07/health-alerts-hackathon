"""Checks an AI summary against the numbers before it can go in an email."""
import re

from .rules import plain

MEASURE_WORDS = {"pain": r"\bpain", "mood": r"\bmood", "sleep": r"\bsle(?:ep|pt)"}
WRONG_WAY = {
    "pain": r"\b(fell|fallen|dropp\w+|down|below|improv\w+|decreas\w+|less|better|eased|lower)\b",
    "mood": r"\b(rose|risen|up|above|improv\w+|increas\w+|higher|better|more)\b",
    "sleep": r"\b(rose|risen|up|above|improv\w+|increas\w+|higher|better|longer)\b",
}
NOT_ALLOWED = (
    r"\b(diagnos\w*|infect\w*|clots?|depress\w*|should|recommend\w*|advis\w*|medicat\w*|"
    r"medicine|treat\w*|prescri\w*|consider|likely|probably|might|may|suggests?|"
    r"indicat\w*|caus\w*|because|due to|risk|he|she|his|her)\b"
)
REASSURING = r"\b(no (?:other )?changes?|unchanged|normal|stable|fine|okay|not? (?:serious|urgent))\b"
NUMBER = r"(?<![\w.])\d+(?:\.\d+)?"
NUMBER_WORDS = r"\b(two|three|four|five|six|seven|eight|nine|ten|twice|double\w*|half)\b"
MAX_WORDS = 60


def show(value):
    """One decimal at most: 7.333 -> 7.3, 6.0 -> 6."""
    return f"{value:.1f}".removesuffix(".0")


def nth_low(alert):
    """Sleep alerts say which short night this is, for example "third low check-in in a row"."""
    words = ("second", "third", "fourth", "fifth", "sixth", "seventh")
    which = words[alert.low_in_a_row - 2] if alert.low_in_a_row <= 7 else "latest"
    return f"{which} low check-in in a row"


def single_quotes(text):
    """Speech marks inside a note become single ones, so the note can be quoted whole."""
    return re.sub('["\u201c\u201d]', "'", text)


def check(text, alerts, symptoms):
    """Returns a list of problems. An empty list means the summary passed."""
    problems = []
    clean = plain(text).replace("\u201c", '"').replace("\u201d", '"')
    by_kind = {a.kind: a for a in alerts if a.kind != "emergency"}

    if not clean.strip():
        return ["The summary is empty"]
    if len(clean.split()) > MAX_WORDS:
        problems.append(f"Longer than {MAX_WORDS} words: quote only the most important part")
    for quote in re.findall(r'"([^"]*)"', clean):
        if quote.strip(" .,") not in plain(single_quotes(symptoms)):
            problems.append(f'Quotes words the patient did not write: "{quote}"')
    for alert in alerts:
        if alert.kind == "emergency" and plain(alert.phrase) not in clean:
            problems.append(f'Leaves out the emergency word "{alert.phrase}"')

    # Patient words are checked above; the rest is checked as the AI's own claims.
    own = re.sub(r'"[^"]*"', "", clean)
    own = re.sub(r"(?<=\d) out of (?:5|10)\b|(?<=\d)/(?:5|10)\b", "", own)
    for word in re.findall(NOT_ALLOWED, own):
        problems.append(f'Uses "{word}": no causes, advice, guesses or he/she')
    for word in re.findall(REASSURING, own):
        problems.append(f'Uses "{word}": say only what got worse')
    for word in re.findall(NUMBER_WORDS, own):
        problems.append(f'Write "{word}" as a digit so it can be checked')

    seen = {kind: set() for kind in by_kind}
    stated_usual = set()
    for sentence in re.split(r"(?<=[.!?])\s+", own):
        numbers = re.findall(NUMBER, sentence)
        measures = [m for m, words in MEASURE_WORDS.items() if re.search(words, sentence)]
        for m in measures:
            if m not in by_kind:
                problems.append(f"Mentions {m}, which did not set off this alert")
            elif found := re.search(WRONG_WAY[m], sentence):
                problems.append(f'Says {m} went the wrong way: "{found.group()}"')
        if numbers and len(measures) != 1:
            problems.append("Each sentence with a number must be about exactly one measure")
            continue
        if not numbers or measures[0] not in by_kind:
            continue
        alert = by_kind[measures[0]]
        allowed = {show(v) for v in (alert.now, alert.usual, alert.change, alert.previous)
                   if v is not None}
        for n in numbers:
            if show(float(n)) not in allowed:
                problems.append(f"{n} is not one of the {alert.kind} numbers")
        seen[alert.kind].update(show(float(n)) for n in numbers)
        for n in re.findall(r"usual level of (\d+(?:\.\d+)?)", sentence):
            stated_usual.add(alert.kind)
            if show(float(n)) != show(alert.usual):
                problems.append(f"Usual {alert.kind} level is {show(alert.usual)}, not {n}")
    if "sleep" in by_kind:
        hours = show(by_kind["sleep"].now)
        if not re.search(rf"(?<![\w.]){re.escape(hours)} hours\b", own):
            problems.append(f'Must give sleep as "{hours} hours"')
        if nth_low(by_kind["sleep"]) not in own:
            problems.append(f'Must say sleep is "the {nth_low(by_kind["sleep"])}"')
    for kind, alert in by_kind.items():
        if show(alert.now) not in seen[kind]:
            problems.append(f"Leaves out the {kind} number, {show(alert.now)}")
        if kind not in stated_usual:
            problems.append(f'Must say {kind} has a "usual level of {show(alert.usual)}"')
    return problems
