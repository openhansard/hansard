from fastapi import APIRouter, Depends, Path, Query
from sqlmodel import Session

from database.engine import get_session
from exceptions.base import ErrorCode
from schemas.act import GetActPeopleResponse, GetActResponse, GetAllActsResponse
from services import act as act_service
from utils.api_docs_text import PARAMETER_SSO_CODE_DESCRIPTION
from utils.api_example import EXAMPLE_SSO_CODE, get_example_extra
from utils.error_responses import get_error_responses
from validators.request_limits import MAX_INTEGER_COLUMN_VALUE, NO_NUL_BYTE_PATTERN
from validators.unreleased_endpoint import validate_can_read_unreleased_endpoint

_DEFAULT_PAGE_SIZE = 20
_MAX_PAGE_SIZE = 100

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
        description=PARAMETER_SSO_CODE_DESCRIPTION,
        pattern=NO_NUL_BYTE_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_SSO_CODE),
    ),
    session: Session = Depends(get_session),
) -> GetActResponse:
    return act_service.get_act(sso_code, session)


@router.get(
    "/{sso_code}/people",
    status_code=200,
    dependencies=[Depends(validate_can_read_unreleased_endpoint)],
)
def get_act_people(
    sso_code: str = Path(pattern=NO_NUL_BYTE_PATTERN),
    page: int = Query(default=1, ge=1, le=MAX_INTEGER_COLUMN_VALUE),
    page_size: int = Query(default=_DEFAULT_PAGE_SIZE, ge=1, le=_MAX_PAGE_SIZE),
    session: Session = Depends(get_session),
) -> GetActPeopleResponse:
    return act_service.get_act_people(sso_code, page, page_size, session)
