import pytest
from sqlalchemy.dialects import postgresql

from utils.search_query import get_quoted_terms, get_search_query_groups
from utils.whole_sentence_headline import (
    MAX_SNIPPET_WORDS,
    FirstMatchSentence,
    get_first_match_sentence,
    get_headline_cut_to_cap,
    get_id_to_first_match_sentence,
    get_id_to_matching_sentences_headline,
    get_id_to_whole_sentence_headline,
    get_quoted_term_headline,
    get_sentence_headline_statement,
)

_NEHRU_TEXT = (
    "Many systems would be unrecognisable. While Nehru's India has become one "
    "where half the MPs face charges, it is said many are politically-motivated. "
    "Next sentence."
)
_NEHRU_SENTENCE = (
    "While Nehru's India has become one where half the MPs face charges, "
    "it is said many are politically-motivated."
)
_NEHRU_FRAGMENT = (
    "<mark>India</mark> has become one where half the MPs face charges, it is said"
)
_FILLER_WORD_COUNT = 100


def _get_sentence(text: str, marked_fragment: str) -> str:
    first_match_sentence = get_first_match_sentence(text, marked_fragment)
    assert first_match_sentence is not None
    return first_match_sentence.text


def test_sentence_starts_before_the_fragment_and_runs_to_its_end() -> None:
    assert _get_sentence(_NEHRU_TEXT, _NEHRU_FRAGMENT) == _NEHRU_SENTENCE


def test_sentence_start_is_the_text_start_when_no_full_stop_comes_before() -> None:
    assert _get_sentence("The Bill. Done.", "<mark>The</mark> Bill.") == "The Bill."


@pytest.mark.parametrize(
    ("sentence", "matched_word"),
    [
        ("The motion by Mr. Lee on Bill No. 5 of 1960 under s. 33 was lost.", "lost"),
        (
            "Dr. Goh moved that Rs. 500 be paid at 10 a.m. on Monday for the road.",
            "road",
        ),
        (
            "Mr. J. Y. Pillay spent 3.5 million on the housing scheme this year.",
            "housing",
        ),
        ("Ask the Hon. Minister about Cap. 12 and Paras. 4 to 6 of the Act.", "Act"),
    ],
)
def test_abbreviations_and_decimals_do_not_end_a_sentence(
    sentence: str, matched_word: str
) -> None:
    text = f"Before this. {sentence} After this."

    assert _get_sentence(text, f"<mark>{matched_word}</mark>") == sentence


def test_a_line_break_ends_a_sentence_without_a_full_stop() -> None:
    text = "Heading line\nThe hawker rent rose without notice."

    assert _get_sentence(text, "<mark>hawker</mark> rent rose") == (
        "The hawker rent rose without notice."
    )


def test_a_question_mark_ends_a_sentence() -> None:
    text = "Is it so? The hawker rent rose. Yes."

    assert _get_sentence(text, "<mark>hawker</mark> rent") == "The hawker rent rose."


def test_a_closing_quote_after_the_full_stop_stays_in_the_sentence() -> None:
    text = 'He said "the hawker rent rose." Then he left.'

    assert _get_sentence(text, "<mark>hawker</mark> rent") == (
        'He said "the hawker rent rose."'
    )


def test_a_fragment_that_is_not_in_the_text_gives_no_sentence() -> None:
    assert get_first_match_sentence("Some text.", "<mark>other</mark> words") is None


def test_a_headline_without_a_mark_gives_no_sentence() -> None:
    assert get_first_match_sentence("Some text.", "Some text.") is None


def test_the_match_word_index_counts_words_before_the_first_match() -> None:
    first_match_sentence = get_first_match_sentence(_NEHRU_TEXT, _NEHRU_FRAGMENT)

    assert first_match_sentence == FirstMatchSentence(
        text=_NEHRU_SENTENCE, next_sentence_text="Next sentence.", match_word_index=2
    )


def test_a_match_inside_a_word_belongs_to_that_word() -> None:
    first_match_sentence = get_first_match_sentence(
        "Hello. Nehru's India is big.", "Nehru'<mark>s</mark> India is big."
    )

    assert first_match_sentence is not None
    assert first_match_sentence.match_word_index == 0


