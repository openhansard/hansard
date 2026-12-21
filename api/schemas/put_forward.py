from datetime import date
from typing import Optional

from pydantic import BaseModel

from enums import PutForwardKind, PutForwardRole


class PutForwardPersonData(BaseModel):
    person_id: int
    person_slug: str
    person_name: str


class PersonPutForwardData(BaseModel):
    id: int
    kind: PutForwardKind
    role: PutForwardRole
    title: str
    report_slug: str
    sitting_date: date
    parliament_number: int
    on_behalf_of: Optional[str]
    extract: Optional[str]
    also_named: list[PutForwardPersonData]
    mover: Optional[PutForwardPersonData]
    second_reading_mover: Optional[PutForwardPersonData]
    minister: Optional[PutForwardPersonData]


class GetPersonPutForwardResponse(BaseModel):
    put_forward: list[PersonPutForwardData]
