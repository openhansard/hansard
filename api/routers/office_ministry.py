from fastapi import APIRouter, Depends, Path
from sqlmodel import Session

from database.engine import get_session
from schemas.office import GetAllMinistriesResponse, GetMinistryResponse
from services import office as office_service
from validators.request_limits import NO_NUL_BYTE_PATTERN

_MINISTRY_SLUG_MAX_LENGTH = 100

router = APIRouter(prefix="/offices", tags=["offices"])


@router.get("/ministries", status_code=200)
def get_all_ministries(
    session: Session = Depends(get_session),
) -> GetAllMinistriesResponse:
    return office_service.get_all_ministries(session)


@router.get("/ministries/{ministry_slug}", status_code=200)
def get_ministry(
    ministry_slug: str = Path(
        pattern=NO_NUL_BYTE_PATTERN, max_length=_MINISTRY_SLUG_MAX_LENGTH
    ),
    session: Session = Depends(get_session),
) -> GetMinistryResponse:
    return office_service.get_ministry(ministry_slug, session)
