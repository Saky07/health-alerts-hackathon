import io
import json
from urllib.error import URLError

from health_alerts import writer
from health_alerts.checker import check
from health_alerts.loader import load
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


GOOD = "Pain is 6, up from a usual level of 2."
BAD = "Pain is 9, up from a usual level of 2."


def test_good_summary_is_used():
    s = writer.write(first_alert("P003")[1], FakeModel(GOOD))
    assert (s.text, s.source) == (GOOD, "ai")


def test_bad_summary_is_retried_with_the_reason():
    model = FakeModel(BAD, GOOD)
    s = writer.write(first_alert("P003")[1], model)
    assert s.source == "ai" and len(s.tries) == 2
    assert "9 is not one of the pain numbers" in model.prompts[1]


def test_two_bad_summaries_fall_back_to_plain_facts():
    s = writer.write(first_alert("P003")[1], FakeModel(BAD, BAD))
    assert s.source == "plain" and "usual level of 2" in s.text


def test_ollama_not_running_still_gives_an_alert():
    s = writer.write(first_alert("P010")[1], FakeModel(URLError("refused")))
    assert s.source == "plain" and "fainted" in s.text
    assert "Ollama" in s.error


def test_request_stays_on_this_computer(monkeypatch):
    sent = []

    def fake_open(request, timeout):
        sent.append(request)
        return io.BytesIO(json.dumps({"message": {"content": " Hi. "}}).encode())

    monkeypatch.setattr(writer, "urlopen", fake_open)
    assert writer.ask("facts") == "Hi."
    assert sent[0].host == "127.0.0.1:11434"
    assert json.loads(sent[0].data)["model"] == writer.MODEL


def test_every_plain_summary_passes_the_checker():
    for p in evaluate(load("data/check-ins.xlsx")):
        for r in p.alerted:
            assert check(writer.plain_summary(r), r.alerts, r.checkin.symptoms) == []
