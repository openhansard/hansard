from sqlmodel import Session, col, select

from database.recorded_dissent_member import RecordedDissentMember


class CRUDRecordedDissentMember:
    def __init__(self, session: Session):
        self.session = session

    def get_all(self) -> list[RecordedDissentMember]:
        statement = select(RecordedDissentMember).order_by(
            col(RecordedDissentMember.recorded_dissent_id),
            col(RecordedDissentMember.list_source),
            col(RecordedDissentMember.ordinal),
        )
        return list(self.session.exec(statement).all())
