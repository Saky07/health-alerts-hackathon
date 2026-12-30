"""Makes data/new-patients.xlsx: 30 more made-up patients, to test the tool on data it was not
built around. Run: uv run make_test_data.py   (always makes the same file)

S01 to S16 are awkward cases. Their right answers are written here by hand, before any run.
R01 to R14 are random. The test works out their answers with separate code."""
import random

import openpyxl

SOURCE = "data/check-ins.xlsx"  # the alert rules are copied from here
OUTPUT = "data/new-patients.xlsx"
_ = None

# patient: (about, [(day, mood, pain, sleep, symptoms)], {day: alerts that should be sent})
AWKWARD = {
    "S01": ("Age 52, after a wrist fracture; pain rises by exactly the alert level",
            [(1, 4, 2, 7, _), (2, 4, 2, 7, _), (3, 4, 2, 7, "Wrist aches"), (4, 4, 5, 7, "Cast feels tight")],
            {4: "pain"}),
    "S02": ("Age 45, tennis elbow; pain rises by 2.7, just under the level",
            [(1, 4, 3, 7, _), (2, 4, 3, 7, _), (3, 4, 4, 7, _), (4, 4, 6, 7, "Elbow sore after gardening")], {}),
    "S03": ("Age 38, after a tooth removal; usual levels are not whole numbers",
            [(1, 4, 2, 7.5, _), (2, 5, 2, 6.5, _), (3, 4, 3, 8, _), (4, 2, 6, 7, "Jaw throbbing, couldn't eat")],
            {4: "pain mood"}),
    "S04": ("Age 70, trouble sleeping; a missed day between two short nights",
            [(1, 4, 1, 8, _), (2, 4, 1, 8, _), (3, 4, 1, 8, _), (4, 4, 1, 5, _), (6, 4, 1, 5.5, "Up since 3am")],
            {6: "sleep"}),
    "S05": ("Age 63, trouble sleeping; a blank answer between two short nights",
            [(1, 4, 1, 8, _), (2, 4, 1, 8, _), (3, 4, 1, 8, _), (4, 4, 1, 5, _), (5, 4, 1, _, _), (6, 4, 1, 5, _)], {}),
    "S06": ("Age 33, new parent; three short nights in a row",
            [(1, 4, 1, 7, _), (2, 4, 1, 7, _), (3, 4, 1, 7, _), (4, 4, 1, 4, _), (5, 4, 1, 3.5, _), (6, 4, 1, 4, "Baby up all night")],
            {5: "sleep", 6: "sleep"}),
    "S07": ("Age 59, high blood pressure; emergency word on the first day, in capitals",
            [(1, 3, 2, 7, "CHEST PAIN when climbing stairs"), (2, 4, 2, 7, _)], {1: "emergency"}),
    "S08": ("Age 26, asthma; a straight apostrophe where the rule has a curly one",
            [(1, 4, 0, 8, _), (2, 4, 0, 8, _), (3, 4, 0, 8, _), (4, 4, 0, 8, "Can't breathe properly when I lie flat")],
            {4: "emergency"}),
    "S09": ("Age 81, after a fall; everything goes wrong in one check-in",
            [(1, 4, 2, 8, _), (2, 4, 2, 8, _), (3, 4, 2, 8, _), (4, 4, 2, 5, _), (5, 1, 8, 4.5, "Fainted twice, whole body hurts")],
            {5: "emergency mood pain sleep"}),
    "S10": ("Age 44, migraines; new to the tool, only two check-ins",
            [(1, 4, 1, 7, _), (2, 1, 9, 3, "Worst headache in months")], {}),
    "S11": ("Age 57, stiff shoulder; pain left blank three times, so there is no usual pain level",
            [(1, 4, _, 7, _), (2, 4, _, 7, _), (3, 4, _, 7, _), (4, 4, 9, 7, "Shoulder is agony")], {}),
    "S12": ("Age 36, back strain; numbers and speech marks in the symptoms",
            [(1, 4, 3, 7, _), (2, 4, 3, 7, _), (3, 4, 3, 7, _), (4, 4, 7, 7, 'Took 2 tablets at 3am, partner said "you look awful"')],
            {4: "pain"}),
    "S13": ("Age 49, after knee surgery; the note gives a different number from the answer",
            [(1, 4, 2, 7, _), (2, 4, 2, 7, _), (3, 4, 2, 7, _), (4, 4, 6, 7, "Felt more like a 2 out of 10 by the evening")],
            {4: "pain"}),
    "S14": ("Age 67, long-term pain; a very long note",
            [(1, 4, 3, 7, _), (2, 4, 3, 7, _), (3, 4, 3, 7, _), (4, 2, 7, 7,
             "Started in my hip after breakfast, then went down the leg to the knee and by lunch I could not get "
             "comfortable in any chair, tried lying down, tried a warm bath, tried walking to the gate and back, "
             "nothing helped, and I missed my granddaughter's school play, which upset me more than the pain did, "
             "and now it is evening and it is still just as bad as it was")],
            {4: "pain mood"}),
    "S15": ("Age 31, after an ankle sprain; getting better every day",
            [(1, 2, 8, 5, _), (2, 2, 7, 5, _), (3, 3, 7, 6, _), (4, 4, 4, 7, "Much better"), (5, 5, 1, 8, "No chest tightness, slept well")], {}),
    "S16": ("Age 74, lives alone; an emergency in other words, for the AI second look",
            [(1, 4, 1, 7, _), (2, 4, 1, 7, _), (3, 4, 1, 7, _), (4, 4, 1, 7, "Everything went black and I came round on the kitchen floor")], {}),
}
NOTES = {
    "pain": ["Sharp pain when I bend", "Could not manage the stairs", "Burning feeling down my arm", _],
    "mood": ["Did not want to see anyone", "Cried most of the afternoon", "Everything feels pointless", _],
    "sleep": ["Tossing and turning", "Kept waking every hour", _],
    "calm": ["Bit stiff this morning", "Went for a short walk", "Slight cold", _, _, _, _],
}


