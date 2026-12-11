from datetime import datetime
from typing import Optional

from sqlmodel import Session, col, func, select

from database.report_recheck import ReportRecheck
from enums import ReportRecheckOutcome


class CRUDReportRecheck:
    def __init__(self, session: Session):
        self.session = session

    def get_min_checked_at_by_report_id_and_outcome_and_fetched_content_hash(
        self, report_id: str, outcome: ReportRecheckOutcome, fetched_content_hash: str
    ) -> Optional[datetime]:
        statement = (
            select(func.min(col(ReportRecheck.checked_at)))
            .where(ReportRecheck.report_id == report_id)
            .where(ReportRecheck.outcome == outcome)
            .where(ReportRecheck.fetched_content_hash == fetched_content_hash)
        )
        return self.session.exec(statement).one()