def test_a_sentence_within_the_cap_is_kept_whole() -> None:
    marked_sentence = "While <mark>Nehru's India</mark> has become one."

    assert get_headline_cut_to_cap(marked_sentence, 1) == marked_sentence


def _get_long_marked_sentence(match_position: int) -> str:
    words = [f"w{index}" for index in range(_FILLER_WORD_COUNT)]
    words[match_position] = "<mark>India</mark>"
    return " ".join(words)


def test_a_long_sentence_is_cut_to_the_cap_around_the_match() -> None:
    cut = get_headline_cut_to_cap(_get_long_marked_sentence(40), 40)

    assert cut.startswith("…w25 ")
    assert cut.endswith("w84…")
    assert len(cut.strip("…").split()) == MAX_SNIPPET_WORDS
    assert "<mark>India</mark>" in cut


def test_a_match_near_the_start_of_a_long_sentence_cuts_only_the_end() -> None:
    cut = get_headline_cut_to_cap(_get_long_marked_sentence(3), 3)

    assert cut.startswith("w0 ")
    assert cut.endswith("…")


def test_a_match_near_the_end_of_a_long_sentence_keeps_the_sentence_end() -> None:
    cut = get_headline_cut_to_cap(_get_long_marked_sentence(95), 95)

    assert cut.startswith("…w80 ")
    assert cut.endswith("w99")
    assert "<mark>India</mark>" in cut


def test_a_long_phrase_is_cut_whole_or_not_at_all() -> None:
    words = [f"w{index}" for index in range(_FILLER_WORD_COUNT)]
    words[70] = "<mark>one"
    words[71] = "two"
    words[72] = "three</mark>"
    marked_sentence = " ".join(words)

    cut = get_headline_cut_to_cap(marked_sentence, 70)

    assert "<mark>one two three</mark>" in cut
    assert cut.count("<mark>") == cut.count("</mark>")


def test_a_cut_does_not_end_inside_a_later_mark() -> None:
    words = [f"w{index}" for index in range(_FILLER_WORD_COUNT)]
    words[10] = "<mark>India</mark>"
    words[69] = "<mark>far"
    words[70] = "away</mark>"
    marked_sentence = " ".join(words)

    cut = get_headline_cut_to_cap(marked_sentence, 10)

    assert cut.count("<mark>") == cut.count("</mark>")


def test_rows_without_a_found_sentence_keep_their_fragment_headline() -> None:
    id_to_text_and_headline = {
        1: (_NEHRU_TEXT, _NEHRU_FRAGMENT),
        2: ("Some text.", "<mark>other</mark>"),
    }

    id_to_sentence = get_id_to_first_match_sentence(id_to_text_and_headline)

    assert list(id_to_sentence) == [1]
    assert get_id_to_whole_sentence_headline(
        {1: _NEHRU_FRAGMENT, 2: "<mark>other</mark>"},
        id_to_sentence,
        {1: "While <mark>Nehru's India</mark> has become one."},
    ) == {
        1: "While <mark>Nehru's India</mark> has become one.",
        2: "<mark>other</mark>",
    }


def test_the_sentence_statement_highlights_every_match_in_the_sentence() -> None:
    statement = get_sentence_headline_statement(
        '"Nehru\'s India"',
        {
            1: FirstMatchSentence(
                text=_NEHRU_SENTENCE,
                next_sentence_text="Next sentence.",
                match_word_index=2,
            )
        },
    )

    compiled = str(
        statement.compile(
            dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}
        )
    )

    assert "HighlightAll=true" in compiled
    assert "MaxWords" not in compiled
    assert "While Nehru''s India" in compiled
    assert "Next sentence." in compiled


@pytest.mark.parametrize(
    ("text", "expected_next_sentence_text"),
    [
        ("The BTO flats. The Waiting Time fell. Third.", "The Waiting Time fell."),
        ("The BTO flats.\nThe Waiting Time fell.\nThird.", "The Waiting Time fell."),
        ("Before. The BTO flats.", ""),
    ],
)
def test_the_sentence_after_the_first_match_sentence_is_kept_apart(
    text: str, expected_next_sentence_text: str
) -> None:
    first_match_sentence = get_first_match_sentence(text, "<mark>BTO</mark> flats")

    assert first_match_sentence is not None
    assert first_match_sentence.text == "The BTO flats."
    assert first_match_sentence.next_sentence_text == expected_next_sentence_text


