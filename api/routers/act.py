from fastapi import APIRouter, Depends, Path
from sqlmodel import Session

from database.engine import get_session
from exceptions.base import ErrorCode
from schemas.act import GetActResponse, GetAllActsResponse
from services import act as act_service
from utils.api_example import EXAMPLE_SSO_CODE, get_example_extra
from utils.error_responses import get_error_responses
from validators.request_limits import NO_NUL_BYTE_PATTERN

router = APIRouter(prefix="/acts", tags=["acts"])


@router.get("", status_code=200, operation_id="listActs", summary="List Acts")
def get_all_acts(
    session: Session = Depends(get_session),
) -> GetAllActsResponse:
    return act_service.get_all_acts(session)


@router.get(
    "/{sso_code}",
    status_code=200,
    operation_id="getAct",
    summary="Get an Act",
    responses=get_error_responses(ErrorCode.ACT_NOT_FOUND),
)
def get_act(
    sso_code: str = Path(
        pattern=NO_NUL_BYTE_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_SSO_CODE),
    ),
    session: Session = Depends(get_session),
) -> GetActResponse:
    return act_service.get_act(sso_code, session)
