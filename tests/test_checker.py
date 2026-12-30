import pytest

from health_alerts.checker import check, show
from health_alerts.rules import Alert
from tests.checker_attacks import FALSE

PAIN = [Alert("pain", 6, 2)]
BOTH = [Alert("mood", 2, 4), Alert("sleep", 4.5, 22 / 3, 4.5)]
SLEEP = [Alert("sleep", 4, 7, 4.5)]
THIRD = [Alert("sleep", 4, 7, 3.5, low_in_a_row=3)]
WOKE = "Woke up a lot"
SWELLING = "Swelling and throbbing in left leg"
LOW = "Feel low, not eating much"

GOOD = [
    ('Pain is 6, up from a usual level of 2. The patient wrote "Swelling and throbbing in left leg."',
     PAIN, SWELLING),
    ("Mood is 2, down from a usual level of 4. Sleep was 4.5 hours, below a usual level of 7.3, "
     'the second low check-in in a row. The patient wrote "Feel low, not eating much".', BOTH, LOW),
    ('The patient used an emergency word, "fainted". They wrote "Fainted in the kitchen this morning".',
     [Alert("emergency", phrase="fainted")], "Fainted in the kitchen this morning"),
    ('Sleep was 4 hours, down from a usual level of 7, the third low check-in in a row. They wrote "Woke up a lot".',
     THIRD, WOKE),
    ("Pain is 6, up from a usual level of 2. The patient wrote \"Partner said 'you look awful'\".",
     PAIN, 'Partner said "you look awful"'),
]
# (what is wrong, the text, alerts, symptoms)
PLANTED = [
    ("wrong number", "Pain is 8, up from a usual level of 2.", PAIN, SWELLING),
    ("numbers swapped", "Pain is 2, up from a usual level of 6.", PAIN, SWELLING),
    ("wrong direction", "Pain fell to 6 from a usual level of 2.", PAIN, SWELLING),
    ("diagnosis", "Pain is 6, up from a usual level of 2. This suggests a clot.", PAIN, SWELLING),
    ("advice", "Pain is 6, up from a usual level of 2. The patient should rest.", PAIN, SWELLING),
    ("invented quote", 'Pain is 6, up from a usual level of 2. The patient wrote "I fell".', PAIN, SWELLING),
    ("missing alert", "Mood is 2, down from a usual level of 4.", BOTH, LOW),
    ("measures mixed up", "Mood is 4.5, down from a usual level of 7.3. Sleep was 2 hours, "
     "below a usual level of 4, the second low check-in in a row.", BOTH, LOW),
    ("emergency word left out", "The patient reported feeling unwell this morning.",
     [Alert("emergency", phrase="fainted")], "Fainted in the kitchen this morning"),
    # The checker missed all of these at first. Live tests or deliberate attacks showed them up.
    ("hours written as check-ins", "Sleep was 4 check-ins in a row, compared with the usual level of 7.",
     SLEEP, WOKE),
    ("same hours claimed for both check-ins", "Sleep was 4 hours for two check-ins in a row, "
     "compared with the usual level of 7.", SLEEP, WOKE),
    ("second low check-in left out", "Sleep was 4 hours, compared with a usual level of 7.", SLEEP, WOKE),
    ("third short night called the second", "Sleep was 4 hours, down from a usual level of 7, "
     "the second low check-in in a row.", THIRD, WOKE),
    ("urgency added", "Pain is 6, up from a usual level of 2. This is serious.", PAIN, SWELLING),
    ("instruction added", "Pain is 6, up from a usual level of 2. Call the patient today.", PAIN, SWELLING),
    ("event made up", "Pain is 6, up from a usual level of 2. The patient fell at home.", PAIN, SWELLING),
    ("comfort added", "Pain is 6, up from a usual level of 2. Nothing to worry about.", PAIN, SWELLING),
    ("minus number", "Mood is -2, down from a usual level of 4.", [Alert("mood", 2, 4)], LOW),
    ("says no symptoms when there are some", "Pain is 6, up from a usual level of 2. "
     "The patient gave no symptoms.", PAIN, SWELLING),
    ("empty quote", 'Pain is 6, up from a usual level of 2. The patient wrote "".', PAIN, SWELLING),
    ("false reassurance", 'Emergency: fainted. There were no changes to usual measures reported.',
     [Alert("emergency", phrase="fainted")], "Fainted in the kitchen this morning"),
]


