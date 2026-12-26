from sqlmodel import Session, col, select

from database.recorded_dissent import RecordedDissent
from database.report import Report


class CRUDRecordedDissent:
    def __init__(self, session: Session):
        self.session = session

    def get_all(self) -> list[RecordedDissent]:
        statement = select(RecordedDissent).order_by(
            col(RecordedDissent.sitting_date).desc(), col(RecordedDissent.id)
        )
        return list(self.session.exec(statement).all())

    def get_all_report_ids(self) -> list[int]:
        statement = (
            select(Report.id)
            .join(
                RecordedDissent,
                col(RecordedDissent.sprs_report_id) == col(Report.report_id),
            )
            .distinct()
        )
        return list(self.session.exec(statement).all())
