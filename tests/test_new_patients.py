"""The rules, tried on 30 made-up patients the tool was not built around."""
from fractions import Fraction

import openpyxl
import pytest

from health_alerts.loader import load
from health_alerts.rules import evaluate
from health_alerts.writer import facts, request_text
from make_test_data import AWKWARD

FILE = "data/new-patients.xlsx"
REPORTS = {p.patient: p for p in evaluate(load(FILE))}
SENT = {name: {r.checkin.date: {a.kind for a in r.alerts} for r in p.alerted}
        for name, p in REPORTS.items()}


@pytest.mark.parametrize("patient", AWKWARD)
def test_awkward_patient_gets_the_alerts_decided_by_hand(patient):
    expected = {f"2026-12-{day:02}": set(kinds.split()) for day, kinds in AWKWARD[patient][2].items()}
    assert SENT[patient] == expected


def test_random_patients_match_a_separate_calculation():
    """Exact fractions, and none of the tool's own code."""
    rows = {}
    for r in openpyxl.load_workbook(FILE)["Check-ins"].iter_rows(min_row=2, values_only=True):
        if r[0].startswith("R"):
            rows.setdefault(r[0], []).append(r)
    expected = {}
    for patient, rs in rows.items():
        rs.sort(key=lambda r: r[1])
        usual = []
        for column in (2, 3, 4):
            known = [Fraction(str(r[column])) for r in rs[:3] if r[column] is not None]
            usual.append(sum(known) / len(known) if known else None)
        gap = lambda r, i: None if r[i + 2] is None or usual[i] is None else usual[i] - Fraction(str(r[i + 2]))
        short = lambda r: gap(r, 2) is not None and gap(r, 2) >= Fraction("2.5")
        expected[patient] = {}
        for n, r in enumerate(rs[3:], 3):
            kinds = set()
            if gap(r, 0) is not None and gap(r, 0) >= 2:
                kinds.add("mood")
            if gap(r, 1) is not None and -gap(r, 1) >= 3:
                kinds.add("pain")
            if n > 3 and short(r) and short(rs[n - 1]):
                kinds.add("sleep")
            if kinds:
                expected[patient][r[1]] = kinds
    assert len(expected) == 14 and any(expected.values())
    assert {p: s for p, s in SENT.items() if p.startswith("R")} == expected


def test_third_short_night_is_counted_as_the_third():
    assert [r.alerts[0].low_in_a_row for r in REPORTS["S06"].alerted] == [2, 3]


def test_patients_who_cannot_be_fully_checked_are_named():
    assert "pain" in REPORTS["S11"].cannot_check
    assert "first three check-ins" in REPORTS["S10"].cannot_check
    assert REPORTS["S01"].cannot_check == ""


def test_long_or_quoted_notes_reach_the_ai_in_a_form_it_can_copy():
    note = facts(REPORTS["S12"].alerted[0])["symptoms"]
    assert '"' not in note and "'you look awful'" in note


def test_a_long_note_comes_with_its_own_reminder_to_quote_one_part():
    assert "at most 25 words" in request_text(REPORTS["S14"].alerted[0])
    assert "at most 25 words" not in request_text(REPORTS["S01"].alerted[0])
