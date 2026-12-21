from dataclasses import replace
from typing import Optional

import pytest
from sqlalchemy import Select
from sqlalchemy.dialects import postgresql

from crud.report_search import CRUDReportSearch, _get_word_list_wildcard_units
from utils.search_query import (
    ReportSearchGroup,
    get_report_search_groups,
    is_wildcard_matching_stop_word,
)

# NOTE: what websearch_to_tsquery('english', ...) returns for each root, so these tests need no database
_WEBSEARCH_QUERY_TO_TSQUERY_TEXT = {
    "the!": "'the'",
    "whe!": "'whe'",
    "you!": "'you'",
    "int!": "'int'",
    "govern!": "'govern'",
    "employ!": "'employ'",
    "capabilit!": "'capabilit'",
    "disabilit!": "'disabilit'",
    "levy": "'levi'",
    "foreign": "'foreign'",
    "minister": "'minist'",
    "housing": "'hous'",
    "school": "'school'",
    '"foreign minister"': "'foreign' <-> 'minist'",
}
_STOP_WORD_ROOTS = ("the!", "whe!", "you!", "int!")


class _OneRowResult:
    def __init__(self, row: tuple[int, int, int]):
        self._row = row

    def one(self) -> tuple[int, int, int]:
        return self._row

    def all(self) -> list[int]:
        return []


class _CountingSession:
    # NOTE: stands in for a session whose word list holds these (clean, other, unlisted word) counts for each wildcard, in the order the routing asks
    def __init__(self, rows: list[tuple[int, int, int]]):
        self._rows = rows
        self.statement_count = 0
        self.last_statement: Optional[Select] = None

    def exec(self, statement: Select) -> _OneRowResult:
        row = self._rows[min(self.statement_count, len(self._rows) - 1)]
        self.statement_count += 1
        self.last_statement = statement
        return _OneRowResult(row)

    def execute(self, statement: Select) -> _OneRowResult:
        return self.exec(statement)


def _get_only_group(query: str) -> ReportSearchGroup:
    groups = get_report_search_groups(query, _WEBSEARCH_QUERY_TO_TSQUERY_TEXT)
    assert len(groups) == 1
    return groups[0]


def _is_word_list_skipped(
    query: str,
    rows: list[tuple[int, int, int]],
    membership_ids: Optional[list[int]] = None,
) -> tuple[bool, int]:
    session = _CountingSession(rows)
    is_skipped = CRUDReportSearch(session)._is_word_list_skipped(  # pyright: ignore[reportArgumentType]
        _get_only_group(query), membership_ids
    )
    return is_skipped, session.statement_count


@pytest.mark.parametrize(
    ("query", "expected_is_stop_word_root"),
    [
        ("the!", True),
        ("whe!", True),
        ("you!", True),
        ("int!", True),
        ("govern!", False),
        ("employ!", False),
        ("capabilit!", False),
    ],
)
def test_a_root_that_starts_a_stop_word_is_a_stop_word_root(
    query: str, expected_is_stop_word_root: bool
) -> None:
    term = _get_only_group(query).required_units[0].terms[0]

    assert is_wildcard_matching_stop_word(term) == expected_is_stop_word_root


@pytest.mark.parametrize("query", _STOP_WORD_ROOTS)
def test_a_stop_word_root_stays_on_the_old_read(query: str) -> None:
    assert _get_word_list_wildcard_units(_get_only_group(query), None) == []


@pytest.mark.parametrize(
    "query", ["govern!", "capabilit!", "govern! NOT employ!", "employ! NOT foreign"]
)
def test_a_wildcard_with_a_left_out_word_can_read_the_word_list(query: str) -> None:
    assert len(_get_word_list_wildcard_units(_get_only_group(query), None)) == 1


@pytest.mark.parametrize(
    "query",
    [
        "employ! levy",
        "levy govern!",
        "govern! levy foreign",
        "govern! levy housing school",
    ],
)
def test_plain_words_beside_the_wildcard_can_read_the_word_list(query: str) -> None:
    assert len(_get_word_list_wildcard_units(_get_only_group(query), None)) == 1


@pytest.mark.parametrize(
    "query",
    [
        "govern! levy NOT foreign",
        "govern! employ! levy",
        "govern! AND levy",
        'govern! "foreign minister"',
        "levy foreign",
    ],
)
def test_a_wildcard_beside_a_left_out_word_a_second_wildcard_or_a_phrase_keeps_the_old_read(
    query: str,
) -> None:
    assert _get_word_list_wildcard_units(_get_only_group(query), None) == []


def test_a_person_search_keeps_the_old_read() -> None:
    group = _get_only_group("govern!")

    assert _get_word_list_wildcard_units(group, [1]) == []
    assert _get_word_list_wildcard_units(_get_only_group("govern! levy"), [1]) == []


