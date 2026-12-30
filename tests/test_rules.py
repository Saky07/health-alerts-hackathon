import pytest

from health_alerts.loader import CheckIn, Data, Rules, load
from health_alerts.rules import evaluate


@pytest.fixture
def data():
    return load("data/check-ins.xlsx")


def fired(reports):
    return {(p.patient, r.checkin.date[-2:]): [a.kind for a in r.alerts]
            for p in reports for r in p.alerted}


def add(data, patient, day, mood=None, pain=None, sleep=None, symptoms=""):
    data.checkins.append(CheckIn(patient, day, mood, pain, sleep, symptoms))


def test_exact_alerts_for_all_ten_patients(data):
    assert fired(evaluate(data)) == {
        ("P003", "05"): ["pain"], ("P003", "06"): ["pain"],
        ("P005", "05"): ["mood", "sleep"], ("P005", "06"): ["mood"],
        ("P007", "06"): ["pain"], ("P008", "06"): ["sleep"],
        ("P009", "04"): ["mood"], ("P010", "02"): ["emergency"],
    }


def test_blank_is_left_out_of_the_usual_level(data):
    usual = next(p for p in evaluate(data) if p.patient == "P009").usual
    assert usual["mood"] == 4


def test_blank_answer_never_counts_as_zero(data):
    add(data, "P001", "2026-12-08")
    assert ("P001", "08") not in fired(evaluate(data))


def test_emergency_word_with_a_straight_apostrophe(data):
    add(data, "P001", "2026-12-08", symptoms="I CAN'T BREATHE well")
    assert fired(evaluate(data))[("P001", "08")] == ["emergency"]


def test_only_p004_is_a_slow_change(data):
    assert [p.patient for p in evaluate(data) if p.watch] == ["P004"]


@pytest.mark.parametrize("note", ["cant breathe", "CAN\u2018T BREATHE", "chest  pain", "chest-pain all day", "chest\u2011pain", "chest\u200b pain", "can\u02bct breathe",
                                  "can\uff07t breathe", "can\u2032t breathe", "can\u00b4t breathe"])
def test_emergency_words_match_with_untidy_spacing_or_apostrophes(note):
    checkin = CheckIn("X", "2026-12-01", 3, 3, 7, note)
    rules = Rules(3, 2, 2.5, ("chest pain", "can\u2019t breathe", "fainted"))
    assert evaluate(Data({"X": ""}, [checkin], rules))[0].alerted
