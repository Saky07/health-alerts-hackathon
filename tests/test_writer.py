from types import SimpleNamespace as NS

from health_alerts import writer
from health_alerts.checker import check
from health_alerts.loader import load
from health_alerts.rules import evaluate


class FakeClaude:
    """Returns the given replies in order, through the same call the app makes."""

    def __init__(self, *replies, stop="end_turn"):
        self.replies, self.stop, self.prompts = list(replies), stop, []
        self.beta = NS(messages=NS(create=self.create))

    def create(self, **request):
        self.prompts.append(request["messages"][0]["content"])
        return NS(stop_reason=self.stop, content=[NS(type="text", text=self.replies.pop(0))])


def first_alert(patient):
    report = next(p for p in evaluate(load("data/check-ins.xlsx")) if p.patient == patient)
    return report, report.alerted[0]


GOOD = "Pain is 6, up from a usual level of 2."
BAD = "Pain is 9, up from a usual level of 2."


def test_good_summary_is_used():
    s = writer.write(first_alert("P003")[1], FakeClaude(GOOD))
    assert (s.text, s.source) == (GOOD, "ai")


def test_bad_summary_is_retried_with_the_reason():
    claude = FakeClaude(BAD, GOOD)
    s = writer.write(first_alert("P003")[1], claude)
    assert s.source == "ai" and len(s.tries) == 2
    assert "9 is not one of the pain numbers" in claude.prompts[1]


def test_two_bad_summaries_fall_back_to_plain_facts():
    s = writer.write(first_alert("P003")[1], FakeClaude(BAD, BAD))
    assert s.source == "plain" and "usual level of 2" in s.text


def test_refusal_still_gives_an_alert():
    s = writer.write(first_alert("P010")[1], FakeClaude("", stop="refusal"))
    assert s.source == "plain" and "fainted" in s.text


def test_every_plain_summary_passes_the_checker():
    for p in evaluate(load("data/check-ins.xlsx")):
        for r in p.alerted:
            assert check(writer.plain_summary(r), r.alerts, r.checkin.symptoms) == []
