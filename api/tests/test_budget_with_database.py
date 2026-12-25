from collections.abc import Generator
from datetime import datetime
from typing import Optional

import pytest
from sqlalchemy import create_engine
from sqlmodel import Session, text

from crud.budget_line import CRUDBudgetLine
from crud.budget_report import CRUDBudgetReport
from crud.speech import CRUDSpeech
from enums import BudgetReportKind
from services.budget import _HEAD_ROW_PATTERN_TEMPLATE
from settings import settings

pytestmark = pytest.mark.database

# NOTE: temporary tables come before the real ones in the search path, so each query reads the rows of its own test alone, on a scratch database with or without the Budget tables, and the rollback drops them
_TEMPORARY_TABLE_STATEMENTS = (
    "CREATE TEMPORARY TABLE report (LIKE public.report INCLUDING DEFAULTS)",
    "CREATE TEMPORARY TABLE speech (LIKE public.speech INCLUDING DEFAULTS)",
    "CREATE TEMPORARY TABLE budget_report (id integer, financial_year integer, "
    "kind text, body_printed text, head_code text, is_on_account boolean, "
    "sprs_report_id text, period_printed text)",
    "CREATE TEMPORARY TABLE budget_line (id integer, ordinal integer, "
    "position integer, kind text, side text, head_printed text, head_code text, "
    "amount_printed text, flag text, paper_printed text, period_printed text, "
    "wording_printed text, sprs_report_id text)",
)


@pytest.fixture
def session() -> Generator[Session, None, None]:
    engine = create_engine(settings.database_url)
    with engine.connect() as connection:
        transaction = connection.begin()
        for statement in _TEMPORARY_TABLE_STATEMENTS:
            connection.execute(text(statement))
        with Session(bind=connection) as session:
            yield session
        transaction.rollback()
    engine.dispose()


def _add_budget_report(
    session: Session,
    row_id: int,
    financial_year: int = 2000,
    sitting_day: int = 1,
    printed_place: Optional[int] = None,
    speech_number: int = 1,
) -> None:
    parameters = {
        "id": row_id,
        "financial_year": financial_year,
        "sitting_date": datetime(financial_year, 3, sitting_day),
        "printed_place": printed_place,
        "speech_number": speech_number,
        "report_id": f"budget-{row_id}#",
    }
    session.connection().execute(
        text(
            "INSERT INTO report (id, volume_number, parliament_number, sitting_date, "
            "speech_number, printed_place, original_title, title, report_id, "
            "report_type, report_version) VALUES (:id, 1, 1, :sitting_date, "
            ":speech_number, :printed_place, 'BUDGET', 'BUDGET', :report_id, "
            "'budget', '1')"
        ),
        parameters,
    )
    session.connection().execute(
        text(
            "INSERT INTO budget_report (id, financial_year, kind, is_on_account, "
            "sprs_report_id) VALUES (:id, :financial_year, 'HEAD_DEBATE', false, "
            ":report_id)"
        ),
        parameters,
    )
    session.connection().execute(
        text(
            "INSERT INTO budget_line (id, ordinal, position, kind, sprs_report_id) "
            "VALUES (:id, 1, 0, 'HEAD_VOTE', :report_id)"
        ),
        parameters,
    )


def test_a_years_reports_leave_out_a_taken_down_one(session: Session) -> None:
    _add_budget_report(session, 1)
    _add_budget_report(session, 2)

    budget_reports = CRUDBudgetReport(
        session
    ).get_all_by_financial_year_excluding_report_ids(2000, [2])

    assert [budget_report.id for budget_report in budget_reports] == [1]


def test_a_neighbouring_year_with_only_taken_down_reports_is_left_out(
    session: Session,
) -> None:
    _add_budget_report(session, 1, financial_year=1999)
    _add_budget_report(session, 2, financial_year=2001)

    financial_years = CRUDBudgetReport(
        session
    ).get_all_financial_years_by_financial_years_excluding_report_ids([1999, 2001], [2])

    assert financial_years == [1999]


def test_budget_lines_leave_out_those_of_a_taken_down_report(
    session: Session,
) -> None:
    _add_budget_report(session, 1)
    _add_budget_report(session, 2)

    lines = CRUDBudgetLine(session).get_all_by_sprs_report_ids_excluding_report_ids(
        ["budget-1#", "budget-2#"], [2]
    )

    assert [line.id for line in lines] == [1]


def test_a_years_reports_come_in_the_order_the_record_prints(
    session: Session,
) -> None:
    _add_budget_report(session, 1, sitting_day=2, printed_place=1)
    _add_budget_report(session, 2, speech_number=2)
    _add_budget_report(session, 4)
    _add_budget_report(session, 3)
    _add_budget_report(session, 5, printed_place=2, speech_number=1)
    _add_budget_report(session, 6, printed_place=1, speech_number=9)

    budget_reports = CRUDBudgetReport(
        session
    ).get_all_by_financial_year_excluding_report_ids(2000, [])

    assert [budget_report.id for budget_report in budget_reports] == [6, 5, 3, 4, 2, 1]


