"""Works out the week chart, drawn like the paper chart by a hospital bed: one column a day, and a
red zone where a reading is bad enough to send an email. Positions only: the template draws it."""
from datetime import date, timedelta

from .checker import show
from .rules import MEASURES, reaches, worse_by

LEFT, RIGHT, HEAD, ROW, PAD = 92, 178, 48, 96, 16
SCALES = {"pain": (0, 10, "0 none", "10 worst"), "mood": (1, 5, "1 lowest", "5 best"), "sleep": (0, 12, "0", "12 hours")}
MOST_DAYS = 14  # past this, only days with a check-in get a column


def columns(report):
    """(day, result) in order. The result is None for a missed day."""
    done = {r.checkin.date: r for r in report.results}
    if not done:
        return []
    first, last = (date.fromisoformat(d) for d in (min(done), max(done)))
    length = (last - first).days + 1
    days = [(first + timedelta(n)).isoformat() for n in range(length)] if length <= MOST_DAYS else sorted(done)
    return [(d, done.get(d)) for d in days]


def strip(report, most=10):
    """The last few days as small squares for the patient list."""
    def kind(result):
        if result is None:
            return "missed"
        kinds = {a.kind for a in result.alerts}
        if kinds:
            return "emergency" if "emergency" in kinds else "alert"
        if result.in_baseline:
            return "usual"
        return "blank" if any(getattr(result.checkin, m) is None for m in MEASURES) else "ok"

    return [{"day": d, "kind": kind(r)} for d, r in columns(report)[-most:]]


def limit_for(measure, usual, rules):
    """The answer that is just bad enough, or None if no answer on the scale could be."""
    if usual is None:
        return None
    low, high = SCALES[measure][:2]
    limit = usual + rules.pain if measure == "pain" else usual - getattr(rules, measure)
    return limit if low <= limit <= high else None


def week(report, rules, only=MEASURES):
    cols = columns(report)
    step = min(104, max(58, 720 / max(1, len(cols))))
    middle = lambda i: round(LEFT + (i + .5) * step, 1)
    late = next((i for i, (_, r) in enumerate(cols) if r and not r.in_baseline), None)
    rows = []
    for n, measure in enumerate(only):
        low, high, bottom_text, top_text = SCALES[measure]
        top = HEAD + n * ROW
        y = lambda v: round(top + ROW - PAD - (ROW - 2 * PAD) * (min(max(v, low), high) - low) / (high - low), 1)
        usual, limit = report.usual[measure], limit_for(measure, report.usual[measure], rules)
        points, lines, before = [], [], None
        for i, (day, result) in enumerate(cols):
            value = getattr(result.checkin, measure) if result else None
            if value is None:
                before = None
                continue
            point = {"x": middle(i), "y": y(value), "value": show(value), "day": day,
                     "alert": any(a.kind == measure for a in result.alerts),
                     "in_zone": not result.in_baseline
                     and reaches(worse_by(measure, value, usual), getattr(rules, measure))}
            if before:
                lines.append((before, point))
            points.append(point)
            before = point
        zone = None
        if limit is not None and late is not None:
            at = y(limit)
            start, end = (top, at) if measure == "pain" else (at, top + ROW)
            more = "more" if measure == "pain" else "less, twice" if measure == "sleep" else "less"
            zone = {"x": round(LEFT + late * step, 1), "y": start, "h": round(end - start, 1), "label": at,
                    "text": f"email at {show(limit)} or {more}"}
        rows.append({"measure": measure, "top": top, "points": points, "lines": lines, "zone": zone,
                     "usual": None if usual is None else y(usual), "usual_text": None if usual is None else show(usual),
                     "top_text": top_text, "bottom_text": bottom_text,
                     "blanks": [middle(i) for i, (_, r) in enumerate(cols) if r and getattr(r.checkin, measure) is None]})
    return {"columns": [{"day": d, "x": round(LEFT + i * step, 1), "middle": middle(i),
                         "kind": "missed" if r is None else "usual" if r.in_baseline else "checked",
                         "alert": bool(r and r.alerts)} for i, (d, r) in enumerate(cols)],
            "rows": rows, "step": round(step, 1), "left": LEFT, "right": round(LEFT + len(cols) * step, 1),
            "head": HEAD, "row": ROW, "width": round(LEFT + len(cols) * step + RIGHT), "height": HEAD + len(only) * ROW + 2,
            "early": round(LEFT + (len(cols) if late is None else late) * step, 1), "compared": late is not None}
