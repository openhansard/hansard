from sqlmodel import Session, col, select

from database.amendment import Amendment
from database.report import Report


class CRUDAmendment:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_membership_ids_excluding_report_ids(
        self, membership_ids: list[int], excluded_report_ids: list[int]
    ) -> list[Amendment]:
        statement = (
            select(Amendment)
            .join(Report, col(Report.report_id) == col(Amendment.sprs_report_id))
            .where(col(Amendment.speaker_id).in_(membership_ids))
            .where(col(Report.id).not_in(excluded_report_ids))
            .order_by(col(Amendment.id))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_ids_excluding_report_ids(
        self, amendment_ids: list[int], excluded_report_ids: list[int]
    ) -> list[Amendment]:
        statement = (
            select(Amendment)
            .join(Report, col(Report.report_id) == col(Amendment.sprs_report_id))
            .where(col(Amendment.id).in_(amendment_ids))
            .where(col(Report.id).not_in(excluded_report_ids))
            .order_by(col(Amendment.id))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_motion_sprs_report_ids_excluding_report_ids(
        self, motion_sprs_report_ids: list[str], excluded_report_ids: list[int]
    ) -> list[Amendment]:
        statement = (
            select(Amendment)
            .join(Report, col(Report.report_id) == col(Amendment.sprs_report_id))
            .where(col(Amendment.motion_sprs_report_id).in_(motion_sprs_report_ids))
            .where(col(Report.id).not_in(excluded_report_ids))
            .order_by(col(Amendment.id))
        )
        return list(self.session.exec(statement).all())
