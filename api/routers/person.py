from typing import Optional

from fastapi import APIRouter, Depends, Path, Query
from sqlmodel import Session

from database.engine import get_session
from enums import PersonReportFilter, ReportType
from exceptions.base import ErrorCode
from schemas.person import (
    GetAllPersonsResponse,
    GetPersonReportsResponse,
    GetPersonResponse,
)
from services import person as person_service
from utils.api_docs_text import (
    LIST_PERSON_REPORTS_DESCRIPTION,
    PARAMETER_CONSTITUENCY_DESCRIPTION,
    PARAMETER_PAGE_DESCRIPTION,
    PARAMETER_PAGE_SIZE_DESCRIPTION,
    PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION,
    PARAMETER_PARTY_DESCRIPTION,
    PARAMETER_PERSON_ID_DESCRIPTION,
    PARAMETER_PERSON_REPORT_TYPE_DESCRIPTION,
    PARAMETER_REPORT_FILTER_DESCRIPTION,
)
from utils.api_example import EXAMPLE_PERSON_ID, get_example_extra
from utils.error_responses import get_error_responses
from validators.request_limits import MAX_INTEGER_COLUMN_VALUE, NO_NUL_BYTE_PATTERN

_DEFAULT_PAGE_SIZE = 20
_MAX_PAGE_SIZE = 100

router = APIRouter(prefix="/people", tags=["people"])


@router.get("", status_code=200, operation_id="listPeople", summary="List people")
def get_all_persons(
    parliament_number: Optional[int] = Query(
        description=PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION,
        default=None,
        ge=0,
        le=MAX_INTEGER_COLUMN_VALUE,
    ),
    party: Optional[str] = Query(
        description=PARAMETER_PARTY_DESCRIPTION,
        default=None,
        min_length=1,
        pattern=NO_NUL_BYTE_PATTERN,
    ),
    constituency: Optional[str] = Query(
        description=PARAMETER_CONSTITUENCY_DESCRIPTION,
        default=None,
        min_length=1,
        pattern=NO_NUL_BYTE_PATTERN,
    ),
    session: Session = Depends(get_session),
) -> GetAllPersonsResponse:
    return person_service.get_all_persons(
        parliament_number, party, constituency, session
    )


@router.get(
    "/{person_id}",
    status_code=200,
    operation_id="getPerson",
    summary="Get a person",
    responses=get_error_responses(ErrorCode.PERSON_NOT_FOUND),
)
def get_person(
    person_id: int = Path(
        description=PARAMETER_PERSON_ID_DESCRIPTION,
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
        json_schema_extra=get_example_extra(EXAMPLE_PERSON_ID),
    ),
    session: Session = Depends(get_session),
) -> GetPersonResponse:
    return person_service.get_person(person_id, session)


@router.get(
    "/{person_id}/reports",
    status_code=200,
    operation_id="listPersonReports",
    summary="List a person's reports",
    description=LIST_PERSON_REPORTS_DESCRIPTION,
    responses=get_error_responses(ErrorCode.PERSON_NOT_FOUND),
)
def get_person_reports(
    person_id: int = Path(
        description=PARAMETER_PERSON_ID_DESCRIPTION,
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
        json_schema_extra=get_example_extra(EXAMPLE_PERSON_ID),
    ),
    page: int = Query(
        description=PARAMETER_PAGE_DESCRIPTION,
        default=1,
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
    ),
    page_size: int = Query(
        description=PARAMETER_PAGE_SIZE_DESCRIPTION,
        default=_DEFAULT_PAGE_SIZE,
        ge=1,
        le=_MAX_PAGE_SIZE,
    ),
    report_filter: Optional[PersonReportFilter] = Query(
        description=PARAMETER_REPORT_FILTER_DESCRIPTION, default=None, alias="filter"
    ),
    report_type: Optional[ReportType] = Query(
        description=PARAMETER_PERSON_REPORT_TYPE_DESCRIPTION, default=None, alias="type"
    ),
    session: Session = Depends(get_session),
) -> GetPersonReportsResponse:
    return person_service.get_person_reports(
        person_id, page, page_size, report_filter, report_type, session
    )