def test_a_year_with_only_taken_down_reports_is_not_listed(session: Session) -> None:
    _add_budget_report(session, 1, financial_year=1999)
    _add_budget_report(session, 2, financial_year=2001)

    financial_years = CRUDBudgetReport(
        session
    ).get_all_financial_years_excluding_report_ids([2])

    assert financial_years == [1999]


def test_a_report_reads_its_own_budget_row(session: Session) -> None:
    _add_budget_report(session, 1, financial_year=1999)
    _add_budget_report(session, 2, financial_year=2000)

    budget_report = CRUDBudgetReport(session).get_by_sprs_report_id("budget-2#")

    assert budget_report is not None
    assert budget_report.financial_year == 2000
    assert CRUDBudgetReport(session).get_by_sprs_report_id("budget-3#") is None


def _add_speech(session: Session, row_id: int, report_id: int, ordinal: int) -> None:
    session.connection().execute(
        text(
            "INSERT INTO speech (id, ordinal, speaker, transcript, kind, "
            "sitting_date, report_type, report_id) VALUES (:id, :ordinal, '', "
            "'words', 'SPEECH', '2000-03-01', 'budget', :report_id)"
        ),
        {"id": row_id, "ordinal": ordinal, "report_id": report_id},
    )


def test_a_heads_paragraphs_come_by_report_and_place(session: Session) -> None:
    _add_speech(session, 1, report_id=2, ordinal=1)
    _add_speech(session, 2, report_id=1, ordinal=2)
    _add_speech(session, 3, report_id=1, ordinal=1)
    _add_speech(session, 4, report_id=3, ordinal=1)

    speeches = CRUDSpeech(session).get_all_by_report_ids([1, 2])

    assert [speech.id for speech in speeches] == [3, 2, 1]


def test_each_head_of_a_year_is_read_once_unless_all_its_reports_are_taken_down(
    session: Session,
) -> None:
    for row_id, financial_year, head_code in (
        (1, 2000, "V"),
        (2, 2000, "V"),
        (3, 2000, "S"),
        (4, 1999, "V"),
        (5, 2000, None),
        (6, 2000, "B"),
        (7, 2000, "W"),
    ):
        _add_budget_report(session, row_id, financial_year=financial_year)
        session.connection().execute(
            text("UPDATE budget_report SET head_code = :head_code WHERE id = :id"),
            {"id": row_id, "head_code": head_code},
        )
    session.connection().execute(
        text("UPDATE budget_report SET kind = 'HEADS_TOGETHER' WHERE id = 6")
    )
    session.connection().execute(
        text("UPDATE budget_report SET is_on_account = true WHERE id = 7")
    )

    budget_reports = CRUDBudgetReport(
        session
    ).get_all_by_kind_and_is_on_account_distinct_on_financial_year_and_head_code_excluding_report_ids(
        BudgetReportKind.HEAD_DEBATE, False, [3]
    )

    assert [
        (budget_report.financial_year, budget_report.head_code)
        for budget_report in budget_reports
    ] == [(1999, "V"), (2000, "V")]


def test_only_a_short_row_that_opens_a_head_or_moves_its_cut_finds_a_report(
    session: Session,
) -> None:
    for row_id, report_id, kind, transcript in (
        (1, 1, "HEADING", "_Head K – Ministry of Education_"),
        (2, 2, "UNCLASSIFIED", "Head K"),
        (3, 3, "SPEECH", "That the sum to be allocated for Head K be reduced."),
        (4, 4, "HEADING", "_Head KA_"),
        (5, 5, "HEADING", "Head K " + "x" * 200),
        (6, 6, "HEADING", "_Head K_"),
        (7, 7, "SPEECH", "I turn to Head K."),
        (8, 8, "SPEECH", "That the sum to be allocated for Head D44 be reduced."),
        (9, 9, "SPEECH", "That the sum to be allocated for Head 441 be reduced."),
    ):
        session.connection().execute(
            text(
                "INSERT INTO speech (id, ordinal, speaker, transcript, kind, "
                "sitting_date, report_type, report_id) VALUES (:id, 1, '', "
                ":transcript, :kind, '2000-03-01', 'budget', :report_id)"
            ),
            {
                "id": row_id,
                "report_id": report_id,
                "kind": kind,
                "transcript": transcript,
            },
        )

    head_code_to_report_ids = {
        head_code: set(
            CRUDSpeech(
                session
            ).get_all_report_ids_by_report_ids_with_short_transcript_matching(
                [1, 2, 3, 4, 5, 7, 8, 9],
                200,
                _HEAD_ROW_PATTERN_TEMPLATE.format(head_code=head_code),
            )
        )
        for head_code in ("K", "44")
    }

    assert head_code_to_report_ids == {"K": {1, 2, 3}, "44": {8}}
