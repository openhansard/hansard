from typing import Optional

from sqlmodel import Field, SQLModel


class Act(SQLModel, table=True):
    id: int = Field(primary_key=True)
    sso_code: str
    title: str
    repealed_act_entry_id: Optional[int] = None
    bill_id: Optional[int] = None
