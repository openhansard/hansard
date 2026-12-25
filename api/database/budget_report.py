from typing import Optional

from sqlalchemy.dialects.postgresql import ENUM
from sqlmodel import Field, SQLModel

from enums import BudgetReportKind


class BudgetReport(SQLModel, table=True):
    __tablename__ = "budget_report"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    financial_year: int
    kind: BudgetReportKind = Field(
        sa_type=ENUM(BudgetReportKind, name="budgetreportkind", create_type=False)
    )
    body_printed: Optional[str] = None
    head_code: Optional[str] = None
    is_on_account: bool
    sprs_report_id: str
    period_printed: Optional[str] = None