def test_a_group_the_routing_skipped_keeps_the_old_read() -> None:
    group = replace(_get_only_group("govern!"), is_word_list_skipped=True)

    assert _get_word_list_wildcard_units(group, None) == []


def test_a_root_whose_words_all_pass_the_prefilter_and_stand_plain_reads_the_word_list() -> (
    None
):
    assert _is_word_list_skipped("govern!", [(100, 5, 0)]) == (False, 1)


def test_a_root_held_mostly_beside_a_mark_keeps_the_old_read() -> None:
    assert _is_word_list_skipped("govern!", [(5, 100, 0)]) == (True, 1)


def test_a_root_with_a_word_the_prefilter_misses_keeps_the_old_read() -> None:
    assert _is_word_list_skipped("capabilit!", [(100, 5, 1)]) == (True, 1)


def test_an_excluded_root_with_a_word_the_prefilter_misses_keeps_the_old_read() -> None:
    assert _is_word_list_skipped(
        "employ! NOT disabilit!", [(100, 5, 0), (3, 0, 2)]
    ) == (
        True,
        2,
    )


def test_an_excluded_root_held_mostly_beside_a_mark_alone_does_not_keep_the_old_read() -> (
    None
):
    assert _is_word_list_skipped(
        "employ! NOT disabilit!", [(100, 5, 0), (3, 90, 0)]
    ) == (
        False,
        2,
    )


def test_a_group_the_word_list_cannot_answer_asks_the_word_list_nothing() -> None:
    assert _is_word_list_skipped("the!", []) == (False, 0)


def test_a_filtered_plain_word_or_a_list_wildcard_reads_the_facts_and_the_word_list() -> (
    None
):
    session = _CountingSession([(100, 5, 0)])
    crud = CRUDReportSearch(session)  # pyright: ignore[reportArgumentType]
    crud.get_all_report_ids_by_report_search_groups_filtered_by_relevance(
        report_search_groups=get_report_search_groups(
            "minister OR govern!", _WEBSEARCH_QUERY_TO_TSQUERY_TEXT
        ),
        parliament_number=14,
        date_from=None,
        date_to=None,
        report_type=None,
        membership_ids=None,
        excluded_report_ids=[],
        report_ids=None,
        term_frequency_saturation=1.2,
        length_normalization=0.75,
        title_mention_bonus=1,
        max_character_count=1_000_000,
        max_prefilter_combination_count=10,
        limit=20,
        offset=0,
    )

    assert session.last_statement is not None
    sql = str(session.last_statement.compile(dialect=postgresql.dialect()))
    assert "filtered_facts" in sql
    assert "report_search_wildcard_word" in sql


def _get_ranking_sql(
    query: str,
    rows: list[tuple[int, int, int]],
    parliament_number: Optional[int],
    membership_ids: Optional[list[int]] = None,
) -> str:
    session = _CountingSession(rows)
    crud = CRUDReportSearch(session)  # pyright: ignore[reportArgumentType]
    crud.get_all_report_ids_by_report_search_groups_filtered_by_relevance(
        report_search_groups=get_report_search_groups(
            query, _WEBSEARCH_QUERY_TO_TSQUERY_TEXT
        ),
        parliament_number=parliament_number,
        date_from=None,
        date_to=None,
        report_type=None,
        membership_ids=membership_ids,
        excluded_report_ids=[],
        report_ids=None,
        term_frequency_saturation=1.2,
        length_normalization=0.75,
        title_mention_bonus=1,
        max_character_count=1_000_000,
        max_prefilter_combination_count=10,
        limit=20,
        offset=0,
    )
    assert session.last_statement is not None
    return str(session.last_statement.compile(dialect=postgresql.dialect()))


@pytest.mark.parametrize("parliament_number", [None, 14])
def test_a_wildcard_beside_a_plain_word_reads_the_fact_cut_and_both_word_lists(
    parliament_number: Optional[int],
) -> None:
    sql = _get_ranking_sql("govern! levy", [(100, 5, 0)], parliament_number)

    assert "filtered_facts" in sql
    assert "report_search_word" in sql
    assert "report_search_wildcard_word" in sql
    assert "count(*) OVER ()" in sql


@pytest.mark.parametrize(
    ("query", "rows", "membership_ids"),
    [
        ("govern! levy", [(5, 100, 0)], None),
        ("govern! levy", [(100, 5, 1)], None),
        ("govern! levy NOT foreign", [(100, 5, 0)], None),
        ("govern! levy", [(100, 5, 0)], [1]),
    ],
)
def test_a_wildcard_beside_a_plain_word_the_list_cannot_answer_reads_the_report_vector(
    query: str, rows: list[tuple[int, int, int]], membership_ids: Optional[list[int]]
) -> None:
    sql = _get_ranking_sql(query, rows, 14, membership_ids)

    assert "filtered_facts" not in sql
