from fastapi import APIRouter, Depends
from sqlmodel import Session

from database.engine import get_session
from schemas.dissent import GetAllDissentsResponse
from services import dissent as dissent_service
from utils.api_docs_text import GET_ALL_DISSENTS_DESCRIPTION

router = APIRouter(
    prefix="/dissents",
    tags=["dissents"],
)


@router.get(
    "",
    status_code=200,
    operation_id="listDissents",
    summary="List recorded dissents and abstentions",
    description=GET_ALL_DISSENTS_DESCRIPTION,
)
def get_all_dissents(session: Session = Depends(get_session)) -> GetAllDissentsResponse:
    return dissent_service.get_all_dissents(session)
