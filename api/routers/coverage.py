from fastapi import APIRouter, Depends
from sqlmodel import Session

from database.engine import get_session
from schemas.coverage import GetCoverageResponse
from services import coverage as coverage_service
from utils.api_docs_text import GET_COVERAGE_DESCRIPTION

router = APIRouter(prefix="/coverage", tags=["archive"])


@router.get(
    "",
    status_code=200,
    operation_id="getCoverage",
    summary="Get archive statistics",
    description=GET_COVERAGE_DESCRIPTION,
)
def get_coverage(
    session: Session = Depends(get_session),
    refresh_run_session: Session = Depends(get_session, use_cache=False),
) -> GetCoverageResponse:
    return coverage_service.get_coverage(session, refresh_run_session)
