from contextlib import nullcontext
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
    '"that the minister"': "'minist'",
    '"finance minister"': "'financ' <-> 'minist'",
    '"café minister"': "'café' <-> 'minist'",
    "tax": "'tax'",
    "prime": "'prime'",
    "minister": "'minist'",
}
_PAGE_SIZE = 20
_BATCH_REPORT_COUNT = search_service._PHRASE_WALK_BATCH_REPORT_COUNTS[0]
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
    return _get_match_filters(group, candidates, None, None, [], True)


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
    # NOTE: stands in for the CRUD class, with the reports that hold the phrase
    confirmed_report_ids: set[int] = set()
    checked_report_ids: list[list[int]] = []
    checked_units: list[ReportSearchUnit] = []
    whole_check_groups: list[tuple[ReportSearchGroup, ...]] = []
    # NOTE: None stands for a phrase in more paragraphs than the limit
    few_paragraph_report_ids: Optional[list[int]] = None
    paragraph_filters: list[tuple] = []
    paragraph_limits: list[int] = []
    listed_only_flags: list[bool] = []

    def __init__(self, session: Session):
        self.session = session

    def get_all_report_ids_by_report_ids_and_report_search_unit_if_few_paragraphs(
        self,
        report_ids: list[int],
        unit: ReportSearchUnit,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[ReportTypeGroup],
        max_paragraph_count: int,
        is_listed_reports_only: bool,
    ) -> Optional[list[int]]:
        self.paragraph_filters.append(
            (parliament_number, date_from, date_to, report_type)
        )
        self.paragraph_limits.append(max_paragraph_count)
        self.listed_only_flags.append(is_listed_reports_only)
        return self.few_paragraph_report_ids

    def get_all_report_ids_by_report_search_groups_filtered(
        self, report_search_groups: tuple[ReportSearchGroup, ...], *arguments: object
    ) -> list[int]:
        self.whole_check_groups.append(report_search_groups)
        # NOTE: newest first, which is not the order of the ranking, so a page cannot come from this order
        return sorted(self.confirmed_report_ids, reverse=True)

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


class _FakeReportSearchWordMask:
    # NOTE: stands in for the mask table, with the reports whose bits lack what the phrase needs
    report_ids_without_phrase: list[int] = []
    read_report_id_counts: list[int] = []

    def __init__(self, session: Session):
        self.session = session

    def get_all_report_ids_by_report_ids_and_phrase_word_masks_not_matching(
        self, report_ids: list[int], phrase_word_masks: object
    ) -> list[int]:
        self.read_report_id_counts.append(len(report_ids))
        return self.report_ids_without_phrase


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
    few_paragraph_report_ids: Optional[list[int]] = None,
    query: str = '"prime minister"',
    report_ids_without_phrase: Optional[list[int]] = None,
) -> search_service.ReportMatchIds:
    _FakeReportSearchWordMask.report_ids_without_phrase = (
        report_ids_without_phrase or []
    )
    _FakeReportSearchWordMask.read_report_id_counts = []
    monkeypatch.setattr(
        search_service, "CRUDReportSearchWordMask", _FakeReportSearchWordMask
    )
    _FakeReportSearch.few_paragraph_report_ids = few_paragraph_report_ids
    _FakeReportSearch.paragraph_filters = []
    _FakeReportSearch.paragraph_limits = []
    _FakeReportSearch.listed_only_flags = []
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
        _get_groups(query),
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


