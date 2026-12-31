from datetime import date
from typing import Any, cast

import pytest
from sqlalchemy.dialects import postgresql
from sqlalchemy.sql.expression import ClauseElement
from sqlmodel import Session

from crud.speech import CRUDSpeech
from enums import SearchSort

_PARLIAMENT_FIRST_SITTING_DATE = "min(report_1.sitting_date)"
_PHRASE_QUERY = '"minister is the minister"'
_LEFT_OUT_WILDCARD_QUERY = '"flight disruptions" OR -con*'
_SITTING_DATE = date(1955, 5, 16)
_REPORT_JOIN = "JOIN report ON report.id = speech.report_id"


class _EmptyResult:
    def all(self) -> list[Any]:
        return []


class _RecordingSession:
    def __init__(self):
        self.statements: list[ClauseElement] = []

    def exec(self, statement: ClauseElement) -> _EmptyResult:
        self.statements.append(statement)
        return _EmptyResult()


def _get_probe_statement(
    parliament_number: int | None,
    sort: SearchSort,
    query: str = _PHRASE_QUERY,
    sitting_date: date | None = None,
) -> str:
    recording_session = _RecordingSession()
    CRUDSpeech(
        cast(Session, recording_session)
    ).get_all_limited_before_ordering_by_query_filtered(
        query, parliament_number, sitting_date, sitting_date, None, [], sort, 101
    )
    return str(
        recording_session.statements[0].compile(
            dialect=postgresql.dialect(),
            compile_kwargs={"literal_binds": True},
        )
    )


@pytest.mark.parametrize("sort", [SearchSort.DATE, SearchSort.OLDEST])
def test_the_probe_in_a_parliament_reads_only_its_dates_unless_sorted_by_relevance(
    sort: SearchSort,
) -> None:
    assert _PARLIAMENT_FIRST_SITTING_DATE in _get_probe_statement(14, sort)


def test_the_probe_in_a_parliament_sorted_by_relevance_gets_no_dates() -> None:
    assert _PARLIAMENT_FIRST_SITTING_DATE not in _get_probe_statement(
        14, SearchSort.RELEVANCE
    )


def test_the_probe_over_the_whole_record_gets_no_dates() -> None:
    assert _PARLIAMENT_FIRST_SITTING_DATE not in _get_probe_statement(
        None, SearchSort.DATE
    )


def test_the_probe_dated_by_report_joins_the_report() -> None:
    assert _REPORT_JOIN in _get_probe_statement(
        None, SearchSort.DATE, _LEFT_OUT_WILDCARD_QUERY, _SITTING_DATE
    )
