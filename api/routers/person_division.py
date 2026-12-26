from fastapi import APIRouter, Depends, Path
from sqlmodel import Session

from database.engine import get_session
from exceptions.base import ErrorCode
from schemas.division import GetPersonDivisionsResponse
from services import division as division_service
from utils.api_docs_text import LIST_PERSON_DIVISIONS_DESCRIPTION
from utils.api_example import EXAMPLE_PERSON_ID, get_example_extra
from utils.error_responses import get_error_responses
from validators.request_limits import MAX_INTEGER_COLUMN_VALUE

router = APIRouter(prefix="/people", tags=["people"])


@router.get(
    "/{person_id}/divisions",
    status_code=200,
    operation_id="listPersonDivisions",
    summary="List the counted votes that name the person",
    description=LIST_PERSON_DIVISIONS_DESCRIPTION,
    responses=get_error_responses(ErrorCode.PERSON_NOT_FOUND),
)
def get_person_divisions(
    person_id: int = Path(
        ge=1,
        le=MAX_INTEGER_COLUMN_VALUE,
        json_schema_extra=get_example_extra(EXAMPLE_PERSON_ID),
    ),
    session: Session = Depends(get_session),
) -> GetPersonDivisionsResponse:
    return division_service.get_person_divisions(person_id, session)
