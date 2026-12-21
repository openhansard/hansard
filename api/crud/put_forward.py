from sqlmodel import Session, col, select

from database.put_forward import PutForward
from database.report import Report


class CRUDPutForward:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_membership_ids_excluding_report_ids(
        self, membership_ids: list[int], excluded_report_ids: list[int]
    ) -> list[PutForward]:
        statement = (
            select(PutForward)
            .join(Report, col(Report.report_id) == col(PutForward.sprs_report_id))
            .where(col(PutForward.speaker_id).in_(membership_ids))
            .where(col(Report.id).not_in(excluded_report_ids))
            .order_by(col(PutForward.id))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_sprs_report_ids_excluding_report_ids(
        self, sprs_report_ids: list[str], excluded_report_ids: list[int]
    ) -> list[PutForward]:
        statement = (
            select(PutForward)
            .join(Report, col(Report.report_id) == col(PutForward.sprs_report_id))
            .where(col(PutForward.sprs_report_id).in_(sprs_report_ids))
            .where(col(Report.id).not_in(excluded_report_ids))
            .order_by(col(PutForward.id))
        )
        return list(self.session.exec(statement).all())
