import csv
from functools import cache
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, field_validator

from enums import BudgetSide

# NOTE: one row for each head debated in the Budgets of 1956 to 1976 that belonged to a ministry. The rule and the heads left out are in docs/adr/0011-links-come-from-fixed-rules.md
_BUDGET_HEAD_MINISTRIES_PATH = (
    Path(__file__).parent.parent / "data" / "budget_head_ministries.csv"
)


class BudgetHeadMinistry(BaseModel):
    financial_year: int
    head_code: str
    body_printed: str
    side: Optional[BudgetSide]
    ministry_name: str

    @field_validator("side", mode="before")
    @classmethod
    def _get_side_or_none(cls, value: str) -> Optional[str]:
        return value or None


@cache
def get_budget_head_to_budget_head_ministry() -> dict[
    tuple[int, str], BudgetHeadMinistry
]:
    with _BUDGET_HEAD_MINISTRIES_PATH.open(encoding="utf-8", newline="") as csv_file:
        budget_head_ministries = [
            BudgetHeadMinistry.model_validate(row) for row in csv.DictReader(csv_file)
        ]
    return {
        (
            budget_head_ministry.financial_year,
            budget_head_ministry.head_code,
        ): budget_head_ministry
        for budget_head_ministry in budget_head_ministries
    }
