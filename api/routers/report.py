from typing import Optional

from fastapi import APIRouter, Depends, Path, Query, Response
from sqlmodel import Session

from database.engine import get_search_session, get_session
from exceptions.base import ErrorCode
from schemas.report import GetReportMatchedWordsResponse, GetReportResponse
from services import report as report_service
from utils.api_docs_text import (
    GET_REPORT_MATCHED_WORDS_DESCRIPTION,
    GET_REPORT_PICTURE_DESCRIPTION,
    PARAMETER_Q_ANCHOR_DESCRIPTION,
    PARAMETER_Q_MATCHED_DESCRIPTION,
    PARAMETER_REPORT_SLUG_PATH_DESCRIPTION,
    PARAMETER_S_ORDINAL_DESCRIPTION,
    PARAMETER_SHA256_DESCRIPTION,
)
from utils.api_example import (
    EXAMPLE_MATCHED_WORD_QUERY,
    EXAMPLE_PICTURE_REPORT_SLUG,
    EXAMPLE_PICTURE_SHA256,
    EXAMPLE_REPORT_SLUG,
    get_example_extra,
)
from utils.error_responses import get_error_responses
from validators.request_limits import NO_NUL_BYTE_PATTERN
from validators.search import validate_can_get_report_matched_words

_MAX_SPEECH_ANCHOR_LENGTH = 200
_MAX_WORDS_LENGTH = 512
_SHA256_PATTERN = r"^[0-9a-f]{64}$"
_CACHE_CONTROL_HEADER = "Cache-Control"
_IMMUTABLE_CACHE_CONTROL = "public, max-age=31536000, immutable"
_PNG_MEDIA_TYPE = "image/png"
_JPEG_MEDIA_TYPE = "image/jpeg"

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get(
    "/{report_slug}",
    status_code=200,
    operation_id="getReport",
    summary="Get a report",
    responses=get_error_responses(
        ErrorCode.REPORT_NOT_FOUND, ErrorCode.REPORT_TAKEN_DOWN
    ),
)
def get_report(
    report_slug: str = Path(
        description=PARAMETER_REPORT_SLUG_PATH_DESCRIPTION,
        pattern=NO_NUL_BYTE_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_REPORT_SLUG),
    ),
    speech_ordinal: Optional[int] = Query(
        description=PARAMETER_S_ORDINAL_DESCRIPTION, default=None, alias="s", ge=0
    ),
    speech_anchor: Optional[str] = Query(
        description=PARAMETER_Q_ANCHOR_DESCRIPTION,
        default=None,
        alias="q",
        max_length=_MAX_SPEECH_ANCHOR_LENGTH,
    ),
    session: Session = Depends(get_session),
) -> GetReportResponse:
    return report_service.get_report(
        report_slug, speech_ordinal, speech_anchor, session
    )


@router.get(
    "/{report_slug}/matched-words",
    status_code=200,
    operation_id="getReportMatchedWords",
    summary="Get words to highlight in a report",
    description=GET_REPORT_MATCHED_WORDS_DESCRIPTION,
    responses=get_error_responses(
        ErrorCode.REPORT_NOT_FOUND,
        ErrorCode.REPORT_TAKEN_DOWN,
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
def get_report_matched_words(
    report_slug: str = Path(
        description=PARAMETER_REPORT_SLUG_PATH_DESCRIPTION,
        pattern=NO_NUL_BYTE_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_REPORT_SLUG),
    ),
    words: str = Query(
        description=PARAMETER_Q_MATCHED_DESCRIPTION,
        alias="q",
        max_length=_MAX_WORDS_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_MATCHED_WORD_QUERY),
    ),
    session: Session = Depends(get_search_session),
) -> GetReportMatchedWordsResponse:
    validate_can_get_report_matched_words(words)
    return report_service.get_report_matched_words(report_slug, words, session)


@router.get(
    "/{report_slug}/pictures/{sha256}",
    status_code=200,
    response_class=Response,
    operation_id="getReportPicture",
    summary="Get a report picture",
    description=GET_REPORT_PICTURE_DESCRIPTION,
    responses={
        200: {"content": {_PNG_MEDIA_TYPE: {}, _JPEG_MEDIA_TYPE: {}}},
        **get_error_responses(
            ErrorCode.REPORT_NOT_FOUND,
            ErrorCode.REPORT_PICTURE_NOT_FOUND,
            ErrorCode.REPORT_TAKEN_DOWN,
        ),
    },
)
def get_report_picture(
    report_slug: str = Path(
        description=PARAMETER_REPORT_SLUG_PATH_DESCRIPTION,
        pattern=NO_NUL_BYTE_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_PICTURE_REPORT_SLUG),
    ),
    sha256: str = Path(
        description=PARAMETER_SHA256_DESCRIPTION,
        pattern=_SHA256_PATTERN,
        json_schema_extra=get_example_extra(EXAMPLE_PICTURE_SHA256),
    ),
    session: Session = Depends(get_session),
) -> Response:
    report_picture = report_service.get_report_picture(report_slug, sha256, session)
    return Response(
        report_picture.picture_bytes,
        media_type=report_picture.media_type,
        headers={_CACHE_CONTROL_HEADER: _IMMUTABLE_CACHE_CONTROL},
    )
