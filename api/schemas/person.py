from datetime import date
from typing import Optional

from pydantic import BaseModel

from enums import DatePrecision, PersonNameSpellingKind


class PartyAffiliationSourceReportData(BaseModel):
    report_slug: str
    sitting_date: date


class PartyAffiliationData(BaseModel):
    party: str
    started_on: date
    started_on_precision: DatePrecision
    is_started_on_upper_bound: bool
    event: str
    source_url: Optional[str]
    source_report: Optional[PartyAffiliationSourceReportData]


class MembershipData(BaseModel):
    parliament_number: int
    legislative_assembly_election_year: Optional[int]
    party: str
    party_affiliations: list[PartyAffiliationData]
    is_legislative_assembly: bool
    is_member: bool
    is_sitting: bool
    constituencies: list[str]
    first_sitting_date: Optional[date]
    last_sitting_date: Optional[date]


class PersonNameSpellingData(BaseModel):
    spelling: str
    kind: PersonNameSpellingKind
    note: str


class PersonData(BaseModel):
    person_id: int
    person_slug: str
    canonical_name: str
    name_variants: list[str]
    name_spellings: list[PersonNameSpellingData]
    memberships: list[MembershipData]


class GetAllPersonsResponse(BaseModel):
    persons: list[PersonData]


class PersonMembershipData(BaseModel):
    parliament_number: int
    legislative_assembly_election_year: Optional[int]
    party: str
    party_affiliations: list[PartyAffiliationData]
    is_legislative_assembly: bool
    is_member: bool
    is_sitting: bool
    constituencies: list[str]
    first_sitting_date: Optional[date]
    last_sitting_date: Optional[date]
    present_count: int
    absent_count: int
    address_count: int


class ParliamentCountData(BaseModel):
    parliament_number: int
    legislative_assembly_election_year: Optional[int]
    speech_count: int
    questions_asked_count: int
    present_count: int
    absent_count: int


class GetPersonResponse(BaseModel):
    person_id: int
    person_slug: str
    canonical_name: str
    name_variants: list[str]
    name_spellings: list[PersonNameSpellingData]
    memberships: list[PersonMembershipData]
    parliament_counts: list[ParliamentCountData]


class PersonReportData(BaseModel):
    report_slug: str
    title: str
    subtitle: str
    report_type: str
    sitting_date: date
    parliament_number: int
    speech_count: int
    first_speech_ordinal: Optional[int]
    division_count: int


class ReportTypeCountData(BaseModel):
    report_type: str
    count: int


class GetPersonReportsResponse(BaseModel):
    reports: list[PersonReportData]
    page: int
    page_size: int
    has_next_page: bool
    total_count: int
    questions_asked_count: int
    type_counts: list[ReportTypeCountData]
