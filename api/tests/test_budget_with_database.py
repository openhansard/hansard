from collections.abc import Generator
from datetime import datetime
from typing import Optional

import pytest
from sqlalchemy import create_engine
from sqlmodel import Session, text

from crud.budget_line import CRUDBudgetLine
from crud.budget_report import CRUDBudgetReport
from settings import settings

pytestmark = pytest.mark.database

# NOTE: temporary tables come before the real ones in the search path, so each query reads the rows of its own test alone, on a scratch database with or without the Budget tables, and the rollback drops them
_TEMPORARY_TABLE_STATEMENTS = (
    "CREATE TEMPORARY TABLE report (LIKE public.report INCLUDING DEFAULTS)",
    "CREATE TEMPORARY TABLE budget_report (id integer, financial_year integer, "
    "kind text, body_printed text, head_code text, is_on_account boolean, "
    "sprs_report_id text)",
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
