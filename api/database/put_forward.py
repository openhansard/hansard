from typing import Optional

from sqlalchemy.dialects.postgresql import ENUM
from sqlmodel import Field, SQLModel

from enums import PutForwardKind, PutForwardRole


class PutForward(SQLModel, table=True):
    __tablename__ = "put_forward"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    kind: PutForwardKind = Field(
        sa_type=ENUM(PutForwardKind, name="putforwardkind", create_type=False)
    )
    role: PutForwardRole = Field(
        sa_type=ENUM(PutForwardRole, name="putforwardrole", create_type=False)
    )
    on_behalf_of: Optional[str] = None
    extract: Optional[str] = None
    ordinal: int
    sprs_report_id: str
    speaker_id: Optional[int] = None
