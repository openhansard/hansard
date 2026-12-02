from sqlalchemy.dialects.postgresql import ENUM
from sqlmodel import Field, SQLModel

from enums import MinistrySeeAlsoKind


class MinistrySeeAlso(SQLModel, table=True):
    __tablename__ = "ministry_see_also"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    note: str
    source_url: str
    effective_date_printed: str
    source_title: str
    kind: MinistrySeeAlsoKind = Field(
        sa_type=ENUM(MinistrySeeAlsoKind, name="ministryseealsokind", create_type=False)
    )
    ministry_id: int
    see_also_ministry_id: int
