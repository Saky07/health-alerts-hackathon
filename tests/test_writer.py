import pytest

from health_alerts import writer
from health_alerts.checker import check
from health_alerts.loader import CheckIn, load
from health_alerts.model import ModelError
from health_alerts.rules import Alert, Result, evaluate


class FakeModel:
    """Stands in for the local model: returns the given replies in order."""

    def __init__(self, *replies):
        self.replies, self.prompts = list(replies), []

    def __call__(self, prompt):
        self.prompts.append(prompt)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


def first_alert(patient):
    report = next(p for p in evaluate(load("data/check-ins.xlsx")) if p.patient == patient)
    return report, report.alerted[0]


NOTE = ' The patient wrote "Swelling and throbbing in left leg".'
GOOD = "Pain is 6, up from a usual level of 2." + NOTE
BAD = "Pain is 9, up from a usual level of 2." + NOTE


def test_good_summary_is_used():
    s = writer.write(first_alert("P003")[1], FakeModel(GOOD))
    assert (s.text, s.source) == (GOOD, "ai")


def test_bad_summary_is_retried_with_the_reason():
    model = FakeModel(BAD, GOOD)
    s = writer.write(first_alert("P003")[1], model)
    assert s.source == "ai" and len(s.tries) == 2
    assert "Pain is 6, up from a usual level of 2." in model.prompts[1]


def test_two_bad_summaries_fall_back_to_plain_facts():
    s = writer.write(first_alert("P003")[1], FakeModel(BAD, BAD))
    assert s.source == "plain" and "usual level of 2" in s.text


def test_ollama_not_running_still_gives_an_alert():
    s = writer.write(first_alert("P010")[1], FakeModel(ModelError("Could not reach Ollama. Is it running?")))
    assert s.source == "plain" and "fainted" in s.text
    assert "Ollama" in s.error


def test_every_plain_summary_passes_the_checker():
    for p in evaluate(load("data/check-ins.xlsx")):
        for r in p.alerted:
            assert check(writer.plain_summary(r), r.alerts, r.checkin.symptoms) == []


def test_a_cut_note_is_marked_as_part_of_a_longer_one():
    result = next(p for p in evaluate(load("data/new-patients.xlsx")) if p.patient == "S14").alerted[0]
    text = ("Pain is 7, up from a usual level of 3. Mood is 2, down from a usual level of 4. "
            'The patient wrote "nothing helped".')
    assert writer.write(result, FakeModel(text)).text == text + " " + writer.PART
    assert writer.PART not in writer.write(first_alert("P003")[1], FakeModel(GOOD)).text


START = "I had a slow morning and made some toast, then my neighbour came round and we talked about the garden for an hour. "
CHEST, BREATH, FAINT = (Alert("emergency", phrase=p) for p in ("chest pain", "can\u2019t breathe", "fainted"))


def written(note, *alerts):
    names = [f'"{a.phrase}"' for a in alerts]
    word = "an emergency word" if len(names) == 1 else "emergency words"
    model = FakeModel(f"The patient used {word}, {' and '.join(names)}.")
    summary = writer.write(Result(CheckIn("X", "2026-12-04", 4, 1, 7, note), False, list(alerts)), model)
    return summary, model.prompts[0]


def test_code_copies_the_emergency_sentences_from_a_long_note():
    note = START + ("I fainted at breakfast. My wife made soup and I slept in the chair until the afternoon. "
                    "Then I had chest pain on the stairs.")
    summary, prompt = written(note, CHEST, FAINT)
    assert summary.source == "ai" and "added by code" in prompt
    assert '"I fainted at breakfast. ... Then I had chest pain on the stairs."' in summary.text
    assert summary.text.endswith(writer.PART)


def test_a_denial_is_never_lost_from_a_long_note():
    told = START + ("The nurse asked me lots of things and I told her I have no fever or chest pain and no rash, only "
                    "that my knee is swollen.")
    assert "I have no fever or chest pain" in written(told, CHEST)[0].text
    asked = START + "The nurse asked if I had chest pain at any point this week. I said no. My hip is sore and stiff today."
    assert "I said no." in written(asked, CHEST)[0].text


def test_a_very_long_sentence_is_copied_whole_so_an_early_not_is_kept():
    sentence = ("I have not had any of the things that you asked me about on the phone last week when you rang after "
                "lunch while my daughter was here with the children and the dog, such as chest pain or anything like that.")
    assert sentence in written(START + sentence + " My knee is sore.", CHEST)[0].text


def test_a_note_that_is_one_long_sentence_is_not_called_part_of_a_longer_one():
    note = "and then " * 40 + "I fainted in the hall " + "and so on " * 40
    text = written(note.strip(), FAINT)[0].text
    assert note.strip() in text and writer.PART not in text


def test_dashes_do_not_count_as_words():
    result = Result(CheckIn("X", "2026-12-04", 4, 6, 7, " - ".join(["knee sore"] * 18)), False, [Alert("pain", 6, 2)])
    assert "This note is long" not in writer.request_text(result)


@pytest.mark.parametrize("extra", ['The patient gave no symptoms.', 'They wrote "I feel fine".', 'The patient wrote "toast"'])
def test_code_replaces_any_quote_the_ai_adds_to_a_long_emergency_note(extra):
    note = START + "Then I fainted in the hall. My wife caught me and made some sweet tea, and I sat in the chair all day."
    model = FakeModel(f'The patient used an emergency word, "fainted". {extra}')
    result = Result(CheckIn("X", "2026-12-04", 4, 1, 7, note), False, [FAINT])
    text = writer.write(result, model).text
    assert "toast" not in model.prompts[0]
    assert text == f'The patient used an emergency word, "fainted". They wrote "Then I fainted in the hall." {writer.PART}'
