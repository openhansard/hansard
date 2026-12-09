from fastapi import APIRouter, Depends
from sqlmodel import Session

from database.engine import get_session
from schemas.refresh import GetRefreshResponse
from services import refresh as refresh_service
from utils.api_docs_text import GET_REFRESH_DESCRIPTION

router = APIRouter(prefix="/refresh", tags=["updates"])


@router.get(
    "",
    status_code=200,
    operation_id="getRefresh",
    summary="Get archive update dates",
    description=GET_REFRESH_DESCRIPTION,
)
def get_refresh(session: Session = Depends(get_session)) -> GetRefreshResponse:
    return refresh_service.get_refresh(session)
