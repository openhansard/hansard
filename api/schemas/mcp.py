from typing import Optional

from pydantic import BaseModel

from schemas.report import GetReportResponse


class GetReportPageResponse(GetReportResponse):
    paragraph_total: int
    next_first_ordinal: Optional[int]


class PersonListData(BaseModel):
    person_id: int
    canonical_name: str
    name_variants: list[str]
    name_spellings: list[str]
    person_url: str
    first_year: Optional[int]
    last_year: Optional[int]


class GetPersonListResponse(BaseModel):
    persons: list[PersonListData]
