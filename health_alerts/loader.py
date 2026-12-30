"""Reads the workbook: patients, check-ins and the alert rules written in it."""
import re
import string
from dataclasses import dataclass
from datetime import date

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


def brief(value):
    text = str(value)
    return repr(text if len(text) <= 30 else text[:30] + "...")


def decimal(value):
    """A plain number. Python's own float() also takes "nan", "inf", "1_0" and True."""
    if isinstance(value, bool) or not re.fullmatch(r"\s*[-+]?(\d+\.?\d*|\.\d+)\s*", str(value), re.ASCII):
        raise ValueError(f"must be a number, not {brief(value)}")
    return float(value)


def number(value, measure):
    """Blank stays None (never 0). Anything off the scale is an error, not a guess."""
    if value is None or str(value).strip() == "":
        return None
    low, high = SCALES[measure]
    try:
        result = decimal(value)
    except ValueError as e:
        raise ValueError(f"{measure} {e}")
    if not low <= result <= high:
        raise ValueError(f"{measure} must be from {low} to {high}, not {brief(value)}")
    return result


def one_line(value):
    return " ".join(str("" if value is None else value).split())


def read_date(value):
    try:
        if isinstance(value, date):  # a real date cell. Its time of day, if any, is not needed
            return f"{value:%Y-%m-%d}"
        if not re.fullmatch(r"\d{4}-\d\d-\d\d( 00:00:00)?", one_line(value), re.ASCII):
            raise ValueError
        return date.fromisoformat(one_line(value)[:10]).isoformat()
    except ValueError:
        raise ValueError(f"the date must look like 2026-12-01, not {brief(value) if value else 'blank'}")


def tidy_note(text):
    """One line, single spaces. A lone dash or dots means the patient had nothing to add."""
    text = " ".join(str(text or "").split())
    return text if text.strip(string.punctuation + " ") else ""


def read_checkin(row, patients):
    """Refuses a row it can't place, so a check-in is never lost without anyone knowing."""
    patient, day, mood, pain, sleep, symptoms = row[:6]
    patient = one_line(patient)
    if not patient:
        raise ValueError("the patient is blank")
    if patient not in patients:
        raise ValueError(f"{patient[:30]} is not in the Patients tab")
    day = read_date(day)
    return CheckIn(patient, day, number(mood, "mood"), number(pain, "pain"), number(sleep, "sleep"),
                   tidy_note(symptoms))


def read_rules(rows):
    text = {name: rule for name, rule in rows}

    def level(name):
        found = re.search(r"(-?\d+(?:\.\d+)?) or more", str(text.get(name, "")))
        if not found or float(found.group(1)) <= 0:
            raise ValueError(f"No '... or more' level for {name} above 0 in the Alerts tab")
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

    patients = {one_line(r[0]): one_line(r[1]) for r in rows("Patients")}
    checkins, seen = [], set()
    for n, r in enumerate(book["Check-ins"].iter_rows(min_row=2, values_only=True), 2):
        if all(v is None for v in r):
            continue
        try:
            checkin = read_checkin(r, patients)
            if (checkin.patient, checkin.date) in seen:
                raise ValueError(f"{checkin.patient} already has a check-in on {checkin.date}")
        except ValueError as e:
            raise ValueError(f"Check-ins tab, row {n}: {e}")
        seen.add((checkin.patient, checkin.date))
        checkins.append(checkin)
    return Data(patients, checkins, read_rules([r[:2] for r in rows("Alerts")]))
