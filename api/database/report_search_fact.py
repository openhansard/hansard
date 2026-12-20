from typing import ClassVar

from pydantic import NaiveDatetime
from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.orm import deferred
from sqlmodel import Field, SQLModel


class ReportSearchFact(SQLModel, table=True):
    __tablename__ = "report_search_fact"  # type: ignore[assignment]

    report_id: int = Field(primary_key=True)
    character_count: int
    sitting_date: NaiveDatetime
    title: str
    parliament_number: int
    report_type: str
    # NOTE: a deferred class attribute, so reading a ReportSearchFact never loads the vector
    title_tsv: ClassVar = deferred(Column(TSVECTOR))
