from sqlmodel import Session, col, select

from database.report_participant import ReportParticipant
from enums import ParticipantRole


class CRUDReportParticipant:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_report_id(self, report_id: int) -> list[ReportParticipant]:
        statement = (
            select(ReportParticipant)
            .where(ReportParticipant.report_id == report_id)
            .order_by(col(ReportParticipant.ordinal))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_report_id_and_role(
        self, report_id: int, role: ParticipantRole
    ) -> list[ReportParticipant]:
        statement = (
            select(ReportParticipant)
            .where(ReportParticipant.report_id == report_id)
            .where(ReportParticipant.role == role)
            .order_by(col(ReportParticipant.ordinal))
        )
        return list(self.session.exec(statement).all())
