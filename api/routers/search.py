from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from database.engine import get_search_session
from enums import ReportType, SearchSort
from exceptions.base import ErrorCode
from schemas.search import (
    SearchReportMatchesResponse,
    SearchReportsResponse,
    SearchSpeechesResponse,
)
from services import search as search_service
from utils.api_docs_text import (
    PARAMETER_ACT_DESCRIPTION,
    PARAMETER_DATE_FROM_DESCRIPTION,
    PARAMETER_DATE_TO_DESCRIPTION,
    PARAMETER_IS_TEXT_AVAILABLE_DESCRIPTION,
    PARAMETER_MATCHES_PER_REPORT_DESCRIPTION,
    PARAMETER_MINISTRY_DESCRIPTION,
    PARAMETER_PAGE_SIZE_DESCRIPTION,
    PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION,
    PARAMETER_PERSON_ID_DESCRIPTION,
    PARAMETER_PERSON_ID_REPORT_MATCHES_DESCRIPTION,
    PARAMETER_Q_REPORT_MATCHES_DESCRIPTION,
    PARAMETER_Q_REPORTS_DESCRIPTION,
    PARAMETER_Q_SPEECHES_DESCRIPTION,
    PARAMETER_REPORT_QUERY_DESCRIPTION,
    PARAMETER_REPORT_TYPE_DESCRIPTION,
    PARAMETER_SEARCH_CONSTITUENCY_DESCRIPTION,
    PARAMETER_SEARCH_PAGE_DESCRIPTION,
    PARAMETER_SORT_DESCRIPTION,
    SEARCH_REPORT_MATCHES_DESCRIPTION,
    SEARCH_REPORT_MATCHES_SUMMARY,
    SEARCH_REPORTS_DESCRIPTION,
    SEARCH_SPEECHES_DESCRIPTION,
)
from utils.api_example import EXAMPLE_PERSON_ID, EXAMPLE_SEARCH_QUERY, get_example_extra
from utils.error_responses import get_error_responses
from validators.request_limits import (
    EARLIEST_SEARCH_DATE,
    LATEST_SEARCH_DATE,
    MAX_ACT_SSO_CODE_LENGTH,
    MAX_CONSTITUENCY_LENGTH,
    MAX_INTEGER_COLUMN_VALUE,
    MAX_MINISTRY_SLUG_LENGTH,
    MAX_SEARCH_QUERY_LENGTH,
    NO_NUL_BYTE_PATTERN,
)
from validators.search import (
    validate_can_search_report_matches,
    validate_can_search_reports,
    validate_can_search_speeches,
)
from validators.unreleased_endpoint import validate_can_read_unreleased_endpoint

_DEFAULT_PAGE_SIZE = 20
_MAX_PAGE_SIZE = 100
_MAX_REPORT_SLUG_LENGTH = 200

router = APIRouter(prefix="/search", tags=["search"])


