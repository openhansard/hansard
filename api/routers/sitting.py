from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Path, Query
from sqlmodel import Session

from database.engine import get_session
from exceptions.base import ErrorCode
from schemas.sitting import (
    GetAllOpeningSittingsResponse,
    GetAllSittingsResponse,
    GetSittingResponse,
)
from services import sitting as sitting_service
from utils.api_docs_text import (
    LIST_OPENING_SITTINGS_DESCRIPTION,
    LIST_SITTINGS_DESCRIPTION,
    PARAMETER_ASSEMBLY_ELECTION_YEAR_DESCRIPTION,
    PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION,
    PARAMETER_SITTING_DATE_DESCRIPTION,
    PARAMETER_YEAR_DESCRIPTION,
)
from utils.api_example import (
    EXAMPLE_PARLIAMENT_NUMBER,
    EXAMPLE_SITTING_DATE,
    get_example_extra,
)
from utils.error_responses import get_error_responses
from validators.request_limits import MAX_INTEGER_COLUMN_VALUE, MAX_SITTING_YEAR
from validators.sitting import validate_can_list_sittings

router = APIRouter(prefix="/sittings", tags=["sittings"])


@router.get(
    "",
    status_code=200,
    operation_id="listSittings",
    summary="List sittings",
    description=LIST_SITTINGS_DESCRIPTION,
    responses=get_error_responses(
        ErrorCode.LEGISLATIVE_ASSEMBLY_NOT_FOUND, ErrorCode.SITTING_FILTER_REQUIRED
    ),
)
def get_all_sittings(
    parliament_number: Optional[int] = Query(
        description=PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION,
        default=None,
        ge=0,
        le=MAX_INTEGER_COLUMN_VALUE,
        json_schema_extra=get_example_extra(EXAMPLE_PARLIAMENT_NUMBER),
    ),
    year: Optional[int] = Query(
        description=PARAMETER_YEAR_DESCRIPTION, default=None, ge=1, le=MAX_SITTING_YEAR
    ),
    assembly_election_year: Optional[int] = Query(
        description=PARAMETER_ASSEMBLY_ELECTION_YEAR_DESCRIPTION,
        default=None,
        ge=0,
        le=MAX_INTEGER_COLUMN_VALUE,
    ),
    session: Session = Depends(get_session),
) -> GetAllSittingsResponse:
    validate_can_list_sittings(parliament_number, year, assembly_election_year)
    return sitting_service.get_all_sittings(
        parliament_number, year, assembly_election_year, session
    )


@router.get(
    "/openings",
    status_code=200,
    operation_id="listOpeningSittings",
    summary="List opening sittings and members",
    description=LIST_OPENING_SITTINGS_DESCRIPTION,
)
def get_all_opening_sittings(
    session: Session = Depends(get_session),
) -> GetAllOpeningSittingsResponse:
    return sitting_service.get_all_opening_sittings(session)


@router.get(
    "/{sitting_date}",
    status_code=200,
    operation_id="getSitting",
    summary="Get a sitting",
    responses=get_error_responses(ErrorCode.SITTING_NOT_FOUND),
)
def get_sitting(
    sitting_date: date = Path(
        description=PARAMETER_SITTING_DATE_DESCRIPTION,
        json_schema_extra=get_example_extra(EXAMPLE_SITTING_DATE),
    ),
    session: Session = Depends(get_session),
) -> GetSittingResponse:
    return sitting_service.get_sitting(sitting_date, session)
