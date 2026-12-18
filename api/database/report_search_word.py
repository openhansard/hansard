from sqlalchemy import ARRAY, Column, Integer, SmallInteger
from sqlmodel import Field, SQLModel


class ReportSearchWord(SQLModel, table=True):
    __tablename__ = "report_search_word"  # type: ignore[assignment]

    lexeme: str = Field(primary_key=True)
    report_count: int
    report_ids: list[int] = Field(sa_column=Column(ARRAY(Integer), nullable=False))
    mention_counts: list[int] = Field(
        sa_column=Column(ARRAY(SmallInteger), nullable=False)
    )
