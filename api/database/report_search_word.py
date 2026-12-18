from sqlmodel import Field, SQLModel


class ReportSearchWord(SQLModel, table=True):
    __tablename__ = "report_search_word"  # type: ignore[assignment]

    lexeme: str = Field(primary_key=True)
    report_count: int
