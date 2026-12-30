from datetime import date
from typing import Optional

from pydantic import BaseModel

from enums import OfficeClass


class SittingReportData(BaseModel):
    report_slug: str
    title: str
    subtitle: str
    report_type: str
    speech_number: int
    is_text_available: bool
    division_count: int


class AttendanceLeaveNoteData(BaseModel):
    printing_sitting_date: Optional[date]
    start_date: Optional[date]
    end_date: Optional[date]
    end_text: Optional[str]


class AttendanceOfficeData(BaseModel):
    office_printed: str
    office_class: OfficeClass


class AttendanceData(BaseModel):
    name: str
    is_present: bool
    constituency: str
    person_id: Optional[int]
    person_slug: str
    person_name: str
    leave_note: Optional[AttendanceLeaveNoteData]
    offices: list[AttendanceOfficeData]
    oath_place: Optional[str]


class SittingPersonData(BaseModel):
    person_id: int
    person_slug: str
    person_name: str


class SittingReportPeopleData(BaseModel):
    askers: list[SittingPersonData]
    first_speaker: Optional[SittingPersonData]


class GetSittingResponse(BaseModel):
    sitting_date: date
    parliament_number: int
    volume_number: int
    sitting_number: Optional[int]
    session_number: Optional[int]
    start_time: Optional[str]
    previous_sitting_date: Optional[date]
    next_sitting_date: Optional[date]
    reports: list[SittingReportData]
    is_attendance_available: bool
    attendance: list[AttendanceData]


class SittingChamberTitleData(BaseModel):
    report_slug: str
    title: str


class SittingData(BaseModel):
    sitting_date: date
    parliament_number: int
    legislative_assembly_election_year: Optional[int]
    volume_number: int
    sitting_number: Optional[int]
    session_number: Optional[int]
    report_count: int
    written_answer_count: int
    written_statement_count: int
    chamber_titles: list[SittingChamberTitleData]


class GetAllSittingsResponse(BaseModel):
    sittings: list[SittingData]


class OpeningSittingMemberData(BaseModel):
    name: str
    constituency: str
    person_id: Optional[int]
    person_slug: str
    person_name: str
    party: str
    offices: list[AttendanceOfficeData]


class OpeningSittingNominatedMemberData(BaseModel):
    person_id: int
    person_slug: str
    person_name: str
    first_sitting_date: date


class OpeningSittingData(BaseModel):
    sitting_date: date
    parliament_number: int
    legislative_assembly_election_year: Optional[int]
    members: list[OpeningSittingMemberData]
    nominated_members: list[OpeningSittingNominatedMemberData]


class GetAllOpeningSittingsResponse(BaseModel):
    opening_sittings: list[OpeningSittingData]
