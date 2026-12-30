import json

from health_alerts.model import ModelError
from health_alerts.second_look import read

PHRASES = ("chest pain", "can\u2019t breathe", "fainted")


def answers(value, words=""):
    return lambda symptoms, phrases: json.dumps({"same_as": value, "words": words})


def test_emergency_in_other_words_is_marked_for_review():
    reading = read("Passed out in the shower", PHRASES, answers("fainted"))
    assert (reading.status, reading.like) == ("review", "fainted")


def test_ordinary_symptom_is_clear():
    assert read("Stiff knee", PHRASES, answers("none")).status == "clear"


def test_answer_outside_the_list_is_not_trusted():
    assert read("Stiff knee", PHRASES, answers("knee pain")).status == "unread"


def test_answer_that_is_not_json_is_not_trusted():
    assert read("Stiff knee", PHRASES, lambda *_: "all fine!").status == "unread"


def test_ai_being_off_is_never_shown_as_clear():
    def off(*_):
        raise ModelError("Could not reach Ollama. Is it running?")

    reading = read("Passed out", PHRASES, off)
    assert reading.status == "unread" and "Ollama" in reading.error


def test_the_words_the_ai_relied_on_are_kept_as_the_patient_wrote_them():
    reading = read("Knee ok. PASSED OUT at noon.", PHRASES, answers("fainted", "passed  out"))
    assert reading.words == "PASSED OUT"


def test_words_the_patient_did_not_write_are_dropped_but_the_note_is_still_reviewed():
    reading = read("Legs went and I was on the floor", PHRASES, answers("fainted", "lost consciousness"))
    assert (reading.status, reading.words) == ("review", "")
