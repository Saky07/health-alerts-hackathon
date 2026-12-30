"""Checks an AI summary against the check-in before it can go in an email. No AI in this file.

Every sentence must match one of a few forms, built from this alert's own numbers. Anything else is
refused, so there is no list of bad words to keep up to date."""
import re

from .rules import loose, plain

LONG_NOTE = 40  # words. A note up to this long must be quoted whole
NEGATIVE = set("no not never none nobody nothing without hardly barely cannot cant dont doesnt didnt isnt wasnt "
               "arent werent wont wouldnt couldnt shouldnt havent hasnt hadnt neither nor unable denied deny".split())
NEW_CLAUSE = {"and", "but", "then", "so", "because", "since"}
QUOTE_MARKS = "\"\u201c\u201d\u201e\u201f\u00ab\u00bb"
WHO = r"(?:the patient|they|patient)"


def show(value):
    """An answer as it was given (5.25). A long average to one decimal (7.333 -> 7.3)."""
    for places in (0, 1, 2):
        if abs(value - round(value, places)) < 1e-9:
            return f"{value:.{places}f}"
    return f"{value:.1f}".removesuffix(".0")


def nth_low(alert):
    """Sleep alerts say which short night this is, for example "third low check-in in a row"."""
    words = ("second", "third", "fourth", "fifth", "sixth", "seventh")
    which = words[alert.low_in_a_row - 2] if alert.low_in_a_row <= 7 else "latest"
    return f"{which} low check-in in a row"


def single_quotes(text):
    """Speech marks inside a note become single ones, so the note can be quoted whole."""
    return re.sub(f"[{QUOTE_MARKS}]", "'", text)


def tidy(text):
    return " ".join(re.sub("[\u201c\u201d]", '"', plain(text)).split())


def hours(value):
    return "hour" if show(value) == "1" else "hours"


def example(alert):
    """A sentence that passes, used to tell the AI what was wrong."""
    side = "up" if alert.kind == "pain" else "down"
    unit, row = (f" {hours(alert.now)}", f", the {nth_low(alert)}") if alert.kind == "sleep" else ("", "")
    return (f"{alert.kind.capitalize()} is {show(alert.now)}{unit}, {side} from a usual level of "
            f"{show(alert.usual)}{row}.")


def measure_form(alert):
    way = ("up from|above|higher than" if alert.kind == "pain" else "down from|below|lower than")
    unit, row = (f" {hours(alert.now)}", f", the {nth_low(alert)}") if alert.kind == "sleep" else ("", "")
    return (rf"{alert.kind} (?:is|was)(?: now)? {re.escape(show(alert.now))}{unit},? "
            rf"(?:{way}|compared with|compared to|against) (?:a |the |their )?usual level of "
            rf"{re.escape(show(alert.usual))}(?!\.?\d){' ?(?:hours)?' if unit else ''}{row}")


def emergency_form(phrases):
    one = '"?(?:' + "|".join(re.escape(plain(p)) for p in phrases) + ')[.,]?"?'
    return (rf"(?:{WHO} used (?:an |the )?emergency words?|emergency(?: words?)?)[,:]? "
            rf"({one}(?:(?:, and |, | and ){one})*)")


def words_of(text):
    """(word as written, word to compare) for each word, ignoring case, apostrophes and punctuation."""
    pairs = [(w, w.strip(".,!?;:'()[]\u2026\u2039\u203a\u201a" + QUOTE_MARKS)) for w in loose(text).split()]
    return [(w, bare) for w, bare in pairs if bare]


def place(quote, note):
    """Where the quote starts in the note, in whole words. None if it isn't there."""
    q, n = [b for _, b in words_of(quote)], [b for _, b in words_of(note)]
    return next((i for i in range(len(n) - len(q) + 1) if q and n[i:i + len(q)] == q), None)


def is_whole(quote, note):
    joined = lambda text: "".join(b for _, b in words_of(text))
    return joined(quote) == joined(note)


def check_quote(quote, note):
    if is_whole(quote, note):
        return []
    start, words = place(quote, note), words_of(note)
    if start is None:
        return [f'Quotes words the patient did not write: "{quote}"']
    if len(words) <= LONG_NOTE:
        return ["Quote the whole note, word for word"]
    problems = []
    if len(words_of(quote)) > LONG_NOTE:
        problems.append("The quote is too long: copy at most 25 words")
    for written, bare in reversed(words[:start]):
        if written[-1] in ".,!?;:" or bare in NEW_CLAUSE:
            break
        if bare in NEGATIVE:
            problems.append(f'Start the quote earlier: "{bare}" just before it changes the meaning')
            break
    return problems


def quotes_in(text):
    return re.findall(rf'{WHO} (?:also )?(?:wrote|reported|said)(?: that)?[,:]? "([^"]*)"', tidy(text))


def check(text, alerts, symptoms, quoted_by_code=False):
    """Returns a list of problems. An empty list means the summary passed.
    quoted_by_code: the note is copied in afterwards, so the AI must not quote it."""
    measures = {a.kind: a for a in alerts if a.kind != "emergency"}
    phrases = [a.phrase for a in alerts if a.kind == "emergency"]
    forms = {kind: measure_form(a) for kind, a in measures.items()}
    if phrases:
        forms["emergency"] = emergency_form(phrases)
    if not quoted_by_code:
        forms["quote"] = rf'{WHO} (?:also )?(?:wrote|reported|said)(?: that)?[,:]? "[^"]*"'
    if not words_of(symptoms):
        forms["none"] = rf"{WHO} (?:gave|reported|wrote) no symptoms"

    rest = tidy(text)
    found, problems = {}, []
    while rest:
        for name, form in forms.items():
            match = re.match(form + r"[.,;]?(?:\s+|$)", rest)
            if match and name not in found:
                found[name] = match.group()
                rest = rest[match.end():].removeprefix("and ")
                break
        else:
            problems.append(f'This is not one of the allowed sentences: "{rest.split(". ")[0]}"')
            break

    for kind, alert in measures.items():
        if kind not in found:
            problems.append(f"Write this sentence: {example(alert)}")
    named = found.get("emergency", "")
    for phrase in phrases:
        if plain(phrase) not in named:
            problems.append(f'Name the emergency word "{phrase}" before the quote')

    if quoted_by_code:
        return problems
    quotes = quotes_in(text)
    if words_of(symptoms) and not quotes:
        problems.append("Quote the patient's note")
    for quote in quotes:
        problems += check_quote(quote, symptoms)
    return problems
