from sqlmodel import Session, col, select

from database.motion_result import MotionResult


class CRUDMotionResult:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_sprs_report_ids(
        self, sprs_report_ids: list[str]
    ) -> list[MotionResult]:
        statement = (
            select(MotionResult)
            .where(col(MotionResult.sprs_report_id).in_(sprs_report_ids))
            .order_by(col(MotionResult.id))
        )
        return list(self.session.exec(statement).all())
