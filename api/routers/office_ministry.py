from fastapi import APIRouter, Depends, Path, Query
from sqlmodel import Session

from database.engine import get_session
from exceptions.base import ErrorCode
from schemas.office import (
    GetAllMinistriesResponse,
    GetMinistryReportsResponse,
    GetMinistryResponse,
)
from services import ministry_report as ministry_report_service
from services import office as office_service
from utils.api_docs_text import LIST_MINISTRY_REPORTS_DESCRIPTION
from utils.api_example import EXAMPLE_MINISTRY_SLUG, get_example_extra
from utils.error_responses import get_error_responses
from validators.request_limits import (
    MAX_INTEGER_COLUMN_VALUE,
    MAX_MINISTRY_SLUG_LENGTH,
    NO_NUL_BYTE_PATTERN,
)

_DEFAULT_PAGE_SIZE = 20
_MAX_PAGE_SIZE = 100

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
        pattern=NO_NUL_BYTE_PATTERN,
        max_length=MAX_MINISTRY_SLUG_LENGTH,
        json_schema_extra=get_example_extra(EXAMPLE_MINISTRY_SLUG),
    ),
    session: Session = Depends(get_session),
) -> GetMinistryResponse:
    return office_service.get_ministry(ministry_slug, session)


@router.get(
    "/ministries/{ministry_slug}/reports",
    status_code=200,
    operation_id="listMinistryReports",
    summary="List reports of questions to a ministry",
    description=LIST_MINISTRY_REPORTS_DESCRIPTION,
    responses=get_error_responses(ErrorCode.OFFICE_MINISTRY_NOT_FOUND),
)
def get_ministry_reports(
    ministry_slug: str = Path(
        pattern=NO_NUL_BYTE_PATTERN,
        max_length=MAX_MINISTRY_SLUG_LENGTH,
        json_schema_extra=get_example_extra(EXAMPLE_MINISTRY_SLUG),
    ),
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
    session: Session = Depends(get_session),
) -> GetMinistryReportsResponse:
    return ministry_report_service.get_ministry_reports(
        ministry_slug, page, page_size, session
    )
