from typing import Optional

from sqlalchemy.dialects.postgresql import ENUM
from sqlmodel import Field, SQLModel

from enums import BudgetLineFlag, BudgetLineKind, BudgetSide


class BudgetLine(SQLModel, table=True):
    __tablename__ = "budget_line"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    ordinal: int
    position: int
    kind: BudgetLineKind = Field(
        sa_type=ENUM(BudgetLineKind, name="budgetlinekind", create_type=False)
    )
    side: Optional[BudgetSide] = Field(
        default=None,
        sa_type=ENUM(BudgetSide, name="budgetside", create_type=False),
    )
    head_printed: Optional[str] = None
    head_code: Optional[str] = None
    amount_printed: Optional[str] = None
    flag: Optional[BudgetLineFlag] = Field(
        default=None,
        sa_type=ENUM(BudgetLineFlag, name="budgetlineflag", create_type=False),
    )
    paper_printed: Optional[str] = None
    period_printed: Optional[str] = None
    wording_printed: Optional[str] = None
    sprs_report_id: str
