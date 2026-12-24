from sqlmodel import Session, col, select

from database.budget_line import BudgetLine
from database.report import Report


class CRUDBudgetLine:
    def __init__(self, session: Session):
        self.session = session

    def get_all_by_sprs_report_ids_excluding_report_ids(
        self, sprs_report_ids: list[str], excluded_report_ids: list[int]
    ) -> list[BudgetLine]:
        statement = (
            select(BudgetLine)
            .join(Report, col(Report.report_id) == col(BudgetLine.sprs_report_id))
            .where(col(BudgetLine.sprs_report_id).in_(sprs_report_ids))
            .where(col(Report.id).not_in(excluded_report_ids))
            .order_by(col(BudgetLine.ordinal), col(BudgetLine.position))
        )
        return list(self.session.exec(statement).all())
