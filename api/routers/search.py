from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from database.engine import get_search_session
from enums import SearchReportType, SearchSort
from exceptions.base import ErrorCode
from schemas.search import (
    SearchAbsentWordsResponse,
    SearchDivisionsResponse,
    SearchReportMatchesResponse,
    SearchReportsResponse,
    SearchSpeechesResponse,
)
from services import search as search_service
from utils.api_docs_text import (
    PARAMETER_ACT_DESCRIPTION,
    PARAMETER_ASKED_BY_DESCRIPTION,
    PARAMETER_MATCHES_PER_REPORT_DESCRIPTION,
    PARAMETER_MINISTRY_DESCRIPTION,
    PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION,
    PARAMETER_PERSON_ID_REPORT_MATCHES_DESCRIPTION,
    PARAMETER_REPORT_QUERY_DESCRIPTION,
    PARAMETER_REPORT_TYPE_DESCRIPTION,
    PARAMETER_SEARCH_CONSTITUENCY_DESCRIPTION,
    SEARCH_ABSENT_WORDS_DESCRIPTION,
    SEARCH_DIVISIONS_DESCRIPTION,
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
    validate_can_search_absent_words,
    validate_can_search_divisions,
    validate_can_search_report_matches,
    validate_can_search_reports,
    validate_can_search_speeches,
)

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
        ErrorCode.PERSON_NOT_FOUND,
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
        default=None,
        ge=EARLIEST_SEARCH_DATE,
        le=LATEST_SEARCH_DATE,
    ),
    date_to: Optional[date] = Query(
        default=None,
        ge=EARLIEST_SEARCH_DATE,
        le=LATEST_SEARCH_DATE,
    ),
    report_type: Optional[SearchReportType] = Query(
        description=PARAMETER_REPORT_TYPE_DESCRIPTION, default=None
    ),
    person_id: Optional[int] = Query(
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
    asked_by_person_id: Optional[int] = Query(
        description=PARAMETER_ASKED_BY_DESCRIPTION,
        default=None,
        alias="asked_by",
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
        json_schema_extra=get_example_extra(EXAMPLE_PERSON_ID),
    ),
    sort: SearchSort = Query(default=SearchSort.RELEVANCE),
    page: int = Query(
        default=1,
        ge=1,
        le=search_service.MAX_SEARCH_PAGE,
    ),
    page_size: int = Query(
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
        asked_by_person_id,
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
        asked_by_person_id,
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
        default=None,
        ge=EARLIEST_SEARCH_DATE,
        le=LATEST_SEARCH_DATE,
    ),
    date_to: Optional[date] = Query(
        default=None,
        ge=EARLIEST_SEARCH_DATE,
        le=LATEST_SEARCH_DATE,
    ),
    report_type: Optional[SearchReportType] = Query(
        description=PARAMETER_REPORT_TYPE_DESCRIPTION, default=None
    ),
    is_text_available: Optional[bool] = Query(default=None),
    ministry_slug: Optional[str] = Query(
        description=PARAMETER_MINISTRY_DESCRIPTION,
        default=None,
        alias="ministry",
        max_length=MAX_MINISTRY_SLUG_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
    ),
    sort: SearchSort = Query(default=SearchSort.RELEVANCE),
    page: int = Query(
        default=1,
        ge=1,
        le=search_service.MAX_SEARCH_PAGE,
    ),
    page_size: int = Query(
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
    responses=get_error_responses(
        ErrorCode.ACT_NOT_FOUND,
        ErrorCode.SEARCH_MINISTRY_NOT_FOUND,
        ErrorCode.PERSON_NOT_FOUND,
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
        default=None,
        ge=EARLIEST_SEARCH_DATE,  # pyright: ignore[reportArgumentType]
        le=LATEST_SEARCH_DATE,  # pyright: ignore[reportArgumentType]
    ),
    date_to: Optional[date] = Query(
        default=None,
        ge=EARLIEST_SEARCH_DATE,  # pyright: ignore[reportArgumentType]
        le=LATEST_SEARCH_DATE,  # pyright: ignore[reportArgumentType]
    ),
    report_type: Optional[SearchReportType] = Query(
        description=PARAMETER_REPORT_TYPE_DESCRIPTION, default=None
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
    asked_by_person_id: Optional[int] = Query(
        description=PARAMETER_ASKED_BY_DESCRIPTION,
        default=None,
        alias="asked_by",
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
        json_schema_extra=get_example_extra(EXAMPLE_PERSON_ID),
    ),
    sort: SearchSort = Query(default=SearchSort.RELEVANCE),
    page: int = Query(
        default=1,
        ge=1,
        le=search_service.MAX_SEARCH_PAGE,
    ),
    page_size: int = Query(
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
        asked_by_person_id,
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
        asked_by_person_id,
        sort,
        page,
        page_size,
        session,
    )


@router.get(
    "/divisions",
    status_code=200,
    operation_id="searchDivisions",
    summary="Search the reports that hold a recorded vote",
    description=SEARCH_DIVISIONS_DESCRIPTION,
    responses=get_error_responses(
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
def search_divisions(
    query: str = Query(
        alias="q",
        max_length=MAX_SEARCH_QUERY_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_SEARCH_QUERY),
    ),
    session: Session = Depends(get_search_session),
) -> SearchDivisionsResponse:
    validate_can_search_divisions(query)
    return search_service.search_divisions(query, session)


@router.get(
    "/absent-words",
    status_code=200,
    operation_id="searchAbsentWords",
    summary="Find the searched words that no report holds",
    description=SEARCH_ABSENT_WORDS_DESCRIPTION,
    responses=get_error_responses(
        ErrorCode.SEARCH_CONNECTOR_WITHOUT_OPERAND,
        ErrorCode.SEARCH_WILDCARD_ROOT_TOO_SHORT,
        ErrorCode.SEARCH_TOO_MANY_ALTERNATIVES,
        ErrorCode.SEARCH_WILDCARD_IN_NEGATED_PROXIMITY,
        ErrorCode.SEARCH_TOO_MANY_DISTANCE_CHECKS,
        ErrorCode.SEARCH_RATE_LIMITED,
        ErrorCode.SEARCH_BUSY,
        ErrorCode.SEARCH_TIMED_OUT,
    ),
)
def search_absent_words(
    query: str = Query(
        alias="q",
        max_length=MAX_SEARCH_QUERY_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_SEARCH_QUERY),
    ),
    session: Session = Depends(get_search_session),
) -> SearchAbsentWordsResponse:
    validate_can_search_absent_words(query)
    return search_service.search_absent_words(query, session)
