from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel

from enums import (
    AttendanceOfficeSource,
    MinistrySeeAlsoDirection,
    OfficeClass,
    OfficeMisreadNeighbourSide,
)


class MinistryIndexHolderData(BaseModel):
    name: str
    role: str


class MinistryIndexRenameData(BaseModel):
    earlier_name: str
    later_name: str
    effective_date_printed: str
    source_url: str


class MinistryIndexEntryData(BaseModel):
    slug: str
    name: str
    first_sitting_date: date
    last_sitting_date: date
    holders: list[MinistryIndexHolderData]
    vacant_since: Optional[date]
    renames: list[MinistryIndexRenameData]
    is_ministry_with_questions: bool


class GetAllMinistriesResponse(BaseModel):
    ministries: list[MinistryIndexEntryData]
    portfolios: list[MinistryIndexEntryData]
    offices: list[MinistryIndexEntryData]
    former_ministries: list[MinistryIndexEntryData]
    former_offices: list[MinistryIndexEntryData]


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
    slug: Optional[str]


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
    legislative_assembly_election_year: Optional[int]
    is_continued_into_parliament_1: bool
    ranges: list[PrintedRangeData]


class MinistryRenameData(BaseModel):
    name: str
    effective_date_printed: str
    source_title: str
    source_url: str


class MinistryPrintedNameData(BaseModel):
    name: str
    first_sitting_date: date
    last_sitting_date: date
    renamed_to: Optional[MinistryRenameData]


class MinistrySeeAlsoData(BaseModel):
    direction: MinistrySeeAlsoDirection
    slug: str
    name: str
    effective_date_printed: str
    source_url: str


class MinistryPageHolderData(BaseModel):
    person_id: int
    person_slug: str
    name: str
    memberships: list[PersonPrintedRangesMembershipData]


class GetMinistryResponse(BaseModel):
    slug: str
    name: str
    is_former: bool
    names: list[MinistryPrintedNameData]
    see_also: list[MinistrySeeAlsoData]
    holders: list[MinistryPageHolderData]


class GetPersonPrintedRangesResponse(BaseModel):
    person_id: int
    memberships: list[PersonPrintedRangesMembershipData]


class GetReportOfficesResponse(BaseModel):
    put_to: list[PutToData]
    answered_by: list[AnsweredByData]
