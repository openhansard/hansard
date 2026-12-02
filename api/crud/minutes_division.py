from sqlmodel import Session, col, select

from database.minutes_division import MinutesDivision


class CRUDMinutesDivision:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_division_id(self, division_id: int) -> list[MinutesDivision]:
        statement = (
            select(MinutesDivision)
            .where(MinutesDivision.division_id == division_id)
            .order_by(col(MinutesDivision.minutes_id), col(MinutesDivision.ordinal))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_division_ids(self, division_ids: list[int]) -> list[MinutesDivision]:
        statement = (
            select(MinutesDivision)
            .where(col(MinutesDivision.division_id).in_(division_ids))
            .order_by(
                col(MinutesDivision.division_id),
                col(MinutesDivision.minutes_id),
                col(MinutesDivision.ordinal),
            )
        )
        return list(self.session.exec(statement).all())
