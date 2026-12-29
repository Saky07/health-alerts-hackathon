from health_alerts import mailer, writer
from health_alerts.loader import load
from health_alerts.rules import evaluate


def test_email_names_both_alerts_and_shows_the_disclaimer():
    report = next(p for p in evaluate(load("data/check-ins.xlsx")) if p.patient == "P005")
    msg = mailer.build(report, report.alerted[0], writer.Summary("Text", "ai"))
    assert msg["Subject"] == "[Mood + Sleep] P005, check-in 2026-12-05"
    for part in msg.iter_parts():
        assert mailer.DISCLAIMER in part.get_content().replace("\n", " ")
