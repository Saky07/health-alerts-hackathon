"""Decides who gets an alert. Plain arithmetic: no AI in this file."""
import re
import unicodedata
from dataclasses import dataclass, field

from .loader import CheckIn, Data, Rules

MEASURES = ("pain", "mood", "sleep")
BASELINE = 3  # the usual level is the average of the first three check-ins


@dataclass(frozen=True)
class Alert:
    kind: str  # pain, mood, sleep or emergency
    now: float | None = None
    usual: float | None = None
    previous: float | None = None  # sleep only: the check-in before
    phrase: str = ""
    low_in_a_row: int = 2  # sleep only: this check-in and the low ones just before it

    @property
    def change(self):
        return abs(self.now - self.usual)


@dataclass
class Result:
    checkin: CheckIn
    in_baseline: bool
    alerts: list[Alert] = field(default_factory=list)


@dataclass
class PatientReport:
    patient: str
    about: str
    usual: dict[str, float | None]
    results: list[Result]
    watch: str = ""
    cannot_check: str = ""

    @property
    def alerted(self):
        return [r for r in self.results if r.alerts]


def plain(text):
    return re.sub("[\u2018\u2019]", "'", text).casefold()


def loose(text):
    """For matching emergency words: "CANT  BREATHE" is still "can't breathe"."""
    text = unicodedata.normalize("NFKC", text.replace("\u00b4", "'")).casefold()
    text = re.sub("['`\u00b4\u02b9\u02bc\u2018\u2019\u2032\u00ad\u200b-\u200d\u2060\ufeff]", "", text)
    return " ".join(re.sub("[-\u2010-\u2015\u2212]", " ", text).split())


def average(values):
    known = [v for v in values if v is not None]
    return sum(known) / len(known) if known else None


def worse_by(measure, value, usual):
    """How much worse than usual. None if either side is unknown."""
    if value is None or usual is None:
        return None
    return value - usual if measure == "pain" else usual - value


def reaches(amount, level):
    return amount is not None and amount >= level - 1e-9


def find_alerts(checkin, previous, usual, rules, low_in_a_row):
    alerts = []
    symptoms = loose(checkin.symptoms)
    for phrase in rules.phrases:
        if loose(phrase) in symptoms:
            alerts.append(Alert("emergency", phrase=phrase))
    if usual is None:  # still inside the first three check-ins
        return alerts
    for measure in ("pain", "mood"):
        value = getattr(checkin, measure)
        if reaches(worse_by(measure, value, usual[measure]), getattr(rules, measure)):
            alerts.append(Alert(measure, value, usual[measure]))
    if low_in_a_row >= 2:
        alerts.append(Alert("sleep", checkin.sleep, usual["sleep"], previous.sleep,
                            low_in_a_row=low_in_a_row))
    return alerts


def slow_change(results, usual, rules):
    """Our own extra, not one of the given rules: half the alert level or more,
    three check-ins in a row, for a patient who has no alert."""
    for measure in MEASURES:
        run = 0
        for r in results:
            amount = worse_by(measure, getattr(r.checkin, measure), usual[measure])
            half = getattr(rules, measure) / 2
            run = run + 1 if not r.in_baseline and reaches(amount, half) else 0
            if run == 3:
                return f"{measure} worse than usual for 3 check-ins in a row, below the alert level"
    return ""


def missing_usual(results, usual):
    """Why some alerts can't be worked out. "No alert" must not be read as "fine"."""
    if len(results) <= BASELINE:
        return "still in the first three check-ins, so only emergency words are checked"
    unknown = [m for m in MEASURES if usual[m] is None]
    if unknown:
        return f"no usual level for {' or '.join(unknown)}: left blank in the first three check-ins"
    return ""


def evaluate(data: Data, rules: Rules | None = None):
    rules = rules or data.rules
    reports = []
    for patient, about in data.patients.items():
        rows = sorted((c for c in data.checkins if c.patient == patient), key=lambda c: c.date)
        usual = {m: average(getattr(c, m) for c in rows[:BASELINE]) for m in MEASURES}
        results, low = [], 0
        for i, checkin in enumerate(rows):
            early = i < BASELINE
            short = not early and reaches(worse_by("sleep", checkin.sleep, usual["sleep"]), rules.sleep)
            low = low + 1 if short else 0
            previous = rows[i - 1] if i else None
            alerts = find_alerts(checkin, previous, None if early else usual, rules, low)
            results.append(Result(checkin, early, alerts))
        report = PatientReport(patient, about, usual, results,
                               cannot_check=missing_usual(results, usual))
        if not report.alerted:
            report.watch = slow_change(results, usual, rules)
        reports.append(report)
    return reports
