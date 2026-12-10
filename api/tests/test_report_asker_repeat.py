from datetime import datetime
from typing import Any, Callable, cast
from unittest.mock import MagicMock

import pytest
from sqlalchemy.dialects import postgresql
from sqlalchemy.sql.expression import ClauseElement
from sqlmodel import Session

from crud.report import CRUDReport
from crud.report_asker import CRUDReportAsker
from crud.report_asker_repeat import CRUDReportAskerRepeat
from database.person import Person
from database.report import Report
from database.report_asker import ReportAsker
from database.report_asker_repeat import ReportAskerRepeat
from enums import RepeatKind, ReportType
from schemas.report import AskerRepeatData, ContinuedReportData
from services import report as report_service

_KEPT_REPORT_ID = 5
_ASKER_MEMBERSHIP_ID = 7
_DEFERRED_ASKER_ID = 100
_CONTINUED_ASKER_ID = 101
_COUNTED_ASKER_ID = 102
_EARLY_KEPT_REPORT_ID = 11
_LATE_KEPT_REPORT_ID = 12


class _EmptyResult:
    def all(self) -> list[Any]:
        return []


class _RecordingSession:
    def __init__(self):
        self.statements: list[ClauseElement] = []

    def exec(self, statement: ClauseElement) -> _EmptyResult:
        self.statements.append(statement)
        return _EmptyResult()


def _get_compiled_statement(call: Callable[[Session], object]) -> str:
    recording_session = _RecordingSession()
    call(cast(Session, recording_session))
    return str(
        recording_session.statements[0].compile(
            dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}
        )
    )


def _get_report(report_id: int, sitting_date: datetime) -> Report:
    return Report(
        id=report_id,
        volume_number=1,
        parliament_number=1,
        sitting_date=sitting_date,
        speech_number=1,
        title=f"Title of {report_id}",
        report_id=f"oral-answer-{report_id}",
        report_type=ReportType.ORAL_ANSWER,
        report_version="1",
    )


def _get_asker(asker_id: int) -> ReportAsker:
    return ReportAsker(
        id=asker_id,
        ordinal=1,
        printed_name="Mr Test",
        report_id=1,
        speaker_id=_ASKER_MEMBERSHIP_ID,
    )


def _get_repeat(
    asker_id: int, kept_report_id: int, kind: RepeatKind
) -> ReportAskerRepeat:
    return ReportAskerRepeat(
        id=asker_id * 10 + kept_report_id,
        kind=kind,
        report_asker_id=asker_id,
        kept_report_id=kept_report_id,
    )


def _stub_repeat_reads(
    monkeypatch: pytest.MonkeyPatch,
    repeats: list[ReportAskerRepeat],
    reports: list[Report],
) -> None:
    monkeypatch.setattr(
        CRUDReportAskerRepeat,
        "get_all_by_report_asker_ids",
        lambda self, report_asker_ids: [
            repeat for repeat in repeats if repeat.report_asker_id in report_asker_ids
        ],
    )
    monkeypatch.setattr(
        CRUDReport,
        "get_by_ids",
        lambda self, report_ids: [
            report for report in reports if report.id in report_ids
        ],
    )
    monkeypatch.setattr(
        report_service, "is_report_slug_taken_down", lambda report_id: False
    )


def test_a_kept_report_finds_the_reports_that_continue_it() -> None:
    statement = _get_compiled_statement(
        lambda session: CRUDReportAsker(
            session
        ).get_all_continued_report_ids_by_kept_report_id(_KEPT_REPORT_ID)
    )

    assert "JOIN report_asker_repeat" in statement
    assert "report_asker_repeat.kept_report_id = 5" in statement
    assert "report_asker_repeat.kind = 'CONTINUED'" in statement


