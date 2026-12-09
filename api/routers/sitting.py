from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from database.engine import get_session
from schemas.sitting import (
    GetAllOpeningSittingsResponse,
    GetAllSittingsResponse,
    GetSittingResponse,
)
from services import sitting as sitting_service
from validators.request_limits import MAX_INTEGER_COLUMN_VALUE, MAX_SITTING_YEAR
from validators.sitting import validate_can_list_sittings

router = APIRouter(prefix="/sittings", tags=["sittings"])


@router.get("", status_code=200, operation_id="listSittings")
def get_all_sittings(
    parliament_number: Optional[int] = Query(
        default=None, ge=0, le=MAX_INTEGER_COLUMN_VALUE
    ),
    year: Optional[int] = Query(default=None, ge=1, le=MAX_SITTING_YEAR),
    assembly_election_year: Optional[int] = Query(
        default=None, ge=0, le=MAX_INTEGER_COLUMN_VALUE
    ),
    session: Session = Depends(get_session),
) -> GetAllSittingsResponse:
    validate_can_list_sittings(parliament_number, year, assembly_election_year)
    return sitting_service.get_all_sittings(
        parliament_number, year, assembly_election_year, session
    )


@router.get("/openings", status_code=200, operation_id="listOpeningSittings")
def get_all_opening_sittings(
    session: Session = Depends(get_session),
) -> GetAllOpeningSittingsResponse:
    return sitting_service.get_all_opening_sittings(session)


@router.get("/{sitting_date}", status_code=200, operation_id="getSitting")
def get_sitting(
    sitting_date: date, session: Session = Depends(get_session)
) -> GetSittingResponse:
    return sitting_service.get_sitting(sitting_date, session)
