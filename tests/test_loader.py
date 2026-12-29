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
