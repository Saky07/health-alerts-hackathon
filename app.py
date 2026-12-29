"""Local web app. Run: uv run app.py, then open http://127.0.0.1:5005"""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import date

from flask import Flask, flash, redirect, render_template, request, url_for

from health_alerts import mailer, writer
from health_alerts.checker import show
from health_alerts.loader import CheckIn, load, number
from health_alerts.rules import evaluate

app = Flask(__name__)
app.secret_key = "local-demo-only"  # signs on-screen messages, protects nothing
app.jinja_env.globals.update(show=show, names=mailer.names, disclaimer=mailer.DISCLAIMER)

# One user on one computer, so the state lives in memory. A restart clears it.
state = {"data": None, "rules": None, "file": "", "sent": {}}


def reports():
    return evaluate(state["data"], state["rules"]) if state["data"] else []


def key(result):
    """One email per check-in and set of alerts, so pressing Send twice is safe."""
    return result.checkin, tuple((a.kind, a.phrase) for a in result.alerts)


@app.get("/")
def home():
    found = reports()
    pending = [r for p in found for r in p.alerted if key(r) not in state["sent"]]
    return render_template("index.html", reports=found, pending=pending, key=key, **state)


@app.post("/load")
def load_file():
    upload = request.files.get("file")
    if not upload or not upload.filename:
        flash("Choose the Excel file first.")
        return redirect(url_for("home"))
    try:
        data = load(upload.stream)
    except Exception as e:
        flash(f"Could not load that file: {e}")
        return redirect(url_for("home"))
    state.update(data=data, rules=data.rules, file=upload.filename, sent={})
    return redirect(url_for("home"))


@app.post("/levels")
def levels():
    try:
        new = {m: float(request.form[m]) for m in ("pain", "mood", "sleep")}
        if min(new.values()) <= 0:
            raise ValueError
    except ValueError:
        flash("Alert levels must be numbers above 0.")
    else:
        state["rules"] = replace(state["rules"], **new)
    return redirect(url_for("home"))


@app.get("/patient/<patient>")
def patient(patient):
    report = next((p for p in reports() if p.patient == patient), None)
    if not report:
        return redirect(url_for("home"))
    return render_template("patient.html", p=report, key=key, sent=state["sent"])


@app.post("/patient/<patient>/check-in")
def add_checkin(patient):
    form, data = request.form, state["data"]
    try:
        if not data or patient not in data.patients:
            raise ValueError("Load the file first")
        day = date.fromisoformat(form["date"]).isoformat()
        if any(c.patient == patient and c.date == day for c in data.checkins):
            raise ValueError(f"{patient} already has a check-in on {day}")
        data.checkins.append(CheckIn(
            patient, day, *(number(form[m], m) for m in ("mood", "pain", "sleep")),
            form["symptoms"].strip()))
    except ValueError as e:
        flash(f"Check-in not added: {e}.")
    return redirect(url_for("patient", patient=patient))


@app.post("/send")
def send():
    jobs = [(p, r) for p in reports() for r in p.alerted if key(r) not in state["sent"]]
    with ThreadPoolExecutor(max_workers=4) as pool:
        summaries = list(pool.map(lambda job: writer.write(job[1]), jobs))
    count = 0
    for (report, result), summary in zip(jobs, summaries):
        try:
            mailer.send(mailer.build(report, result, summary))
        except OSError:
            flash("No test inbox found. Start Mailpit, then press Send again.")
            break
        state["sent"][key(result)] = summary
        count += 1
    flash(f"{count} alert email{'' if count == 1 else 's'} sent to the test inbox.")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(port=5005)