def test_a_repeated_credit_names_every_report_where_the_question_counts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    reports = [
        _get_report(_LATE_KEPT_REPORT_ID, datetime(2019, 3, 5)),
        _get_report(_EARLY_KEPT_REPORT_ID, datetime(2019, 3, 1)),
    ]
    _stub_repeat_reads(
        monkeypatch,
        [
            _get_repeat(_DEFERRED_ASKER_ID, _LATE_KEPT_REPORT_ID, RepeatKind.CONTINUED),
            _get_repeat(_DEFERRED_ASKER_ID, _EARLY_KEPT_REPORT_ID, RepeatKind.DEFERRED),
        ],
        reports,
    )

    report_asker_id_to_repeat_of = report_service._get_report_asker_id_to_repeat_of(
        [_get_asker(_DEFERRED_ASKER_ID), _get_asker(_COUNTED_ASKER_ID)], MagicMock()
    )

    assert report_asker_id_to_repeat_of == {
        _DEFERRED_ASKER_ID: [
            AskerRepeatData(
                kind=RepeatKind.DEFERRED,
                report_slug="oral-answer-11",
                title="Title of 11",
                sitting_date=datetime(2019, 3, 1).date(),
            ),
            AskerRepeatData(
                kind=RepeatKind.CONTINUED,
                report_slug="oral-answer-12",
                title="Title of 12",
                sitting_date=datetime(2019, 3, 5).date(),
            ),
        ]
    }


def test_a_repeat_kept_in_a_taken_down_report_names_no_report(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _stub_repeat_reads(
        monkeypatch,
        [_get_repeat(_DEFERRED_ASKER_ID, _EARLY_KEPT_REPORT_ID, RepeatKind.DEFERRED)],
        [_get_report(_EARLY_KEPT_REPORT_ID, datetime(2019, 3, 1))],
    )
    monkeypatch.setattr(
        report_service, "is_report_slug_taken_down", lambda report_id: True
    )

    assert (
        report_service._get_report_asker_id_to_repeat_of(
            [_get_asker(_DEFERRED_ASKER_ID)], MagicMock()
        )
        == {}
    )


def test_a_report_with_no_askers_reads_no_repeat_rows(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_read(self: CRUDReportAskerRepeat, report_asker_ids: list[int]) -> None:
        raise AssertionError("A report with no askers must not read repeat rows.")

    monkeypatch.setattr(CRUDReportAskerRepeat, "get_all_by_report_asker_ids", fail_read)

    assert report_service._get_report_asker_id_to_repeat_of([], MagicMock()) == {}


def test_a_repeated_credit_keeps_its_asker_with_the_report_where_it_counts() -> None:
    person = Person(id=3, canonical_name="Test Member")
    repeat_of = AskerRepeatData(
        kind=RepeatKind.DEFERRED,
        report_slug="oral-answer-11",
        title="Title of 11",
        sitting_date=datetime(2019, 3, 1).date(),
    )

    askers = report_service._get_asker_data(
        [_get_asker(_DEFERRED_ASKER_ID), _get_asker(_COUNTED_ASKER_ID)],
        {_ASKER_MEMBERSHIP_ID: person},
        {_DEFERRED_ASKER_ID: [repeat_of]},
    )

    assert [asker.repeat_of for asker in askers] == [[repeat_of], []]
    assert [asker.printed_name for asker in askers] == ["Mr Test", "Mr Test"]


def test_a_kept_report_lists_the_continued_reports_that_point_back_to_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    kept_report = _get_report(_KEPT_REPORT_ID, datetime(2019, 3, 1))
    _stub_repeat_reads(
        monkeypatch,
        [],
        [
            _get_report(_LATE_KEPT_REPORT_ID, datetime(2019, 3, 5)),
            _get_report(_EARLY_KEPT_REPORT_ID, datetime(2019, 3, 3)),
        ],
    )
    monkeypatch.setattr(
        CRUDReportAsker,
        "get_all_continued_report_ids_by_kept_report_id",
        lambda self, kept_report_id: (
            [_LATE_KEPT_REPORT_ID, _EARLY_KEPT_REPORT_ID]
            if kept_report_id == kept_report.id
            else []
        ),
    )

    assert report_service._get_continued_report_data(kept_report, MagicMock()) == [
        ContinuedReportData(
            report_slug="oral-answer-11",
            title="Title of 11",
            sitting_date=datetime(2019, 3, 3).date(),
        ),
        ContinuedReportData(
            report_slug="oral-answer-12",
            title="Title of 12",
            sitting_date=datetime(2019, 3, 5).date(),
        ),
    ]
