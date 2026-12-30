"""Local web app. Run: uv run app.py, then open http://127.0.0.1:5005"""
from dataclasses import replace
from datetime import date, datetime
from math import isfinite
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, urlsplit
from zipfile import BadZipFile

from flask import Flask, flash, redirect, render_template, request, url_for

from health_alerts import mailer, model, second_look, writer
from health_alerts.checker import show
from health_alerts.explain import cautions, evidence, unanswered
from health_alerts.explain import day as day_name
from health_alerts.loader import CheckIn, load, number, read_date, tidy_note
from health_alerts.rules import evaluate

app = Flask(__name__)
app.secret_key = "local-demo-only"  # signs on-screen messages, protects nothing
app.jinja_env.globals.update(show=show, names=mailer.names, disclaimer=mailer.DISCLAIMER,
                             cautions=cautions, evidence=evidence, unanswered=unanswered)

SAMPLE = "data/check-ins.xlsx"
PEOPLE = ("Nurse A", "Nurse B", "Doctor A")  # made up: this prototype has no sign-in
STATUSES = ("new", "escalated", "reviewed")  # also the order in the queue
URGENCY = {"emergency": "Emergency word", "several": "Two or more signs", "one": "One sign"}
FILTERS = ("urgency", "patient", "date", "status")
GUIDE = [
    ("A normal check-in", "P001 stays close to the dashed line, their usual level. No rule is met, so nobody is emailed.",
     "/patient/P001"),
    ("A rule-based alert", "On Dec 5, P005's mood and sleep are both well below usual. The table shows the sum, the gap "
     "and the rule that was met. AI had no say in this.", "/patient/P005"),
    ("An AI flag", "We added a note for P002: \"Passed out in the shower\". The word list misses it. Press the "
     "Read button and AI will flag it.", "/second-look"),
    ("A human decision", "AI only suggests. Choose who you are, then email the care team or mark P002's note as not an "
     "emergency. Your choice is recorded under History.", "/second-look"),
]


app.template_filter("day")(day_name)


@app.template_filter("pairs")
def pairs(values, dates=False):
    """(value, label) for a list of choices"""
    return [(v, day_name(v) if dates else v) for v in values]


def back(place):
    """Returns to the tab the person was using, with their filters still on."""
    query = parse_qs(urlsplit(request.referrer or "").query)
    kept = {name: query[name][0] for name in FILTERS if name in query}
    return redirect(url_for(place, **kept))


# One user on one computer, so the state lives in memory. A restart clears it.
state = {"data": None, "rules": None, "file": "", "sent": {}, "readings": {}, "reviewed": {},
         "status": {}, "log": [], "guide": 0, "who": PEOPLE[0]}


def record(text, who=""):
    state["log"].append({"time": f"{datetime.now():%H:%M}", "who": who, "text": text})


def decision(name):
    """What someone chose, who they are and when. Remembers the person for next time."""
    who = request.form.get("who", state["who"])
    if who not in PEOPLE:
        return None
    state["who"] = who
    return {"choice": name, "who": who, "when": f"{datetime.now():%H:%M}"}


AI_LOCK = Lock()  # a second window waits, so nothing is read or sent twice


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


def queue(found):
    """Every rule-based alert, the ones that still need attention and the most urgent first."""
    items = []
    for p in found:
        for r in p.alerted:
            kinds = {a.kind for a in r.alerts}
            urgency = "emergency" if "emergency" in kinds else "several" if len(kinds) > 1 else "one"
            done = state["status"].get(key(r), {"choice": "new"})
            items.append({"p": p, "r": r, "urgency": urgency, "patient": p.patient, "date": r.checkin.date,
                          "status": done["choice"], "done": done, "summary": state["sent"].get(key(r))})
    items.sort(key=lambda i: i["date"], reverse=True)
    return sorted(items, key=lambda i: (STATUSES.index(i["status"]), list(URGENCY).index(i["urgency"])))


def filtered(items):
    """Only filters on values that exist, so an odd link never hides an alert."""
    known = {"urgency": URGENCY, "status": STATUSES, "patient": {i["patient"] for i in items},
             "date": {i["date"] for i in items}}
    chosen = {f: request.args[f] for f in FILTERS if request.args.get(f) in known[f]}
    return [i for i in items if all(i[f] == v for f, v in chosen.items())], chosen


@app.context_processor
def guide_bar():
    step = state["guide"]
    return {"tour": {"step": step, "steps": len(GUIDE), "title": GUIDE[step - 1][0], "text": GUIDE[step - 1][1]}
            if step and state["data"] else None}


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


def tab(template, **extra):
    """One tab of the site, with what the navigation bar needs."""
    if not state["data"]:
        return render_template("start.html", ai_ready=model.ready(), inbox_ready=mailer.ready(), log=state["log"])
    found = reports()
    review, everything = flags(found), queue(found)
    return render_template(
        template, reports=most_urgent_first(found, review), key=key, review=review, waiting=waiting(review),
        unread=unread(found), alerts=everything, new=sum(i["status"] == "new" for i in everything),
        pending=sum(i["summary"] is None for i in everything), people=PEOPLE,
        ai_ready=model.ready(), inbox_ready=mailer.ready(), **state, **extra)


@app.get("/")
def home():
    return tab("patients.html")


@app.get("/alerts")
def alerts():
    if not state["data"]:
        return redirect(url_for("home"))
    shown, chosen = filtered(queue(reports()))
    return tab("alerts.html", shown=shown, chosen=chosen, urgency=URGENCY)


@app.get("/second-look")
def look():
    return tab("look.html") if state["data"] else redirect(url_for("home"))


