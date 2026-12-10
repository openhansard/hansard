from sqlmodel import Session, col, select

from database.report_asker_repeat import ReportAskerRepeat


class CRUDReportAskerRepeat:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_report_asker_ids(
        self, report_asker_ids: list[int]
    ) -> list[ReportAskerRepeat]:
        statement = select(ReportAskerRepeat).where(
            col(ReportAskerRepeat.report_asker_id).in_(report_asker_ids)
        )
        return list(self.session.exec(statement).all())
