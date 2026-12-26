from typing import Optional

from sqlmodel import Session, col, select

from database.budget_report import BudgetReport
from database.report import Report
from enums import BudgetReportKind


class CRUDBudgetReport:
    def __init__(self, session: Session):
        self.session = session

    def get_by_sprs_report_id(self, sprs_report_id: str) -> Optional[BudgetReport]:
        statement = select(BudgetReport).where(
            col(BudgetReport.sprs_report_id) == sprs_report_id
        )
        return self.session.exec(statement).first()

    # NOTE: the order the record prints: sitting date, then place within the sitting
    def get_all_by_financial_year_excluding_report_ids(
        self, financial_year: int, excluded_report_ids: list[int]
    ) -> list[BudgetReport]:
        statement = (
            select(BudgetReport)
            .join(Report, col(Report.report_id) == col(BudgetReport.sprs_report_id))
            .where(col(BudgetReport.financial_year) == financial_year)
            .where(col(Report.id).not_in(excluded_report_ids))
            .order_by(
                col(Report.sitting_date),
                col(Report.printed_place).nulls_last(),
                col(Report.speech_number),
                col(Report.id),
            )
        )
        return list(self.session.exec(statement).all())

    def get_all_by_kind_and_is_on_account_distinct_on_financial_year_and_head_code_excluding_report_ids(
        self,
        kind: BudgetReportKind,
        is_on_account: bool,
        excluded_report_ids: list[int],
    ) -> list[BudgetReport]:
        statement = (
            select(BudgetReport)
            .join(Report, col(Report.report_id) == col(BudgetReport.sprs_report_id))
            .where(col(BudgetReport.kind) == kind)
            .where(col(BudgetReport.is_on_account) == is_on_account)
            .where(col(BudgetReport.head_code).is_not(None))
            .where(col(Report.id).not_in(excluded_report_ids))
            .distinct(col(BudgetReport.financial_year), col(BudgetReport.head_code))
            .order_by(col(BudgetReport.financial_year), col(BudgetReport.head_code))
        )
        return list(self.session.exec(statement).all())

    # NOTE: the newest year first, and each year in the order the record prints
    def get_all_by_kind_and_is_on_account_and_min_financial_year_excluding_report_ids(
        self,
        kind: BudgetReportKind,
        is_on_account: bool,
        min_financial_year: int,
        excluded_report_ids: list[int],
    ) -> list[BudgetReport]:
        statement = (
            select(BudgetReport)
            .join(Report, col(Report.report_id) == col(BudgetReport.sprs_report_id))
            .where(col(BudgetReport.kind) == kind)
            .where(col(BudgetReport.is_on_account) == is_on_account)
            .where(col(BudgetReport.financial_year) >= min_financial_year)
            .where(col(Report.id).not_in(excluded_report_ids))
            .order_by(
                col(BudgetReport.financial_year).desc(),
                col(Report.sitting_date),
                col(Report.printed_place).nulls_last(),
                col(Report.speech_number),
                col(Report.id),
            )
        )
        return list(self.session.exec(statement).all())

    def get_all_financial_years_by_financial_years_excluding_report_ids(
        self, financial_years: list[int], excluded_report_ids: list[int]
    ) -> list[int]:
        statement = (
            select(BudgetReport.financial_year)
            .join(Report, col(Report.report_id) == col(BudgetReport.sprs_report_id))
            .where(col(BudgetReport.financial_year).in_(financial_years))
            .where(col(Report.id).not_in(excluded_report_ids))
            .distinct()
        )
        return list(self.session.exec(statement).all())

    def get_all_financial_years_excluding_report_ids(
        self, excluded_report_ids: list[int]
    ) -> list[int]:
        statement = (
            select(BudgetReport.financial_year)
            .join(Report, col(Report.report_id) == col(BudgetReport.sprs_report_id))
            .where(col(Report.id).not_in(excluded_report_ids))
            .distinct()
            .order_by(col(BudgetReport.financial_year))
        )
        return list(self.session.exec(statement).all())
