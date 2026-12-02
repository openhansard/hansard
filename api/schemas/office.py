from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel

from enums import (
    AttendanceOfficeSource,
    OfficeClass,
    OfficeMisreadNeighbourSide,
    OfficeTitleMinistrySource,
)


class MinistryIndexHolderData(BaseModel):
    name: str
    role: str


class MinistryIndexEntryData(BaseModel):
    slug: str
    name: str
    first_sitting_date: date
    last_sitting_date: date
    holders: list[MinistryIndexHolderData]
    vacant_since: Optional[date]


class GetAllMinistriesResponse(BaseModel):
    ministries: list[MinistryIndexEntryData]
    portfolios: list[MinistryIndexEntryData]
    offices: list[MinistryIndexEntryData]
    former_ministries: list[MinistryIndexEntryData]
    former_offices: list[MinistryIndexEntryData]


class MinistryTitleData(BaseModel):
    office_printed: str
    source: OfficeTitleMinistrySource


class MinistrySeeAlsoData(BaseModel):
    ministry_id: int
    name: str
    note: str
    source_url: str


class GetMinistryResponse(BaseModel):
    id: int
    name: str
    titles: list[MinistryTitleData]
    see_also: list[MinistrySeeAlsoData]


class MinistryReferenceData(BaseModel):
    id: int
    name: str


class PutToData(BaseModel):
    ordinal: int
    office_printed: str
    printed_text: str
    ministries: list[MinistryReferenceData]


class AnsweredByData(BaseModel):
    ordinal: int
    printed_name: str
    membership_id: Optional[int]
    office_printed: str
    office_class: Optional[OfficeClass]
    answering_for_printed: str
    ministries: list[MinistryReferenceData]


class MinistryQuestionData(BaseModel):
    report_slug: str
    title: str
    sitting_date: date
    report_type: str
    put_to: list[PutToData]
    answered_by: list[AnsweredByData]


class GetMinistryQuestionsResponse(BaseModel):
    total_count: int
    questions: list[MinistryQuestionData]


class PrintEvidenceData(BaseModel):
    sitting_date: date
    entry_line_printed: str
    source: AttendanceOfficeSource
    extracted_at: datetime


class OfficeLaneData(BaseModel):
    name: str
    role: str


class OfficeMisreadData(BaseModel):
    neighbour_office_printed: str
    neighbour_side: OfficeMisreadNeighbourSide


class MinutesTitleData(BaseModel):
    office_printed: str
    sitting_count: int


class PrintedRangeData(BaseModel):
    office_printed: str
    office_class: OfficeClass
    ministries: list[MinistryReferenceData]
    lanes: list[OfficeLaneData]
    sitting_count: int
    first_print: PrintEvidenceData
    last_print: PrintEvidenceData
    misread: Optional[OfficeMisreadData]
    minutes_titles: list[MinutesTitleData]


class GetMembershipPrintedRangesResponse(BaseModel):
    membership_id: int
    ranges: list[PrintedRangeData]


class PersonPrintedRangesMembershipData(BaseModel):
    membership_id: int
    parliament_number: int
    is_continued_into_parliament_1: bool
    ranges: list[PrintedRangeData]


class GetPersonPrintedRangesResponse(BaseModel):
    person_id: int
    memberships: list[PersonPrintedRangesMembershipData]


class GetReportOfficesResponse(BaseModel):
    put_to: list[PutToData]
    answered_by: list[AnsweredByData]
