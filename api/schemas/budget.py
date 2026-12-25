from datetime import date
from typing import Optional

from pydantic import BaseModel

from enums import BillStage, BudgetSide


class GetAllBudgetsResponse(BaseModel):
    financial_years: list[int]


class BudgetDebateData(BaseModel):
    report_slug: str
    sitting_date: date


class BudgetStatementData(BaseModel):
    title: str
    reports: list[BudgetDebateData]


class BudgetVoteOnAccountData(BaseModel):
    reports: list[BudgetDebateData]


class BudgetHeadData(BaseModel):
    body_printed: Optional[str]
    head_printed: Optional[str]
    debates: list[BudgetDebateData]


class BudgetUnnamedHeadsData(BaseModel):
    report_slug: str
    heads_printed: list[str]
    sitting_date: date


class BudgetHeadSectionData(BaseModel):
    side: Optional[BudgetSide]
    heads: list[BudgetHeadData]
    unnamed: list[BudgetUnnamedHeadsData]


class BudgetTotalData(BaseModel):
    side: Optional[BudgetSide]
    amount_printed: str
    paper_printed: Optional[str]
    report_slug: str
    wording_printed: Optional[str]


class BudgetSupplyBillData(BaseModel):
    report_slug: str
    title: str
    stages: list[BillStage]
    sitting_date: date


class GetBudgetResponse(BaseModel):
    financial_year: int
    period_printed: Optional[str]
    first_sitting_date: date
    previous_financial_year: Optional[int]
    next_financial_year: Optional[int]
    statements: list[BudgetStatementData]
    vote_on_account: Optional[BudgetVoteOnAccountData]
    head_sections: list[BudgetHeadSectionData]
    totals: list[BudgetTotalData]
    supply_bill: list[BudgetSupplyBillData]
    statement_in_bill_reading: Optional[BudgetDebateData]
