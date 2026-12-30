import json

from health_alerts.model import ModelError
from health_alerts.second_look import EXAMPLES, example_turns, find, read

from tests import second_look_phrases as phrases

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


def test_a_note_the_ai_cannot_make_out_goes_to_a_person():
    reading = read("glorp zint", PHRASES, answers("unclear"))
    assert (reading.status, reading.like) == ("review", "")


def test_highlight_uses_whole_words():
    assert read("The drain is blocked. LOC 20 seconds", PHRASES, answers("fainted", "LOC")).words == "LOC"
    assert read("Unblocked", PHRASES, answers("fainted", "block")).words == ""


def test_highlight_still_works_in_a_language_without_spaces():
    note = "\u4eca\u5929\u80f8\u53e3\u5f88\u75db"
    assert read(note, PHRASES, answers("chest pain", "\u80f8\u53e3\u5f88\u75db")).words == "\u80f8\u53e3\u5f88\u75db"


def test_worked_examples_are_right_about_their_own_words():
    for note, answer in EXAMPLES:
        assert (answer["same_as"] in PHRASES) == bool(answer["words"])
        assert not answer["words"] or find(answer["words"], note) == answer["words"]


def test_examples_follow_the_emergency_words_in_the_file():
    turns = example_turns(("fainted", "seizure"))
    assert all(json.loads(question)["emergencies"] == ["fainted", "seizure"] for question, _ in turns)
    assert {json.loads(answer)["same_as"] for _, answer in turns} == {"fainted", "none"}


def test_examples_are_not_also_test_notes():
    seen = {n for name in dir(phrases) if name[0] != "_" and name.isupper() and isinstance(getattr(phrases, name), list)
            for n in (x if isinstance(x, str) else x[0] for x in getattr(phrases, name))}
    assert not seen & {note for note, _ in EXAMPLES}
