from fastapi import APIRouter, Depends, Path
from sqlmodel import Session

from database.engine import get_session
from exceptions.base import ErrorCode
from schemas.office import GetPersonPrintedRangesResponse
from services import office as office_service
from utils.api_docs_text import (
    LIST_PERSON_PRINTED_RANGES_DESCRIPTION,
    PARAMETER_PERSON_ID_DESCRIPTION,
)
from utils.api_example import EXAMPLE_PERSON_ID, get_example_extra
from utils.error_responses import get_error_responses
from validators.request_limits import MAX_INTEGER_COLUMN_VALUE

router = APIRouter(prefix="/people", tags=["people"])


@router.get(
    "/{person_id}/printed-ranges",
    status_code=200,
    operation_id="listPersonPrintedRanges",
    summary="List a person's printed office titles",
    description=LIST_PERSON_PRINTED_RANGES_DESCRIPTION,
    responses=get_error_responses(ErrorCode.PERSON_NOT_FOUND),
)
def get_person_printed_ranges(
    person_id: int = Path(
        description=PARAMETER_PERSON_ID_DESCRIPTION,
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
        json_schema_extra=get_example_extra(EXAMPLE_PERSON_ID),
    ),
    session: Session = Depends(get_session),
) -> GetPersonPrintedRangesResponse:
    return office_service.get_person_printed_ranges(person_id, session)
