from typing import Optional

from sqlalchemy.dialects.postgresql import ENUM
from sqlmodel import Field, SQLModel

from enums import AmendmentOutcome, AmendmentTarget


class Amendment(SQLModel, table=True):
    id: int = Field(primary_key=True)
    target: AmendmentTarget = Field(
        sa_type=ENUM(AmendmentTarget, name="amendmenttarget", create_type=False)
    )
    outcome: Optional[AmendmentOutcome] = Field(
        default=None,
        sa_type=ENUM(AmendmentOutcome, name="amendmentoutcome", create_type=False),
    )
    outcome_text: Optional[str] = None
    implied_outcome: Optional[AmendmentOutcome] = Field(
        default=None,
        sa_type=ENUM(AmendmentOutcome, name="amendmentoutcome", create_type=False),
    )
    implied_outcome_text: Optional[str] = None
    on_behalf_of: Optional[str] = None
    ordinal: int
    outcome_ordinal: Optional[int] = None
    implied_outcome_ordinal: Optional[int] = None
    motion_ordinal: Optional[int] = None
    sprs_report_id: str
    outcome_sprs_report_id: Optional[str] = None
    motion_sprs_report_id: Optional[str] = None
    speaker_id: Optional[int] = None
    amends_id: Optional[int] = None
