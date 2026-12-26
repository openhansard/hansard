import pytest

from utils.search_query import get_plain_word_to_websearch_queries
from utils.spelling_suggestion import get_suggested_word, get_suggestion_candidates


@pytest.mark.parametrize(
    ("typed_word", "suggested_word"),
    [
        ("happyness", "happiness"),
        ("Quarentine", "quarantine"),
        ("recieve", "receive"),
        ("guidence", "guidance"),
    ],
)
def test_a_candidate_is_one_letter_away_with_the_same_consonants(
    typed_word: str, suggested_word: str
) -> None:
    assert suggested_word in get_suggestion_candidates(typed_word)


@pytest.mark.parametrize(
    ("typed_word", "other_word"),
    [("goverment", "government"), ("sotong", "potong"), ("happyness", "happy")],
)
def test_other_consonants_or_two_letters_away_make_no_candidate(
    typed_word: str, other_word: str
) -> None:
    assert other_word not in get_suggestion_candidates(typed_word)


@pytest.mark.parametrize("typed_word", ["labr", "covid19", "e-scooter", "a" * 26])
def test_a_short_long_or_marked_word_has_no_candidate(typed_word: str) -> None:
    assert get_suggestion_candidates(typed_word) == []


def test_a_word_in_fewer_than_20_reports_is_not_suggested() -> None:
    assert get_suggested_word(["happiness"], {"happiness": 19}) is None
    assert get_suggested_word(["happiness"], {"happiness": 20}) == "happiness"


def test_the_word_most_reports_hold_is_suggested_then_the_first_by_letter() -> None:
    assert get_suggested_word(["bat", "cat"], {"bat": 20, "cat": 21}) == "cat"
    assert get_suggested_word(["cat", "bat"], {"bat": 20, "cat": 20}) == "bat"


def test_quoted_wildcard_left_out_and_operator_words_are_not_checked() -> None:
    words = get_plain_word_to_websearch_queries(
        '"quokka" kangaro* -wombat #numbat quarentine OR isolation AND NOT bilby'
    )

    assert list(words) == ["quarentine", "isolation"]


def test_words_beside_a_distance_connector_are_checked() -> None:
    assert list(get_plain_word_to_websearch_queries("quarentine /3 hotel")) == [
        "quarentine",
        "hotel",
    ]


def test_a_word_typed_twice_is_checked_once() -> None:
    assert len(get_plain_word_to_websearch_queries("Quokka quokka")) == 1


def test_a_listed_word_is_read_in_its_other_spelling_too() -> None:
    assert get_plain_word_to_websearch_queries("wellbeing") == {
        "wellbeing": ("wellbeing", "well-being")
    }


def test_a_hyphenated_word_is_read_in_its_parts_too() -> None:
    assert get_plain_word_to_websearch_queries("Kian-Min") == {
        "Kian-Min": ("Kian-Min", "Kian Min")
    }
