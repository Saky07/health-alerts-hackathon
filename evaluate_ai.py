"""Measures the AI on the real alerts and the checker on planted mistakes.
Run: uv run evaluate_ai.py 3   (3 runs of the 8 alerts, a few minutes)"""
import sys
import time
from pathlib import Path

from health_alerts import model, writer
from health_alerts.checker import check
from health_alerts.loader import load
from health_alerts.rules import evaluate
from tests.test_checker import PLANTED

runs = int(sys.argv[1]) if len(sys.argv) > 1 else 3
alerts = [r for p in evaluate(load("data/check-ins.xlsx")) for r in p.alerted]
start = time.time()
results = [(r, writer.write(r)) for _ in range(runs) for r in alerts]
seconds = (time.time() - start) / len(results)
if any(not s.tries for _, s in results):
    sys.exit("The model did not answer: " + next(s.error for _, s in results if not s.tries))

first = sum(not s.tries[0]["problems"] for _, s in results)
final = sum(s.source == "ai" for _, s in results)
caught = [(name, bool(check(text, a, sym))) for name, text, a, sym in PLANTED]
lines = [
    "# AI test results", "",
    f"Model: {model.MODEL}. {len(alerts)} alerts, {runs} runs each, {len(results)} summaries, about {seconds:.0f} seconds each.", "",
    f"- Passed every check on the first try: {first} of {len(results)}",
    f"- Passed after at most one retry: {final} of {len(results)}",
    f"- Fell back to the plain summary: {len(results) - final} of {len(results)}",
    f"- Planted mistakes caught by the checker: {sum(ok for _, ok in caught)} of {len(caught)}", "",
    "## Planted mistakes", "", *[f"- {name}: {'caught' if ok else 'MISSED'}" for name, ok in caught], "",
    "## Every summary", "",
]
for r, s in results:
    lines.append(f"- {r.checkin.patient} {r.checkin.date} ({s.source}): {s.text}")
    lines += [f"  - rejected: {t['text']} ({'; '.join(t['problems'])})" for t in s.tries if t["problems"]]
Path("AI_RESULTS.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines[:9]))
