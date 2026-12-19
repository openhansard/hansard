from typing import Optional

from sqlalchemy import ARRAY, Column, Integer
from sqlmodel import Field, SQLModel


class ReportSearchWildcardWord(SQLModel, table=True):
    __tablename__ = "report_search_wildcard_word"  # type: ignore[assignment]

    word: str = Field(primary_key=True)
    clean_ids: Optional[list[int]] = Field(
        default=None, sa_column=Column(ARRAY(Integer))
    )
    other_ids: Optional[list[int]] = Field(
        default=None, sa_column=Column(ARRAY(Integer))
    )
