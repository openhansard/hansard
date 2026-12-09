from fastapi import APIRouter, Depends, Path
from sqlmodel import Session

from database.engine import get_session
from exceptions.base import ErrorCode
from schemas.leave_period import (
    GetLatestSittingLeavePeriodsResponse,
    GetPersonLeavePeriodsResponse,
)
from services import leave_period as leave_period_service
from utils.api_docs_text import (
    LIST_LATEST_SITTING_LEAVE_PERIODS_DESCRIPTION,
    PARAMETER_PERSON_ID_DESCRIPTION,
)
from utils.api_example import EXAMPLE_PERSON_ID, get_example_extra
from utils.error_responses import get_error_responses
from validators.request_limits import MAX_INTEGER_COLUMN_VALUE
from validators.unreleased_endpoint import validate_can_read_leave_endpoint

router = APIRouter(dependencies=[Depends(validate_can_read_leave_endpoint)])


@router.get(
    "/people/{person_id}/leave-periods",
    status_code=200,
    operation_id="listPersonLeavePeriods",
    summary="List a person's leave periods",
    responses=get_error_responses(ErrorCode.PERSON_NOT_FOUND),
    tags=["people"],
)
def get_person_leave_periods(
    person_id: int = Path(
        description=PARAMETER_PERSON_ID_DESCRIPTION,
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
        json_schema_extra=get_example_extra(EXAMPLE_PERSON_ID),
    ),
    session: Session = Depends(get_session),
) -> GetPersonLeavePeriodsResponse:
    return leave_period_service.get_person_leave_periods(person_id, session)


@router.get(
    "/leave-periods/latest-sitting",
    status_code=200,
    operation_id="listLatestSittingLeavePeriods",
    summary="List leave periods for the latest sitting",
    description=LIST_LATEST_SITTING_LEAVE_PERIODS_DESCRIPTION,
    tags=["sittings"],
)
def get_latest_sitting_leave_periods(
    session: Session = Depends(get_session),
) -> GetLatestSittingLeavePeriodsResponse:
    return leave_period_service.get_latest_sitting_leave_periods(session)