@router.get(
    "/speeches",
    status_code=200,
    operation_id="searchSpeeches",
    summary="Search speeches",
    description=SEARCH_SPEECHES_DESCRIPTION,
    responses=get_error_responses(
        ErrorCode.SEARCH_CONSTITUENCY_NOT_FOUND,
        ErrorCode.REPORT_NOT_FOUND,
        ErrorCode.ACT_NOT_FOUND,
        ErrorCode.SEARCH_MINISTRY_NOT_FOUND,
        ErrorCode.REPORT_TAKEN_DOWN,
        ErrorCode.SEARCH_FILTER_REQUIRED,
        ErrorCode.SEARCH_CONNECTOR_WITHOUT_OPERAND,
        ErrorCode.SEARCH_WILDCARD_ROOT_TOO_SHORT,
        ErrorCode.SEARCH_TOO_MANY_ALTERNATIVES,
        ErrorCode.SEARCH_WILDCARD_IN_NEGATED_PROXIMITY,
        ErrorCode.SEARCH_TOO_MANY_DISTANCE_CHECKS,
        ErrorCode.SEARCH_EXCLUDED_WORDS_ONLY,
        ErrorCode.SEARCH_RATE_LIMITED,
        ErrorCode.SEARCH_BUSY,
        ErrorCode.SEARCH_TIMED_OUT,
    ),
)
def search_speeches(
    query: str = Query(
        description=PARAMETER_Q_SPEECHES_DESCRIPTION,
        default="",
        alias="q",
        max_length=MAX_SEARCH_QUERY_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_SEARCH_QUERY),
    ),
    parliament_number: Optional[int] = Query(
        description=PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION,
        default=None,
        ge=0,
        le=MAX_INTEGER_COLUMN_VALUE,
    ),
    date_from: Optional[date] = Query(
        description=PARAMETER_DATE_FROM_DESCRIPTION,
        default=None,
        ge=EARLIEST_SEARCH_DATE,
        le=LATEST_SEARCH_DATE,
    ),
    date_to: Optional[date] = Query(
        description=PARAMETER_DATE_TO_DESCRIPTION,
        default=None,
        ge=EARLIEST_SEARCH_DATE,
        le=LATEST_SEARCH_DATE,
    ),
    report_type: Optional[ReportType] = Query(
        default=None, description=PARAMETER_REPORT_TYPE_DESCRIPTION
    ),
    person_id: Optional[int] = Query(
        description=PARAMETER_PERSON_ID_DESCRIPTION,
        default=None,
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
        json_schema_extra=get_example_extra(EXAMPLE_PERSON_ID),
    ),
    constituency: Optional[str] = Query(
        description=PARAMETER_SEARCH_CONSTITUENCY_DESCRIPTION,
        default=None,
        min_length=1,
        max_length=MAX_CONSTITUENCY_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
    ),
    report_slug: Optional[str] = Query(
        description=PARAMETER_REPORT_QUERY_DESCRIPTION,
        default=None,
        alias="report",
        max_length=_MAX_REPORT_SLUG_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
    ),
    act_sso_code: Optional[str] = Query(
        description=PARAMETER_ACT_DESCRIPTION,
        default=None,
        alias="act",
        max_length=MAX_ACT_SSO_CODE_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
    ),
    ministry_slug: Optional[str] = Query(
        description=PARAMETER_MINISTRY_DESCRIPTION,
        default=None,
        alias="ministry",
        max_length=MAX_MINISTRY_SLUG_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
    ),
    sort: SearchSort = Query(
        default=SearchSort.RELEVANCE, description=PARAMETER_SORT_DESCRIPTION
    ),
    page: int = Query(
        description=PARAMETER_SEARCH_PAGE_DESCRIPTION,
        default=1,
        ge=1,
        le=search_service.MAX_SEARCH_PAGE,
    ),
    page_size: int = Query(
        description=PARAMETER_PAGE_SIZE_DESCRIPTION,
        default=_DEFAULT_PAGE_SIZE,
        ge=1,
        le=_MAX_PAGE_SIZE,
    ),
    matches_per_report: Optional[int] = Query(
        description=PARAMETER_MATCHES_PER_REPORT_DESCRIPTION,
        default=None,
        ge=1,
        le=_MAX_PAGE_SIZE,
    ),
    session: Session = Depends(get_search_session),
) -> SearchSpeechesResponse:
    validate_can_search_speeches(
        query,
        parliament_number,
        date_from,
        date_to,
        report_type,
        person_id,
        constituency,
        act_sso_code,
        ministry_slug,
    )
    return search_service.search_speeches(
        query,
        parliament_number,
        date_from,
        date_to,
        report_type,
        person_id,
        constituency,
        report_slug,
        act_sso_code,
        ministry_slug,
        sort,
        page,
        page_size,
        matches_per_report,
        session,
    )


@router.get(
    "/reports",
    status_code=200,
    operation_id="searchReports",
    summary="Search reports",
    description=SEARCH_REPORTS_DESCRIPTION,
    responses=get_error_responses(
        ErrorCode.SEARCH_MINISTRY_NOT_FOUND,
        ErrorCode.SEARCH_FILTER_REQUIRED,
        ErrorCode.SEARCH_CONNECTOR_WITHOUT_OPERAND,
        ErrorCode.SEARCH_WILDCARD_ROOT_TOO_SHORT,
        ErrorCode.SEARCH_TOO_MANY_ALTERNATIVES,
        ErrorCode.SEARCH_WILDCARD_IN_NEGATED_PROXIMITY,
        ErrorCode.SEARCH_TOO_MANY_DISTANCE_CHECKS,
        ErrorCode.SEARCH_EXCLUDED_WORDS_ONLY,
        ErrorCode.SEARCH_RATE_LIMITED,
        ErrorCode.SEARCH_BUSY,
        ErrorCode.SEARCH_TIMED_OUT,
    ),
)
def search_reports(
    query: str = Query(
        description=PARAMETER_Q_REPORTS_DESCRIPTION,
        default="",
        alias="q",
        max_length=MAX_SEARCH_QUERY_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_SEARCH_QUERY),
    ),
    parliament_number: Optional[int] = Query(
        description=PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION,
        default=None,
        ge=0,
        le=MAX_INTEGER_COLUMN_VALUE,
    ),
    date_from: Optional[date] = Query(
        description=PARAMETER_DATE_FROM_DESCRIPTION,
        default=None,
        ge=EARLIEST_SEARCH_DATE,
        le=LATEST_SEARCH_DATE,
    ),
    date_to: Optional[date] = Query(
        description=PARAMETER_DATE_TO_DESCRIPTION,
        default=None,
        ge=EARLIEST_SEARCH_DATE,
        le=LATEST_SEARCH_DATE,
    ),
    report_type: Optional[ReportType] = Query(
        default=None, description=PARAMETER_REPORT_TYPE_DESCRIPTION
    ),
    is_text_available: Optional[bool] = Query(
        default=None, description=PARAMETER_IS_TEXT_AVAILABLE_DESCRIPTION
    ),
    ministry_slug: Optional[str] = Query(
        description=PARAMETER_MINISTRY_DESCRIPTION,
        default=None,
        alias="ministry",
        max_length=MAX_MINISTRY_SLUG_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
    ),
    sort: SearchSort = Query(
        default=SearchSort.RELEVANCE, description=PARAMETER_SORT_DESCRIPTION
    ),
    page: int = Query(
        description=PARAMETER_SEARCH_PAGE_DESCRIPTION,
        default=1,
        ge=1,
        le=search_service.MAX_SEARCH_PAGE,
    ),
    page_size: int = Query(
        description=PARAMETER_PAGE_SIZE_DESCRIPTION,
        default=_DEFAULT_PAGE_SIZE,
        ge=1,
        le=_MAX_PAGE_SIZE,
    ),
    session: Session = Depends(get_search_session),
) -> SearchReportsResponse:
    validate_can_search_reports(
        query,
        parliament_number,
        date_from,
        date_to,
        report_type,
        is_text_available,
        ministry_slug,
    )
    return search_service.search_reports(
        query,
        parliament_number,
        date_from,
        date_to,
        report_type,
        is_text_available,
        ministry_slug,
        sort,
        page,
        page_size,
        session,
    )


