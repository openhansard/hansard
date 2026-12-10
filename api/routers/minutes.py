from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from database.engine import get_session
from enums import MinutesStatus
from schemas.minutes import GetAllMinutesResponse
from services import minutes as minutes_service
from utils.api_docs_text import (
    LIST_MINUTES_DESCRIPTION,
    PARAMETER_MINUTES_STATUS_DESCRIPTION,
)
from validators.request_limits import MAX_INTEGER_COLUMN_VALUE
from validators.unreleased_endpoint import validate_can_read_minutes_endpoint

_DEFAULT_PAGE_SIZE = 20
_MAX_PAGE_SIZE = 100

router = APIRouter(
    prefix="/minutes",
    tags=["minutes"],
    dependencies=[Depends(validate_can_read_minutes_endpoint)],
)


@router.get(
    "",
    status_code=200,
    operation_id="listMinutes",
    summary="TODO(astra): summary of a few words. Lists the Votes and Proceedings files, one row a sitting day, newest first.",
    description=LIST_MINUTES_DESCRIPTION,
)
def get_all_minutes(
    page: int = Query(default=1, ge=1, le=MAX_INTEGER_COLUMN_VALUE),
    page_size: int = Query(default=_DEFAULT_PAGE_SIZE, ge=1, le=_MAX_PAGE_SIZE),
    status: Optional[MinutesStatus] = Query(
        description=PARAMETER_MINUTES_STATUS_DESCRIPTION, default=None
    ),
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    session: Session = Depends(get_session),
) -> GetAllMinutesResponse:
    return minutes_service.get_all_minutes(
        page, page_size, status, date_from, date_to, session
    )
