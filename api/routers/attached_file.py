from datetime import date

from fastapi import APIRouter, Depends, Path
from sqlmodel import Session

from database.engine import get_session
from exceptions.base import ErrorCode
from schemas.attached_file import (
    GetReportAttachedFilesResponse,
    GetSittingAttachedFilesResponse,
)
from services import attached_file as attached_file_service
from utils.api_docs_text import (
    PARAMETER_REPORT_SLUG_PATH_DESCRIPTION,
    PARAMETER_SITTING_DATE_DESCRIPTION,
)
from utils.api_example import (
    EXAMPLE_ATTACHED_FILES_REPORT_SLUG,
    EXAMPLE_SITTING_DATE,
    get_example_extra,
)
from utils.error_responses import get_error_responses
from validators.request_limits import NO_NUL_BYTE_PATTERN
from validators.unreleased_endpoint import validate_can_read_attached_file_endpoint

router = APIRouter(dependencies=[Depends(validate_can_read_attached_file_endpoint)])


@router.get(
    "/reports/{report_slug}/attached-files",
    status_code=200,
    operation_id="getReportAttachedFiles",
    summary="List a report's file references",
    responses=get_error_responses(
        ErrorCode.REPORT_NOT_FOUND, ErrorCode.REPORT_TAKEN_DOWN
    ),
    tags=["reports"],
)
def get_report_attached_files(
    report_slug: str = Path(
        description=PARAMETER_REPORT_SLUG_PATH_DESCRIPTION,
        pattern=NO_NUL_BYTE_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_ATTACHED_FILES_REPORT_SLUG),
    ),
    session: Session = Depends(get_session),
) -> GetReportAttachedFilesResponse:
    return attached_file_service.get_report_attached_files(report_slug, session)


@router.get(
    "/sittings/{sitting_date}/attached-files",
    status_code=200,
    operation_id="getSittingAttachedFiles",
    summary="List a sitting's attached files",
    responses=get_error_responses(ErrorCode.SITTING_NOT_FOUND),
    tags=["sittings"],
)
def get_sitting_attached_files(
    sitting_date: date = Path(
        description=PARAMETER_SITTING_DATE_DESCRIPTION,
        json_schema_extra=get_example_extra(EXAMPLE_SITTING_DATE),
    ),
    session: Session = Depends(get_session),
) -> GetSittingAttachedFilesResponse:
    return attached_file_service.get_sitting_attached_files(sitting_date, session)
