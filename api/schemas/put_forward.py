from datetime import date
from typing import Optional

from pydantic import BaseModel

from enums import PutForwardKind, PutForwardOutcome, PutForwardRole


class PutForwardPersonData(BaseModel):
    person_id: int
    person_slug: str
    person_name: str


class PutForwardResultData(BaseModel):
    outcome: PutForwardOutcome
    printed_text: Optional[str]
    report_slug: str
    speech_ordinal: int
    sitting_date: date
    is_some: bool
    is_several: bool


class PersonPutForwardData(BaseModel):
    id: int
    kind: PutForwardKind
    role: PutForwardRole
    title: str
    report_slug: str
    sitting_date: date
    last_sitting_date: Optional[date]
    parliament_number: int
    on_behalf_of: Optional[str]
    extract: Optional[str]
    also_named: list[PutForwardPersonData]
    mover: Optional[PutForwardPersonData]
    second_reading_mover: Optional[PutForwardPersonData]
    minister: Optional[PutForwardPersonData]
    results: list[PutForwardResultData]
    amended_by: list[PutForwardPersonData]


class GetPersonPutForwardResponse(BaseModel):
    put_forward: list[PersonPutForwardData]
