from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Path, Query
from sqlmodel import Session

from database.engine import get_session
from exceptions.base import ErrorCode
from schemas.division import GetAllDivisionsResponse, GetDivisionResponse
from services import division as division_service
from utils.api_docs_text import (
    GET_DIVISION_DESCRIPTION,
    PARAMETER_DIVISION_NUMBER_DESCRIPTION,
    PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION,
)
from utils.api_example import (
    EXAMPLE_DIVISION_NUMBER,
    EXAMPLE_DIVISION_REPORT_SLUG,
    get_example_extra,
)
from utils.error_responses import get_error_responses
from validators.request_limits import MAX_INTEGER_COLUMN_VALUE, NO_NUL_BYTE_PATTERN
from validators.unreleased_endpoint import validate_can_read_division_endpoint

_DEFAULT_PAGE_SIZE = 20
_MAX_PAGE_SIZE = 100

router = APIRouter(
    prefix="/divisions",
    tags=["divisions"],
)


@router.get(
    "", status_code=200, operation_id="listDivisions", summary="List recorded votes"
)
def get_all_divisions(
    page: int = Query(
        default=1,
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
    ),
    page_size: int = Query(
        default=_DEFAULT_PAGE_SIZE,
        ge=1,
        le=_MAX_PAGE_SIZE,
    ),
    parliament_number: Optional[int] = Query(
        description=PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION,
        default=None,
        ge=0,
        le=MAX_INTEGER_COLUMN_VALUE,
    ),
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    report_slug: Optional[str] = Query(
        default=None,
        min_length=1,
        pattern=NO_NUL_BYTE_PATTERN,
    ),
    session: Session = Depends(get_session),
) -> GetAllDivisionsResponse:
    return division_service.get_all_divisions(
        page, page_size, parliament_number, date_from, date_to, report_slug, session
    )


@router.get(
    "/{report_slug}/{division_number}",
    status_code=200,
    operation_id="getDivision",
    summary="TODO(astra): summary of a few words. Gets one counted vote of a report with every name.",
    description=GET_DIVISION_DESCRIPTION,
    responses=get_error_responses(
        ErrorCode.DIVISION_NOT_FOUND, ErrorCode.REPORT_TAKEN_DOWN
    ),
    dependencies=[Depends(validate_can_read_division_endpoint)],
)
def get_division(
    report_slug: str = Path(
        pattern=NO_NUL_BYTE_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_DIVISION_REPORT_SLUG),
    ),
    division_number: int = Path(
        description=PARAMETER_DIVISION_NUMBER_DESCRIPTION,
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
        json_schema_extra=get_example_extra(EXAMPLE_DIVISION_NUMBER),
    ),
    session: Session = Depends(get_session),
) -> GetDivisionResponse:
    return division_service.get_division(report_slug, division_number, session)
