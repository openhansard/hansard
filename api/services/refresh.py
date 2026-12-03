from datetime import date, datetime
from typing import Optional

from psycopg.errors import InsufficientPrivilege, UndefinedTable
from sqlalchemy.exc import ProgrammingError
from sqlmodel import Session

from crud.minutes_run import CRUDMinutesRun
from crud.refresh_run import CRUDRefreshRun
from database.minutes_run import MinutesRun
from database.refresh_run import RefreshRun
from enums import RefreshRunStatus
from schemas.refresh import GetRefreshResponse
from utils.singapore_date import get_singapore_date


def _get_finished_date(finished_at: Optional[datetime]) -> Optional[date]:
    if finished_at is None:
        return None
    return get_singapore_date(finished_at)


def _get_refresh_response(
    succeeded_run: Optional[RefreshRun], succeeded_minutes_run: Optional[MinutesRun]
) -> GetRefreshResponse:
    minutes_last_checked_date = (
        None
        if succeeded_minutes_run is None
        else _get_finished_date(succeeded_minutes_run.finished_at)
    )
    if succeeded_run is None:
        return GetRefreshResponse(
            latest_sitting_date=None,
            last_checked_date=None,
            minutes_last_checked_date=minutes_last_checked_date,
        )
    return GetRefreshResponse(
        latest_sitting_date=succeeded_run.latest_sitting_date_with_text,
        last_checked_date=_get_finished_date(succeeded_run.finished_at),
        minutes_last_checked_date=minutes_last_checked_date,
    )


def _get_validated_succeeded_run(session: Session) -> Optional[RefreshRun]:
    try:
        return CRUDRefreshRun(session).get_latest_by_status(RefreshRunStatus.SUCCEEDED)
    except ProgrammingError as error:
        if isinstance(error.orig, UndefinedTable):
            return None
        if isinstance(error.orig, InsufficientPrivilege):
            return None
        raise


def _get_validated_succeeded_minutes_run(session: Session) -> Optional[MinutesRun]:
    try:
        return CRUDMinutesRun(session).get_latest_by_status(RefreshRunStatus.SUCCEEDED)
    except ProgrammingError as error:
        if isinstance(error.orig, UndefinedTable):
            return None
        if isinstance(error.orig, InsufficientPrivilege):
            return None
        raise


def get_refresh(session: Session, minutes_run_session: Session) -> GetRefreshResponse:
    return _get_refresh_response(
        _get_validated_succeeded_run(session),
        _get_validated_succeeded_minutes_run(minutes_run_session),
    )
