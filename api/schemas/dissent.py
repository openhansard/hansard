from datetime import date
from typing import Optional

from pydantic import BaseModel, Field

from enums import DissentDecision, RecordedDissentChoice
from utils.api_docs_text import (
    DISSENT_DECISION_DESCRIPTION,
    DISSENT_LABEL_DESCRIPTION,
    DISSENT_MINUTES_DESCRIPTION,
    DISSENT_QUESTION_COUNT_DESCRIPTION,
    DISSENT_TOTAL_COUNT_DESCRIPTION,
)


class DissentMemberData(BaseModel):
    printed_name: str
    choice: RecordedDissentChoice
    person_id: Optional[int]
    person_slug: Optional[str]
    person_name: Optional[str]
    constituency: str
    party: Optional[str]


class DissentMinutesData(BaseModel):
    sitting_date: date
    file_url: Optional[str]


class DissentData(BaseModel):
    id: int
    sitting_date: date
    parliament_number: int
    report_slug: Optional[str]
    report_title: Optional[str]
    speech_ordinal: Optional[int]
    label: str = Field(description=DISSENT_LABEL_DESCRIPTION)
    question_count: int = Field(description=DISSENT_QUESTION_COUNT_DESCRIPTION)
    decision: Optional[DissentDecision] = Field(
        description=DISSENT_DECISION_DESCRIPTION
    )
    dissent_count: int
    abstention_count: int
    members: list[DissentMemberData]
    minutes: Optional[DissentMinutesData] = Field(
        description=DISSENT_MINUTES_DESCRIPTION
    )


class GetAllDissentsResponse(BaseModel):
    dissents: list[DissentData]
    total_count: int = Field(description=DISSENT_TOTAL_COUNT_DESCRIPTION)
