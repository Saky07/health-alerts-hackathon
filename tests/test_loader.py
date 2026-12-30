import io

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
