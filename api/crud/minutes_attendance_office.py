from typing import Optional

from sqlalchemy import func
from sqlmodel import Session, col, select

from database.minutes_attendance_office import MinutesAttendanceOffice


class CRUDMinutesAttendanceOffice:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_membership_ids(
        self, membership_ids: list[int]
    ) -> list[MinutesAttendanceOffice]:
        statement = (
            select(MinutesAttendanceOffice)
            .where(col(MinutesAttendanceOffice.speaker_id).is_not(None))
            .where(col(MinutesAttendanceOffice.speaker_id).in_(membership_ids))
            .order_by(
                col(MinutesAttendanceOffice.minutes_id),
                col(MinutesAttendanceOffice.id),
            )
        )
        return list(self.session.exec(statement).all())

    def get_max_id(self) -> Optional[int]:
        statement = select(func.max(col(MinutesAttendanceOffice.id)))
        return self.session.exec(statement).one()
