from datetime import date, datetime, time

from sqlmodel import Session, col, func, select

from database.office_printed_range import OfficePrintedRange


class CRUDOfficePrintedRange:
    def __init__(self, session: Session):
        self.session = session

    def get_all(self) -> list[OfficePrintedRange]:
        statement = select(OfficePrintedRange).order_by(
            col(OfficePrintedRange.first_sitting_date), col(OfficePrintedRange.id)
        )
        return list(self.session.exec(statement).all())

    def get_all_by_membership_id(self, membership_id: int) -> list[OfficePrintedRange]:
        statement = (
            select(OfficePrintedRange)
            .where(OfficePrintedRange.speaker_id == membership_id)
            .order_by(
                col(OfficePrintedRange.first_sitting_date), col(OfficePrintedRange.id)
            )
        )
        return list(self.session.exec(statement).all())

    def get_all_by_membership_ids(
        self, membership_ids: list[int]
    ) -> list[OfficePrintedRange]:
        statement = (
            select(OfficePrintedRange)
            .where(col(OfficePrintedRange.speaker_id).in_(membership_ids))
            .order_by(
                col(OfficePrintedRange.first_sitting_date), col(OfficePrintedRange.id)
            )
        )
        return list(self.session.exec(statement).all())

    def get_all_by_membership_ids_and_sitting_date_in_range(
        self, membership_ids: list[int], sitting_date: date
    ) -> list[OfficePrintedRange]:
        sitting_datetime = datetime.combine(sitting_date, time.min)
        statement = (
            select(OfficePrintedRange)
            .where(col(OfficePrintedRange.speaker_id).in_(membership_ids))
            .where(col(OfficePrintedRange.first_sitting_date) <= sitting_datetime)
            .where(col(OfficePrintedRange.last_sitting_date) >= sitting_datetime)
        )
        return list(self.session.exec(statement).all())

    def get_office_printed_to_sitting_count(self) -> dict[str, int]:
        statement = select(
            col(OfficePrintedRange.office_printed),
            func.sum(OfficePrintedRange.sitting_count),
        ).group_by(col(OfficePrintedRange.office_printed))
        rows = self.session.exec(statement).all()
        return {office_printed: sitting_count for office_printed, sitting_count in rows}
