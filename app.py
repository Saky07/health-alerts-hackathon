"""Local web app. Run: uv run app.py, then open http://127.0.0.1:5005"""
from dataclasses import replace
from datetime import date
from math import isfinite
from pathlib import Path
from zipfile import BadZipFile

from flask import Flask, flash, redirect, render_template, request, url_for

from health_alerts import mailer, model, second_look, writer
from health_alerts.checker import show
from health_alerts.loader import CheckIn, load, number, tidy_note
from health_alerts.rules import evaluate

app = Flask(__name__)
app.secret_key = "local-demo-only"  # signs on-screen messages, protects nothing
app.jinja_env.globals.update(show=show, names=mailer.names, disclaimer=mailer.DISCLAIMER)

SAMPLE = "data/check-ins.xlsx"


@app.template_filter("day")
def day(text):
    """2026-12-05 -> Dec 5"""
    d = date.fromisoformat(text)
    return f"{d:%b} {d.day}"


def back(place):
    """Returns to the part of the page the person was using."""
    return redirect(url_for("home", _anchor=place))


# One user on one computer, so the state lives in memory. A restart clears it.
state = {"data": None, "rules": None, "file": "", "sent": {}, "readings": {}, "reviewed": {}}


def reports():
    return evaluate(state["data"], state["rules"]) if state["data"] else []


def key(result):
    """One email per check-in and set of alerts, so pressing Send twice is safe."""
    return result.checkin, tuple((a.kind, a.phrase) for a in result.alerts)


def notes(found):
    """Check-ins with symptoms that did not already set off an emergency alert."""
    return [r.checkin for p in found for r in p.results
            if r.checkin.symptoms and all(a.kind != "emergency" for a in r.alerts)]


def unread(found):
    texts = dict.fromkeys(c.symptoms for c in notes(found))
    return [t for t in texts if t not in state["readings"]]


def flags(found):
    """Check-ins the AI thinks may be an emergency in other words, as (check-in, its reading)."""
    readings = state["readings"]
    return [(c, readings[c.symptoms]) for c in notes(found)
            if c.symptoms in readings and readings[c.symptoms].status == "review"]


def waiting(review):
    return {c.patient for c, _ in review if c not in state["reviewed"]}


def most_urgent_first(found, review):
    """Emergency words, then AI flags nobody has looked at, then other alerts, then the rest.
    More alerts in one email come first, then the newest."""
    flagged = waiting(review)

    def rank(p):
        kinds = [{a.kind for a in r.alerts} for r in p.alerted]
        if any("emergency" in k for k in kinds):
            return 0
        if p.patient in flagged:
            return 1
        return 2 if kinds else 3 if p.watch or p.cannot_check else 4

    found = sorted(found, key=lambda p: max((r.checkin.date for r in p.alerted), default=""), reverse=True)
    return sorted(found, key=lambda p: (rank(p), -max((len(r.alerts) for r in p.alerted), default=0)))


def chart(report, measure):
    """Points for a small line chart. A blank answer leaves a gap in the line."""
    top = {"pain": 10, "mood": 5, "sleep": 12}[measure]
    step = 260 / max(1, len(report.results) - 1)
    y = lambda value: round(80 - 70 * min(value, top) / top, 1)
    points = [None if (v := getattr(r.checkin, measure)) is None else
              {"x": round(20 + i * step, 1), "y": y(v), "value": show(v), "day": r.checkin.date,
               "alert": any(a.kind == measure for a in r.alerts)}
              for i, r in enumerate(report.results)]
    usual = report.usual[measure]
    return {"points": points, "lines": [(a, b) for a, b in zip(points, points[1:]) if a and b],
            "usual": None if usual is None else y(usual)}


@app.get("/")
def home():
    found = reports()
    review = flags(found)
    pending = [r for p in found for r in p.alerted if key(r) not in state["sent"]]
    return render_template("index.html", reports=most_urgent_first(found, review), pending=pending, key=key,
                           review=review, waiting=waiting(review), unread=unread(found),
                           ai_ready=model.ready(), inbox_ready=mailer.ready(), **state)


def use(data, name):
    state.update(data=data, rules=data.rules, file=name, sent={}, readings={}, reviewed={})


@app.post("/load")
def load_file():
    upload = request.files.get("file")
    if not upload or not upload.filename:
        flash("Choose the Excel file first.")
        return redirect(url_for("home"))
    try:
        data = load(upload.stream)
    except BadZipFile:
        flash("Could not load that file: it is not an Excel .xlsx file.")
        return redirect(url_for("home"))
    except Exception as e:
        flash(f"Could not load that file: {e}")
        return redirect(url_for("home"))
    use(data, upload.filename)
    return redirect(url_for("home"))


@app.post("/load-sample")
def load_sample():
    use(load(Path(app.root_path) / SAMPLE), Path(SAMPLE).name)
    return redirect(url_for("home"))


@app.post("/levels")
def levels():
    try:
        new = {m: float(request.form[m]) for m in ("pain", "mood", "sleep")}
        if not all(isfinite(v) and v > 0 for v in new.values()):
            raise ValueError
    except ValueError:
        flash("Alert levels must be numbers above 0.")
    else:
        state["rules"] = replace(state["rules"], **new)
    return back("who")


@app.get("/patient/<patient>")
def patient(patient):
    report = next((p for p in reports() if p.patient == patient), None)
    if not report:
        return redirect(url_for("home"))
    return render_template("patient.html", p=report, key=key, sent=state["sent"],
                           charts={m: chart(report, m) for m in ("pain", "mood", "sleep")})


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
            tidy_note(form["symptoms"])))
    except ValueError as e:
        flash(f"Check-in not added: {e}.")
    return redirect(url_for("patient", patient=patient))


@app.post("/second-look")
def look_again():
    for text in unread(reports()):
        reading = second_look.read(text, state["rules"].phrases)
        if reading.status == "unread":
            flash(f"The AI second look stopped. {reading.error}")
            break
        state["readings"][text] = reading
    return back("look")


@app.post("/review")
def review():
    """A person decides what happens to a check-in the AI flagged."""
    found, form = reports(), request.form
    for checkin, reading in flags(found):
        if (checkin.patient, checkin.date) != (form["patient"], form["date"]) or checkin in state["reviewed"]:
            continue
        if form["decision"] == "email":
            report = next(p for p in found if p.patient == checkin.patient)
            result = next(r for r in report.results if r.checkin == checkin)
            try:
                mailer.send(mailer.build_review(report, result, reading.like))
            except OSError:
                flash("No test inbox found. Start Mailpit, then try again.")
                break
        state["reviewed"][checkin] = form["decision"]
    return back("look")


@app.post("/send")
def send():
    jobs = [(p, r) for p in reports() for r in p.alerted if key(r) not in state["sent"]]
    count = 0
    for report, result in jobs:
        summary = writer.write(result)
        try:
            mailer.send(mailer.build(report, result, summary))
        except OSError:
            flash("No test inbox found. Start Mailpit, then press Send again.")
            break
        state["sent"][key(result)] = summary
        count += 1
    flash(f"{count} alert email{'' if count == 1 else 's'} sent to the test inbox.")
    return back("send")


if __name__ == "__main__":
    app.run(port=5005)
