from datetime import date

from pydantic import BaseModel

from enums import BillReportRole


class PersonBillReportData(BaseModel):
    report_slug: str
    sitting_date: date
    parliament_number: int
    role: BillReportRole


class PersonBillData(BaseModel):
    bill_key: str
    title: str
    first_sitting_date: date
    last_sitting_date: date
    is_passed: bool
    act_count: int
    printed_speakers: list[str]
    reading_speech_count: int
    budget_debate_speech_count: int
    reading_report_count: int
    budget_debate_report_count: int
    reports: list[PersonBillReportData]


class GetPersonBillsResponse(BaseModel):
    bills: list[PersonBillData]
    page: int
    page_size: int
    has_next_page: bool
    total_count: int
