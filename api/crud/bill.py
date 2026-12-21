from typing import Optional

from sqlmodel import Session, col, select

from database.bill import Bill


class CRUDBill:
    def __init__(self, session: Session):
        self.session = session

    def get_by_ids(self, bill_ids: list[int]) -> list[Bill]:
        statement = (
            select(Bill).where(col(Bill.id).in_(bill_ids)).order_by(col(Bill.id))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_passed_bill_ids(self, passed_bill_ids: list[int]) -> list[Bill]:
        statement = (
            select(Bill)
            .where(col(Bill.passed_bill_id).in_(passed_bill_ids))
            .order_by(col(Bill.first_sitting_date), col(Bill.id))
        )
        return list(self.session.exec(statement).all())

    def get_repealed_act_url_to_bill_ids_by_is_passed(
        self, is_passed: bool
    ) -> dict[Optional[str], list[int]]:
        statement = (
            select(Bill.repealed_act_url, Bill.id)
            .where(Bill.is_passed == is_passed)
            .where(col(Bill.repealed_act_url).is_not(None))
            .order_by(col(Bill.repealed_act_url), col(Bill.id))
        )
        repealed_act_url_to_bill_ids: dict[Optional[str], list[int]] = {}
        for repealed_act_url, bill_id in self.session.exec(statement).all():
            repealed_act_url_to_bill_ids.setdefault(repealed_act_url, []).append(
                bill_id
            )
        return repealed_act_url_to_bill_ids
