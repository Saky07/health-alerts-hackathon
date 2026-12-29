"""Reads the workbook: patients, check-ins and the alert rules written in it."""
import re
from dataclasses import dataclass

import openpyxl

SCALES = {"mood": (1, 5), "pain": (0, 10), "sleep": (0, 24)}


@dataclass(frozen=True)
class CheckIn:
    patient: str
    date: str  # YYYY-MM-DD, so text order is date order
    mood: float | None
    pain: float | None
    sleep: float | None
    symptoms: str


@dataclass(frozen=True)
class Rules:
    pain: float
    mood: float
    sleep: float
    phrases: tuple[str, ...]


@dataclass
class Data:
    patients: dict[str, str]
    checkins: list[CheckIn]
    rules: Rules


def number(value, measure):
    """Blank stays None (never 0). Anything off the scale is an error, not a guess."""
    if value is None or str(value).strip() == "":
        return None
    low, high = SCALES[measure]
    try:
        result = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{measure} must be a number, not {value!r}")
    if not low <= result <= high:
        raise ValueError(f"{measure} must be from {low} to {high}, not {value}")
    return result


def read_rules(rows):
    text = {name: rule for name, rule in rows}

    def level(name):
        found = re.search(r"(\d+(?:\.\d+)?) or more", text.get(name, ""))
        if not found:
            raise ValueError(f"No '... or more' level for {name} in the Alerts tab")
        return float(found.group(1))

    phrases = text.get("Emergency words", "").partition(":")[2].split(",")
    phrases = tuple(p.strip() for p in phrases if p.strip())
    if not phrases:
        raise ValueError("No emergency words in the Alerts tab")
    return Rules(level("Pain"), level("Mood"), level("Sleep"), phrases)


def load(source):
    book = openpyxl.load_workbook(source, data_only=True)
    missing = {"Patients", "Check-ins", "Alerts"} - set(book.sheetnames)
    if missing:
        raise ValueError(f"Missing tab: {', '.join(sorted(missing))}")

    def rows(tab):
        body = book[tab].iter_rows(min_row=2, values_only=True)
        return [r for r in body if r[0] is not None]

    checkins = [
        CheckIn(r[0], str(r[1])[:10], number(r[2], "mood"), number(r[3], "pain"),
                number(r[4], "sleep"), (r[5] or "").strip())
        for r in rows("Check-ins")
    ]
    patients = {r[0]: r[1] for r in rows("Patients")}
    return Data(patients, checkins, read_rules([r[:2] for r in rows("Alerts")]))
