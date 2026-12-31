from datetime import date
from typing import Optional

from pydantic import BaseModel, Field

from enums import (
    BillReportPart,
    BillStage,
    ColumnNote,
    DivisionVoteChoice,
    DivisionVoteListSource,
    PictureKind,
    RepeatKind,
    SpeechKind,
    SpeechLinkStatus,
)
from schemas.division import DivisionQuestionData
from schemas.select_committee_report import SelectCommitteeReportData
from utils.api_docs_text import (
    ASKER_REPEAT_OF_DESCRIPTION,
    CONTINUED_REPORTS_DESCRIPTION,
    DEBATE_REPORTS_DESCRIPTION,
    FIRST_SPEAKER_NAME_DESCRIPTION,
    IS_SHARED_ROLE_CREDIT_DESCRIPTION,
    SPEECH_KIND_DESCRIPTION,
    TEXT_CHANGE_FOUND_DATE_DESCRIPTION,
)


class SpeechData(BaseModel):
    ordinal: int
    speaker_label: str
    language_note: Optional[str]
    transcript: str
    kind: Optional[SpeechKind] = Field(description=SPEECH_KIND_DESCRIPTION)
    person_id: Optional[int]
    person_slug: str
    person_name: str
    is_shared_role_credit: bool = Field(description=IS_SHARED_ROLE_CREDIT_DESCRIPTION)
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


class AskerRepeatData(BaseModel):
    kind: RepeatKind
    report_slug: str
    title: str
    sitting_date: date


class ContinuedReportData(BaseModel):
    report_slug: str
    title: str
    sitting_date: date


class AskerData(BaseModel):
    person_id: int
    person_slug: str
    person_name: str
    printed_name: str
    reader_person_name: str
    repeat_of: list[AskerRepeatData] = Field(description=ASKER_REPEAT_OF_DESCRIPTION)


class ReportBillReportData(BaseModel):
    report_slug: str
    title: str
    sitting_date: date
    stages: list[BillStage]


class ReportBillActData(BaseModel):
    sso_code: str
    title: str
    is_made_by_bill: bool


class ReportLinkedBillData(BaseModel):
    title: str
    bill_text_url: Optional[str]
    reports: list[ReportBillReportData]
    select_committee_reports: list[SelectCommitteeReportData]
    acts: list[ReportBillActData]


class ReportBillData(ReportLinkedBillData):
    report_part: Optional[BillReportPart]
    passed_bill: Optional[ReportLinkedBillData]
    lapsed_bills: list[ReportLinkedBillData]


class ReportDebateReportData(BaseModel):
    report_slug: str
    sitting_date: date
    title: str
    report_type: str
    first_speaker_name: Optional[str] = Field(
        description=FIRST_SPEAKER_NAME_DESCRIPTION
    )


class ReportDivisionNoteData(BaseModel):
    count_line_ordinal: int
    non_chair_speech_ordinal: Optional[int]
    is_list_before_count_line: bool
    question_text: Optional[str]


class ReportDivisionWithoutNamesData(BaseModel):
    count_line_ordinal: int
    question_text: Optional[str]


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
    question: Optional[DivisionQuestionData]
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
    column_start: Optional[int]
    column_end: Optional[int]
    speeches: list[SpeechData]
    askers: list[AskerData]
    continued_reports: list[ContinuedReportData] = Field(
        description=CONTINUED_REPORTS_DESCRIPTION
    )
    speech_link: Optional[SpeechLinkData]
    text_change_found_date: Optional[date] = Field(
        description=TEXT_CHANGE_FOUND_DATE_DESCRIPTION
    )
    referenced_written_answer: Optional[ReferencedReportData]
    referencing_oral_answer: Optional[ReferencedReportData]
    previous_report: Optional[ReferencedReportData]
    next_report: Optional[ReferencedReportData]
    bill: Optional[ReportBillData]
    debate_reports: Optional[list[ReportDebateReportData]] = Field(
        description=DEBATE_REPORTS_DESCRIPTION
    )
    division_notes: list[ReportDivisionNoteData]
    divisions: list[ReportDivisionData]
    divisions_without_names: list[ReportDivisionWithoutNamesData]
    pictures: list[ReportPictureData]
    budget_financial_year: Optional[int]
    budget_head_code: Optional[str]


class GetReportMatchedWordsResponse(BaseModel):
    words: list[str]
    quoted_texts: list[str]
