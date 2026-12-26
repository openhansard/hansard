from sqlmodel import Session, col, select

from database.minutes_recorded_dissent import MinutesRecordedDissent


class CRUDMinutesRecordedDissent:
    def __init__(self, session: Session):
        self.session = session

    def get_all(self) -> list[MinutesRecordedDissent]:
        statement = select(MinutesRecordedDissent).order_by(
            col(MinutesRecordedDissent.minutes_id),
            col(MinutesRecordedDissent.ordinal),
        )
        return list(self.session.exec(statement).all())
