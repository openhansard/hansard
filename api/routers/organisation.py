from fastapi import APIRouter, Depends
from sqlmodel import Session

from database.engine import get_session
from schemas.organisation import GetAllOrganisationsResponse
from services import organisation as organisation_service

router = APIRouter(prefix="/organisations", tags=["organisations"])


@router.get(
    "",
    status_code=200,
    operation_id="listOrganisations",
    summary="List organisations",
)
def get_all_organisations(
    session: Session = Depends(get_session),
) -> GetAllOrganisationsResponse:
    return organisation_service.get_all_organisations(session)