def test_a_common_phrase_stops_walking_once_the_page_and_the_count_are_proved(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confirmed = {
        report_id for report_id in range(1, _CANDIDATE_COUNT + 1) if report_id % 4
    }

    matched = _route(monkeypatch, _CANDIDATE_COUNT, confirmed)

    assert matched.report_ids == _get_expected_page(confirmed, _CANDIDATE_COUNT)
    assert matched.match_count == 101
    assert matched.count_cap == 100
    assert _FakeReportSearch.checked_report_ids == [
        list(range(1, _BATCH_REPORT_COUNT + 1)),
        list(range(_BATCH_REPORT_COUNT + 1, 2 * _BATCH_REPORT_COUNT + 1)),
    ]


@pytest.mark.parametrize(
    ("offset", "count_cap"),
    [(0, 100), (20, 100), (80, 100), (81, 200), (100, 200), (400, 500), (980, 1000)],
)
def test_the_count_stops_at_the_first_hundred_above_the_pages_last_report(
    monkeypatch: pytest.MonkeyPatch, offset: int, count_cap: int
) -> None:
    candidate_count = 5_000
    confirmed = set(range(1, candidate_count + 1))

    matched = _route(monkeypatch, candidate_count, confirmed, offset)

    assert matched.report_ids == _get_expected_page(confirmed, candidate_count, offset)
    assert matched.count_cap == count_cap
    assert matched.match_count == count_cap + 1


def test_a_list_that_runs_out_before_the_goal_gives_the_exact_count(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    candidate_count = 1_200
    confirmed = {
        report_id for report_id in range(1, candidate_count + 1) if report_id % 25 == 0
    }

    matched = _route(
        monkeypatch, candidate_count, confirmed, query='"that the minister"'
    )

    assert matched.report_ids == _get_expected_page(confirmed, candidate_count)
    assert matched.match_count == len(confirmed)
    assert matched.count_cap == 100
    assert [len(ids) for ids in _FakeReportSearch.checked_report_ids] == [
        100,
        500,
        500,
        100,
    ]


def test_a_report_the_masks_drop_is_never_checked(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    dropped = [
        report_id for report_id in range(1, _CANDIDATE_COUNT + 1) if report_id % 2
    ]
    confirmed = {
        report_id for report_id in range(1, _CANDIDATE_COUNT + 1) if not report_id % 2
    }

    matched = _route(
        monkeypatch, _CANDIDATE_COUNT, confirmed, report_ids_without_phrase=dropped
    )

    assert matched.report_ids == _get_expected_page(confirmed, _CANDIDATE_COUNT)
    assert _FakeReportSearchWordMask.read_report_id_counts == [_CANDIDATE_COUNT]
    assert not set(dropped) & {
        report_id
        for report_ids in _FakeReportSearch.checked_report_ids
        for report_id in report_ids
    }


def test_the_masks_leave_a_list_of_1000_or_fewer_survivors_counted_exactly(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    survivors = set(range(1, 801))
    dropped = list(range(801, _CANDIDATE_COUNT + 1))

    matched = _route(
        monkeypatch, _CANDIDATE_COUNT, survivors, report_ids_without_phrase=dropped
    )

    assert matched.match_count == len(survivors)
    assert matched.count_cap is None
    assert _FakeReportSearch.checked_report_ids == [list(range(1, 801))]


def test_a_phrase_with_a_letter_outside_ascii_never_reads_the_masks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confirmed = set(range(1, 51))

    _route(monkeypatch, 60, confirmed, query='"café minister"')

    assert _FakeReportSearchWordMask.read_report_id_counts == []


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
    assert matched.count_cap is None
    assert _FakeReportSearch.checked_report_ids == [list(range(1, candidate_count + 1))]


def test_a_phrase_in_few_paragraphs_is_checked_in_full_with_the_exact_count(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confirmed = [2, 7, _CANDIDATE_COUNT - 5]

    matched = _route(
        monkeypatch,
        _CANDIDATE_COUNT,
        set(),
        few_paragraph_report_ids=[*confirmed, 7],
    )

    assert matched.report_ids == confirmed
    assert matched.match_count == len(confirmed)
    assert matched.count_cap is None
    assert _FakeReportSearch.paragraph_limits == [
        search_service._PHRASE_MAX_PARAGRAPH_COUNT
    ]
    assert _FakeReportSearch.checked_report_ids == []


def test_a_phrase_in_few_reports_walks_the_whole_list_in_growing_batches(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    candidate_count = 20_000
    confirmed = {2, 7, candidate_count - 5}

    matched = _route(
        monkeypatch, candidate_count, confirmed, query='"that the minister"'
    )

    assert matched.report_ids == sorted(confirmed)
    assert matched.match_count == len(confirmed)
    assert _FakeReportSearch.whole_check_groups == []
    assert [len(ids) for ids in _FakeReportSearch.checked_report_ids] == [
        100,
        500,
        2_000,
        6_000,
        6_000,
        5_400,
    ]


def test_a_walk_that_keeps_hitting_goes_on_batch_by_batch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confirmed = {
        report_id for report_id in range(1, _CANDIDATE_COUNT + 1) if report_id % 10 == 0
    }

    matched = _route(
        monkeypatch, _CANDIDATE_COUNT, confirmed, query='"that the minister"'
    )

    assert matched.match_count == 101
    # NOTE: 10 hits in the first 100 project to 910 more reports, so one batch of 500; then 410 more, so 100 at a time
    assert [len(ids) for ids in _FakeReportSearch.checked_report_ids] == [
        100,
        500,
        *[100] * 5,
    ]
    assert [
        report_id for ids in _FakeReportSearch.checked_report_ids for report_id in ids
    ] == list(range(1, 1_101))


def test_a_phrase_of_one_indexed_word_skips_the_question_of_few_paragraphs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _route(monkeypatch, _CANDIDATE_COUNT, {1, 2, 3}, query='"that the minister"')

    assert _FakeReportSearch.paragraph_limits == []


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
def test_a_filter_keeps_the_question_of_few_paragraphs_for_one_indexed_word(
    monkeypatch: pytest.MonkeyPatch, filters: dict
) -> None:
    _route(
        monkeypatch,
        _CANDIDATE_COUNT,
        {1, 2, 3},
        query='"that the minister"',
        **filters,
    )

    assert _FakeReportSearch.paragraph_limits == [
        search_service._PHRASE_MAX_PARAGRAPH_COUNT
    ]


def test_a_phrase_of_indexed_words_in_few_reports_checks_the_rest_at_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confirmed = {2, 7, _CANDIDATE_COUNT - 5}

    matched = _route(monkeypatch, _CANDIDATE_COUNT, confirmed)

    assert matched.report_ids == sorted(confirmed)
    assert matched.match_count == len(confirmed)
    # NOTE: 2 hits in 100 reports project to 5,050 reports for 101, past the 5,000 limit
    assert [len(ids) for ids in _FakeReportSearch.checked_report_ids] == [100]
    assert len(_FakeReportSearch.whole_check_groups) == 1


@pytest.mark.parametrize(
    ("candidate_count", "filters", "is_listed_reports_only"),
    [
        (2_000, {"parliament_number": 14}, True),
        (2_000, {"report_type": ReportTypeGroup.QUESTION}, True),
        (2_000, {"report_ids": [5, 6]}, True),
        (2_000, {}, False),
        (
            search_service._PHRASE_MAX_FILTERED_CANDIDATE_COUNT + 1,
            {"parliament_number": 14},
            False,
        ),
    ],
)
def test_a_filter_keeps_the_paragraph_question_to_the_listed_reports(
    monkeypatch: pytest.MonkeyPatch,
    candidate_count: int,
    filters: dict,
    is_listed_reports_only: bool,
) -> None:
    _route(monkeypatch, candidate_count, {1, 2, 3}, **filters)

    assert _FakeReportSearch.paragraph_filters == [
        (
            filters.get("parliament_number"),
            None,
            None,
            filters.get("report_type"),
        )
    ]

    assert _FakeReportSearch.listed_only_flags == [is_listed_reports_only]


def test_a_page_past_the_last_match_of_a_long_list_is_empty_with_the_exact_count(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    matched = _route(monkeypatch, _CANDIDATE_COUNT, {1, 2, 3}, _PAGE_SIZE)

    assert matched.report_ids == []
    assert matched.match_count == 3


def test_a_page_past_the_last_match_is_empty_with_the_exact_count(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    matched = _route(monkeypatch, 30, {1, 2, 3}, _PAGE_SIZE)

    assert matched.report_ids == []
    assert matched.match_count == 3


def test_a_filtered_search_with_no_candidates_has_no_match(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    matched = _route(monkeypatch, 0, set(), parliament_number=14)

    assert matched.report_ids == []
    assert matched.match_count == 0


def test_a_later_page_of_a_filtered_search_comes_from_the_checked_candidates(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confirmed = {report_id for report_id in range(1, 60) if report_id % 2}

    matched = _route(monkeypatch, 100, confirmed, _PAGE_SIZE, parliament_number=14)

    assert matched.report_ids == _get_expected_page(confirmed, 100, _PAGE_SIZE)
    assert matched.match_count == len(confirmed)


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


def test_the_ranking_gets_the_search_own_filters(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _FakeReportSearch.confirmed_report_ids = {1, 2, 3}
    ranking_arguments: list[tuple] = []

    def rank(
        groups: tuple[ReportSearchGroup, ...], *arguments: object
    ) -> search_service.ReportMatchIds:
        ranking_arguments.append(arguments)
        return search_service.ReportMatchIds(
            report_ids=list(range(1, 30)),
            match_count=None,
        )

    monkeypatch.setattr(search_service, "CRUDReportSearch", _FakeReportSearch)
    monkeypatch.setattr(
        search_service, "CRUDReportSearchWordMask", _FakeReportSearchWordMask
    )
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
        SearchSort.RELEVANCE,
        _PAGE_SIZE + 1,
        0,
        None,  # pyright: ignore[reportArgumentType]
    )

    assert ranking_arguments[0][:8] == (*filters, SearchSort.RELEVANCE)


@pytest.mark.parametrize(
    ("count_cap", "match_count", "total_count", "is_total_capped"),
    [(100, 101, 100, True), (200, 150, 150, False), (None, 1001, 1000, True)],
)
def test_the_answer_reads_the_count_against_the_cap_the_route_set(
    monkeypatch: pytest.MonkeyPatch,
    count_cap: Optional[int],
    match_count: int,
    total_count: int,
    is_total_capped: bool,
) -> None:
    monkeypatch.setattr(
        search_service, "hold_search_slot", lambda *arguments: nullcontext()
    )
    monkeypatch.setattr(search_service, "_get_membership_ids", lambda *arguments: None)
    monkeypatch.setattr(
        search_service, "get_taken_down_report_ids", lambda *arguments: []
    )
    monkeypatch.setattr(search_service, "_get_report_ids", lambda *arguments: None)
    monkeypatch.setattr(
        search_service,
        "_get_websearch_query_to_tsquery_text",
        lambda *arguments: _WEBSEARCH_QUERY_TO_TSQUERY_TEXT,
    )
    monkeypatch.setattr(
        search_service,
        "_get_phrase_rank_first_match_ids",
        lambda *arguments: search_service.ReportMatchIds(
            report_ids=list(range(1, _PAGE_SIZE + 2)),
            match_count=match_count,
            count_cap=count_cap,
        ),
    )
    monkeypatch.setattr(
        search_service,
        "CRUDReport",
        lambda session: type("FakeReport", (), {"get_by_ids": lambda self, ids: []})(),
    )
    monkeypatch.setattr(
        search_service, "_get_report_words_match_data", lambda *arguments: []
    )

    response = search_service.search_report_matches(
        '"prime minister"',
        None,
        None,
        None,
        None,
        None,
        None,
        None,
        None,
        SearchSort.RELEVANCE,
        1,
        _PAGE_SIZE,
        None,  # pyright: ignore[reportArgumentType]
    )

    assert response.total_count == total_count
    assert response.is_total_capped == is_total_capped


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


def _assert_same_answer_but_for_the_count_cap(walked: dict, full_check: dict) -> None:
    assert walked["results"] == full_check["results"]
    assert walked["has_next_page"] == full_check["has_next_page"]
    if walked["is_total_capped"]:
        assert walked["total_count"] % 100 == 0
        assert (
            walked["total_count"] < full_check["total_count"]
            or (full_check["is_total_capped"])
        )
    else:
        assert walked["total_count"] == full_check["total_count"]
        assert not full_check["is_total_capped"]


@pytest.mark.database
@pytest.mark.speech_rows
@pytest.mark.parametrize("sort", list(SearchSort))
def test_a_phrase_walked_down_the_ranking_answers_what_the_full_check_answers(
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
    walked = _get_phrase_body(api_client, sort)
    monkeypatch.setattr(response_cache, "_cache_key_to_cached_response", {})
    monkeypatch.setattr(search_service, "_is_phrase_alone", lambda *arguments: False)
    full_check = _get_phrase_body(api_client, sort)

    # NOTE: a date sorted batch runs to the end of its last sitting, so one batch can hold all 101
    assert len(check_count) in (1, 2)
    _assert_same_answer_but_for_the_count_cap(walked, full_check)
    assert walked["total_count"] == 100
    assert walked["is_total_capped"]
    assert walked["has_next_page"]


@pytest.mark.database
@pytest.mark.speech_rows
@pytest.mark.parametrize("sort", list(SearchSort))
@pytest.mark.parametrize("page", [1, 2, 6])
def test_a_phrase_of_a_longer_list_answers_what_the_full_check_answers(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch, sort: SearchSort, page: int
) -> None:
    query = '"public housing"'
    walked = _get_phrase_body(api_client, sort, query, page)
    monkeypatch.setattr(response_cache, "_cache_key_to_cached_response", {})
    monkeypatch.setattr(search_service, "_is_phrase_alone", lambda *arguments: False)
    full_check = _get_phrase_body(api_client, sort, query, page)

    _assert_same_answer_but_for_the_count_cap(walked, full_check)
    assert walked["results"]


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
    _assert_same_answer_but_for_the_count_cap(checked_on_candidates, full_check)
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
