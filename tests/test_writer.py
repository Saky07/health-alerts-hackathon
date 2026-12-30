from health_alerts import writer
from health_alerts.checker import check
from health_alerts.loader import load
from health_alerts.model import ModelError
from health_alerts.rules import evaluate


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
