import pytest

from utils.search_query import (
    get_added_forms,
    get_report_search_groups,
    get_report_search_websearch_queries,
    get_search_query_groups,
)
from utils.spelling_names import SPELLING_NAMES
from utils.spelling_variants import SPELLING_VARIANTS

_LABOUR_TSQUERY_TEXTS = {
    "hawker": "'hawker'",
    "rent": "'rent'",
    "labour": "'labour'",
    "labor": "'labor'",
}


def _get_added_form_pairs(query: str) -> list[tuple[str, str]]:
    return [
        (added_form.typed_word, added_form.added_form)
        for added_form in get_added_forms(query)
    ]


@pytest.mark.parametrize(
    ("query", "expected_added_form_pairs"),
    [
        ("labour", [("labour", "labor")]),
        ("Labor", [("Labor", "labour")]),
        ("centres", [("centres", "centers")]),
        ("centred", [("centred", "centered")]),
        ("organise", [("organise", "organize")]),
        ("organised", [("organised", "organized")]),
        ("program", [("program", "programme")]),
        ("healthcare", [("healthcare", "health care")]),
        ("well-being", [("well-being", "wellbeing")]),
        ("organisation", [("organisation", "organization")]),
        ("redesigned", [("redesigned", "re-designed")]),
        (
            "labour OR centre OR hawker OR rent",
            [("labour", "labor"), ("centre", "center")],
        ),
        ("labour OR flats", [("labour", "labor")]),
        ("labour /p flats", [("labour", "labor")]),
    ],
)
def test_a_listed_word_also_searches_its_other_spelling(
    query: str, expected_added_form_pairs: list[tuple[str, str]]
) -> None:
    assert _get_added_form_pairs(query) == expected_added_form_pairs


# NOTE: "programme" and "organ" are words the list adds nothing to; "learned" and "hardwork" are left out of it on purpose
@pytest.mark.parametrize(
    "query",
    [
        '"labour"',
        '"labour force"',
        "flats -labour",
        "#labour",
        "labou*",
        "labour!",
        "labour /3 flats",
        "programme",
        "organ",
        "learned",
        "hardwork",
    ],
)
def test_a_search_that_keeps_its_spelling_adds_nothing(query: str) -> None:
    assert _get_added_form_pairs(f"{query} centre") == (
        [] if "/3" in query else [("centre", "center")]
    )


@pytest.mark.parametrize(
    "query",
    [
        "labour -labor",
        "labour -labors",
        "labour NOT labor",
        "labour labor",
        "labour OR labor",
        'labour "labor unions"',
        "centre -cente*",
        'healthcare "health care"',
    ],
)
def test_a_spelling_the_search_already_holds_is_not_added(query: str) -> None:
    assert _get_added_form_pairs(query) == []
    assert all(
        term.added_terms == ()
        for group in get_search_query_groups(query)
        for term in group.terms
    )


@pytest.mark.parametrize("query", ["redesignated", "redesignation", "re-designated"])
def test_another_word_with_the_same_stem_adds_nothing(query: str) -> None:
    assert _get_added_form_pairs(query) == []


@pytest.mark.parametrize(
    "query",
    [
        "(healthcare OR childcare) (centre OR online) (percent OR wellbeing)",
        "labour OR centre OR hawker OR rent OR flats",
    ],
)
def test_a_search_of_more_than_four_alternatives_keeps_every_word_as_typed(
    query: str,
) -> None:
    assert _get_added_form_pairs(query) == []


@pytest.mark.parametrize(
    ("query", "expected_added_form_count"),
    [
        ("healthcare preschool percent childcare", 4),
        ("healthcare preschool percent childcare carpark", 0),
        ("(healthcare OR childcare) (preschool OR percent) labour", 0),
        ("(government OR minister) healthcare labour", 2),
    ],
)
def test_a_search_of_more_than_four_two_word_spellings_keeps_every_word_as_typed(
    query: str, expected_added_form_count: int
) -> None:
    assert len(get_added_forms(query)) == expected_added_form_count


@pytest.mark.parametrize(
    ("typed_word", "is_added_form_more_common"),
    [
        ("labor", True),
        ("labour", False),
        ("organisation", False),
        ("organization", True),
        ("wellbeing", True),
        ("well-being", False),
        ("program", True),
        ("healthcare", False),
        ("privatization", True),
        ("finalize", True),
        ("authorize", True),
        ("criticize", True),
        ("globalization", True),
        ("whistleblower", True),
    ],
)
def test_an_added_form_says_whether_it_is_the_more_common_one(
    typed_word: str, is_added_form_more_common: bool
) -> None:
    assert [
        added_form.is_added_form_more_common
        for added_form in get_added_forms(typed_word)
    ] == [is_added_form_more_common]


def test_a_british_word_whose_american_twin_is_not_listed_has_no_added_form() -> None:
    assert get_added_forms("privatisation") == ()


def test_rows_that_share_a_typed_word_hold_the_same_paragraph_counts() -> None:
    typed_word_and_count_pairs = {
        (
            typed_word,
            spelling_variant.typed_paragraph_count,
            spelling_variant.added_paragraph_count,
        )
        for spelling_variant in SPELLING_VARIANTS
        for typed_word in spelling_variant.typed_words.split()
    }

    typed_words = [typed_word for typed_word, _, _ in typed_word_and_count_pairs]
    assert len(typed_words) == len(set(typed_words))


def test_every_listed_word_has_one_name_in_the_other_spelling() -> None:
    typed_words = [spelling_name.typed_word for spelling_name in SPELLING_NAMES]

    assert len(typed_words) == len(set(typed_words))
    assert set(typed_words) == {
        typed_word
        for spelling_variant in SPELLING_VARIANTS
        for typed_word in spelling_variant.typed_words.split()
    }
    assert all(
        spelling_name.other_spelling != spelling_name.typed_word
        for spelling_name in SPELLING_NAMES
    )


def test_report_search_counts_a_word_once_whichever_spelling_a_report_holds() -> None:
    query = "hawker rent labour"

    assert get_report_search_websearch_queries(query) == (
        "hawker",
        "rent",
        "labour",
        "labor",
    )
    group = get_report_search_groups(query, _LABOUR_TSQUERY_TEXTS)[0]
    assert len(group.counted_units) == 3
    assert group.required_units == ()
    assert group.min_counted_unit_count == 2
    assert [unit.lexemes for unit in group.counted_units[2].form_units] == [
        ("labour",),
        ("labor",),
    ]
