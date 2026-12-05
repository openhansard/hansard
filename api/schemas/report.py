from datetime import date
from typing import Optional

from pydantic import BaseModel

from enums import (
    BillReportPart,
    BillStage,
    ColumnNote,
    DivisionQuestionSource,
    DivisionVoteChoice,
    DivisionVoteListSource,
    PictureKind,
    SpeechKind,
    SpeechLinkStatus,
)
from schemas.select_committee_report import SelectCommitteeReportData


class SpeechData(BaseModel):
    ordinal: int
    speaker_label: str
    language_note: Optional[str]
    transcript: str
    kind: Optional[SpeechKind]
    person_id: Optional[int]
    person_slug: str
    person_name: str
    is_shared_role_credit: bool
    anchor: str
    column_start: Optional[int]
    column_note: Optional[ColumnNote]
    column_suggested: Optional[int]


class SpeechLinkData(BaseModel):
    status: SpeechLinkStatus
    ordinal: Optional[int]


class ReferencedReportData(BaseModel):
    report_slug: str
    title: str


class AskerData(BaseModel):
    person_id: int
    person_slug: str
    person_name: str
    printed_name: str
    reader_person_name: str


class ReportBillReportData(BaseModel):
    report_slug: str
    sitting_date: date
    stages: list[BillStage]


class ReportBillActData(BaseModel):
    sso_code: str
    title: str
    is_made_by_bill: bool


class ReportBillData(BaseModel):
    title: str
    report_part: Optional[BillReportPart]
    reports: list[ReportBillReportData]
    select_committee_reports: list[SelectCommitteeReportData]
    acts: list[ReportBillActData]


class ReportDivisionNoteData(BaseModel):
    count_line_ordinal: int
    non_chair_speech_ordinal: Optional[int]
    is_list_before_count_line: bool


class ReportColumnRangeData(BaseModel):
    column_start: Optional[int]
    column_end: Optional[int]


class TypedTableData(BaseModel):
    caption: str
    header_rows: list[list[str]]
    body_rows: list[list[str]]
    notes: list[str]


class TypedCopyData(BaseModel):
    heading: str
    tables: list[TypedTableData]


class ReportPictureData(BaseModel):
    picture_index: int
    kind: PictureKind
    follows_ordinal: Optional[int]
    sha256: str
    typed_copy: Optional[TypedCopyData]


class ReportDivisionVoteData(BaseModel):
    printed_name: str
    vote_choice: DivisionVoteChoice
    party: Optional[str]
    is_party_uncertain: bool
    person_id: Optional[int]
    person_slug: Optional[str]
    person_name: Optional[str]
    constituency: str


class ReportDivisionData(BaseModel):
    count_line_ordinal: int
    list_source: DivisionVoteListSource
    minutes_sitting_date: Optional[date]
    minutes_file_url: Optional[str]
    question_text: Optional[str]
    question_source: DivisionQuestionSource
    question_referred_text: Optional[str]
    votes: list[ReportDivisionVoteData]


class GetReportResponse(BaseModel):
    report_slug: str
    title: str
    subtitle: str
    report_type: str
    parliament_number: int
    volume_number: int
    sitting_number: Optional[int]
    sitting_date: date
    official_record_url: str
    is_text_available: bool
    speeches: list[SpeechData]
    askers: list[AskerData]
    speech_link: Optional[SpeechLinkData]
    referenced_written_answer: Optional[ReferencedReportData]
    referencing_oral_answer: Optional[ReferencedReportData]
    previous_report: Optional[ReferencedReportData]
    next_report: Optional[ReferencedReportData]
    bill: Optional[ReportBillData]
    division_notes: list[ReportDivisionNoteData]
    divisions: list[ReportDivisionData]
    pictures: list[ReportPictureData]


class GetReportMatchedWordsResponse(BaseModel):
    words: list[str]
