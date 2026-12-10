from typing import ClassVar

from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.orm import deferred
from sqlmodel import Field, SQLModel


class ReportSearch(SQLModel, table=True):
    __tablename__ = "report_search"  # type: ignore[assignment]

    report_id: int = Field(primary_key=True)
    # NOTE: a deferred class attribute, so reading a ReportSearch never loads the vector
    search_tsv: ClassVar = deferred(Column(TSVECTOR))
    character_count: int
