import pytest

from utils.phrase_masks import PhraseWordMask, get_phrase_word_masks, is_phrase_masked


def test_a_phrase_of_two_plain_words_is_masked() -> None:
    assert is_phrase_masked(("is", "the", "minister"))


@pytest.mark.parametrize(
    "words",
    [
        ("minister",),
        ("minister's", "office"),
        ("covid-19", "cases"),
        ("café", "table"),
        ("5,000", "dollars"),
    ],
)
def test_a_lone_word_or_a_word_with_punctuation_or_accents_is_not_masked(
    words: tuple[str, ...],
) -> None:
    assert not is_phrase_masked(words)


# NOTE: the scraper's tests/test_phrase_masks.py asserts the same bits for the grams "is the minister" (2199023255552, 32768) and "the minister" (137438953472, 274877906944)
def test_each_word_needs_the_bits_of_its_neighbours_in_the_phrase() -> None:
    assert get_phrase_word_masks(("is", "the", "minister")) == [
        PhraseWordMask("is", 0, 0, 2199023517696, 18014398509514752),
        PhraseWordMask("the", 262144, 18014398509481984, 137438953472, 274877906944),
        PhraseWordMask("minister", 2336462209024, 274877939712, 0, 0),
    ]


def test_a_word_is_lowercased_before_its_bits_are_taken() -> None:
    assert get_phrase_word_masks(("A", "Passing")) == get_phrase_word_masks(
        ("a", "passing")
    )
