from typing import Optional

from sqlmodel import Field, SQLModel


class MinutesRecordedDissent(SQLModel, table=True):
    __tablename__ = "minutes_recorded_dissent"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    ordinal: int
    printed_decision: str
    question_text: Optional[str] = None
    printed_list: str
    minutes_id: int
    recorded_dissent_id: int
