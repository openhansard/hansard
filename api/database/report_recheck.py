from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, Text
from sqlmodel import Field, SQLModel

from enums import ReportRecheckOutcome


class ReportRecheck(SQLModel, table=True):
    __tablename__ = "report_recheck"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    report_id: str
    fetched_content_hash: Optional[str] = None
    checked_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False)
    )
    outcome: ReportRecheckOutcome = Field(sa_column=Column(Text, nullable=False))
