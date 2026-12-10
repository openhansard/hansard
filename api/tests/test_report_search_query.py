import pytest

from utils.search_query import (
    ReportSearchGroup,
    ReportSearchUnit,
    get_report_search_groups,
    get_report_search_websearch_queries,
)

# NOTE: what websearch_to_tsquery('english', ...) returns for each reading, so these tests need no database
_WEBSEARCH_QUERY_TO_TSQUERY_TEXT = {
    "hawker": "'hawker'",
    "rent": "'rent'",
    "increase": "'increas'",
    "stall": "'stall'",
    "market": "'market'",
    "grants": "'grant'",
    "tax": "'tax'",
    "law": "'law'",
    "fiduciary": "'fiduciari'",
    "duty": "'duti'",
    "trust": "'trust'",
    "charitable": "'charit'",
    "crim!": "'crim'",
    "R&D": "'r' <-> 'd'",
    "e-commerce": "'e-commerc' <-> 'e' <-> 'commerc'",
    '"rent increase"': "'rent' <-> 'increas'",
    "the": "",
    "of": "",
}


def _describe_units(
    units: tuple[ReportSearchUnit, ...],
) -> list[tuple[tuple[str, ...], bool]]:
    return [(unit.lexemes, unit.is_paragraph_scoped) for unit in units]


def _get_only_group(query: str) -> ReportSearchGroup:
    groups = get_report_search_groups(query, _WEBSEARCH_QUERY_TO_TSQUERY_TEXT)
    assert len(groups) == 1
    return groups[0]


def test_no_words_give_one_group_that_finds_every_report() -> None:
    group = _get_only_group("")

    assert group.counted_units == ()
    assert group.required_units == ()
    assert group.excluded_units == ()
    assert group.min_counted_unit_count == 0


def test_words_that_are_all_stop_words_give_no_group() -> None:
    assert get_report_search_groups("the of", _WEBSEARCH_QUERY_TO_TSQUERY_TEXT) == ()


@pytest.mark.parametrize(
    ("query", "expected_min_counted_unit_count"),
    [
        ("hawker", 1),
        ("hawker rent", 2),
        ("hawker rent increase", 2),
        ("hawker rent increase stall", 3),
        ("the hawker rent", 2),
    ],
)
def test_most_of_the_counted_words_is_more_than_half(
    query: str, expected_min_counted_unit_count: int
) -> None:
    assert _get_only_group(query).min_counted_unit_count == (
        expected_min_counted_unit_count
    )


def test_plain_words_count_on_the_report_vector() -> None:
    group = _get_only_group("hawker rent increase")

    assert _describe_units(group.counted_units) == [
        (("hawker",), False),
        (("rent",), False),
        (("increas",), False),
    ]
    assert group.required_units == ()


def test_a_typed_and_moves_its_words_out_of_the_count() -> None:
    group = _get_only_group("hawker AND rent increase")

    assert _describe_units(group.counted_units) == [(("increas",), False)]
    assert _describe_units(group.required_units) == [
        (("hawker",), False),
        (("rent",), False),
    ]
    assert group.min_counted_unit_count == 1


@pytest.mark.parametrize(
    ("query", "expected_required_units"),
    [
        ('"rent increase" hawker', [(("increas", "rent"), True)]),
        ("crim! law", [(("crim",), True)]),
    ],
)
def test_a_quoted_phrase_or_a_wildcard_is_required_in_one_paragraph(
    query: str, expected_required_units: list[tuple[tuple[str, ...], bool]]
) -> None:
    group = _get_only_group(query)

    assert _describe_units(group.required_units) == expected_required_units
    assert len(group.counted_units) == 1


@pytest.mark.parametrize("query", ["R&D grants", "e-commerce tax"])
def test_a_word_read_as_a_phrase_counts_in_one_paragraph(query: str) -> None:
    group = _get_only_group(query)

    assert [unit.is_paragraph_scoped for unit in group.counted_units] == [
        True,
        False,
    ]


def test_connectors_that_share_a_word_are_one_required_unit() -> None:
    group = _get_only_group("fiduciary /3 duty /5 trust")

    assert group.counted_units == ()
    assert len(group.required_units) == 1
    assert group.required_units[0].lexemes == ("duti", "fiduciari", "trust")
    assert len(group.required_units[0].proximities) == 2
    assert group.required_units[0].is_paragraph_scoped


def test_a_negated_connector_is_a_required_unit() -> None:
    group = _get_only_group("trust NOT w/5 charitable")

    assert _describe_units(group.required_units) == [(("trust",), True)]
    assert group.required_units[0].proximities[0].is_negated


@pytest.mark.parametrize(
    ("query", "expected_is_paragraph_scoped"),
    [("hawker -stall", False), ('hawker -"rent increase"', True)],
)
def test_an_excluded_word_is_checked_on_the_report_and_a_phrase_on_paragraphs(
    query: str, expected_is_paragraph_scoped: bool
) -> None:
    group = _get_only_group(query)

    assert _describe_units(group.counted_units) == [(("hawker",), False)]
    assert [unit.is_paragraph_scoped for unit in group.excluded_units] == [
        expected_is_paragraph_scoped
    ]


def test_each_or_alternative_is_its_own_group() -> None:
    groups = get_report_search_groups(
        "hawker OR market rent", _WEBSEARCH_QUERY_TO_TSQUERY_TEXT
    )

    assert [_describe_units(group.counted_units) for group in groups] == [
        [(("hawker",), False), (("rent",), False)],
        [(("market",), False), (("rent",), False)],
    ]


def test_an_excluded_word_is_read_without_its_minus_sign() -> None:
    assert get_report_search_websearch_queries('hawker -stall -"rent increase"') == (
        "hawker",
        "stall",
        '"rent increase"',
    )
