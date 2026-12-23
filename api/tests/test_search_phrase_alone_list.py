from datetime import datetime

import pytest
from sqlmodel import Session

from database.speech import Speech
from enums import ReportType, SearchSort
from services import search as search_service
from utils.search_query import SearchQueryTerm

_PAGE_SIZE = 20
_SPEECHES_PER_REPORT = 3
_FIRST_MATCH_COUNT = 101
# NOTE: reports 1 to 15 hold six matches each, so the first 100 matches reach report 21 and hold only one match of report 20, and report 22 holds only the 101st match, the one past the cap
_REPORT_ID_PER_MATCH = (
    [report_id for report_id in range(1, 16) for _ in range(6)]
    + [16, 16, 17, 17, 18, 18, 19, 19, 20, 21, 22]
    + [20, 20]
    + [report_id for report_id in range(23, 31) for _ in range(2)]
)
_SHORT_REPORT_ID_PER_MATCH = [report_id for report_id in range(1, 16) for _ in range(6)]


class _FakeSpeechTable:
    def __init__(self, report_id_per_match: list[int]) -> None:
        self.speeches = [
            Speech(
                id=index,
                report_id=report_id,
                ordinal=index,
                transcript="",
                sitting_date=datetime(2025, 9, 5),
                report_type=ReportType.ORAL_ANSWER,
            )
            for index, report_id in enumerate(report_id_per_match)
        ]
        self.match_limits: list[int] = []

    def __call__(self, _: Session) -> "_FakeSpeechTable":
        return self

    def get_all_by_query_filtered(self, *args: object) -> list[Speech]:
        *_, limit, offset, is_index_walked = args
        assert isinstance(limit, int) and isinstance(offset, int)
        assert is_index_walked is True
        self.match_limits.append(limit)
        return self.speeches[offset : offset + limit]

    def get_all_first_per_report_by_query_filtered(self, *args: object) -> list[Speech]:
        *_, report_ids, _, speeches_per_report = args
        assert isinstance(report_ids, list) and isinstance(speeches_per_report, int)
        report_id_to_speeches: dict[int, list[Speech]] = {
            report_id: [] for report_id in report_ids
        }
        for speech in self.speeches:
            if (
                speech.report_id in report_id_to_speeches
                and len(report_id_to_speeches[speech.report_id]) < speeches_per_report
            ):
                report_id_to_speeches[speech.report_id].append(speech)
        return [
            speech for speeches in report_id_to_speeches.values() for speech in speeches
        ]


def _get_page(
    monkeypatch: pytest.MonkeyPatch,
    speech_table: _FakeSpeechTable,
    page: int,
) -> search_service._SpeechPage:
    monkeypatch.setattr(search_service, "CRUDSpeech", speech_table)
    return search_service._get_speech_page_grouped_by_report(
        '"is the minister"',
        None,
        None,
        None,
        None,
        None,
        None,
        [],
        None,
        SearchSort.RELEVANCE,
        page,
        _PAGE_SIZE,
        _SPEECHES_PER_REPORT,
        None,
        True,
        Session(),
    )


def test_a_capped_phrase_keeps_the_speeches_per_report_of_its_default_view(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    speech_table = _FakeSpeechTable(_REPORT_ID_PER_MATCH)

    page = _get_page(monkeypatch, speech_table, 1)

    assert speech_table.match_limits == [_FIRST_MATCH_COUNT]
    assert [speech.report_id for speech in page.speeches].count(20) == (
        _SPEECHES_PER_REPORT
    )
    assert page.match_count == _FIRST_MATCH_COUNT


def test_a_capped_phrase_lists_the_reports_of_its_first_100_matches_and_no_others(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    speech_table = _FakeSpeechTable(_REPORT_ID_PER_MATCH)

    first_page = _get_page(monkeypatch, speech_table, 1)
    second_page = _get_page(monkeypatch, speech_table, 2)

    assert {speech.report_id for speech in first_page.speeches} == set(range(1, 21))
    assert first_page.is_next_page_available
    assert {speech.report_id for speech in second_page.speeches} == {21}
    assert not second_page.is_next_page_available
    assert speech_table.match_limits == [_FIRST_MATCH_COUNT] * 2


def test_a_phrase_with_fewer_matches_than_the_first_read_is_counted_exactly(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    speech_table = _FakeSpeechTable(_SHORT_REPORT_ID_PER_MATCH)

    page = _get_page(monkeypatch, speech_table, 1)

    assert speech_table.match_limits == [_FIRST_MATCH_COUNT]
    assert not page.is_next_page_available
    assert page.match_count == len(_SHORT_REPORT_ID_PER_MATCH)


def test_a_search_with_a_report_list_is_not_a_phrase_alone() -> None:
    assert (
        search_service._get_speech_phrase_alone_term(
            '"prime minister"', None, [1], Session()
        )
        is None
    )


def test_a_search_with_no_quote_is_not_a_phrase_alone() -> None:
    assert (
        search_service._get_speech_phrase_alone_term(
            "prime minister", None, None, Session()
        )
        is None
    )


_TWO_WORD_PHRASE = SearchQueryTerm(
    words=("minister", "minister"), is_quoted=True, is_excluded=False
)
_ONE_WORD_PHRASE = SearchQueryTerm(
    words=("is", "the", "minister"), is_quoted=True, is_excluded=False
)


def _get_rare_speeches(
    monkeypatch: pytest.MonkeyPatch,
    report_id_per_match: list[int],
    phrase_alone_term: SearchQueryTerm | None,
) -> list[Speech] | None:
    speech_table = _FakeSpeechTable(report_id_per_match)
    monkeypatch.setattr(search_service, "CRUDSpeech", speech_table)
    speech_table.get_all_limited_before_ordering_by_query_filtered = (  # pyright: ignore[reportAttributeAccessIssue]
        lambda *args: speech_table.speeches[: args[-1]]
    )
    return search_service._get_rare_phrase_speeches(
        phrase_alone_term,
        '"minister is the minister"',
        None,
        None,
        None,
        None,
        [],
        SearchSort.DATE,
        Session(),
    )


def test_a_phrase_of_100_matches_or_fewer_is_answered_from_its_first_read(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rare_speeches = _get_rare_speeches(monkeypatch, [1] * 100, _TWO_WORD_PHRASE)

    assert rare_speeches is not None
    assert len(rare_speeches) == 100


def test_a_phrase_of_more_than_100_matches_is_left_to_the_walk(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert _get_rare_speeches(monkeypatch, [1] * 300, _TWO_WORD_PHRASE) is None


def test_a_phrase_of_one_indexed_word_is_not_read_ahead_of_the_walk(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert _get_rare_speeches(monkeypatch, [1] * 10, _ONE_WORD_PHRASE) is None


def test_a_rare_phrase_keeps_its_exact_count_and_its_page_of_reports(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    speech_table = _FakeSpeechTable([report_id for report_id in range(1, 31)] * 3)
    monkeypatch.setattr(search_service, "CRUDSpeech", speech_table)

    page = search_service._get_speech_page_grouped_by_report(
        '"minister is the minister"',
        None,
        None,
        None,
        None,
        None,
        None,
        [],
        None,
        SearchSort.OLDEST,
        2,
        _PAGE_SIZE,
        _SPEECHES_PER_REPORT,
        speech_table.speeches[:90],
        False,
        Session(),
    )

    assert speech_table.match_limits == []
    assert page.match_count == 90
    assert {speech.report_id for speech in page.speeches} == set(range(21, 31))
    assert not page.is_next_page_available
