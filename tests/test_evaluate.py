from evaluate_ai import score_second_look
from health_alerts.second_look import Reading
from tests.second_look_phrases import HARD_EMERGENCY, HARD_ORDINARY, MEANS_EMERGENCY, NOT_EMERGENCY


def test_word_list_alone_finds_none_of_the_test_phrases():
    phrases = ("chest pain", "can't breathe", "fainted")
    texts = [t for t, _ in MEANS_EMERGENCY] + NOT_EMERGENCY
    assert not any(p in t.replace("\u2019", "'").casefold() for t in texts for p in phrases)


def test_score_counts_found_and_false_flags():
    everything = score_second_look(lambda text, phrases: Reading("review", "fainted"))
    assert (everything["found"], everything["false_flags"]) == (12, 12)
    nothing = score_second_look(lambda text, phrases: Reading("clear"))
    assert (nothing["found"], nothing["false_flags"]) == (0, 0)


def test_harder_notes_are_scored_against_the_word_list_too():
    score = score_second_look(lambda text, phrases: Reading("clear"), HARD_EMERGENCY, HARD_ORDINARY)
    assert (score["found"], score["by_word_list"], len(score["rows"])) == (0, 1, 40)
