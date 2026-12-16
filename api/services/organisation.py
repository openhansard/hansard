import csv
from datetime import date
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, field_validator
from sqlmodel import Session

from enums import OrganisationListing, OrganisationStatus
from exceptions.office import OfficeMinistryNotFoundException
from middleware.ministry_page import (
    MinistryPage,
    MinistryPageReading,
    get_ministry_page_by_slug,
    get_ministry_page_reading,
)
from schemas.organisation import (
    GetAllOrganisationsResponse,
    OrganisationData,
    OrganisationGroupData,
)

_ORGANISATIONS_PATH = Path(__file__).parent.parent / "data" / "organisations.csv"
_ORGANS_OF_STATE_KEY = "organs-of-state"
_OTHER_ORGANISATIONS_KEY = "other-organisations"
_ORGANS_OF_STATE_HEADING = "Organs of State"
_OTHER_ORGANISATIONS_HEADING = "Other organisations"
_OTHER_NAME_SEPARATOR = ";"
_EARLIER_NAME_REASON_PREFIX = "earlier name of "
_EARLIER_FORM_REASON_PREFIX = "earlier form of "


class _OrganisationRow(BaseModel):
    name: str
    short_form: str
    other_names: str
    heading: str
    status: OrganisationStatus
    first_year: Optional[int]
    last_year: Optional[int]
    listed: OrganisationListing
    reason: str
    search: str
    date_from: Optional[date]
    date_to: Optional[date]

    @field_validator("first_year", "last_year", "date_from", "date_to", mode="before")
    @classmethod
    def _get_value_or_none(cls, value: str) -> Optional[str]:
        return value or None


def _read_organisation_rows() -> tuple[_OrganisationRow, ...]:
    with _ORGANISATIONS_PATH.open(encoding="utf-8", newline="") as organisations_file:
        return tuple(
            _OrganisationRow.model_validate(row)
            for row in csv.DictReader(organisations_file)
        )


_ORGANISATION_ROWS = _read_organisation_rows()


def _get_other_names(row: _OrganisationRow) -> list[str]:
    return [
        other_name.strip()
        for other_name in row.other_names.split(_OTHER_NAME_SEPARATOR)
        if other_name.strip() != ""
    ]


def _get_parent_name_to_folded_names() -> dict[str, list[str]]:
    parent_name_to_folded_names: dict[str, list[str]] = {}
    for row in _ORGANISATION_ROWS:
        if row.listed != OrganisationListing.FOLDED:
            continue
        parent_name = row.reason.removeprefix(_EARLIER_NAME_REASON_PREFIX).removeprefix(
            _EARLIER_FORM_REASON_PREFIX
        )
        parent_name_to_folded_names.setdefault(parent_name, []).extend(
            folded_name
            for folded_name in (row.name, *_get_other_names(row), row.short_form)
            if folded_name != ""
        )
    return parent_name_to_folded_names


def _get_organisation_data(
    row: _OrganisationRow, folded_names: list[str]
) -> OrganisationData:
    return OrganisationData(
        name=row.name,
        short_form=row.short_form,
        other_names=list(dict.fromkeys([*_get_other_names(row), *folded_names])),
        is_former=row.status == OrganisationStatus.FORMER,
        first_year=row.first_year,
        last_year=row.last_year,
        search=row.search,
        date_from=row.date_from,
        date_to=row.date_to,
    )


def _get_heading_key_to_organisations() -> dict[str, list[OrganisationData]]:
    parent_name_to_folded_names = _get_parent_name_to_folded_names()
    heading_key_to_organisations: dict[str, list[OrganisationData]] = {}
    for row in _ORGANISATION_ROWS:
        if row.listed != OrganisationListing.LISTED:
            continue
        heading_key_to_organisations.setdefault(row.heading, []).append(
            _get_organisation_data(row, parent_name_to_folded_names.get(row.name, []))
        )
    return heading_key_to_organisations


def _get_organisation_name_sort_key(organisation: OrganisationData) -> str:
    return organisation.name.casefold()


def _get_group_data(
    heading: str,
    ministry_slug: Optional[str],
    organisations: list[OrganisationData],
) -> OrganisationGroupData:
    return OrganisationGroupData(
        heading=heading,
        ministry_slug=ministry_slug,
        organisations=sorted(organisations, key=_get_organisation_name_sort_key),
    )


def _get_ministry_page(
    ministry_slug: str, ministry_page_reading: MinistryPageReading
) -> Optional[MinistryPage]:
    try:
        return get_ministry_page_by_slug(ministry_page_reading, ministry_slug)
    except OfficeMinistryNotFoundException:
        return None


def _get_ministry_page_sort_key(ministry_page: MinistryPage) -> str:
    return ministry_page.name.casefold()


def get_all_organisations(session: Session) -> GetAllOrganisationsResponse:
    ministry_page_reading = get_ministry_page_reading(session)
    heading_key_to_organisations = _get_heading_key_to_organisations()
    organs_of_state = heading_key_to_organisations.pop(_ORGANS_OF_STATE_KEY, [])
    other_organisations = heading_key_to_organisations.pop(_OTHER_ORGANISATIONS_KEY, [])
    slug_to_ministry_page: dict[str, MinistryPage] = {}
    slug_to_organisations: dict[str, list[OrganisationData]] = {}
    for ministry_slug, organisations in heading_key_to_organisations.items():
        ministry_page = _get_ministry_page(ministry_slug, ministry_page_reading)
        # NOTE: a slug with no page lists its organisations under Other organisations, so a slug the record no longer gives cannot drop them or break the page
        if ministry_page is None:
            other_organisations.extend(organisations)
            continue
        slug_to_ministry_page[ministry_page.slug] = ministry_page
        slug_to_organisations.setdefault(ministry_page.slug, []).extend(organisations)
    ministry_groups = [
        _get_group_data(
            ministry_page.name,
            ministry_page.slug,
            slug_to_organisations[ministry_page.slug],
        )
        for ministry_page in sorted(
            slug_to_ministry_page.values(), key=_get_ministry_page_sort_key
        )
    ]
    other_groups = [
        _get_group_data(heading, None, organisations)
        for heading, organisations in (
            (_ORGANS_OF_STATE_HEADING, organs_of_state),
            (_OTHER_ORGANISATIONS_HEADING, other_organisations),
        )
        if len(organisations) > 0
    ]
    return GetAllOrganisationsResponse(groups=[*ministry_groups, *other_groups])
