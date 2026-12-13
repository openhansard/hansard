import pytest
from sqlmodel import Session, col, select

from crud.report import CRUDReport
from database.engine import engine
from database.report import Report

pytestmark = pytest.mark.database


def test_the_latest_sitting_has_a_previous_sitting_and_no_next_one() -> None:
    with Session(engine) as session:
        latest_two_dates = session.exec(
            select(Report.sitting_date)
            .distinct()
            .order_by(col(Report.sitting_date).desc())
            .limit(2)
        ).all()

        assert (
            CRUDReport(session).get_previous_sitting_date(latest_two_dates[0])
            == latest_two_dates[1]
        )
        assert CRUDReport(session).get_next_sitting_date(latest_two_dates[0]) is None


def test_the_earliest_sitting_has_a_next_sitting_and_no_previous_one() -> None:
    with Session(engine) as session:
        earliest_two_dates = session.exec(
            select(Report.sitting_date)
            .distinct()
            .order_by(col(Report.sitting_date))
            .limit(2)
        ).all()

        assert (
            CRUDReport(session).get_previous_sitting_date(earliest_two_dates[0]) is None
        )
        assert (
            CRUDReport(session).get_next_sitting_date(earliest_two_dates[0])
            == earliest_two_dates[1]
        )
