from sqlalchemy.dialects.postgresql import ENUM
from sqlmodel import Field, SQLModel

from enums import RepeatKind


class ReportAskerRepeat(SQLModel, table=True):
    __tablename__ = "report_asker_repeat"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    kind: RepeatKind = Field(
        sa_type=ENUM(RepeatKind, name="repeatkind", create_type=False)
    )
    report_asker_id: int
    kept_report_id: int
