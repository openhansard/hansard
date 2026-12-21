from datetime import date
from typing import Optional

from pydantic import BaseModel, Field

from utils.api_docs_text import LINKED_ROW_COUNT_DESCRIPTION


class ParliamentGroupFiguresData(BaseModel):
    first_parliament_number: int
    last_parliament_number: int
    linked_row_count: int = Field(description=LINKED_ROW_COUNT_DESCRIPTION)
    speaker_label_row_count: int
    row_count: int
    named_linked_share: float
    all_linked_share: float
    text_share: float


class AttributionFiguresData(BaseModel):
    measured_on: date
    groups: list[ParliamentGroupFiguresData]


class GetCoverageResponse(BaseModel):
    report_count: int
    speech_count: int
    linked_speech_count: int
    person_count: int
    sitting_count: int
    first_sitting_date: Optional[date]
    last_sitting_date: Optional[date]
    attendance_last_sitting_date: Optional[date]
    attribution: Optional[AttributionFiguresData]
