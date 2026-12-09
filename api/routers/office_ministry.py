from fastapi import APIRouter, Depends, Path
from sqlmodel import Session

from database.engine import get_session
from schemas.office import GetAllMinistriesResponse, GetMinistryResponse
from services import office as office_service
from validators.request_limits import MAX_MINISTRY_SLUG_LENGTH, NO_NUL_BYTE_PATTERN

router = APIRouter(prefix="/offices", tags=["offices"])


@router.get("/ministries", status_code=200, operation_id="listMinistries")
def get_all_ministries(
    session: Session = Depends(get_session),
) -> GetAllMinistriesResponse:
    return office_service.get_all_ministries(session)


@router.get("/ministries/{ministry_slug}", status_code=200, operation_id="getMinistry")
def get_ministry(
    ministry_slug: str = Path(
        pattern=NO_NUL_BYTE_PATTERN, max_length=MAX_MINISTRY_SLUG_LENGTH
    ),
    session: Session = Depends(get_session),
) -> GetMinistryResponse:
    return office_service.get_ministry(ministry_slug, session)
