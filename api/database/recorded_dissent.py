from datetime import date
from typing import Optional

from sqlalchemy.dialects.postgresql import ENUM
from sqlmodel import Field, SQLModel

from enums import RecordedDissentChoice


class RecordedDissent(SQLModel, table=True):
    __tablename__ = "recorded_dissent"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    sitting_date: date
    parliament_number: int
    speech_ordinal: Optional[int] = None
    choice: RecordedDissentChoice = Field(
        sa_type=ENUM(
            RecordedDissentChoice, name="recordeddissentchoice", create_type=False
        )
    )
    question_text: Optional[str] = None
    sprs_report_id: Optional[str] = None
