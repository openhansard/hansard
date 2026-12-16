from datetime import date
from typing import Optional

from pydantic import BaseModel


class OrganisationData(BaseModel):
    name: str
    short_form: str
    other_names: list[str]
    is_former: bool
    first_year: Optional[int]
    last_year: Optional[int]
    search: str
    date_from: Optional[date]
    date_to: Optional[date]


class OrganisationGroupData(BaseModel):
    heading: str
    ministry_slug: Optional[str]
    organisations: list[OrganisationData]


class GetAllOrganisationsResponse(BaseModel):
    groups: list[OrganisationGroupData]
