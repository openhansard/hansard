from dataclasses import replace
from datetime import date
from typing import Optional

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session, select

from crud.report_search import CRUDReportSearch, _get_match_filters
from database.engine import search_engine
from database.report_search_fact import ReportSearchFact
from enums import ReportTypeGroup, SearchSort
from middleware import response_cache
from services import search as search_service
from services.search import _is_phrase_alone
from utils.search_query import (
    ReportSearchGroup,
    ReportSearchUnit,
    get_report_search_groups,
)

# NOTE: what websearch_to_tsquery('english', ...) returns for each query, so these tests need no database
_WEBSEARCH_QUERY_TO_TSQUERY_TEXT = {
    '"prime minister"': "'prime' <-> 'minist'",
    '"finance minister"': "'financ' <-> 'minist'",
    "tax": "'tax'",
    "prime": "'prime'",
    "minister": "'minist'",
}
_PAGE_SIZE = 20
_HEAD_REPORT_COUNT = 60
_CANDIDATE_COUNT = 3_000
# NOTE: a report whose title holds the phrase and whose paragraphs do not, in the desktop copy
_TITLE_ONLY_REPORT_ID = 11_298


def _get_groups(query: str) -> tuple[ReportSearchGroup, ...]:
    return get_report_search_groups(query, _WEBSEARCH_QUERY_TO_TSQUERY_TEXT)


@pytest.mark.parametrize("query", ['"prime minister"', '"finance minister"'])
def test_one_phrase_alone_ranks_first(query: str) -> None:
    assert _is_phrase_alone(_get_groups(query), None)


@pytest.mark.parametrize(
    "query",
    [
        '"prime minister" tax',
        '"prime minister" NOT tax',
        '"prime minister" OR tax',
        '"prime minister" /3 tax',
        '"prime minister" "finance minister"',
        "prime minister",
        "tax",
    ],
)
def test_any_other_shape_stays_on_the_full_check(query: str) -> None:
    assert not _is_phrase_alone(_get_groups(query), None)


def test_a_person_stays_on_the_full_check() -> None:
    assert not _is_phrase_alone(_get_groups('"prime minister"'), [255])


def _get_required_unit_filters(group: ReportSearchGroup) -> list:
    candidates = (
        select(  # pyright: ignore[reportCallIssue]
            ReportSearchFact.report_id,
            ReportSearchFact.title_tsv,
            ReportSearchFact.title,
        )
        .offset(0)
        .subquery()
    )
    return _get_match_filters(group, candidates, None, None, True)


def test_a_group_that_skips_the_wording_check_keeps_every_candidate() -> None:
    group = _get_groups('"prime minister"')[0]

    assert len(_get_required_unit_filters(group)) == 1
    assert (
        _get_required_unit_filters(
            replace(group, is_required_wording_check_skipped=True)
        )
        == []
    )


def test_a_group_that_skips_the_wording_check_still_leaves_out_an_excluded_phrase() -> (
    None
):
    group = _get_groups('"prime minister" NOT "finance minister"')[0]

    filters = _get_required_unit_filters(
        replace(group, is_required_wording_check_skipped=True)
    )

    assert len(filters) == 1


class _FakeReportSearch:
    # NOTE: stands in for the CRUD class, with the reports that hold the phrase and each report's length
    confirmed_report_ids: set[int] = set()
    checked_report_ids: list[list[int]] = []
    checked_units: list[ReportSearchUnit] = []
    whole_check_groups: list[tuple[ReportSearchGroup, ...]] = []

    def __init__(self, session: Session):
        self.session = session

    def get_report_id_to_character_count_by_report_ids(
        self, report_ids: list[int]
    ) -> dict[int, int]:
        return {report_id: report_id * 10 for report_id in report_ids}

    def get_all_report_ids_by_report_ids_and_report_search_unit(
        self, report_ids: list[int], unit: ReportSearchUnit
    ) -> list[int]:
        self.checked_report_ids.append(list(report_ids))
        self.checked_units.append(unit)
        return [
            report_id
            for report_id in report_ids
            if report_id in self.confirmed_report_ids
        ]

    def get_all_report_ids_by_report_search_groups_filtered(
        self, report_search_groups: tuple[ReportSearchGroup, ...], *arguments: object
    ) -> list[int]:
        self.whole_check_groups.append(report_search_groups)
        # NOTE: newest first, which is not the order of the ranking, so a page cannot come from this order
        return sorted(self.confirmed_report_ids, reverse=True)