def random_patient(rng):
    """Steady for three or four check-ins, then some patients get worse in one way."""
    mood, pain, sleep = rng.randint(3, 5), rng.randint(0, 5), rng.choice([6.5, 7, 7.5, 8])
    worse = rng.choice(["pain", "mood", "sleep", "calm", "calm"])
    start, rows = rng.randint(4, 6), []
    for day in range(1, 8):
        if day > 3 and rng.random() < 0.1:
            continue  # a missed day
        now = {"mood": mood + rng.choice([-1, 0, 0]), "pain": pain + rng.choice([0, 0, 1]),
               "sleep": sleep + rng.choice([-0.5, 0, 0.5])}
        late = day >= start and worse != "calm"
        if late:
            now[worse] += {"pain": rng.randint(2, 5), "mood": -rng.randint(1, 3), "sleep": -rng.choice([2, 3, 3.5])}[worse]
        now["mood"], now["pain"] = max(1, now["mood"]), min(10, now["pain"])
        for m in now:
            if rng.random() < 0.05:
                now[m] = None
        rows.append((day, now["mood"], now["pain"], now["sleep"], rng.choice(NOTES[worse if late else "calm"])))
    return "Random made-up patient", rows


def main():
    rng = random.Random(2026)
    patients = {p: case[:2] for p, case in AWKWARD.items()}
    patients |= {f"R{n:02}": random_patient(rng) for n in range(1, 15)}
    rules = openpyxl.load_workbook(SOURCE)["Alerts"]
    book = openpyxl.Workbook()
    book.active.title = "Read first"
    book.active.append(["Made up by make_test_data.py. No real patient is described."])
    about, checkins, alerts = (book.create_sheet(t) for t in ("Patients", "Check-ins", "Alerts"))
    about.append(["Patient", "About them"])
    checkins.append(["Patient", "Date", "Mood (1 to 5)", "Pain (0 to 10)", "Sleep (hours)", "Symptoms"])
    for patient, (text, _rows) in patients.items():
        about.append([patient, text])
    rows = [[p, f"2026-12-{r[0]:02}", *r[1:]] for p, (_t, rs) in patients.items() for r in rs]
    rng.shuffle(rows)  # the tool must not rely on rows being in order
    for row in rows:
        checkins.append(row)
    for row in rules.iter_rows(values_only=True):
        alerts.append(row[:2])
    book.save(OUTPUT)


if __name__ == "__main__":
    main()