def _get_words(word_count: int) -> str:
    return " ".join(f"w{index}" for index in range(word_count))


@pytest.mark.parametrize(
    ("sentence_headline", "next_sentence_headline", "expected_headline"),
    [
        (
            "The <mark>BTO</mark> flats.",
            "The <mark>Waiting</mark> <mark>Time</mark> fell.",
            "The <mark>BTO</mark> flats. The <mark>Waiting</mark> <mark>Time</mark> fell.",
        ),
        ("The <mark>BTO</mark> flats.", "Rents rose.", "The <mark>BTO</mark> flats."),
        (
            "Stabilise <mark>COE</mark> <mark>premiums</mark>.",
            "<mark>Premiums</mark> for a <mark>COE</mark> rose.",
            "Stabilise <mark>COE</mark> <mark>premiums</mark>.",
        ),
        (
            "The <mark>waiting</mark> <mark>times</mark> fell.",
            "The <mark>wait</mark> <mark>time</mark> was long.",
            "The <mark>waiting</mark> <mark>times</mark> fell.",
        ),
        ("The <mark>BTO</mark> flats.", "", "The <mark>BTO</mark> flats."),
        (
            _get_words(MAX_SNIPPET_WORDS - 1),
            "<mark>BTO</mark>",
            f"{_get_words(MAX_SNIPPET_WORDS - 1)} <mark>BTO</mark>",
        ),
        (
            _get_words(MAX_SNIPPET_WORDS - 1),
            "<mark>BTO</mark> flats.",
            _get_words(MAX_SNIPPET_WORDS - 1),
        ),
    ],
)
def test_the_next_sentence_joins_when_it_adds_a_search_word_and_fits_the_cap(
    sentence_headline: str, next_sentence_headline: str, expected_headline: str
) -> None:
    assert get_id_to_matching_sentences_headline(
        [(1, sentence_headline, next_sentence_headline)]
    ) == {1: expected_headline}


@pytest.mark.parametrize(
    ("query", "text", "unquoted_words_marked_text", "expected_headline"),
    [
        (
            '"Property Office"',
            "Property rose. The Property Office met a property owner.",
            "Property rose. The Property Office met a property owner.",
            "The <mark>Property Office</mark> met a property owner.",
        ),
        (
            '"CASE" court',
            "In this case it lost. CASE went to court.",
            "In this case it lost. CASE went to <mark>court</mark>.",
            "<mark>CASE</mark> went to <mark>court</mark>.",
        ),
        (
            '"CASE" OR court',
            "The court sat on a case.",
            "The <mark>court</mark> sat on a case.",
            "The <mark>court</mark> sat on a case.",
        ),
        (
            '"public housing" housing',
            "Public housing is housing.",
            "Public <mark>housing</mark> is <mark>housing</mark>.",
            "<mark>Public housing</mark> is <mark>housing</mark>.",
        ),
        (
            '"fair price" "price shop"',
            "A fair price shop opened.",
            "A fair price shop opened.",
            "A <mark>fair price shop</mark> opened.",
        ),
        (
            '"public housing"',
            "We are public.\nHousing is next. Then rent.",
            "We are public.\nHousing is next. Then rent.",
            "We are <mark>public.\nHousing</mark> is next.",
        ),
        (
            '"CASE" OR "IPOS"',
            "This case is old.",
            "This case is old.",
            "This case",
        ),
    ],
)
def test_a_quoted_term_is_marked_whole_in_its_sentence(
    query: str, text: str, unquoted_words_marked_text: str, expected_headline: str
) -> None:
    assert (
        get_quoted_term_headline(
            text,
            "This <mark>case</mark>",
            unquoted_words_marked_text,
            get_quoted_terms(get_search_query_groups(query)),
        )
        == expected_headline
    )
