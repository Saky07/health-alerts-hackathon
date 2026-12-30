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


def tidy_note(text):
    """One line, single spaces. A lone dash or dots means the patient had nothing to add."""
    text = " ".join(str(text or "").split())
    return text if text.strip(string.punctuation + " ") else ""


def read_checkin(row, patients):
    """Refuses a row it can't place, so a check-in is never lost without anyone knowing."""
    patient, day, mood, pain, sleep, symptoms = row[:6]
    patient = str(patient or "").strip()
    if not patient:
        raise ValueError("the patient is blank")
    if patient not in patients:
        raise ValueError(f"{patient} is not in the Patients tab")
    try:
        day = date.fromisoformat(str(day)[:10]).isoformat()
    except ValueError:
        raise ValueError(f"the date must look like 2026-12-01, not {day or 'blank'}")
    return CheckIn(patient, day, number(mood, "mood"), number(pain, "pain"), number(sleep, "sleep"),
                   tidy_note(symptoms))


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

    patients = {str(r[0]).strip(): r[1] or "" for r in rows("Patients")}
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
