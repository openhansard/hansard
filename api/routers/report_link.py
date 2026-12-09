from fastapi import APIRouter, Depends, Path
from sqlmodel import Session

from database.engine import get_session
from exceptions.base import ErrorCode
from schemas.report_link import GetReportLinksResponse
from services import report as report_service
from utils.api_docs_text import PARAMETER_REPORT_SLUG_PATH_DESCRIPTION
from utils.api_example import EXAMPLE_REPORT_SLUG, get_example_extra
from utils.error_responses import get_error_responses
from validators.request_limits import NO_NUL_BYTE_PATTERN
from validators.unreleased_endpoint import validate_can_read_report_link_endpoint

router = APIRouter(
    prefix="/reports",
    tags=["reports"],
    dependencies=[Depends(validate_can_read_report_link_endpoint)],
)


@router.get(
    "/{report_slug}/links",
    status_code=200,
    operation_id="getReportLinks",
    summary="List related reports",
    responses=get_error_responses(
        ErrorCode.REPORT_NOT_FOUND, ErrorCode.REPORT_TAKEN_DOWN
    ),
)
def get_report_links(
    report_slug: str = Path(
        description=PARAMETER_REPORT_SLUG_PATH_DESCRIPTION,
        pattern=NO_NUL_BYTE_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_REPORT_SLUG),
    ),
    session: Session = Depends(get_session),
) -> GetReportLinksResponse:
    return report_service.get_report_links(report_slug, session)
