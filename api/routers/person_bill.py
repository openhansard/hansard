from fastapi import APIRouter, Depends, Path, Query
from sqlmodel import Session

from database.engine import get_session
from exceptions.base import ErrorCode
from schemas.bill import GetPersonBillsResponse
from services import bill as bill_service
from utils.api_docs_text import (
    LIST_PERSON_BILLS_DESCRIPTION,
    PARAMETER_PAGE_DESCRIPTION,
    PARAMETER_PAGE_SIZE_DESCRIPTION,
    PARAMETER_PERSON_ID_DESCRIPTION,
)
from utils.api_example import EXAMPLE_PERSON_ID, get_example_extra
from utils.error_responses import get_error_responses
from validators.request_limits import MAX_INTEGER_COLUMN_VALUE

_DEFAULT_PAGE_SIZE = 20
_MAX_PAGE_SIZE = 100

router = APIRouter(prefix="/people", tags=["people"])


@router.get(
    "/{person_id}/bills",
    status_code=200,
    operation_id="listPersonBills",
    summary="List Bills the person spoke on",
    description=LIST_PERSON_BILLS_DESCRIPTION,
    responses=get_error_responses(ErrorCode.PERSON_NOT_FOUND),
)
def get_person_bills(
    person_id: int = Path(
        description=PARAMETER_PERSON_ID_DESCRIPTION,
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
        json_schema_extra=get_example_extra(EXAMPLE_PERSON_ID),
    ),
    page: int = Query(
        description=PARAMETER_PAGE_DESCRIPTION,
        default=1,
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
    ),
    page_size: int = Query(
        description=PARAMETER_PAGE_SIZE_DESCRIPTION,
        default=_DEFAULT_PAGE_SIZE,
        ge=1,
        le=_MAX_PAGE_SIZE,
    ),
    session: Session = Depends(get_session),
) -> GetPersonBillsResponse:
    return bill_service.get_person_bills(person_id, page, page_size, session)
