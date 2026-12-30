import pytest

from health_alerts.checker import check
from health_alerts.rules import Alert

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
    ('The patient reported "Fainted in the kitchen this morning".',
     [Alert("emergency", phrase="fainted")], "Fainted in the kitchen this morning"),
    ("Sleep was 4 hours, down from a usual level of 7, the third low check-in in a row.", THIRD, WOKE),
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
