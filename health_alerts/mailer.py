"""Builds the alert email and hands it to a test inbox on this computer only."""
import smtplib
import socket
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


def build_review(report, result, like):
    """For a check-in the AI flagged and a person approved. The alert rules did not send it."""
    guess = f'This may mean "{like}".' if like else "AI could not tell what this means."
    text = f'The patient wrote "{result.checkin.symptoms}". {guess}'
    note = "Flagged by AI and approved by a person. The alert rules did not send this."
    return build(report, result, title="PLEASE REVIEW", text=text, note=note)


def build(report, result, summary=None, title="", text="", note="", why=()):
    c = result.checkin
    title = title or names(result)
    text = text or summary.text
    fired = {a.kind for a in result.alerts}
    rows = []
    for m, label in UNITS.items():
        now, usual = getattr(c, m), report.usual[m]
        rows.append((label, "no answer" if now is None else show(now),
                     "not set yet" if result.in_baseline or usual is None else show(usual),
                     "ALERT" if m in fired else ""))
    note = note or ("Written by AI and checked against the numbers below." if summary.source == "ai"
                    else f"Plain summary, no AI. {summary.error}")

    met = "Rule met: " + "; ".join(e["rule"] for e in why) if why else ""

    msg = EmailMessage()
    msg["Subject"] = f"[{title}] {c.patient}, check-in {c.date}"
    msg["From"] = "health-alerts@example.com"
    msg["To"] = "care-team@example.com"
    table = "\n".join(f"{a}: {b} (usual {u}) {f}".rstrip() for a, b, u, f in rows)
    msg.set_content(f"{c.patient} ({report.about})\nCheck-in: {c.date}\nAlert: {title}\n\n"
                    f"What changed\n{text}\n{note}\n\n{table}\n"
                    f"Symptoms: {c.symptoms or 'none given'}\n{met}\n\n{DISCLAIMER}\n")
    cells = "".join(
        f"<tr{' style=background:#fde8e8;font-weight:bold' if f else ''}>"
        + "".join(f"<td style='padding:6px 14px;border-bottom:1px solid #ddd'>{escape(x)}</td>"
                  for x in (a, b, u, f)) + "</tr>" for a, b, u, f in rows)
    msg.add_alternative(
        f"<div style='font-family:Arial,sans-serif;max-width:600px;color:#1c2430'>"
        f"<h2 style='color:#b42318;margin-bottom:4px'>{escape(title)}</h2>"
        f"<p style='margin-top:0'><b>{escape(c.patient)}</b>, {escape(report.about)}<br>"
        f"Check-in: {c.date}</p><h3>What changed</h3>"
        f"<p style='font-size:17px'>{escape(text)}</p>"
        f"<p style='color:#667;font-size:13px'>{escape(note)}</p>"
        f"<table style='border-collapse:collapse'><tr><th align=left style='padding:6px 14px'>Answer"
        f"</th><th align=left style='padding:6px 14px'>This check-in</th>"
        f"<th align=left style='padding:6px 14px'>Usual level</th><th></th></tr>{cells}</table>"
        f"<p><b>Symptoms:</b> {escape(c.symptoms or 'none given')}</p>"
        f"<p>{escape(met)}</p><hr>"
        f"<p style='color:#667;font-size:13px'>{DISCLAIMER}</p></div>", subtype="html")
    return msg


def ready():
    """True if the test inbox is running."""
    try:
        socket.create_connection((HOST, PORT), timeout=1).close()
        return True
    except OSError:
        return False


def send(msg):
    with smtplib.SMTP(HOST, PORT, timeout=5) as server:
        server.send_message(msg)
