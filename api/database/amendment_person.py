from typing import Optional

from sqlalchemy.dialects.postgresql import ENUM
from sqlmodel import Field, SQLModel

from enums import PutForwardRole


class AmendmentPerson(SQLModel, table=True):
    __tablename__ = "amendment_person"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    role: PutForwardRole = Field(
        sa_type=ENUM(PutForwardRole, name="putforwardrole", create_type=False)
    )
    amendment_id: int
    speaker_id: Optional[int] = None