@app.get("/history")
def history():
    return tab("history.html")


def use(data, name):
    state.update(data=data, rules=data.rules, file=name, sent={}, readings={}, reviewed={}, status={},
                 guide=0)
    record(f"Loaded {name}: {len(data.patients)} patients, {len(data.checkins)} check-ins")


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
        record(f"Refused {upload.filename}: not an Excel file")
        return redirect(url_for("home"))
    except Exception as e:
        flash(f"Could not load that file: {e}")
        record(f"Refused {upload.filename}: {e}")
        return redirect(url_for("home"))
    use(data, upload.filename)
    return redirect(url_for("home"))


@app.post("/load-sample")
def load_sample():
    use(load(Path(app.root_path) / SAMPLE), Path(SAMPLE).name)
    return redirect(url_for("home"))


@app.post("/levels")
def levels():
    if not state["data"]:
        return redirect(url_for("home"))
    try:
        new = {m: float(request.form[m]) for m in ("pain", "mood", "sleep")}
        if not all(isfinite(v) and v > 0 for v in new.values()):
            raise ValueError
    except ValueError:
        flash("Alert levels must be numbers above 0.")
    else:
        old = {m: getattr(state["rules"], m) for m in new}
        changes = [f"{m} {show(old[m])} to {show(new[m])}" for m in new if old[m] != new[m]]
        if changes:
            record("Changed alert levels: " + ", ".join(changes))
        state["rules"] = replace(state["rules"], **new)
    return redirect(url_for("home"))


@app.get("/patient/<path:patient>")
def patient(patient):
    report = next((p for p in reports() if p.patient == patient), None)
    if not report:
        return redirect(url_for("home"))
    return tab("patient.html", p=report, charts={m: chart(report, m) for m in ("pain", "mood", "sleep")})


@app.post("/patient/<path:patient>/check-in")
def add_checkin(patient):
    form, data = request.form, state["data"]
    try:
        if not data or patient not in data.patients:
            raise ValueError("Load the file first")
        day = read_date(form["date"])
        if any(c.patient == patient and c.date == day for c in data.checkins):
            raise ValueError(f"{patient} already has a check-in on {day}")
        data.checkins.append(CheckIn(
            patient, day, *(number(form[m], m) for m in ("mood", "pain", "sleep")),
            tidy_note(form["symptoms"])))
        record(f"Added a check-in for {patient}, {day_name(day)}")
    except ValueError as e:
        flash(f"Check-in not added: {e}.")
    return redirect(url_for("patient", patient=patient))


@app.post("/second-look")
def look_again():
    with AI_LOCK:
        before = len(state["readings"])
        for text in unread(reports()):
            reading = second_look.read(text, state["rules"].phrases)
            if reading.status == "unread":
                flash(f"The AI second look stopped. {reading.error}")
                break
            state["readings"][text] = reading
        if read := len(state["readings"]) - before:
            record(f"AI read {read} symptom note{'' if read == 1 else 's'} and flagged {len(flags(reports()))}")
        return back("look")


@app.post("/review")
def review():
    """A person decides what happens to a check-in the AI flagged."""
    found, form = reports(), request.form
    choice = decision(form.get("decision"))
    if not choice or choice["choice"] not in ("email", "dismiss"):
        return back("look")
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
        state["reviewed"][checkin] = choice
        done = "emailed to the care team" if form["decision"] == "email" else "marked as not an emergency"
        record(f"AI flag for {checkin.patient}, {day_name(checkin.date)}: {done}", choice["who"])
    return back("look")


@app.post("/status")
def set_status():
    """A person says where an alert stands. The alert itself is never changed."""
    form, choice = request.form, decision(request.form.get("status"))
    for item in queue(reports()):
        if (item["patient"], item["date"]) == (form.get("patient"), form.get("date")):
            if choice and choice["choice"] in STATUSES:
                state["status"][key(item["r"])] = choice
                done = "reopened" if choice["choice"] == "new" else f"marked {choice['choice']}"
                record(f"{item['patient']}, {day_name(item['date'])}: {done}", choice["who"])
    return back("alerts")


@app.post("/guide")
def guide():
    """A short tour of the sample file: a normal check-in, an alert, an AI flag and a decision."""
    go = request.form.get("go")
    if go == "start":
        data = load(Path(app.root_path) / SAMPLE)
        data.checkins.append(CheckIn("P002", "2026-12-08", 4, 2, 7, "Passed out in the shower"))
        use(data, "guided example")
    step = 1 if go == "start" else state["guide"] + 1 if go == "next" and state["guide"] else 0
    state["guide"] = step if step <= len(GUIDE) else 0
    return redirect(GUIDE[state["guide"] - 1][2] if state["guide"] else url_for("home"))


@app.post("/send")
def send():
    with AI_LOCK:
        jobs = [(p, r) for p in reports() for r in p.alerted if key(r) not in state["sent"]]
        count = 0
        for report, result in jobs:
            summary = writer.write(result)
            try:
                mailer.send(mailer.build(report, result, summary,
                                         why=evidence(report, result, state["rules"])))
            except OSError:
                flash("No test inbox found. Start Mailpit, then press Send again.")
                break
            state["sent"][key(result)] = summary
            count += 1
        if count:
            by_ai = sum(state["sent"][key(r)].source == "ai" for _, r in jobs[:count])
            record(f"Sent {count} alert email{'' if count == 1 else 's'}: {by_ai} written by AI, {count - by_ai} plain")
        flash(f"{count} alert email{'' if count == 1 else 's'} sent to the test inbox.")
        return back("alerts")


if __name__ == "__main__":
    app.run(port=5005)
