from fastapi import APIRouter, Depends, Path
from sqlmodel import Session

from database.engine import get_session
from exceptions.base import ErrorCode
from schemas.office import GetAllMinistriesResponse, GetMinistryResponse
from services import office as office_service
from utils.api_docs_text import PARAMETER_MINISTRY_SLUG_DESCRIPTION
from utils.api_example import EXAMPLE_MINISTRY_SLUG, get_example_extra
from utils.error_responses import get_error_responses
from validators.request_limits import MAX_MINISTRY_SLUG_LENGTH, NO_NUL_BYTE_PATTERN

router = APIRouter(prefix="/offices", tags=["offices"])


@router.get(
    "/ministries",
    status_code=200,
    operation_id="listMinistries",
    summary="List ministries, portfolios, and offices",
)
def get_all_ministries(
    session: Session = Depends(get_session),
) -> GetAllMinistriesResponse:
    return office_service.get_all_ministries(session)


@router.get(
    "/ministries/{ministry_slug}",
    status_code=200,
    operation_id="getMinistry",
    summary="Get a ministry",
    responses=get_error_responses(ErrorCode.OFFICE_MINISTRY_NOT_FOUND),
)
def get_ministry(
    ministry_slug: str = Path(
        description=PARAMETER_MINISTRY_SLUG_DESCRIPTION,
        pattern=NO_NUL_BYTE_PATTERN,
        max_length=MAX_MINISTRY_SLUG_LENGTH,
        json_schema_extra=get_example_extra(EXAMPLE_MINISTRY_SLUG),
    ),
    session: Session = Depends(get_session),
) -> GetMinistryResponse:
    return office_service.get_ministry(ministry_slug, session)
