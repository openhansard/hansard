from sqlalchemy import exists
from sqlmodel import Session, col, select

from database.report_asker import ReportAsker
from database.report_asker_repeat import ReportAskerRepeat


class CRUDReportAsker:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_report_id(self, report_id: int) -> list[ReportAsker]:
        statement = (
            select(ReportAsker)
            .where(ReportAsker.report_id == report_id)
            .order_by(col(ReportAsker.ordinal))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_report_ids(self, report_ids: list[int]) -> list[ReportAsker]:
        statement = (
            select(ReportAsker)
            .where(col(ReportAsker.report_id).in_(report_ids))
            .order_by(col(ReportAsker.report_id), col(ReportAsker.ordinal))
        )
        return list(self.session.exec(statement).all())

    def get_all_report_ids_by_membership_ids(
        self, membership_ids: list[int]
    ) -> list[int]:
        statement = (
            select(col(ReportAsker.report_id))
            .where(col(ReportAsker.speaker_id).in_(membership_ids))
            .where(
                ~exists().where(
                    col(ReportAskerRepeat.report_asker_id) == col(ReportAsker.id)
                )
            )
            .distinct()
        )
        return list(self.session.exec(statement).all())
