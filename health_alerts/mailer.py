"""Builds the alert email and hands it to a test inbox on this computer only."""
import smtplib
from email.message import EmailMessage
from html import escape

from .checker import show

HOST, PORT = "127.0.0.1", 1025  # Mailpit. Fixed on purpose: no real mail server.
DISCLAIMER = ("Hackathon prototype. Not a medical device. It gives no medical advice "
              "and uses made-up data only.")
UNITS = {"pain": "Pain (0 to 10)", "mood": "Mood (1 to 5)", "sleep": "Sleep (hours)"}


def names(result):
    return " + ".join(dict.fromkeys(
        "EMERGENCY WORD" if a.kind == "emergency" else a.kind.capitalize()
        for a in result.alerts))


def build(report, result, summary):
    c = result.checkin
    fired = {a.kind for a in result.alerts}
    rows = []
    for m, label in UNITS.items():
        now, usual = getattr(c, m), report.usual[m]
        rows.append((label, "no answer" if now is None else show(now),
                     "not set yet" if result.in_baseline or usual is None else show(usual),
                     "ALERT" if m in fired else ""))
    note = ("Written by AI and checked against the numbers below." if summary.source == "ai"
            else f"Plain summary, no AI. {summary.error}.")

    msg = EmailMessage()
    msg["Subject"] = f"[{names(result)}] {c.patient}, check-in {c.date}"
    msg["From"] = "health-alerts@example.com"
    msg["To"] = "care-team@example.com"
    table = "\n".join(f"{a}: {b} (usual {u}) {f}".rstrip() for a, b, u, f in rows)
    msg.set_content(f"{c.patient} ({report.about})\nCheck-in: {c.date}\nAlert: {names(result)}\n\n"
                    f"What changed\n{summary.text}\n{note}\n\n{table}\n"
                    f"Symptoms: {c.symptoms or 'none given'}\n\n{DISCLAIMER}\n")
    cells = "".join(
        f"<tr{' style=background:#fde8e8;font-weight:bold' if f else ''}>"
        + "".join(f"<td style='padding:6px 14px;border-bottom:1px solid #ddd'>{escape(x)}</td>"
                  for x in (a, b, u, f)) + "</tr>" for a, b, u, f in rows)
    msg.add_alternative(
        f"<div style='font-family:Arial,sans-serif;max-width:600px;color:#1c2430'>"
        f"<h2 style='color:#b42318;margin-bottom:4px'>{escape(names(result))}</h2>"
        f"<p style='margin-top:0'><b>{escape(c.patient)}</b>, {escape(report.about)}<br>"
        f"Check-in: {c.date}</p><h3>What changed</h3>"
        f"<p style='font-size:17px'>{escape(summary.text)}</p>"
        f"<p style='color:#667;font-size:13px'>{escape(note)}</p>"
        f"<table style='border-collapse:collapse'><tr><th align=left style='padding:6px 14px'>Answer"
        f"</th><th align=left style='padding:6px 14px'>This check-in</th>"
        f"<th align=left style='padding:6px 14px'>Usual level</th><th></th></tr>{cells}</table>"
        f"<p><b>Symptoms:</b> {escape(c.symptoms or 'none given')}</p><hr>"
        f"<p style='color:#667;font-size:13px'>{DISCLAIMER}</p></div>", subtype="html")
    return msg


def send(msg):
    with smtplib.SMTP(HOST, PORT, timeout=5) as server:
        server.send_message(msg)
