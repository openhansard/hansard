from datetime import date
from typing import Optional

from pydantic import BaseModel, Field

from enums import SpeechKind
from schemas.report_link import ReportLinkLineData
from utils.api_docs_text import (
    ABSENT_WORDS_DESCRIPTION,
    ADDED_FORMS_DESCRIPTION,
    READING_LABEL_DESCRIPTION,
    REPORT_MATCH_SPEAKER_LABEL_DESCRIPTION,
    REPORT_MATCH_SPEECH_SNIPPET_DESCRIPTION,
    SPEECH_KIND_DESCRIPTION,
    SPEECH_SNIPPET_DESCRIPTION,
    SUGGESTED_WORD_DESCRIPTION,
)


class AddedFormData(BaseModel):
    typed_word: str
    added_form: str
    is_added_form_more_common: bool


class SpeechMatchData(BaseModel):
    report_slug: str
    title: str
    subtitle: str
    report_type: str
    sitting_date: date
    parliament_number: int
    ordinal: int
    speaker_label: str
    kind: Optional[SpeechKind] = Field(description=SPEECH_KIND_DESCRIPTION)
    person_id: Optional[int]
    person_slug: str
    person_name: str
    snippet: str = Field(description=SPEECH_SNIPPET_DESCRIPTION)
    anchor: str
    report_match_count: int
    division_count: int
    reading_label: str = Field(description=READING_LABEL_DESCRIPTION)
    report_links: list[ReportLinkLineData]


class SearchSpeechesResponse(BaseModel):
    results: list[SpeechMatchData]
    page: int
    page_size: int
    has_next_page: bool
    total_count: int
    is_total_capped: bool
    added_forms: list[AddedFormData] = Field(description=ADDED_FORMS_DESCRIPTION)


class ReportMatchData(BaseModel):
    report_slug: str
    title: str
    subtitle: str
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
    added_forms: list[AddedFormData] = Field(description=ADDED_FORMS_DESCRIPTION)


class ReportWordsMatchData(BaseModel):
    report_slug: str
    title: str
    subtitle: str
    report_type: str
    sitting_date: date
    parliament_number: int
    is_text_available: bool
    snippet: str
    division_count: int
    reading_label: str = Field(description=READING_LABEL_DESCRIPTION)
    speech_ordinal: Optional[int]
    speaker_label: str = Field(description=REPORT_MATCH_SPEAKER_LABEL_DESCRIPTION)
    speech_snippet: str = Field(description=REPORT_MATCH_SPEECH_SNIPPET_DESCRIPTION)
    report_links: list[ReportLinkLineData]


class SearchReportMatchesResponse(BaseModel):
    results: list[ReportWordsMatchData]
    page: int
    page_size: int
    has_next_page: bool
    total_count: int
    is_total_capped: bool
    added_forms: list[AddedFormData] = Field(description=ADDED_FORMS_DESCRIPTION)


class SearchDivisionsResponse(BaseModel):
    report_slugs: list[str]
    added_forms: list[AddedFormData] = Field(description=ADDED_FORMS_DESCRIPTION)


class AbsentWordData(BaseModel):
    typed_word: str
    suggested_word: Optional[str] = Field(description=SUGGESTED_WORD_DESCRIPTION)


class SearchAbsentWordsResponse(BaseModel):
    absent_words: list[AbsentWordData] = Field(description=ABSENT_WORDS_DESCRIPTION)
