from typing import Optional

from sqlmodel import Session, col, select

from database.minutes_run import MinutesRun
from enums import RefreshRunStatus


class CRUDMinutesRun:
    def __init__(self, session: Session):
        self.session = session

    def get_latest_by_status(self, status: RefreshRunStatus) -> Optional[MinutesRun]:
        statement = (
            select(MinutesRun)
            .where(MinutesRun.status == status)
            .order_by(col(MinutesRun.started_at).desc())
        )
        return self.session.exec(statement).first()
