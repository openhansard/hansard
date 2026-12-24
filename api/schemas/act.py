from datetime import date
from typing import Optional

from pydantic import BaseModel

from enums import ActHistoryEntryKind, BillLinkSource, BillStage
from schemas.select_committee_report import SelectCommitteeReportData


class ActSummaryData(BaseModel):
    sso_code: str
    title: str
    repeal_status: Optional[str]


class GetAllActsResponse(BaseModel):
    acts: list[ActSummaryData]


class ActEntryReportData(BaseModel):
    report_slug: str
    title: str
    subtitle: str
    report_type: str
    sitting_date: date
    stages: list[BillStage]


class ActEntryLinkedBillData(BaseModel):
    bill_key: str
    title: str
    first_sitting_date: date
    last_sitting_date: date
    is_passed: bool
    bill_text_url: Optional[str]
    act_count: int
    reports: list[ActEntryReportData]
    select_committee_reports: list[SelectCommitteeReportData]


class ActEntryBillData(ActEntryLinkedBillData):
    lapsed_bills: list[ActEntryLinkedBillData]


class ActEntryData(BaseModel):
    ordinal: int
    kind: ActHistoryEntryKind
    printed_title: str
    printed_law_number: str
    printed_bill_number: Optional[str]
    first_reading_date: Optional[date]
    second_reading_date: Optional[date]
    third_reading_date: Optional[date]
    commencement_date: Optional[date]
    bill_link_source: Optional[BillLinkSource]
    bill: Optional[ActEntryBillData]


class GetActResponse(BaseModel):
    sso_code: str
    title: str
    sso_url: str
    repeal_status: Optional[str]
    repeal_date: Optional[date]
    entries: list[ActEntryData]
    bill: Optional[ActEntryBillData]
    bills: list[ActEntryBillData]
