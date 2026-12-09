from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Path, Query
from sqlmodel import Session

from database.engine import get_session
from schemas.division import GetAllDivisionsResponse, GetDivisionResponse
from services import division as division_service
from utils.api_docs_text import (
    PARAMETER_DATE_FROM_DESCRIPTION,
    PARAMETER_DATE_TO_DESCRIPTION,
    PARAMETER_DIVISION_REPORT_SLUG_DESCRIPTION,
    PARAMETER_PAGE_DESCRIPTION,
    PARAMETER_PAGE_SIZE_DESCRIPTION,
    PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION,
)
from validators.request_limits import MAX_INTEGER_COLUMN_VALUE, NO_NUL_BYTE_PATTERN
from validators.unreleased_endpoint import validate_can_read_unreleased_endpoint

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
    parliament_number: Optional[int] = Query(
        description=PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION,
        default=None,
        ge=0,
        le=MAX_INTEGER_COLUMN_VALUE,
    ),
    date_from: Optional[date] = Query(
        description=PARAMETER_DATE_FROM_DESCRIPTION, default=None
    ),
    date_to: Optional[date] = Query(
        description=PARAMETER_DATE_TO_DESCRIPTION, default=None
    ),
    report_slug: Optional[str] = Query(
        description=PARAMETER_DIVISION_REPORT_SLUG_DESCRIPTION,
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
    "/{division_id}",
    status_code=200,
    dependencies=[Depends(validate_can_read_unreleased_endpoint)],
)
def get_division(
    division_id: int = Path(ge=1, le=MAX_INTEGER_COLUMN_VALUE),
    session: Session = Depends(get_session),
) -> GetDivisionResponse:
    return division_service.get_division(division_id, session)
