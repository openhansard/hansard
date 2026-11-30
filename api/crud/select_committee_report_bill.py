from sqlmodel import Session, col, select

from database.select_committee_report_bill import SelectCommitteeReportBill


class CRUDSelectCommitteeReportBill:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_bill_ids(
        self, bill_ids: list[int]
    ) -> list[SelectCommitteeReportBill]:
        statement = (
            select(SelectCommitteeReportBill)
            .where(col(SelectCommitteeReportBill.bill_id).in_(bill_ids))
            .order_by(
                col(SelectCommitteeReportBill.bill_id),
                col(SelectCommitteeReportBill.id),
            )
        )
        return list(self.session.exec(statement).all())
