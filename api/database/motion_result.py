from sqlalchemy.dialects.postgresql import ENUM
from sqlmodel import Field, SQLModel

from enums import MotionResultKind


class MotionResult(SQLModel, table=True):
    __tablename__ = "motion_result"  # type: ignore[assignment]

    id: int = Field(primary_key=True)
    result: MotionResultKind = Field(
        sa_type=ENUM(MotionResultKind, name="motionresultkind", create_type=False)
    )
    result_text: str
    ordinal: int
    result_ordinal: int
    sprs_report_id: str
    result_sprs_report_id: str
