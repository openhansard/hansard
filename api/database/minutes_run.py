from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, Text
from sqlmodel import Field, SQLModel

from enums import RefreshRunStatus


class MinutesRun(SQLModel, table=True):
    __tablename__ = "minutes_run"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    started_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False)
    )
    finished_at: Optional[datetime] = Field(
        default=None, sa_column=Column(DateTime(timezone=True), nullable=True)
    )
    status: RefreshRunStatus = Field(sa_column=Column(Text, nullable=False))
