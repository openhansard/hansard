from sqlmodel import Session, col, select

from database.report_put_to import ReportPutTo


class CRUDReportPutTo:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_sprs_report_id(self, sprs_report_id: str) -> list[ReportPutTo]:
        statement = (
            select(ReportPutTo)
            .where(ReportPutTo.sprs_report_id == sprs_report_id)
            .order_by(col(ReportPutTo.ordinal))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_sprs_report_ids(
        self, sprs_report_ids: list[str]
    ) -> list[ReportPutTo]:
        statement = (
            select(ReportPutTo)
            .where(col(ReportPutTo.sprs_report_id).in_(sprs_report_ids))
            .order_by(col(ReportPutTo.sprs_report_id), col(ReportPutTo.ordinal))
        )
        return list(self.session.exec(statement).all())