@pytest.mark.parametrize("text,alerts,symptoms", GOOD)
def test_good_summaries_pass(text, alerts, symptoms):
    assert check(text, alerts, symptoms) == []


@pytest.mark.parametrize("name,text,alerts,symptoms", PLANTED, ids=[p[0] for p in PLANTED])
def test_planted_mistakes_are_caught(name, text, alerts, symptoms):
    assert check(text, alerts, symptoms)


@pytest.mark.parametrize("kind,text,alerts,symptoms", FALSE, ids=[f"{n} {a[0]}" for n, a in enumerate(FALSE)])
def test_attacks_do_not_get_past(kind, text, alerts, symptoms):
    assert check(text, alerts, symptoms)


CHEST, BREATH, FAINT = (Alert("emergency", phrase=p) for p in ("chest pain", "can\u2019t breathe", "fainted"))
DENIED = ("The nurse on the phone asked me lots of things and I told her I have no chest pain and no fever and no "
          "rash, only that my knee is swollen and hot and very sore when I walk")
FELL = "Pain is 6, up from a usual level of 2. "


def test_every_emergency_word_must_be_named_not_just_quoted():
    note, alerts = "Chest pain, can't breathe, fainted twice", [CHEST, BREATH, FAINT]
    quote = f'They wrote "{note}".'
    assert check(f'The patient used an emergency word, "chest pain". {quote}', alerts, note)
    named = 'The patient used emergency words, "chest pain", "can\u2019t breathe" and "fainted". '
    assert check(named + quote, alerts, note) == []


def test_a_cut_quote_must_keep_the_emergency_word_and_the_no_before_it():
    used = 'The patient used an emergency word, "chest pain". They wrote '
    assert check(used + '"only that my knee is swollen and hot".', [CHEST], DENIED)
    assert check(used + '"chest pain and no fever and no rash".', [CHEST], DENIED)
    assert check(used + '"I told her I have no chest pain and no fever and no rash".', [CHEST], DENIED) == []


@pytest.mark.parametrize("note", ["Some chest-pain this morning", "CHEST PAIN this morning", "My \u2018bad\u2019 chest pain"])
def test_spelling_differences_the_rules_ignore_do_not_fail_a_correct_summary(note):
    quote = note.replace("-", " ").replace("\u2018", "'").replace("\u2019", "'")
    assert check(f'The patient used an emergency word, "chest pain". They wrote "{quote}".', [CHEST], note) == []


def test_three_alerts_with_a_medium_note_fit():
    note = ("Knee sore and hot since the morning, could not get to the shop, sat in the chair all day and cried "
            "on and off")
    alerts = [Alert("pain", 6, 1), Alert("mood", 2, 5), Alert("sleep", 4, 8, 4)]
    text = ("Pain is 6, up from a usual level of 1. Mood was 2, down from a usual level of 5. Sleep was 4 hours, down "
            f'from a usual level of 8, the second low check-in in a row. The patient wrote "{note}".')
    assert check(text, alerts, note) == []


def test_one_hour_is_not_one_hours():
    one = [Alert("sleep", 1, 8, 2)]
    assert check("Sleep was 1 hour, down from a usual level of 8, the second low check-in in a row.", one, "") == []


@pytest.mark.parametrize("value,text", [(5.25, "5.25"), (7.75, "7.75"), (22 / 3, "7.3"), (6.0, "6"), (4.5, "4.5"), (0, "0")])
def test_numbers_are_shown_as_answered_and_averages_rounded(value, text):
    assert show(value) == text
