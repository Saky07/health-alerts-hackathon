import pytest

from health_alerts.explain import cautions, evidence, in_words, unanswered
from health_alerts.loader import CheckIn, Data, Rules, load
from health_alerts.rules import evaluate

GIVEN = load("data/check-ins.xlsx")
REPORTS = {p.patient: p for p in evaluate(GIVEN)}
RULES = Rules(3, 2, 2.5, ("chest pain", "can\u2019t breathe", "fainted"))


def shown(patient, n=0):
    return evidence(REPORTS[patient], REPORTS[patient].alerted[n], GIVEN.rules)


def made_up(*rows):
    """rows: (day, mood, pain, sleep)"""
    checkins = [CheckIn("X", f"2026-12-{d:02}", m, p, s, "") for d, m, p, s in rows]
    return evaluate(Data({"X": ""}, checkins, RULES))[0]


def test_evidence_gives_the_check_in_the_sum_the_gap_and_the_rule():
    mood, sleep = shown("P005")
    assert mood["checkin"] == "Dec 5: mood 2"
    assert mood["usual"] == "(4 + 4 + 4) \u00f7 3 = 4"
    assert mood["gap"] == "2 below usual"
    assert mood["rule"] == "Mood is 2 or more below usual"


def test_sleep_evidence_shows_both_short_nights():
    sleep = shown("P005")[1]
    assert sleep["checkin"] == "Dec 4: sleep 4.5 hours. Dec 5: sleep 4.5 hours"
    assert sleep["rule"] == "Sleep is 2.5 or more hours below usual, two check-ins in a row"


def test_emergency_evidence_shows_the_word_and_needs_no_usual_level():
    (fainted,) = shown("P010")
    assert fainted["checkin"] == 'Dec 2: the note says "Fainted"'
    assert fainted["usual"] == "Not needed" and "on any day" in fainted["rule"]


def test_evidence_leaves_blanks_out_of_the_sum_and_says_so():
    (mood,) = shown("P009")
    assert "\u00f7 2" in mood["usual"] and "1 blank left out" in mood["usual"]


def test_a_usual_level_from_fewer_than_three_answers_is_pointed_out():
    assert "Usual mood comes from 2 answers, not 3" in cautions(REPORTS["P009"])


def test_blank_answers_after_the_first_three_are_pointed_out():
    assert "Dec 5: pain not answered" in cautions(REPORTS["P007"])
    assert unanswered(REPORTS["P007"].results[4].checkin) == ["pain"]


@pytest.mark.parametrize("last,message", [
    ((5, 4, 1, 0), "Dec 5: 0 hours of sleep. Check this answer"),
    ((5, 4, 1, 18), "Dec 5: 18 hours of sleep. Check this answer"),
    ((20, 4, 1, 7), "Dec 20: 16 days after the check-in before. Check the date"),
])
def test_answers_and_dates_that_look_wrong_are_pointed_out(last, message):
    assert message in cautions(made_up((1, 4, 1, 7), (2, 4, 1, 7), (3, 4, 1, 7), (4, 4, 1, 7), last))


def test_a_complete_ordinary_week_has_no_cautions():
    assert cautions(REPORTS["P001"]) == []


def test_reasons_read_like_a_sentence():
    words = lambda patient: in_words(REPORTS[patient].alerted[0])
    assert words("P005") == ["Mood 2, usually 4", "Slept 4.5 hours, usually 7.3, twice in a row"]
    assert words("P003") == ["Pain 6, usually 2"]
    assert words("P010") == ['Wrote "Fainted"']


def test_three_blank_answers_read_like_a_list():
    report = made_up((1, 4, 1, 7), (2, 4, 1, 7), (3, 4, 1, 7), (4, None, None, None))
    assert "Dec 4: pain, mood and sleep not answered" in cautions(report)
