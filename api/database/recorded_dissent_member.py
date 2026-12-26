from typing import Optional

from sqlalchemy.dialects.postgresql import ENUM
from sqlmodel import Field, SQLModel

from enums import RecordedDissentSource


class RecordedDissentMember(SQLModel, table=True):
    __tablename__ = "recorded_dissent_member"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    ordinal: int
    printed_name: str
    list_source: RecordedDissentSource = Field(
        sa_type=ENUM(
            RecordedDissentSource, name="recordeddissentsource", create_type=False
        )
    )
    recorded_dissent_id: int
    speaker_id: Optional[int] = None
