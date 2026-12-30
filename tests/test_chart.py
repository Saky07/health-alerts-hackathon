from health_alerts.chart import strip, week
from health_alerts.loader import CheckIn, Data, load
from health_alerts.rules import evaluate

DATA = load("data/check-ins.xlsx")
REPORTS = {p.patient: p for p in evaluate(DATA)}


def row(patient, measure):
    return next(r for r in week(REPORTS[patient], DATA.rules)["rows"] if r["measure"] == measure)


def made_up(*days):
    rows = [CheckIn("X", f"2026-12-{d:02}", 4, 1, 7, "") for d in days]
    return evaluate(Data({"X": ""}, rows, DATA.rules))[0]


def test_dots_that_set_off_an_alert_are_inside_the_red_zone():
    mood = row("P005", "mood")
    top, bottom = mood["zone"]["y"], mood["zone"]["y"] + mood["zone"]["h"]
    for p in mood["points"]:
        assert (top <= p["y"] <= bottom) == (p["value"] == "2")
    assert [p["alert"] for p in mood["points"]].count(True) == 2


def test_zone_says_in_words_when_an_email_is_sent():
    assert row("P005", "mood")["zone"]["text"] == "email at 2 or less"
    assert row("P003", "pain")["zone"]["text"] == "email at 5 or more"
    assert row("P005", "sleep")["zone"]["text"] == "email at 4.8 or less, twice"


def test_first_low_night_is_marked_but_is_not_an_alert():
    nights = {p["day"]: p for p in row("P005", "sleep")["points"]}
    assert (nights["2026-12-04"]["alert"], nights["2026-12-04"]["in_zone"]) == (False, True)
    assert nights["2026-12-05"]["alert"]


def test_no_zone_when_no_answer_could_reach_it():
    low_mood = evaluate(Data({"X": ""}, [CheckIn("X", f"2026-12-0{d}", 2, 9, 2, "") for d in range(1, 6)], DATA.rules))[0]
    assert all(r["zone"] is None for r in week(low_mood, DATA.rules)["rows"])


def test_a_missed_day_gets_its_own_empty_column():
    columns = week(made_up(1, 2, 3, 5), DATA.rules)["columns"]
    assert [(c["day"][-2:], c["kind"]) for c in columns] == [
        ("01", "usual"), ("02", "usual"), ("03", "usual"), ("04", "missed"), ("05", "checked")]


def test_long_gaps_do_not_make_hundreds_of_columns():
    assert len(week(made_up(1, 2, 3, 28), DATA.rules)["columns"]) == 4


def test_strip_shows_which_days_set_off_an_alert():
    kinds = {c["day"][-2:]: c["kind"] for c in strip(REPORTS["P005"])}
    assert kinds == {"01": "usual", "02": "usual", "03": "usual", "04": "ok", "05": "alert", "06": "alert", "07": "ok"}
    assert {c["day"][-2:]: c["kind"] for c in strip(REPORTS["P010"])}["02"] == "emergency"
    assert {c["day"][-2:]: c["kind"] for c in strip(REPORTS["P007"])}["05"] == "blank"


def test_a_patient_with_nothing_to_draw_does_not_crash():
    assert week(made_up(), DATA.rules)["columns"] == [] and strip(made_up()) == []


def test_red_zone_is_high_for_pain_and_low_for_mood_and_sleep():
    for patient, measure in (("P003", "pain"), ("P005", "mood"), ("P005", "sleep")):
        r = row(patient, measure)
        alerts = [p for p in r["points"] if p["alert"]]
        assert alerts and all(r["zone"]["y"] <= p["y"] <= r["zone"]["y"] + r["zone"]["h"] for p in alerts)
        assert (r["zone"]["y"] < r["usual"]) == (measure == "pain")
