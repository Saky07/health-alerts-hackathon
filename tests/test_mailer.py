from health_alerts import mailer, writer
from health_alerts.loader import load
from health_alerts.rules import evaluate


def test_email_names_both_alerts_and_shows_the_disclaimer():
    report = next(p for p in evaluate(load("data/check-ins.xlsx")) if p.patient == "P005")
    msg = mailer.build(report, report.alerted[0], writer.Summary("Text", "ai"))
    assert msg["Subject"] == "[Mood + Sleep] P005, check-in 2026-12-05"
    for part in msg.iter_parts():
        assert mailer.DISCLAIMER in part.get_content().replace("\n", " ")


def test_script_in_a_summary_cannot_run_in_the_email():
    report = next(p for p in evaluate(load("data/check-ins.xlsx")) if p.patient == "P005")
    msg = mailer.build(report, report.alerted[0], writer.Summary("<script>x</script>", "ai"))
    assert "<script>" not in msg.get_body(("html",)).get_content()


def test_emails_can_only_go_to_the_inbox_on_this_computer():
    assert (mailer.HOST, mailer.PORT) == ("127.0.0.1", 1025)