@router.get(
    "/report-matches",
    status_code=200,
    operation_id="searchReportMatches",
    summary=SEARCH_REPORT_MATCHES_SUMMARY,
    description=SEARCH_REPORT_MATCHES_DESCRIPTION,
    dependencies=[Depends(validate_can_read_unreleased_endpoint)],
    responses=get_error_responses(
        ErrorCode.ACT_NOT_FOUND,
        ErrorCode.SEARCH_MINISTRY_NOT_FOUND,
        ErrorCode.SEARCH_FILTER_REQUIRED,
        ErrorCode.SEARCH_CONNECTOR_WITHOUT_OPERAND,
        ErrorCode.SEARCH_WILDCARD_ROOT_TOO_SHORT,
        ErrorCode.SEARCH_TOO_MANY_ALTERNATIVES,
        ErrorCode.SEARCH_WILDCARD_IN_NEGATED_PROXIMITY,
        ErrorCode.SEARCH_TOO_MANY_DISTANCE_CHECKS,
        ErrorCode.SEARCH_EXCLUDED_WORDS_ONLY,
        ErrorCode.SEARCH_RATE_LIMITED,
        ErrorCode.SEARCH_BUSY,
        ErrorCode.SEARCH_TIMED_OUT,
    ),
)
def search_report_matches(
    query: str = Query(
        description=PARAMETER_Q_REPORT_MATCHES_DESCRIPTION,
        default="",
        alias="q",
        max_length=MAX_SEARCH_QUERY_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_SEARCH_QUERY),
    ),
    parliament_number: Optional[int] = Query(
        description=PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION,
        default=None,
        ge=0,
        le=MAX_INTEGER_COLUMN_VALUE,
    ),
    date_from: Optional[date] = Query(
        description=PARAMETER_DATE_FROM_DESCRIPTION,
        default=None,
        ge=EARLIEST_SEARCH_DATE,  # pyright: ignore[reportArgumentType]
        le=LATEST_SEARCH_DATE,  # pyright: ignore[reportArgumentType]
    ),
    date_to: Optional[date] = Query(
        description=PARAMETER_DATE_TO_DESCRIPTION,
        default=None,
        ge=EARLIEST_SEARCH_DATE,  # pyright: ignore[reportArgumentType]
        le=LATEST_SEARCH_DATE,  # pyright: ignore[reportArgumentType]
    ),
    report_type: Optional[ReportType] = Query(
        default=None, description=PARAMETER_REPORT_TYPE_DESCRIPTION
    ),
    person_id: Optional[int] = Query(
        description=PARAMETER_PERSON_ID_REPORT_MATCHES_DESCRIPTION,
        default=None,
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
        json_schema_extra=get_example_extra(EXAMPLE_PERSON_ID),
    ),
    act_sso_code: Optional[str] = Query(
        description=PARAMETER_ACT_DESCRIPTION,
        default=None,
        alias="act",
        max_length=MAX_ACT_SSO_CODE_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
    ),
    ministry_slug: Optional[str] = Query(
        description=PARAMETER_MINISTRY_DESCRIPTION,
        default=None,
        alias="ministry",
        max_length=MAX_MINISTRY_SLUG_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
    ),
    sort: SearchSort = Query(
        default=SearchSort.RELEVANCE, description=PARAMETER_SORT_DESCRIPTION
    ),
    page: int = Query(
        description=PARAMETER_SEARCH_PAGE_DESCRIPTION,
        default=1,
        ge=1,
        le=search_service.MAX_SEARCH_PAGE,
    ),
    page_size: int = Query(
        description=PARAMETER_PAGE_SIZE_DESCRIPTION,
        default=_DEFAULT_PAGE_SIZE,
        ge=1,
        le=_MAX_PAGE_SIZE,
    ),
    session: Session = Depends(get_search_session),
) -> SearchReportMatchesResponse:
    validate_can_search_report_matches(
        query,
        parliament_number,
        date_from,
        date_to,
        report_type,
        person_id,
        act_sso_code,
        ministry_slug,
    )
    return search_service.search_report_matches(
        query,
        parliament_number,
        date_from,
        date_to,
        report_type,
        person_id,
        act_sso_code,
        ministry_slug,
        sort,
        page,
        page_size,
        session,
    )