def _route(
    monkeypatch: pytest.MonkeyPatch,
    candidate_count: int,
    confirmed_report_ids: set[int],
    offset: int = 0,
    parliament_number: Optional[int] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    report_type: Optional[ReportTypeGroup] = None,
    report_ids: Optional[list[int]] = None,
) -> search_service.ReportMatchIds:
    _FakeReportSearch.confirmed_report_ids = confirmed_report_ids
    _FakeReportSearch.checked_report_ids = []
    _FakeReportSearch.checked_units = []
    _FakeReportSearch.whole_check_groups = []
    monkeypatch.setattr(search_service, "CRUDReportSearch", _FakeReportSearch)
    ranked = search_service.ReportMatchIds(
        report_ids=list(range(1, candidate_count + 1)), match_count=None
    )
    ranking_groups = []

    def rank(
        groups: tuple[ReportSearchGroup, ...], *arguments: object
    ) -> search_service.ReportMatchIds:
        ranking_groups.append(groups)
        return ranked

    monkeypatch.setattr(search_service, "_get_report_words_match_ids", rank)
    matched = search_service._get_phrase_rank_first_match_ids(
        _get_groups('"prime minister"'),
        parliament_number,
        date_from,
        date_to,
        report_type,
        None,
        [],
        report_ids,
        SearchSort.RELEVANCE,
        _PAGE_SIZE + 1,
        offset,
        None,  # pyright: ignore[reportArgumentType]
    )
    assert matched is not None
    assert all(
        group.is_required_wording_check_skipped
        for groups in ranking_groups
        for group in groups
    )
    return matched


def _get_expected_page(
    confirmed_report_ids: set[int], candidate_count: int, offset: int = 0
) -> list[int]:
    return [
        report_id
        for report_id in range(1, candidate_count + 1)
        if report_id in confirmed_report_ids
    ][offset : offset + _PAGE_SIZE + 1]


