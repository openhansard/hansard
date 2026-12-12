from datetime import date
from typing import Optional

from pydantic import BaseModel

from enums import SpeechKind
from schemas.report_link import ReportLinkLineData


class SpeechMatchData(BaseModel):
    report_slug: str
    title: str
    report_type: str
    sitting_date: date
    parliament_number: int
    ordinal: int
    speaker_label: str
    kind: Optional[SpeechKind]
    person_id: Optional[int]
    person_slug: str
    person_name: str
    snippet: str
    anchor: str
    report_match_count: int
    report_links: list[ReportLinkLineData]


class SearchSpeechesResponse(BaseModel):
    results: list[SpeechMatchData]
    page: int
    page_size: int
    has_next_page: bool
    total_count: int
    is_total_capped: bool


class ReportMatchData(BaseModel):
    report_slug: str
    title: str
    report_type: str
    sitting_date: date
    parliament_number: int
    is_text_available: bool
    snippet: str
    division_count: int
    report_links: list[ReportLinkLineData]


class SearchReportsResponse(BaseModel):
    results: list[ReportMatchData]
    page: int
    page_size: int
    has_next_page: bool
    total_count: int
    is_total_capped: bool


class ReportWordsMatchData(BaseModel):
    report_slug: str
    title: str
    report_type: str
    sitting_date: date
    parliament_number: int
    is_text_available: bool
    snippet: str
    division_count: int
    speech_ordinal: Optional[int]
    report_links: list[ReportLinkLineData]


class SearchReportMatchesResponse(BaseModel):
    results: list[ReportWordsMatchData]
    page: int
    page_size: int
    has_next_page: bool
    total_count: int
    is_total_capped: bool
