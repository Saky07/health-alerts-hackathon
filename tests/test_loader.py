import io
from datetime import datetime

import openpyxl
import pytest

from health_alerts.loader import load, number


def test_loads_the_file():
    data = load("data/check-ins.xlsx")
    assert (len(data.patients), len(data.checkins)) == (10, 69)
    assert (data.rules.pain, data.rules.mood, data.rules.sleep) == (3, 2, 2.5)
    assert data.rules.phrases == ("chest pain", "can\u2019t breathe", "fainted")


def test_blank_is_none_and_off_the_scale_is_refused():
    assert number(None, "pain") is None and number("", "pain") is None
    with pytest.raises(ValueError, match="pain must be from 0 to 10"):
        number(12, "pain")


def edited(cell, value):
    book = openpyxl.load_workbook("data/check-ins.xlsx")
    book["Check-ins"][cell] = value
    out = io.BytesIO()
    book.save(out)
    out.seek(0)
    return out


@pytest.mark.parametrize("cell,value,message", [
    ("A5", "P099", "row 5: P099 is not in the Patients tab"),
    ("A5", None, "row 5: the patient is blank"),
    ("B5", None, "row 5: the date"),
    ("B5", "4/12/2026", "row 5: the date"),
    ("B5", "2026-12-03", "row 5: P001 already has a check-in on 2026-12-03"),
    ("C5", 9, "row 5: mood must be from 1 to 5"),
])
def test_a_row_that_would_be_lost_is_an_error_that_names_the_row(cell, value, message):
    with pytest.raises(ValueError, match=message):
        load(edited(cell, value))


def test_harmless_untidiness_is_accepted():
    assert load(edited("A5", " P001 ")).checkins[3].patient == "P001"
    assert load(edited("F5", 12)).checkins[3].symptoms == "12"


@pytest.mark.parametrize("typed,kept", [("Sore\nand  stiff\n", "Sore and stiff"), ("-", ""), (" ... ", ""), ("\U0001F62D", "\U0001F62D")])
def test_notes_are_tidied_the_way_people_type_them(typed, kept):
    assert load(edited("F5", typed)).checkins[3].symptoms == kept


@pytest.mark.parametrize("cell,value,message", [
    ("C5", True, "mood must be a number"), ("D5", "1_0", "pain must be a number"), ("E5", "7h", "sleep must be a number"),
    ("B5", "2026-12-201", "the date"), ("B5", "2026-12-20 to 2026-12-22", "the date"), ("B5", 46000, "the date"),
])
def test_values_that_only_look_right_are_refused(cell, value, message):
    with pytest.raises(ValueError, match=message):
        load(edited(cell, value))


def test_a_very_long_bad_value_is_cut_short_in_the_message():
    with pytest.raises(ValueError) as error:
        load(edited("C5", "x" * 6000))
    assert len(str(error.value)) < 200


def test_dates_typed_as_real_dates_still_work():
    assert load(edited("B5", datetime(2026, 12, 4))).checkins[3].date == "2026-12-04"


@pytest.mark.parametrize("about", [1990, 4.5, True, datetime(1990, 5, 1)])
def test_about_can_hold_any_kind_of_cell(about):
    book = openpyxl.load_workbook("data/check-ins.xlsx")
    book["Patients"]["B2"] = about
    out = io.BytesIO()
    book.save(out)
    out.seek(0)
    assert isinstance(load(out).patients["P001"], str)


@pytest.mark.parametrize("rule", ["Pain is 0 or more above the usual level", "Pain is -3 or more above the usual level"])
def test_a_level_in_the_file_that_makes_no_sense_is_refused(rule):
    book = openpyxl.load_workbook("data/check-ins.xlsx")
    book["Alerts"]["B2"] = rule
    out = io.BytesIO()
    book.save(out)
    out.seek(0)
    with pytest.raises(ValueError, match="level for Pain"):
        load(out)