def test_enough_confirmed_reports_answer_the_page_and_the_capped_count(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confirmed = {
        report_id for report_id in range(1, _CANDIDATE_COUNT + 1) if report_id % 4
    }

    matched = _route(monkeypatch, _CANDIDATE_COUNT, confirmed)

    assert matched.report_ids == _get_expected_page(confirmed, _CANDIDATE_COUNT)
    assert matched.match_count == search_service._MAX_COUNTED_MATCHES + 1
    assert len(_FakeReportSearch.checked_report_ids) == 2
    assert _FakeReportSearch.whole_check_groups == []


def test_1000_or_fewer_candidates_are_checked_once_over_the_live_match(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    candidate_count = search_service._MAX_COUNTED_MATCHES
    confirmed = {
        report_id for report_id in range(1, candidate_count + 1) if report_id % 3
    }

    matched = _route(monkeypatch, candidate_count, confirmed)

    assert matched.report_ids == _get_expected_page(confirmed, candidate_count)
    assert matched.match_count == len(confirmed)
    assert _FakeReportSearch.checked_report_ids == []
    assert len(_FakeReportSearch.whole_check_groups) == 1
    assert not _FakeReportSearch.whole_check_groups[0][
        0
    ].is_required_wording_check_skipped


def test_a_head_with_too_few_confirmed_reports_finishes_from_the_ranking(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confirmed = {
        *range(1, _PAGE_SIZE),
        *range(_HEAD_REPORT_COUNT + 1, _CANDIDATE_COUNT + 1),
    }

    matched = _route(monkeypatch, _CANDIDATE_COUNT, confirmed)

    assert matched.report_ids == _get_expected_page(confirmed, _CANDIDATE_COUNT)
    assert matched.match_count == search_service._MAX_COUNTED_MATCHES + 1
    assert len(_FakeReportSearch.checked_report_ids) == 1
    assert len(_FakeReportSearch.whole_check_groups) == 1


def test_a_low_hit_rate_finishes_from_the_ranking_with_the_exact_count(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confirmed = {
        report_id for report_id in range(1, _CANDIDATE_COUNT + 1) if report_id % 3 == 0
    }

    matched = _route(monkeypatch, _CANDIDATE_COUNT, confirmed)

    assert matched.report_ids == _get_expected_page(confirmed, _CANDIDATE_COUNT)
    assert matched.match_count == search_service._MAX_COUNTED_MATCHES
    assert len(_FakeReportSearch.checked_report_ids) == 1
    assert len(_FakeReportSearch.whole_check_groups) == 1


def test_unchecked_reports_are_not_counted_as_confirmed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confirmed = {report_id for report_id in range(1, 700) if report_id % 4}

    matched = _route(monkeypatch, _CANDIDATE_COUNT, confirmed)

    assert matched.match_count == len(confirmed)
    assert len(_FakeReportSearch.checked_report_ids) == 2
    assert len(_FakeReportSearch.whole_check_groups) == 1


def test_the_second_batch_holds_the_shortest_reports_the_first_left(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confirmed = {
        report_id for report_id in range(1, _CANDIDATE_COUNT + 1) if report_id % 4
    }

    _route(monkeypatch, _CANDIDATE_COUNT, confirmed)

    first_batch, second_batch = _FakeReportSearch.checked_report_ids
    assert first_batch[:_HEAD_REPORT_COUNT] == list(range(1, _HEAD_REPORT_COUNT + 1))
    assert second_batch[0] == len(first_batch) + 1
    assert not set(first_batch) & set(second_batch)


def test_a_later_page_reads_the_ranking_past_the_head(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confirmed = {
        report_id for report_id in range(1, _CANDIDATE_COUNT + 1) if report_id % 4
    }

    matched = _route(monkeypatch, _CANDIDATE_COUNT, confirmed, _PAGE_SIZE)

    assert matched.report_ids == _get_expected_page(
        confirmed, _CANDIDATE_COUNT, _PAGE_SIZE
    )
    assert matched.match_count == search_service._MAX_COUNTED_MATCHES + 1
    assert _FakeReportSearch.checked_report_ids == []
    assert len(_FakeReportSearch.whole_check_groups) == 1


def test_a_page_past_the_last_match_is_empty_with_the_exact_count(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    matched = _route(monkeypatch, 30, {1, 2, 3}, _PAGE_SIZE)

    assert matched.report_ids == []
    assert matched.match_count == 3


def test_a_filtered_search_with_few_candidates_checks_only_those_candidates(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    candidate_count = search_service._PHRASE_MAX_FILTERED_CANDIDATE_COUNT
    # NOTE: a third of the candidates hold the phrase, which fails the short cut's hit rate, so the finish runs
    confirmed = {
        report_id for report_id in range(1, candidate_count + 1) if report_id % 3 == 0
    }

    matched = _route(monkeypatch, candidate_count, confirmed, parliament_number=14)

    assert matched.report_ids == _get_expected_page(confirmed, candidate_count)
    assert matched.match_count == search_service._MAX_COUNTED_MATCHES + 1
    assert _FakeReportSearch.checked_report_ids[-1] == list(
        range(1, candidate_count + 1)
    )
    assert _FakeReportSearch.whole_check_groups == []


def test_a_filtered_search_with_too_many_candidates_runs_the_whole_check(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    candidate_count = search_service._PHRASE_MAX_FILTERED_CANDIDATE_COUNT + 1
    confirmed = {
        report_id for report_id in range(1, candidate_count + 1) if report_id % 3 == 0
    }

    matched = _route(monkeypatch, candidate_count, confirmed, parliament_number=14)

    assert matched.report_ids == _get_expected_page(confirmed, candidate_count)
    assert len(_FakeReportSearch.whole_check_groups) == 1


def test_an_unfiltered_search_with_few_candidates_runs_the_whole_check(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    matched = _route(monkeypatch, 30, {1, 2, 3})

    assert matched.report_ids == [1, 2, 3]
    assert _FakeReportSearch.checked_report_ids == []
    assert len(_FakeReportSearch.whole_check_groups) == 1


def test_a_filtered_search_with_no_candidates_has_no_match(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    matched = _route(monkeypatch, 0, set(), parliament_number=14)

    assert matched.report_ids == []
    assert matched.match_count == 0
    assert _FakeReportSearch.whole_check_groups == []


def test_a_later_page_of_a_filtered_search_comes_from_the_checked_candidates(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confirmed = {report_id for report_id in range(1, 60) if report_id % 2}

    matched = _route(monkeypatch, 100, confirmed, _PAGE_SIZE, parliament_number=14)

    assert matched.report_ids == _get_expected_page(confirmed, 100, _PAGE_SIZE)
    assert matched.match_count == len(confirmed)
    assert _FakeReportSearch.whole_check_groups == []


@pytest.mark.parametrize(
    "filters",
    [
        {"parliament_number": 14},
        {"date_from": date(2015, 1, 1)},
        {"date_to": date(2020, 12, 31)},
        {"report_type": ReportTypeGroup.QUESTION},
        {"report_ids": [5, 6]},
    ],
)
def test_each_filter_alone_checks_the_phrase_on_the_candidates_only(
    monkeypatch: pytest.MonkeyPatch, filters: dict
) -> None:
    matched = _route(monkeypatch, 3, {1, 3}, **filters)

    assert matched.report_ids == [1, 3]
    assert _FakeReportSearch.checked_report_ids == [[1, 2, 3]]
    assert _FakeReportSearch.checked_units == [
        _get_groups('"prime minister"')[0].required_units[0]
    ]
    assert _FakeReportSearch.whole_check_groups == []


def test_a_report_removed_after_the_ranking_does_not_break_the_short_cut(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confirmed = {
        report_id for report_id in range(1, _CANDIDATE_COUNT + 1) if report_id % 4
    }
    real_get_lengths = _FakeReportSearch.get_report_id_to_character_count_by_report_ids
    monkeypatch.setattr(
        _FakeReportSearch,
        "get_report_id_to_character_count_by_report_ids",
        lambda self, report_ids: {
            report_id: length
            for report_id, length in real_get_lengths(self, report_ids).items()
            if report_id != _HEAD_REPORT_COUNT + 5
        },
    )

    matched = _route(monkeypatch, _CANDIDATE_COUNT, confirmed)

    assert matched.report_ids == _get_expected_page(confirmed, _CANDIDATE_COUNT)


def test_the_ranking_and_the_whole_check_get_the_search_own_filters_and_sort(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _FakeReportSearch.confirmed_report_ids = {1, 2, 3}
    _FakeReportSearch.whole_check_groups = []
    whole_check_arguments: list[tuple] = []
    ranking_arguments: list[tuple] = []

    def get_whole_check(
        self: _FakeReportSearch,
        groups: tuple[ReportSearchGroup, ...],
        *arguments: object,
    ) -> list[int]:
        whole_check_arguments.append(arguments)
        return [1, 2, 3]

    def rank(
        groups: tuple[ReportSearchGroup, ...], *arguments: object
    ) -> search_service.ReportMatchIds:
        ranking_arguments.append(arguments)
        return search_service.ReportMatchIds(
            report_ids=list(
                range(1, search_service._PHRASE_MAX_FILTERED_CANDIDATE_COUNT + 2)
            ),
            match_count=None,
        )

    monkeypatch.setattr(
        _FakeReportSearch,
        "get_all_report_ids_by_report_search_groups_filtered",
        get_whole_check,
    )
    monkeypatch.setattr(search_service, "CRUDReportSearch", _FakeReportSearch)
    monkeypatch.setattr(search_service, "_get_report_words_match_ids", rank)
    filters = (
        14,
        date(2010, 1, 1),
        date(2015, 12, 31),
        ReportTypeGroup.QUESTION,
        None,
        [7, 8],
        [5, 6],
    )

    search_service._get_phrase_rank_first_match_ids(
        _get_groups('"prime minister"'),
        *filters,
        SearchSort.OLDEST,
        _PAGE_SIZE + 1,
        0,
        None,  # pyright: ignore[reportArgumentType]
    )

    assert ranking_arguments[0][:7] == filters
    assert ranking_arguments[0][7] == SearchSort.OLDEST
    assert whole_check_arguments[0][:7] == filters
    assert (
        whole_check_arguments[0][7]
        == search_service._REPORT_MATCH_MAX_PREFILTER_COMBINATION_COUNT
    )


def _get_phrase_body(
    api_client: TestClient,
    sort: SearchSort,
    query: str = '"prime minister"',
    page: int = 1,
) -> dict:
    response = api_client.get(
        "/search/report-matches",
        params={"q": query, "sort": sort.value, "page": page},
    )
    assert response.status_code == status.HTTP_200_OK
    return response.json()


@pytest.mark.database
@pytest.mark.speech_rows
@pytest.mark.parametrize("sort", list(SearchSort))
def test_a_phrase_ranked_first_answers_what_the_full_check_answers(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch, sort: SearchSort
) -> None:
    check_count = []
    real_check = (
        CRUDReportSearch.get_all_report_ids_by_report_ids_and_report_search_unit
    )

    def count_check(*arguments: object) -> list[int]:
        check_count.append(1)
        return real_check(*arguments)  # pyright: ignore[reportArgumentType]

    monkeypatch.setattr(
        CRUDReportSearch,
        "get_all_report_ids_by_report_ids_and_report_search_unit",
        count_check,
    )
    ranked_first = _get_phrase_body(api_client, sort)
    monkeypatch.setattr(response_cache, "_cache_key_to_cached_response", {})
    monkeypatch.setattr(search_service, "_is_phrase_alone", lambda *arguments: False)
    full_check = _get_phrase_body(api_client, sort)

    assert len(check_count) == 2
    assert ranked_first == full_check
    assert ranked_first["is_total_capped"]
    assert ranked_first["has_next_page"]


@pytest.mark.database
@pytest.mark.speech_rows
@pytest.mark.parametrize("sort", list(SearchSort))
@pytest.mark.parametrize("page", [1, 2])
def test_a_phrase_finished_from_the_ranking_answers_what_the_full_check_answers(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch, sort: SearchSort, page: int
) -> None:
    # NOTE: this phrase fails the short cut in the desktop copy, so the page comes from the ranking and one check of every candidate
    query = '"public housing"'
    finished = _get_phrase_body(api_client, sort, query, page)
    monkeypatch.setattr(response_cache, "_cache_key_to_cached_response", {})
    monkeypatch.setattr(search_service, "_is_phrase_alone", lambda *arguments: False)
    full_check = _get_phrase_body(api_client, sort, query, page)

    assert finished == full_check
    assert finished["results"]


@pytest.mark.database
@pytest.mark.speech_rows
@pytest.mark.parametrize("sort", list(SearchSort))
@pytest.mark.parametrize("page", [1, 2])
def test_a_filtered_phrase_checked_on_its_candidates_answers_what_the_full_check_answers(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch, sort: SearchSort, page: int
) -> None:
    query = '"public housing"'
    params = {"parliament_number": 14}
    check_count = []
    real_check = (
        CRUDReportSearch.get_all_report_ids_by_report_ids_and_report_search_unit
    )

    def count_check(*arguments: object) -> list[int]:
        check_count.append(1)
        return real_check(*arguments)  # pyright: ignore[reportArgumentType]

    monkeypatch.setattr(
        CRUDReportSearch,
        "get_all_report_ids_by_report_ids_and_report_search_unit",
        count_check,
    )

    def get_body() -> dict:
        response = api_client.get(
            "/search/report-matches",
            params={"q": query, "sort": sort.value, "page": page, **params},
        )
        assert response.status_code == status.HTTP_200_OK
        return response.json()

    checked_on_candidates = get_body()
    monkeypatch.setattr(response_cache, "_cache_key_to_cached_response", {})
    monkeypatch.setattr(search_service, "_is_phrase_alone", lambda *arguments: False)
    full_check = get_body()

    assert check_count
    assert checked_on_candidates == full_check
    assert checked_on_candidates["results"]


@pytest.mark.database
@pytest.mark.speech_rows
def test_a_phrase_found_only_in_a_title_is_confirmed() -> None:
    with Session(search_engine) as session:
        groups = search_service.get_report_search_groups(
            '"prime minister"',
            search_service._get_websearch_query_to_tsquery_text(
                '"prime minister"', session
            ),
        )

        report_ids = CRUDReportSearch(
            session
        ).get_all_report_ids_by_report_ids_and_report_search_unit(
            [_TITLE_ONLY_REPORT_ID], groups[0].required_units[0]
        )

    assert report_ids == [_TITLE_ONLY_REPORT_ID]
