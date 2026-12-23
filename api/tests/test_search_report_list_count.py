from datetime import date, datetime

import pytest
from sqlmodel import Session

from database.speech import Speech
from enums import ReportType, SearchSort
from services import search as search_service

_LATEST_RANGE = search_service._DateRange(date(2025, 9, 5), None)
_OLDER_RANGE = search_service._DateRange(None, date(2025, 9, 4))
_OLDER_REPORT_IDS = (4, 4, 4, 5, 5)
_REPORT_IDS = (1, 2, 3, 4, 5)


class _FakeSpeechTable:
    def __init__(self, latest_report_ids: list[int]) -> None:
        self.latest_speeches = _get_speeches(latest_report_ids)
        self.older_speeches = _get_speeches(list(_OLDER_REPORT_IDS))
        self.reads: list[str] = []

    def __call__(self, _: Session) -> "_FakeSpeechTable":
        return self

    def _get_range_speeches(self, date_from: date | None) -> list[Speech]:
        if date_from == _LATEST_RANGE.date_from:
            return self.latest_speeches
        return self.older_speeches

    def get_all_by_query_filtered(self, *args: object) -> list[Speech]:
        *_, date_from, _, _, _, _, _, _, _, _, limit, offset, _ = args
        assert date_from is None or isinstance(date_from, date)
        assert isinstance(limit, int) and isinstance(offset, int)
        self.reads.append("rows")
        return self._get_range_speeches(date_from)[offset : offset + limit]

    def get_count_by_query_filtered(self, *args: object) -> int:
        *_, date_from, _, _, _, _, _, _, _, limit, is_planned_for_every_match, _ = args
        assert date_from is None or isinstance(date_from, date)
        assert isinstance(limit, int)
        self.reads.append(
            "count planned for every match" if is_planned_for_every_match else "count"
        )
        return min(len(self._get_range_speeches(date_from)), limit)


def _get_speeches(report_ids: list[int]) -> list[Speech]:
    return [
        Speech(
            id=index,
            report_id=report_id,
            ordinal=index,
            transcript="",
            sitting_date=datetime(2025, 9, 5),
            report_type=ReportType.ORAL_ANSWER,
        )
        for index, report_id in enumerate(report_ids)
    ]


def _get_page(
    monkeypatch: pytest.MonkeyPatch,
    speech_table: _FakeSpeechTable,
    report_ids: list[int] | None,
    page: int,
    membership_ids: list[int] | None = None,
) -> search_service._SpeechPage:
    monkeypatch.setattr(search_service, "CRUDSpeech", speech_table)
    monkeypatch.setattr(
        search_service,
        "_get_newest_first_date_ranges",
        lambda *_: [_LATEST_RANGE, _OLDER_RANGE],
    )
    return search_service._get_speech_page_grouped_by_report(
        "minister",
        None,
        None,
        None,
        None,
        membership_ids,
        None,
        [],
        report_ids,
        SearchSort.DATE,
        page,
        2,
        3,
        None,
        False,
        Session(),
    )


def test_a_page_the_latest_parliament_fills_only_counts_the_older_matches(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    speech_table = _FakeSpeechTable([1, 1, 2, 3])

    page = _get_page(monkeypatch, speech_table, list(_REPORT_IDS), 1)

    assert speech_table.reads == ["rows", "count planned for every match"]
    assert [speech.report_id for speech in page.speeches] == [1, 1, 2]
    assert page.match_count == len(speech_table.latest_speeches) + len(
        _OLDER_REPORT_IDS
    )
    assert page.is_next_page_available


@pytest.mark.parametrize(
    ("latest_report_ids", "page_number", "expected_report_ids", "has_next_page"),
    [
        ([1, 1, 2], 1, [1, 1, 2], True),
        ([1], 1, [1, 4, 4, 4], True),
        ([1, 2, 3], 2, [3, 4, 4, 4], True),
        ([1, 2, 3], 3, [5, 5], False),
    ],
)
def test_a_page_the_latest_parliament_leaves_short_fetches_the_older_matches(
    monkeypatch: pytest.MonkeyPatch,
    latest_report_ids: list[int],
    page_number: int,
    expected_report_ids: list[int],
    has_next_page: bool,
) -> None:
    speech_table = _FakeSpeechTable(latest_report_ids)

    page = _get_page(monkeypatch, speech_table, list(_REPORT_IDS), page_number)

    assert speech_table.reads == ["rows", "rows"]
    assert [speech.report_id for speech in page.speeches] == expected_report_ids
    assert page.match_count == len(latest_report_ids) + len(_OLDER_REPORT_IDS)
    assert page.is_next_page_available == has_next_page


def test_a_search_with_no_report_list_fetches_the_older_matches(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    speech_table = _FakeSpeechTable([1, 1, 2, 3])

    page = _get_page(monkeypatch, speech_table, None, 1)

    assert speech_table.reads == ["rows", "rows"]
    assert page.match_count == len(speech_table.latest_speeches) + len(
        _OLDER_REPORT_IDS
    )


def test_a_count_beside_a_fetch_is_not_planned_for_every_match(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    speech_table = _FakeSpeechTable([1])

    _get_page(monkeypatch, speech_table, list(_REPORT_IDS), 1, membership_ids=[1])

    assert speech_table.reads == ["count", "rows", "count", "rows"]
